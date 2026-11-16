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
class SpeechBookmark:
    session_id: str
    original_text: str
    remaining_text: str
    remaining_chunks: List[str]
    last_spoken_chunk: str
    voice: Optional[str] = None
    interrupted_at: float = field(default_factory=time.time)
    is_resumable: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "original_text": self.original_text,
            "remaining_text": self.remaining_text,
            "remaining_chunks": self.remaining_chunks,
            "last_spoken_chunk": self.last_spoken_chunk,
            "voice": self.voice,
            "interrupted_at": self.interrupted_at,
            "is_resumable": self.is_resumable,
        }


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
    chunks: List[str] = field(default_factory=list)
    active_stream: Optional[Any] = None

    @property
    def is_cancelled(self) -> bool:
        return self._cancelled_event.is_set()

    def stop_stream(self) -> None:
        """Scope audio stoppage to this session's stream handle without process-wide sd.stop()."""
        if self.active_stream is not None:
            try:
                self.active_stream.stop()
                self.active_stream.close()
            except Exception as e:
                logger.debug(f"[TTSSession] Error stopping stream handle: {e}")
            self.active_stream = None

    def cancel(self, reason: str = "barge_in") -> None:
        """Atomically cancel the session and signal any running consumer/producer."""
        if not self.is_cancelled:
            self._cancelled_event.set()
            self.status = TTSSessionStatus.CANCELLED
            self.completed_at = time.time()
            self.stop_stream()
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
        self._bookmark: Optional[SpeechBookmark] = None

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

    def create_bookmark(self, reason: str = "barge_in") -> Optional[SpeechBookmark]:
        """Capture remaining unspoken sentences from current session before cancelling."""
        if self._current_session and self._current_session.chunks:
            idx = self._current_session.current_chunk_index
            # current_chunk_index is 1-based (set in mark_playing)
            remaining = self._current_session.chunks[idx:]
            last_chunk = self._current_session.currently_playing_chunk or (
                self._current_session.chunks[idx - 1] if 0 < idx <= len(self._current_session.chunks) else ""
            )
            if remaining:
                self._bookmark = SpeechBookmark(
                    session_id=self._current_session.id,
                    original_text=self._current_session.text,
                    remaining_text=" ".join(remaining).strip(),
                    remaining_chunks=remaining,
                    last_spoken_chunk=last_chunk,
                    voice=self._current_session.voice,
                    interrupted_at=time.time(),
                    is_resumable=True
                )
                logger.info(f"[TTSSessionManager] Speech bookmarked ({len(remaining)} chunks remaining): '{self._bookmark.remaining_text[:60]}...'")
                self._broadcast_bookmark_state()
                return self._bookmark
        return None

    def get_bookmark(self, max_age_s: float = 300.0) -> Optional[SpeechBookmark]:
        """Get bookmark if within max_age (default 5 minutes)."""
        if self._bookmark:
            if time.time() - self._bookmark.interrupted_at <= max_age_s and self._bookmark.is_resumable:
                return self._bookmark
            self._bookmark = None
            self._broadcast_bookmark_state()
        return None

    def clear_bookmark(self) -> None:
        if self._bookmark:
            logger.info("[TTSSessionManager] Speech bookmark cleared.")
            self._bookmark = None
            self._broadcast_bookmark_state()

    def has_resumable_speech(self) -> bool:
        bm = self.get_bookmark()
        return bm is not None and bool(bm.remaining_text)

    def _broadcast_bookmark_state(self) -> None:
        try:
            from backend.server.websocket_manager import ws_manager
            payload = {
                "has_bookmark": self._bookmark is not None,
                "bookmark": self._bookmark.to_dict() if self._bookmark else None,
                "timestamp": time.time(),
            }
            asyncio.create_task(ws_manager.broadcast("speech_bookmark_updated", payload))
        except Exception as e:
            logger.debug(f"[TTSSessionManager] Could not broadcast bookmark update: {e}")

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

    def cancel_current_session(self, reason: str = "barge_in", preserve_bookmark: bool = True) -> bool:
        """Cancel whatever session is currently queued or playing."""
        if self._current_session and not self._current_session.is_cancelled:
            if preserve_bookmark:
                self.create_bookmark(reason=reason)
            else:
                self.clear_bookmark()
            self._current_session.cancel(reason=reason)
            return True
        return False

    def cancel_all(self, reason: str = "user_stop", preserve_bookmark: bool = True) -> None:
        if self._current_session:
            if preserve_bookmark:
                self.create_bookmark(reason=reason)
            else:
                self.clear_bookmark()
            self._current_session.cancel(reason=reason)


# Global Singleton
tts_session_manager = TTSSessionManager()
