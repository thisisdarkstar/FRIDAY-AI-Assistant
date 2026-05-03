"""
Unified pending-interaction state for FRIDAY.

This keeps short follow-up replies such as "yes", "no", "file", or
"paste here" out of the normal intent router and makes every pending question
visible to the API/dashboard in the same shape.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
import re
import threading
from typing import Any, Optional
from uuid import uuid4

from backend.utils.voice_phrases import (
    CONFIRMATION_AFFIRMATIVE,
    CONFIRMATION_NEGATIVE,
)


def _normalize_reply(text: str) -> str:
    normalized = (text or "").lower().strip()
    normalized = normalized.replace("’", "'")
    normalized = normalized.replace("don't", "dont")
    normalized = normalized.replace("do n't", "dont")
    normalized = re.sub(r"^(?:hey\s+)?friday[\s,]+\s*", "", normalized)
    normalized = re.sub(r"^(?:okay|ok|please)\s+", "", normalized)
    normalized = re.sub(r"\s+(?:please|friday|boss)$", "", normalized)
    normalized = re.sub(r"[^a-z0-9\s]", " ", normalized)
    return re.sub(r"\s+", " ", normalized).strip()


@dataclass(frozen=True)
class InteractionChoice:
    id: str
    label: str
    aliases: tuple[str, ...] = ()
    description: str = ""

    def matches(self, normalized_reply: str) -> bool:
        values = (self.id, self.label, *self.aliases)
        return normalized_reply in {_normalize_reply(value) for value in values if value}

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "label": self.label,
            "aliases": list(self.aliases),
            "description": self.description,
        }


@dataclass
class PendingInteraction:
    interaction_type: str
    prompt: str
    payload: dict[str, Any] = field(default_factory=dict)
    choices: list[InteractionChoice] = field(default_factory=list)
    id: str = field(default_factory=lambda: uuid4().hex)
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: datetime | None = None

    def is_expired(self) -> bool:
        return bool(self.expires_at and datetime.now() > self.expires_at)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "type": self.interaction_type,
            "prompt": self.prompt,
            "payload": dict(self.payload),
            "choices": [choice.to_dict() for choice in self.choices],
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
        }


@dataclass(frozen=True)
class InteractionResolution:
    matched: bool
    choice_id: str | None = None
    cancelled: bool = False
    expired: bool = False
    prompt: str = ""


class InteractionSession:
    """Thread-safe singleton-style manager for one active pending interaction."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._pending: PendingInteraction | None = None

    def set(
        self,
        interaction_type: str,
        prompt: str,
        *,
        payload: dict[str, Any] | None = None,
        choices: list[InteractionChoice] | None = None,
        ttl_seconds: int = 300,
    ) -> PendingInteraction:
        pending = PendingInteraction(
            interaction_type=interaction_type,
            prompt=prompt,
            payload=dict(payload or {}),
            choices=list(choices or []),
            expires_at=datetime.now() + timedelta(seconds=ttl_seconds) if ttl_seconds else None,
        )
        with self._lock:
            self._pending = pending
        return pending

    def set_confirmation(self, prompt: str, action: str, *, tool_name: str = "", args: str = "") -> PendingInteraction:
        return self.set(
            "confirmation",
            prompt,
            payload={"action": action, "tool_name": tool_name, "args": args},
            choices=[
                InteractionChoice("yes", "Yes", tuple(sorted(CONFIRMATION_AFFIRMATIVE)), "Continue"),
                InteractionChoice("no", "No", tuple(sorted(CONFIRMATION_NEGATIVE)), "Cancel"),
            ],
        )

    def set_code_destination(self, prompt: str, query: str) -> PendingInteraction:
        return self.set(
            "code_destination",
            prompt,
            payload={"query": query},
            choices=[
                InteractionChoice("paste", "Paste here", ("here", "type here", "insert here", "cursor"), "Insert at the cursor"),
                InteractionChoice("file", "Create file", ("file", "save", "save it", "script file", "write file"), "Save a script file"),
                InteractionChoice(
                    "cancel",
                    "Cancel",
                    ("cancel it", "no", "stop", "stop it", "nevermind", "never mind"),
                    "Do nothing",
                ),
            ],
        )

    def get(self, *, include_expired: bool = False) -> PendingInteraction | None:
        with self._lock:
            pending = self._pending
            if pending and pending.is_expired() and not include_expired:
                self._pending = None
                return None
            return pending

    def clear(self) -> None:
        with self._lock:
            self._pending = None

    def has_pending(self, interaction_type: str | None = None) -> bool:
        pending = self.get()
        if not pending:
            return False
        return interaction_type is None or pending.interaction_type == interaction_type

    def snapshot(self) -> dict[str, Any] | None:
        pending = self.get()
        return pending.to_dict() if pending else None

    def resolve(self, reply: str) -> InteractionResolution:
        pending = self.get(include_expired=True)
        if not pending:
            return InteractionResolution(matched=False)

        if pending.is_expired():
            self.clear()
            return InteractionResolution(matched=False, expired=True)

        normalized = _normalize_reply(reply)
        if not normalized:
            return InteractionResolution(matched=False, prompt=pending.prompt)

        for choice in pending.choices:
            if choice.matches(normalized):
                return InteractionResolution(
                    matched=True,
                    choice_id=choice.id,
                    cancelled=choice.id in {"no", "cancel"},
                    prompt=pending.prompt,
                )

        return InteractionResolution(matched=False, prompt=pending.prompt)


_session: InteractionSession | None = None
_session_lock = threading.Lock()


def get_interaction_session() -> InteractionSession:
    global _session
    if _session is None:
        with _session_lock:
            if _session is None:
                _session = InteractionSession()
    return _session


def reset_interaction_session() -> None:
    global _session
    with _session_lock:
        _session = InteractionSession()
