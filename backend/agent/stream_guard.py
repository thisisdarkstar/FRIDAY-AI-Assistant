"""
FRIDAY Streaming Action Guard
Inspired by Freefall's src/freefall/brain/stream_guard.py.

Ensures streamed planner command deltas are passed on in order and exactly once:
- Duplicate chunks (same offset, same text) are dropped.
- Out-of-order chunks wait in a bounded buffer until the gap fills.
- Retried attempts advance only beyond already-emitted text, aborting with
  `diverged` if a retry disagrees with text that already executed.
"""

from dataclasses import dataclass
from typing import Dict, Optional

MAX_PENDING_CHUNKS = 256


@dataclass(frozen=True)
class StreamDelta:
    text: str
    offset: int
    attempt: int = 0

    def __str__(self) -> str:
        return self.text


class StreamGuard:
    """Deduplicates, reorders, and validates streamed action text deltas."""

    def __init__(self, max_pending: int = MAX_PENDING_CHUNKS):
        self.max_pending = max_pending
        self.text: str = ""
        self.attempt: int = 0
        self._got: str = ""
        self._pending: Dict[int, str] = {}
        self.repeats: int = 0
        self.reordered: int = 0
        self.restarts: int = 0
        self.diverged: Optional[str] = None

    @property
    def missing(self) -> int:
        return len(self._pending)

    def _stop(self, reason: str) -> str:
        self.diverged = reason
        self._pending.clear()
        return ""

    def _emit(self) -> str:
        # Drain contiguous buffered chunks starting at len(self._got)
        while len(self._got) in self._pending:
            next_off = len(self._got)
            chunk = self._pending.pop(next_off)
            self._got += chunk
            self.reordered += 1

        emitted_len = len(self.text)
        got_len = len(self._got)
        if got_len <= emitted_len:
            if self._got != self.text[:got_len]:
                return self._stop("retry attempt disagreed with already-emitted text")
            return ""

        if emitted_len > 0 and not self._got.startswith(self.text):
            return self._stop("retry attempt diverged from already-emitted prefix")

        new_text = self._got[emitted_len:]
        self.text = self._got
        return new_text

    def feed(self, chunk) -> str:
        """Accept a plain `str` or `StreamDelta` and return newly contiguous safe text."""
        if self.diverged is not None:
            return ""
        if not isinstance(chunk, StreamDelta):
            self._got += str(chunk)
            return self._emit()

        if chunk.attempt < self.attempt:
            self.repeats += 1
            return ""
        if chunk.attempt > self.attempt:
            self.attempt = chunk.attempt
            self.restarts += 1
            self._got = ""
            self._pending.clear()

        offset = int(chunk.offset)
        s = str(chunk.text)
        if offset < 0:
            return self._stop("negative chunk offset")

        have = len(self._got)
        end = offset + len(s)
        if end <= have:
            if self._got[offset:end] != s:
                return self._stop("overlapping chunk disagreed with earlier text")
            self.repeats += 1
            return ""

        if offset < have:
            overlap = have - offset
            if self._got[offset:have] != s[:overlap]:
                return self._stop("partial overlap disagreed with earlier text")
            self._got += s[overlap:]
            return self._emit()

        if offset == have:
            self._got += s
            return self._emit()

        # Future chunk ahead of a gap
        existing = self._pending.get(offset)
        if existing is not None:
            if existing == s:
                self.repeats += 1
                return ""
            return self._stop("conflicting duplicate chunk at future offset")
        if len(self._pending) >= self.max_pending:
            return self._stop("pending out-of-order chunk buffer overflow")
        self._pending[offset] = s
        return ""
