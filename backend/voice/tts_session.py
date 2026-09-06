"""
FRIDAY AI - Cancellable TTS Session Manager
Provides distinct, trackable, and instantly cancellable TTS playback sessions.
Prevents old asynchronous TTS tasks from restarting after barge-in.
"""

import asyncio
import logging
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional

logger = logging.getLogger("FRIDAY.TTSSession")


class TTSSessionStatus(str, Enum):
    QUEUED = "queued"
    PLAYING = "playing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


@dataclass
class TTSSession:
    id: str
    text: str
    voice: Optional[str] = None
    created_at: float = field(default_factory=time.time)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    status: TTSSessionStatus = TTSSessionStatus.QUEUED
    _cancelled_event: asyncio.Event = field(default_factory=asyncio.Event)
    _active_tasks: List[asyncio.Task] = field(default_factory=list)
    current_chunk_index: int = 0
    total_chunks: int = 0
    currently_playing_chunk: str = ""

    @property
    def is_cancelled(self) -> bool:
        return self._cancelled_event.is_set()

    def cancel(self, reason: str = "barge_in") -> None:
        """Atomically cancel the session and signal any running consumer/producer."""
        if not self.is_cancelled:
            self._cancelled_event.set()
            self.status = TTSSessionStatus.CANCELLED
            self.completed_at = time.time()
            logger.info(f"[TTSSession] Session '{self.id}' cancelled (reason: {reason}).")
            for t in list(self._active_tasks):
                if not t.done():
                    t.cancel()
            self._active_tasks.clear()

    def mark_playing(self, chunk: str = "", chunk_idx: int = 0) -> None:
        if self.is_cancelled:
            return
        self.status = TTSSessionStatus.PLAYING
        if not self.started_at:
            self.started_at = time.time()
        self.currently_playing_chunk = chunk
        self.current_chunk_index = chunk_idx

    def mark_completed(self) -> None:
        if not self.is_cancelled:
            self.status = TTSSessionStatus.COMPLETED
            self.completed_at = time.time()
            self.currently_playing_chunk = ""
            logger.info(f"[TTSSession] Session '{self.id}' completed cleanly.")

    def register_task(self, task: asyncio.Task) -> None:
        self._active_tasks.append(task)


class TTSSessionManager:
    """
    Coordinates active TTS sessions.
    Ensures that when a new speech request arrives or barge-in triggers,
    any prior sessions are cancelled immediately and their audio queues purged.
    """

    def __init__(self):
        self._current_session: Optional[TTSSession] = None
        self._session_lock = asyncio.Lock()
        self._recent_sessions: List[TTSSession] = []

    def get_current_session(self) -> Optional[TTSSession]:
        return self._current_session

    def is_speaking(self) -> bool:
        """Return True only if a session is actively in the PLAYING state and not cancelled."""
        if self._current_session:
            return (
                self._current_session.status == TTSSessionStatus.PLAYING
                and not self._current_session.is_cancelled
            )
        return False

    def get_currently_playing_chunk(self) -> str:
        """Return the text segment actively emitting sound from the speakers."""
        if self.is_speaking() and self._current_session:
            return self._current_session.currently_playing_chunk
        return ""

    async def create_session(self, text: str, voice: Optional[str] = None) -> TTSSession:
        """Cancel any previous active session and create a fresh one."""
        async with self._session_lock:
            if self._current_session and not self._current_session.is_cancelled:
                self._current_session.cancel(reason="superseded_by_new_session")

            session_id = f"tts_{int(time.time()*1000)}_{uuid.uuid4().hex[:6]}"
            session = TTSSession(id=session_id, text=text, voice=voice)
            self._current_session = session

            # Keep rolling history of last 10 sessions for audit/echo reference
            self._recent_sessions.append(session)
            if len(self._recent_sessions) > 10:
                self._recent_sessions.pop(0)

            logger.info(f"[TTSSessionManager] Created new TTS session: {session_id}")
            return session

    def cancel_current_session(self, reason: str = "barge_in") -> bool:
        """Cancel whatever session is currently queued or playing."""
        if self._current_session and not self._current_session.is_cancelled:
            self._current_session.cancel(reason=reason)
            return True
        return False

    def cancel_all(self, reason: str = "user_stop") -> None:
        if self._current_session:
            self._current_session.cancel(reason=reason)


# Global Singleton
tts_session_manager = TTSSessionManager()
