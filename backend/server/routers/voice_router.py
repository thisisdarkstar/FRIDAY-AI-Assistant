"""
FRIDAY Voice & Speech Synthesis Router.
Handles TTS playback, voice persona switching, barge-in interruption, and voice transcription processing.
"""

import asyncio
import logging
from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel

from backend.memory.store import memory_store
from backend.server.security import verify_security_token
from backend.server.websocket_manager import ws_manager

logger = logging.getLogger(__name__)

voice_router = APIRouter(tags=["Voice"])


class TTSRequest(BaseModel):
    text: Optional[str] = None
    message: Optional[str] = None
    voice: Optional[str] = None


@voice_router.post("/api/tts")
async def handle_tts(req: Request):
    """Synthesize and stream audio response."""
    body = {}
    try:
        body = await req.json()
    except Exception:
        pass
    text = body.get("text") or body.get("message") or ""
    if not text:
        return {"success": False, "error": "No text provided for speech synthesis"}

    from backend.voice.engine import voice_engine
    voice_engine.speak(text)
    return {"success": True, "message": "Speech synthesis completed"}


@voice_router.post("/api/tts/stop")
@voice_router.post("/api/tts/barge-in")
@voice_router.post("/api/voice/barge-in")
async def handle_tts_stop():
    """Stop active speech synthesis immediately (Barge-In) via authoritative session manager."""
    from backend.voice.engine import voice_engine
    from backend.voice.session import voice_session_manager
    from backend.voice.tts_session import tts_session_manager

    voice_engine.stop_tts()
    tts_session_manager.cancel_all(reason="barge_in_endpoint")
    await voice_session_manager.on_barge_in(reason="barge_in_endpoint")

    try:
        from backend.agent.task_controller import task_controller
        await task_controller.cancel_current_task(reason="Barge-in API endpoint called")
    except Exception as ex:
        logger.debug(f"[VoiceRouter] Task controller cancel error: {ex}")

    return {"success": True, "message": "TTS audio playback interrupted and task cancelled"}


@voice_router.get("/api/tts/voices")
async def get_available_voices():
    """Get list of available TTS voices and currently active voice."""
    from backend.voice.kokoro_tts import kokoro_tts
    return {
        "success": True,
        "current_voice": kokoro_tts.current_voice,
        "voices": kokoro_tts.get_available_voices()
    }


@voice_router.post("/api/tts/voice/switch", dependencies=[Depends(verify_security_token)])
async def switch_voice(req: Request):
    """Dynamically switch active TTS voice."""
    body = {}
    try:
        body = await req.json()
    except Exception:
        pass
    voice_id = body.get("voice") or body.get("voice_id")
    if not voice_id:
        return {"success": False, "error": "voice_id is required"}

    from backend.voice.kokoro_tts import kokoro_tts
    success = kokoro_tts.set_voice(voice_id)
    return {
        "success": success,
        "current_voice": kokoro_tts.current_voice,
        "message": f"TTS voice set to {kokoro_tts.current_voice}"
    }


@voice_router.get("/api/tts/status")
async def get_tts_status():
    """Get active TTS status."""
    from backend.voice.tts_session import tts_session_manager
    from backend.voice.kokoro_tts import kokoro_tts
    return {
        "success": True,
        "playing": tts_session_manager.is_speaking(),
        "queued": 0,
        "current_voice_id": kokoro_tts.current_voice
    }


@voice_router.post("/api/voice/transcribe")
async def handle_transcribe_audio(req: Request):
    """
    Transcribe audio recorded from client (e.g. MediaRecorder or AudioContext)
    using local faster-whisper STT engine.
    Supports JSON with base64 audio or direct binary payload.
    """
    import io
    import soundfile as sf
    import numpy as np
    from backend.voice.engine import voice_engine

    audio_bytes = None
    content_type = req.headers.get("content-type", "")

    if "application/json" in content_type:
        body = await req.json()
        b64_audio = body.get("audio") or body.get("data") or ""
        if b64_audio:
            import base64
            if "," in b64_audio:
                b64_audio = b64_audio.split(",", 1)[1]
            audio_bytes = base64.b64decode(b64_audio)
    else:
        audio_bytes = await req.body()

    if not audio_bytes:
        return {"success": False, "error": "No audio data received", "text": ""}

    try:
        audio_io = io.BytesIO(audio_bytes)
        data, sr = sf.read(audio_io)

        if len(data.shape) > 1:
            data = np.mean(data, axis=1)

        if sr != 16000:
            from scipy import signal
            num_samples = int(len(data) * 16000 / sr)
            data = signal.resample(data, num_samples)

        text = voice_engine.transcribe_chunk(data)
        logger.info(f"[VoiceRouter] Transcribed audio upload: '{text}'")
        return {"success": True, "text": text, "transcript": text}
    except Exception as e:
        logger.error(f"[VoiceRouter] Audio transcription error: {e}")
        return {"success": False, "error": str(e), "text": ""}


@voice_router.post("/api/voice/process")
async def process_voice_input(req: Request):
    """Process voice transcription from UI with Stop phrase detection and Barge-In support."""
    body = {}
    try:
        body = await req.json()
    except Exception:
        pass

    text = body.get("text") or body.get("query") or body.get("command") or ""
    if not text.strip():
        return {"success": False, "error": "Empty voice text"}

    logger.info(f"[VoiceRouter] Processing Voice Command: '{text}'")
    from backend.agent.core import friday_agent
    from backend.voice.engine import voice_engine
    from backend.voice.kokoro_tts import kokoro_tts
    from backend.voice.session import voice_session_manager
    from backend.voice.tts_session import tts_session_manager

    # 1. Stop Phrase Detection / Fast Barge-In
    clean_lower = text.lower().strip().rstrip(".!?,")
    stop_phrases = {
        "stop", "friday stop", "hey friday stop", "hi friday stop",
        "shut up", "be quiet", "cancel", "halt", "stop speaking",
        "pause", "stop reading", "quiet", "silence", "stop it"
    }
    task_cancel_phrases = {
        "stop task", "cancel task", "stop the task", "cancel the task", "cancel that"
    }

    if clean_lower in stop_phrases or any(clean_lower.endswith(f" {s}") for s in ["stop", "shut up", "be quiet", "silence", "cancel"]):
        logger.info(f"Stop phrase triggered: '{text}'. Halting audio playback immediately.")
        voice_engine.stop_tts()
        await voice_session_manager.on_barge_in(reason="voice_stop_phrase")
        return {"success": True, "action": "stop_speaking", "message": "Voice playback stopped."}

    if clean_lower in task_cancel_phrases:
        logger.info(f"Task cancellation phrase triggered: '{text}'. Halting tasks & audio.")
        voice_engine.stop_tts()
        await voice_session_manager.on_barge_in(reason="task_cancel")
        try:
            from backend.agent.controller import autonomous_controller
            autonomous_controller.cancel_current_goal(reason="user_voice_cancel")
        except Exception:
            pass
        return {"success": True, "action": "task_cancelled", "message": "Task cancelled."}

    # 2. Acoustic Feedback & Speaker Echo Suppression
    from backend.voice.echo_filter import echo_filter
    if echo_filter.is_echo(text):
        logger.info(f"[VoiceRouter] Acoustic feedback suppressed: '{text}' matches recent assistant speech.")
        await voice_session_manager.emit_event("voice_echo_detected", {"text": text})
        return {
            "success": True,
            "action": "echo_suppressed",
            "message": "Acoustic feedback suppressed.",
            "query": text
        }

    # 3. If assistant was speaking, any genuine non-echo user speech triggers Barge-In
    if tts_session_manager.is_speaking():
        logger.info(f"[VoiceRouter] User barged in during speech with: '{text}'. Stopping active audio.")
        await voice_session_manager.on_barge_in(reason="user_utterance")

    # 4. Execute via Agent with Concurrent Pipelined Speech Synthesis
    await voice_session_manager.on_agent_processing_start(text)
    await ws_manager.broadcast("status", {"state": "thinking"})
    await ws_manager.broadcast("user_query", {"query": text, "source": "voice"})

    # Log user voice command to persistent SQLite memory
    try:
        memory_store.log_interaction(role="user", content=text)
    except Exception as e:
        logger.warning(f"[VoiceRouter] Failed to log user query to memory: {e}")

    res = await friday_agent.run_step(text)
    ans = res.get("response", "")
    tools_called = res.get("tools_called", [])

    # Register assistant speech into echo filter immediately BEFORE playback begins
    echo_filter.record_speech(ans)

    # Log assistant response to persistent SQLite memory
    try:
        memory_store.log_interaction(role="assistant", content=ans)
    except Exception as e:
        logger.warning(f"[VoiceRouter] Failed to log assistant response to memory: {e}")

    await voice_session_manager.on_agent_processing_complete(ans, tools_called)

    # Broadcast response text to frontend BEFORE speech playback begins
    await ws_manager.broadcast("agent_response", {
        "text": ans,
        "tools_called": tools_called,
        "source": "voice"
    })

    # Pipelined voice playback (asynchronous so HTTP response returns with zero delay)
    if ans:
        asyncio.create_task(kokoro_tts.speak_stream_async(ans))

    await ws_manager.broadcast("status", {"state": "idle"})

    return {
        "success": True,
        "query": text,
        "response": ans,
        "tools_called": tools_called
    }

