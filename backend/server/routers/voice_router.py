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


@voice_router.post("/api/tts", dependencies=[Depends(verify_security_token)])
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
    return {
        "success": True,
        "message": "Speech synthesis started on host audio device",
        "playback_destination": "host_audio_device",
        "notice": "TTS audio plays on the server/host machine speakers."
    }


@voice_router.post("/api/tts/stop", dependencies=[Depends(verify_security_token)])
@voice_router.post("/api/tts/barge-in", dependencies=[Depends(verify_security_token)])
@voice_router.post("/api/voice/barge-in", dependencies=[Depends(verify_security_token)])
async def handle_tts_stop(cancel_task: bool = False):
    """Stop active speech synthesis immediately (Barge-In) via authoritative session manager."""
    from backend.voice.engine import voice_engine
    from backend.voice.session import voice_session_manager
    from backend.voice.tts_session import tts_session_manager

    voice_engine.stop_tts()
    tts_session_manager.cancel_all(reason="barge_in_endpoint", preserve_bookmark=not cancel_task)
    await voice_session_manager.on_barge_in(reason="barge_in_endpoint", cancel_task=cancel_task, preserve_bookmark=not cancel_task)

    if cancel_task:
        try:
            from backend.agent.task_queue import task_queue_manager
            task_queue_manager.clear()
            tts_session_manager.clear_bookmark()
            from backend.agent.task_controller import task_controller
            await task_controller.cancel_current_task(reason="User explicitly requested task cancellation")
        except Exception as ex:
            logger.debug(f"[VoiceRouter] Task controller cancel error: {ex}")

    return {"success": True, "message": "TTS audio playback interrupted"}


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
    """Get active TTS status with explicit host audio playback metadata."""
    from backend.voice.tts_session import tts_session_manager
    from backend.voice.kokoro_tts import kokoro_tts
    return {
        "success": True,
        "playing": tts_session_manager.is_speaking(),
        "queued": 0,
        "current_voice_id": kokoro_tts.current_voice,
        "playback_destination": "host_audio_device",
        "notice": "Web-mode TTS plays on host server sound device."
    }


@voice_router.post("/api/voice/transcribe", dependencies=[Depends(verify_security_token)])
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

    data = None
    # 1. Fast-path: Raw 16kHz Int16 PCM (0.01ms parsing, zero transcoding)
    if "audio/pcm" in content_type or content_type == "application/octet-stream":
        try:
            data = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
        except Exception as pcm_err:
            logger.debug(f"[VoiceRouter] Direct PCM parse fallback: {pcm_err}")

    # 2. Fast-path: In-memory WAV / standard containers via soundfile (0.1ms)
    if data is None:
        try:
            audio_io = io.BytesIO(audio_bytes)
            raw_data, sr = sf.read(audio_io)
            if len(raw_data.shape) > 1:
                raw_data = np.mean(raw_data, axis=1)
            if sr != 16000:
                from scipy import signal
                num_samples = int(len(raw_data) * 16000 / sr)
                raw_data = signal.resample(raw_data, num_samples)
            data = raw_data.astype(np.float32)
        except Exception as sf_err:
            logger.debug(f"[VoiceRouter] soundfile decode failed ({sf_err}), attempting ffmpeg pipe decode...")
            try:
                import subprocess
                proc = subprocess.Popen(
                    ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", "pipe:0", "-f", "s16le", "-ar", "16000", "-ac", "1", "pipe:1"],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                out, err = proc.communicate(input=audio_bytes, timeout=5)
                if out:
                    data = np.frombuffer(out, dtype=np.int16).astype(np.float32) / 32768.0
            except Exception as ff_err:
                logger.error(f"[VoiceRouter] Both soundfile and ffmpeg decoding failed: {ff_err}")

    if data is None or len(data) == 0:
        return {"success": False, "error": "Unable to decode audio format", "text": ""}

    try:
        import asyncio
        text = await asyncio.to_thread(voice_engine.transcribe_chunk, data)
        logger.info(f"[VoiceRouter] Transcribed audio upload: '{text}'")
        return {"success": True, "text": text, "transcript": text}
    except Exception as e:
        logger.error(f"[VoiceRouter] Audio transcription error: {e}")
        return {"success": False, "error": str(e), "text": ""}


@voice_router.post("/api/voice/process", dependencies=[Depends(verify_security_token)])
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

    from backend.observability import new_request_id
    new_request_id("voice")
    logger.info(f"[VoiceRouter] Processing Voice Command: '{text}'")

    from backend.voice.session import voice_session_manager
    return await voice_session_manager.handle_user_utterance(
        text,
        speak=True,
        source="voice",
        session_id="voice"
    )


@voice_router.post("/api/voice/devices/recover", dependencies=[Depends(verify_security_token)])
async def recover_voice_devices():
    """Re-initialize audio devices and return device status (Phase 3 Item 3.5)."""
    from backend.voice.session import recover_audio_devices
    ok = recover_audio_devices()
    return {"success": ok, "message": "Audio devices re-initialized" if ok else "Audio device recovery failed"}


@voice_router.get("/api/voice/devices")
async def list_voice_devices():
    """List available audio input and output devices."""
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        default_in, default_out = sd.default.device
        inputs = []
        for i, d in enumerate(devices):
            if d.get("max_input_channels", 0) > 0:
                inputs.append({
                    "id": i,
                    "name": d["name"],
                    "channels": d.get("max_input_channels", 1),
                    "is_default": (i == default_in)
                })
        return {
            "success": True,
            "default_input_id": default_in,
            "default_output_id": default_out,
            "input_devices": inputs
        }
    except Exception as e:
        return {"success": False, "error": str(e), "input_devices": []}



@voice_router.post("/api/voice/standby", dependencies=[Depends(verify_security_token)])
async def set_voice_standby(req: Request):
    """Synchronize standby / active-listening state with the frontend HUD."""
    body = {}
    try:
        body = await req.json()
    except Exception:
        pass
    standby = bool(body.get("standby", False))
    from backend.voice.session import voice_session_manager
    await voice_session_manager.set_standby(standby)
    return {"success": True, "standby": standby}


@voice_router.get("/api/voice/wake-word/status")
async def get_wake_word_status():
    """Get status of the native wake-word engine and loaded models."""
    from backend.voice.engine import voice_engine
    detector = getattr(voice_engine, "wake_detector", None)
    return {
        "success": True,
        "available": getattr(detector, "is_available", False),
        "engine_type": getattr(detector, "engine_type", "none"),
        "models": getattr(detector, "loaded_models", []),
        "threshold": getattr(detector, "threshold", 0.5),
        "is_active": getattr(detector, "is_active", False)
    }



