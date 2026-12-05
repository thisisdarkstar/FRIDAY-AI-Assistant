"""
FRIDAY Shared Reversible Action Undo Stack
Captures pre-action state for reversible OS/file actions so saying "undo"
reverses the exact last action immediately without confirmation fatigue.
"""

from __future__ import annotations

import logging
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List

logger = logging.getLogger(__name__)

MAX_DEPTH = 10


@dataclass
class _UndoEntry:
    label: str
    undo_fn: Callable[[], Any]
    created_at: float = field(default_factory=time.monotonic)


_stack: List[_UndoEntry] = []
_lock = threading.Lock()


def push_undo(label: str, undo_fn: Callable[[], Any]) -> None:
    """Record a reversible action on the shared thread-safe undo stack."""
    if not callable(undo_fn):
        return
    try:
        with _lock:
            _stack.append(_UndoEntry(label=str(label)[:120], undo_fn=undo_fn))
            while len(_stack) > MAX_DEPTH:
                _stack.pop(0)
    except Exception as e:
        logger.debug(f"[Undo] push failed: {e}")


def can_undo() -> bool:
    """Return True if at least one reversible action is on the stack."""
    with _lock:
        return bool(_stack)


def peek_undo() -> str:
    """Return the label of the most recent reversible action, or ''."""
    with _lock:
        return _stack[-1].label if _stack else ""


def list_undo_history() -> List[str]:
    """Return labels from most-recent to oldest."""
    with _lock:
        return [e.label for e in reversed(_stack)]


def undo_last() -> Dict[str, Any]:
    """Pop and execute the most recent reversible action."""
    with _lock:
        if not _stack:
            return {"success": False, "error": "Nothing to undo.", "message": "There is no recent action to undo."}
        entry = _stack.pop()

    try:
        res = entry.undo_fn()
        if isinstance(res, dict) and not res.get("success", True):
            return {
                "success": False,
                "action": entry.label,
                "error": res.get("error", "Undo callback failed."),
                "message": f"Tried to undo '{entry.label}', but it failed: {res.get('error', 'unknown error')}",
            }
        return {
            "success": True,
            "undone": entry.label,
            "message": f"Undid: {entry.label}.",
        }
    except Exception as e:
        logger.error(f"[Undo] Failed reversing '{entry.label}': {e}")
        return {
            "success": False,
            "action": entry.label,
            "error": str(e),
            "message": f"Could not undo '{entry.label}': {e}",
        }
