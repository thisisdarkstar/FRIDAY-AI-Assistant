"""
FRIDAY AI - Voice Session State Machine & Controller
Authoritative session state for full-duplex voice interaction.
Maintains state across microphone, continuous STT, VAD, and TTS playback.
"""

import asyncio
import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional

logger = logging.getLogger("FRIDAY.VoiceSession")


class VoiceState(str, Enum):
    IDLE = "IDLE"
    LISTENING = "LISTENING"
    PROCESSING = "PROCESSING"
    SPEAKING = "SPEAKING"
    BARGE_IN = "BARGE_IN"


@dataclass
class VoiceSession:
    """Authoritative snapshot of active full-duplex voice session."""
    state: VoiceState = VoiceState.IDLE
    listening: bool = False
    tts_playing: bool = False
    current_tts_session_id: Optional[str] = None
    current_transcript: str = ""
    last_assistant_text: str = ""
    user_speech_detected: bool = False
    barge_in_count: int = 0
    active_task_id: Optional[str] = None
    updated_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "state": self.state.value,
            "listening": self.listening,
            "tts_playing": self.tts_playing,
            "current_tts_session_id": self.current_tts_session_id,
            "current_transcript": self.current_transcript,
            "last_assistant_text": self.last_assistant_text[:80] if self.last_assistant_text else "",
            "user_speech_detected": self.user_speech_detected,
            "barge_in_count": self.barge_in_count,
            "active_task_id": self.active_task_id,
            "updated_at": self.updated_at,
        }


class VoiceSessionManager:
    """
    Central Coordinator for Voice Sessions.
    Emits events over the WebSocket bus to keep frontend HUD and backend in sync.
    """

    def __init__(self):
        self._session = VoiceSession()
        self._lock = asyncio.Lock()

    @property
    def session(self) -> VoiceSession:
        return self._session

    async def emit_event(self, event_type: str, data: Optional[Dict[str, Any]] = None) -> None:
        """Broadcast structured event to connected HUD clients."""
        try:
            from backend.server.websocket_manager import ws_manager
            payload = {
                "event": event_type,
                "session": self._session.to_dict(),
                "data": data or {},
                "timestamp": time.time(),
            }
            await ws_manager.broadcast(event_type, payload)
        except Exception as e:
            logger.debug(f"[VoiceSessionManager] WebSocket emit error ({event_type}): {e}")

    async def set_listening(self, active: bool) -> None:
        async with self._lock:
            self._session.listening = active
            if active:
                if not self._session.tts_playing and self._session.state != VoiceState.PROCESSING:
                    self._session.state = VoiceState.LISTENING
            else:
                if not self._session.tts_playing and self._session.state != VoiceState.PROCESSING:
                    self._session.state = VoiceState.IDLE
            self._session.updated_at = time.time()
        await self.emit_event("voice.session.updated")

    async def on_tts_start(self, tts_session_id: str, text: str) -> None:
        """Called when TTS playback begins."""
        async with self._lock:
            self._session.tts_playing = True
            self._session.current_tts_session_id = tts_session_id
            self._session.last_assistant_text = text
            self._session.state = VoiceState.SPEAKING
            self._session.updated_at = time.time()
        await self.emit_event("tts_started", {
            "session_id": tts_session_id,
            "text": text,
        })

    async def on_tts_finished(self, tts_session_id: str) -> None:
        """Called when TTS completes cleanly without interruption."""
        async with self._lock:
            if self._session.current_tts_session_id == tts_session_id:
                self._session.tts_playing = False
                self._session.current_tts_session_id = None
                self._session.state = VoiceState.LISTENING if self._session.listening else VoiceState.IDLE
                self._session.updated_at = time.time()
        await self.emit_event("tts_finished", {"session_id": tts_session_id})

    async def on_barge_in(self, reason: str = "user_speech") -> None:
        """Called when genuine user speech interrupts active TTS playback."""
        from backend.voice.tts_session import tts_session_manager
        cancelled_id = None
        async with self._lock:
            self._session.barge_in_count += 1
            self._session.tts_playing = False
            cancelled_id = self._session.current_tts_session_id
            self._session.current_tts_session_id = None
            self._session.state = VoiceState.BARGE_IN
            self._session.updated_at = time.time()

        # Stop audio hardware & cancel TTS session
        tts_session_manager.cancel_all(reason=f"barge_in:{reason}")

        try:
            import sounddevice as sd
            sd.stop()
        except Exception:
            pass

        # Cancel any in-flight autonomous agent execution
        try:
            from backend.agent.task_controller import task_controller
            await task_controller.cancel_current_task(reason=f"Voice barge-in interrupted ({reason})")
        except Exception as ex:
            logger.debug(f"[VoiceSessionManager] Could not cancel task_controller on barge-in: {ex}")

        logger.info(f"[VoiceSessionManager] BARGE-IN triggered! Session '{cancelled_id}' cancelled.")
        await self.emit_event("voice.barge_in", {
            "previous_tts_session_id": cancelled_id,
            "reason": reason,
        })
        await self.emit_event("tts_cancelled", {
            "session_id": cancelled_id,
            "reason": reason,
        })

        # Immediately transition back to LISTENING
        async with self._lock:
            self._session.state = VoiceState.LISTENING if self._session.listening else VoiceState.IDLE
            self._session.updated_at = time.time()
        await self.emit_event("voice.session.updated")

    async def on_agent_processing_start(self, query: str) -> None:
        async with self._lock:
            self._session.state = VoiceState.PROCESSING
            self._session.current_transcript = query
            self._session.updated_at = time.time()
        await self.emit_event("agent_processing", {"query": query})

    async def on_agent_processing_complete(self, response: str, tools_called: Optional[List[str]] = None) -> None:
        async with self._lock:
            self._session.last_assistant_text = response
            self._session.updated_at = time.time()
        await self.emit_event("agent_completed", {
            "response": response,
            "tools_called": tools_called or [],
        })


# Global Singleton
voice_session_manager = VoiceSessionManager()
