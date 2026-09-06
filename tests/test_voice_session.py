"""
Unit Tests for Full-Duplex Voice Session Architecture
Tests:
1. TTSSession creation, lifecycle, atomic cancellation, and session isolation.
2. VoiceSession state machine transitions and authoritative tracking.
3. Multi-factor EchoClassifier with phonetic drift rejection and short-command protection.
4. Agent Intent Classifier, context isolation for greetings, and response brevity.
"""

import pytest
import asyncio
import time
from backend.voice.tts_session import TTSSession, TTSSessionManager, TTSSessionStatus
from backend.voice.session import VoiceSessionManager, VoiceState
from backend.voice.echo_filter import AcousticEchoFilter
from backend.agent.core import FridayAgentCore


def test_tts_session_lifecycle():
    """Verify TTSSession creation, state changes, and completion."""
    async def _test():
        manager = TTSSessionManager()
        session = await manager.create_session("Opening Chrome for you.", voice="en-US-AriaNeural")

        assert session.status == TTSSessionStatus.QUEUED
        assert not session.is_cancelled
        assert session.id.startswith("tts_")

        session.mark_playing(chunk="Opening Chrome", chunk_idx=1)
        assert session.status == TTSSessionStatus.PLAYING
        assert session.currently_playing_chunk == "Opening Chrome"
        assert manager.is_speaking()
        assert manager.get_currently_playing_chunk() == "Opening Chrome"

        session.mark_completed()
        assert session.status == TTSSessionStatus.COMPLETED
        assert not manager.is_speaking()

    asyncio.run(_test())


def test_tts_session_cancellation_and_isolation():
    """Verify that cancelling a session prevents it from continuing, and creating Session B cancels Session A."""
    async def _test():
        manager = TTSSessionManager()
        session_a = await manager.create_session("First sentence being spoken.")
        session_a.mark_playing(chunk="First sentence", chunk_idx=1)

        assert manager.is_speaking()

        # Create Session B: must cancel Session A
        session_b = await manager.create_session("Second sentence interrupting.")
        assert session_a.is_cancelled
        assert session_a.status == TTSSessionStatus.CANCELLED
        assert manager.get_current_session().id == session_b.id

        # Test explicit barge-in cancellation
        cancelled = manager.cancel_current_session(reason="barge_in")
        assert cancelled is True
        assert session_b.is_cancelled
        assert session_b.status == TTSSessionStatus.CANCELLED
        assert not manager.is_speaking()

    asyncio.run(_test())


def test_voice_session_state_machine():
    """Verify authoritative VoiceSession state transitions."""
    async def _test():
        session_mgr = VoiceSessionManager()

        assert session_mgr.session.state == VoiceState.IDLE

        # User turns Voice Mode on
        await session_mgr.set_listening(True)
        assert session_mgr.session.state == VoiceState.LISTENING
        assert session_mgr.session.listening is True

        # TTS begins speaking
        await session_mgr.on_tts_start(tts_session_id="tts_101", text="I am reading your email.")
        assert session_mgr.session.state == VoiceState.SPEAKING
        assert session_mgr.session.tts_playing is True
        assert session_mgr.session.current_tts_session_id == "tts_101"

        # User barges in
        await session_mgr.on_barge_in(reason="user_voice")
        assert session_mgr.session.barge_in_count == 1
        assert session_mgr.session.tts_playing is False
        # Immediately returns to listening because voice mode is active
        assert session_mgr.session.state == VoiceState.LISTENING

    asyncio.run(_test())


def test_echo_filter_exact_and_substring_match():
    """Verify acoustic echo filter catches exact and partial assistant utterances."""
    ef = AcousticEchoFilter()
    spoken = "Hello! What can I help you with today? I have opened your calendar."
    ef.record_speech(spoken)

    # Verbatim match
    assert ef.is_echo("What can I help you with today?") is True
    assert ef.is_echo("I have opened your calendar") is True

    # Irrelevant user speech
    assert ef.is_echo("What is the capital of France?") is False


def test_echo_filter_stt_phoneme_drift_and_hallucination():
    """
    Verify acoustic echo filter catches the real-world phoneme drift from production logs:
    Assistant spoke: '...Whether it's finding more info on Nati, watching the Avengers: Doomsday trailer...'
    STT misheard: 'Doomsday trailer is no longer otoday? Whether it's finding more info on Nati, watc'
    """
    ef = AcousticEchoFilter()
    assistant_utterance = (
        "Hello there! It's great to see you again. What can I help you with today? "
        "Whether it's finding more info on Nati, watching the Avengers: Doomsday trailer, "
        "or anything else, just let me know!"
    )
    ef.record_speech(assistant_utterance)

    misheard_mic_input = "Doomsday trailer is no longer otoday? Whether it's finding more info on Nati, watc"
    assert ef.is_echo(misheard_mic_input) is True


def test_echo_filter_short_command_protection():
    """
    Verify Phase 8 short-command shield:
    When Friday says 'Opening YouTube for you now.',
    a user saying 'open youtube' must NOT be discarded as echo!
    """
    ef = AcousticEchoFilter()
    ef.record_speech("Opening YouTube for you now.")

    # Short genuine user commands must be allowed through
    assert ef.is_echo("open youtube") is False
    assert ef.is_echo("play youtube") is False
    assert ef.is_echo("stop") is False
    assert ef.is_echo("cancel") is False
    assert ef.is_echo("what time is it") is False

    # But an exact match of the long assistant response should be caught
    assert ef.is_echo("opening youtube for you now") is True


def test_agent_intent_classification():
    """Verify lightweight conversational intent classifier."""
    agent = FridayAgentCore()

    assert agent._classify_intent("Hello Friday") == "GREETING"
    assert agent._classify_intent("hey friday") == "GREETING"
    assert agent._classify_intent("Good morning") == "GREETING"
    assert agent._classify_intent("hi") == "GREETING"

    assert agent._classify_intent("Explain how an electric motor works") == "EXPLANATION_REQUEST"
    assert agent._classify_intent("Why did the server crash?") == "EXPLANATION_REQUEST"
    assert agent._classify_intent("Give me a detailed report on quarterly sales") == "EXPLANATION_REQUEST"

    assert agent._classify_intent("yes") == "CONFIRMATION"
    assert agent._classify_intent("cancel that") == "CANCELLATION"
    assert agent._classify_intent("open google chrome") == "STANDARD"


def test_agent_response_brevity_sanitizer():
    """Verify response sanitizer trims greetings and action confirmations."""
    agent = FridayAgentCore()

    # 1. Greeting trimming: Rambling multi-sentence response should be pruned
    rambling_greeting = (
        "Hello there! It's great to see you again. What can I help you with today? "
        "Whether it's finding more info on Nati, watching the Avengers: Doomsday trailer, "
        "or anything else, just let me know!"
    )
    clean_greeting = agent._sanitize_agent_response(
        rambling_greeting,
        executed_tools=[],
        intent="GREETING",
        user_query="Hello Friday"
    )
    # Must be 1-2 clean sentences without the rambling movie references
    assert "Doomsday" not in clean_greeting
    assert "Nati" not in clean_greeting
    assert clean_greeting.startswith("Hello there!")

    # 2. Action confirmation brevity
    tool_response = "Opening YouTube for you now. It successfully launched in your default web browser."
    clean_tool = agent._sanitize_agent_response(
        tool_response,
        executed_tools=["launch_app"],
        intent="STANDARD",
        user_query="open youtube"
    )
    assert clean_tool == "Opening YouTube for you now."


def test_voice_transcribe_endpoint_empty_handling():
    """Verify /api/voice/transcribe handles empty payloads gracefully."""
    from fastapi.testclient import TestClient
    from backend.server.app import app

    client = TestClient(app)
    res = client.post("/api/voice/transcribe", json={})
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is False
    assert "No audio data" in data["error"]

