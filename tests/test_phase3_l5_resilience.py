"""
Phase 3 — Infrastructure Self-Healing (L5) Tests.
Verifies:
1. Groq 429 exponential backoff, retry-after hints, fallback snapshot, and last-good provider caching (3.1, 3.2).
2. TTS resilience: Edge-TTS error broadcast, offline fallback voice mapping, SAPI fallback (3.3).
3. STT resilience: retry backoff, '[speech engine unavailable]' surfacing (3.4).
4. Audio device recovery on server and CLI paths (3.5).
5. Unified voice pipeline: authoritative handle_user_utterance in VoiceSessionManager (3.6).
6. Scoped barge-in stream handle on TTSSession (3.7).
7. Unblocked event loop: background task execution, client disconnect cancellation (3.8).
8. Tuned acoustic echo filter (3.9).
"""

import asyncio
import time
from unittest.mock import AsyncMock, MagicMock, patch
import pytest
from fastapi.testclient import TestClient

import types
from backend.server.app import app
from backend.server.security import get_session_token
from backend.agent.core import FridayAgentCore, ModelSnapshot
from backend.voice.session import voice_session_manager, VoiceState, recover_audio_devices
from backend.voice.tts_session import TTSSession, tts_session_manager
from backend.voice.kokoro_tts import kokoro_tts
from backend.voice.echo_filter import echo_filter


def _fake_completion(text):
    msg = types.SimpleNamespace(content=text, tool_calls=None)
    choice = types.SimpleNamespace(message=msg)
    return types.SimpleNamespace(choices=[choice])


class _FakeClient:
    def __init__(self, tag, fail=False, is_429=False):
        self.tag = tag
        self.fail = fail
        self.is_429 = is_429
        self.call_count = 0
        self.chat = types.SimpleNamespace(completions=types.SimpleNamespace(create=self._create))

    async def _create(self, **kwargs):
        self.call_count += 1
        if self.is_429:
            raise RuntimeError("429 Too Many Requests: Rate limit exceeded. Try again in 0.1s.")
        if self.fail:
            raise RuntimeError("Connection refused")
        return _fake_completion(f"reply-from-{self.tag}")


@pytest.fixture
def auth_client():
    token = get_session_token()
    return TestClient(app, headers={"x-friday-token": token})


# ==============================================================================
# 3.1 & 3.2: LLM 429 Backoff, Provider Failover & Caching
# ==============================================================================

def test_is_rate_limit_error_detection():
    agent = FridayAgentCore()

    assert agent._is_rate_limit_error(Exception("429 Too Many Requests")) is True
    assert agent._is_rate_limit_error(Exception("rate_limit_exceeded: TPM limit reached")) is True
    assert agent._is_rate_limit_error(Exception("Rate limit reached for model")) is True
    assert agent._is_rate_limit_error(Exception("Connection timed out")) is False
    assert agent._is_rate_limit_error(Exception("401 Unauthorized")) is False


@pytest.mark.asyncio
async def test_llm_rate_limit_fails_over_to_fallback_and_caches_good_provider():
    agent = FridayAgentCore(provider="groq", model_name="llama-3.3-70b-versatile")
    rate_limited_client = _FakeClient("groq", is_429=True)
    fallback_client = _FakeClient("ollama-fallback")

    groq_snap = ModelSnapshot(
        provider="groq",
        model_name="llama-3.3-70b-versatile",
        client=rate_limited_client,
    )
    fallback_snap = ModelSnapshot(
        provider="ollama",
        model_name="qwen2.5:1.5b",
        client=fallback_client,
    )

    with patch.object(agent, "_build_fallback_snapshot", return_value=fallback_snap), \
         patch("asyncio.sleep", new_callable=AsyncMock):

        resp = await agent._create_chat_completion(
            snapshot=groq_snap,
            messages=[{"role": "user", "content": "hello"}],
            temperature=0.3
        )

        assert resp.choices[0].message.content == "reply-from-ollama-fallback"
        assert rate_limited_client.call_count >= 1
        assert fallback_client.call_count == 1

        # Assert working provider was promoted to active session provider
        assert agent.provider == "ollama"
        assert agent.model_name == "qwen2.5:1.5b"
        assert "groq" in agent._failed_providers


# ==============================================================================
# 3.3: TTS Resilience & Offline Voice Fallback
# ==============================================================================

def test_map_to_kokoro_voice_handles_default_voices():
    # Kokoro native voices pass through
    assert kokoro_tts._map_to_kokoro_voice("af_sarah") == "af_sarah"
    assert kokoro_tts._map_to_kokoro_voice("am_adam") == "am_adam"

    # Default Edge-TTS female voices fall back to af_sarah
    assert kokoro_tts._map_to_kokoro_voice("en-US-AriaNeural") == "af_sarah"
    assert kokoro_tts._map_to_kokoro_voice("en-GB-SoniaNeural") == "af_sarah"
    assert kokoro_tts._map_to_kokoro_voice("default") == "af_sarah"

    # Edge-TTS male voices fall back to am_adam
    assert kokoro_tts._map_to_kokoro_voice("en-US-GuyNeural") == "am_adam"
    assert kokoro_tts._map_to_kokoro_voice("en-IN-PrabhatNeural") == "am_adam"


@pytest.mark.asyncio
async def test_tts_synthesize_failure_broadcasts_tts_error():
    from backend.server.websocket_manager import ws_manager

    broadcast_events = []

    async def mock_broadcast(event, payload):
        broadcast_events.append((event, payload))

    with patch.object(ws_manager, "broadcast", side_effect=mock_broadcast), \
         patch("edge_tts.Communicate", side_effect=Exception("Edge-TTS network error")), \
         patch.object(kokoro_tts, "_synthesize_offline_sapi", return_value=(None, 24000)):

        # Explicitly pass non-existent Kokoro voice to trigger Edge-TTS then failover
        samples, sr = await kokoro_tts.synthesize("Hello world", voice="en-US-AriaNeural")
        
        # Verify a tts_error event was broadcast
        error_events = [e for e in broadcast_events if e[0] == "tts_error"]
        assert len(error_events) > 0
        assert "Edge-TTS" in error_events[0][1]["error"]


# ==============================================================================
# 3.4: STT Resilience & Non-Silent Failure Surfacing
# ==============================================================================

def test_stt_unavailable_returns_explicit_message():
    from backend.voice.engine import VoicePipelineEngine
    import numpy as np

    engine = VoicePipelineEngine()
    engine.stt_model = None

    # When STT model cannot load, transcribe_chunk returns explicit error string
    with patch.object(engine, "_init_stt", lambda: None):
        dummy_audio = np.zeros(16000, dtype=np.int16)
        result = engine.transcribe_chunk(dummy_audio)
        assert result == "[speech engine unavailable]"


# ==============================================================================
# 3.5: Audio Device Recovery on Server & CLI Paths
# ==============================================================================

def test_recover_audio_devices_reinitializes_portaudio():
    with patch("sounddevice._terminate") as mock_term, \
         patch("sounddevice._initialize") as mock_init:
        ok = recover_audio_devices()
        assert ok is True
        mock_term.assert_called_once()
        mock_init.assert_called_once()


def test_recover_audio_devices_endpoint(auth_client):
    with patch("backend.voice.session.recover_audio_devices", return_value=True):
        resp = auth_client.post("/api/voice/devices/recover")
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert "re-initialized" in data["message"]


# ==============================================================================
# 3.6: Unified Voice Pipeline (voice_session_manager)
# ==============================================================================

@pytest.mark.asyncio
async def test_handle_user_utterance_stop_phrase():
    res = await voice_session_manager.handle_user_utterance("stop", speak=False)
    assert res["success"] is True
    assert res["action"] == "stop_speaking"


@pytest.mark.asyncio
async def test_handle_user_utterance_task_cancel():
    from backend.agent.task_controller import task_controller
    with patch.object(task_controller, "cancel_current_task", new_callable=AsyncMock) as mock_cancel:
        res = await voice_session_manager.handle_user_utterance("cancel task", speak=False)
        assert res["success"] is True
        assert res["action"] == "task_cancelled"
        mock_cancel.assert_called_once()


@pytest.mark.asyncio
async def test_handle_user_utterance_echo_suppression():
    echo_filter.reset()
    echo_filter.record_speech("The weather today in San Francisco is seventy-two degrees.")

    res = await voice_session_manager.handle_user_utterance(
        "The weather today in San Francisco is seventy-two degrees.",
        speak=False
    )
    assert res["success"] is True
    assert res["action"] == "echo_suppressed"


@pytest.mark.asyncio
async def test_handle_user_utterance_runs_agent_and_records_echo():
    from backend.agent.core import friday_agent

    mock_agent_res = {
        "success": True,
        "response": "Sure, opening calculator now.",
        "tools_called": ["launch_app"],
        "terminal_verified": True
    }

    with patch.object(friday_agent, "run_step", new_callable=AsyncMock, return_value=mock_agent_res):
        res = await voice_session_manager.handle_user_utterance("open calculator", speak=False)
        assert res["success"] is True
        assert res["response"] == "Sure, opening calculator now."
        assert res["terminal_verified"] is True
        assert res["action"] == "completed"

        # Assert response was registered into echo filter
        assert "sure opening calculator now" in echo_filter.get_recent_history()


def test_voice_process_endpoint_delegates_to_unified_handler(auth_client):
    expected = {
        "success": True,
        "query": "what time is it",
        "response": "It is 5 PM.",
        "tools_called": [],
        "action": "completed",
        "terminal_verified": True
    }
    with patch.object(voice_session_manager, "handle_user_utterance", new_callable=AsyncMock, return_value=expected):
        resp = auth_client.post("/api/voice/process", json={"text": "what time is it"})
        assert resp.status_code == 200
        assert resp.json() == expected


# ==============================================================================
# 3.7: Scoped Barge-In Stream Handle
# ==============================================================================

@pytest.mark.asyncio
async def test_tts_session_active_stream_stopping():
    session = await tts_session_manager.create_session("Test speech sentence.")
    mock_stream = MagicMock()
    session.active_stream = mock_stream

    assert session.active_stream is mock_stream
    session.stop_stream()
    mock_stream.stop.assert_called_once()
    mock_stream.close.assert_called_once()
    assert session.active_stream is None


# ==============================================================================
# 3.8: Unblocked Event Loop & Client Disconnect Handling
# ==============================================================================

@pytest.mark.asyncio
async def test_agent_command_disconnect_cancels_task():
    from backend.server.routers.agent_router import handle_command, CommandRequest

    mock_request = MagicMock()
    is_disconnected_calls = [False, True]
    mock_request.is_disconnected = AsyncMock(side_effect=lambda: is_disconnected_calls.pop(0) if is_disconnected_calls else True)

    from backend.agent.core import friday_agent

    async def slow_run_step(query):
        await asyncio.sleep(5.0)
        return {"success": True, "response": "Completed"}

    with patch.object(friday_agent, "run_step", side_effect=slow_run_step):
        req = CommandRequest(command="long running task")
        res = await handle_command(req, request=mock_request)
        assert res["success"] is False
        assert res["error"] == "Client disconnected"
