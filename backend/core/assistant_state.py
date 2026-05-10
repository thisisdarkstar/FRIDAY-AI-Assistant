"""
Durable local assistant state for daily FRIDAY workflows.

SessionMemory owns chat history and transient search/download pointers. This
module stores compact operational state that the dashboard and follow-up
commands can inspect without asking the LLM to reconstruct it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
import json
import threading
from pathlib import Path
from typing import Any

_DATA_FILE = Path(__file__).parent.parent.parent / "data" / "assistant_state.json"
_MAX_EVENTS = 80
_MAX_ARTIFACTS = 50


@dataclass
class AssistantState:
    active_task: str = ""
    last_action: dict[str, Any] = field(default_factory=dict)
    last_repeatable_action: dict[str, Any] = field(default_factory=dict)
    last_response: dict[str, Any] = field(default_factory=dict)
    events: list[dict[str, Any]] = field(default_factory=list)
    artifacts: list[dict[str, Any]] = field(default_factory=list)


class AssistantStateStore:
    def __init__(self, path: Path = _DATA_FILE) -> None:
        self._path = path
        self._lock = threading.Lock()
        self._state = AssistantState()
        self._load()

    def _load(self) -> None:
        try:
            if not self._path.exists():
                return
            raw = json.loads(self._path.read_text(encoding="utf-8") or "{}")
            self._state = AssistantState(
                active_task=str(raw.get("active_task") or ""),
                last_action=dict(raw.get("last_action") or {}),
                last_repeatable_action=dict(raw.get("last_repeatable_action") or {}),
                last_response=dict(raw.get("last_response") or {}),
                events=list(raw.get("events") or [])[-_MAX_EVENTS:],
                artifacts=list(raw.get("artifacts") or [])[-_MAX_ARTIFACTS:],
            )
        except Exception:
            self._state = AssistantState()

    def _save(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        data = self.snapshot()
        self._path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "active_task": self._state.active_task,
                "last_action": dict(self._state.last_action),
                "last_repeatable_action": dict(self._state.last_repeatable_action),
                "last_response": dict(self._state.last_response),
                "events": list(self._state.events),
                "artifacts": list(self._state.artifacts),
            }

    def set_active_task(self, task: str) -> None:
        with self._lock:
            self._state.active_task = (task or "").strip()
        self._save()

    def clear_active_task(self) -> None:
        self.set_active_task("")

    def record_event(
        self,
        kind: str,
        *,
        query: str = "",
        response: str = "",
        intent: str = "",
        status: str = "completed",
        source: str = "",
        request_id: str = "",
    ) -> None:
        event = {
            "time": datetime.now().isoformat(),
            "kind": kind,
            "query": query,
            "response": response,
            "intent": intent,
            "status": status,
        }
        if source:
            event["source"] = source
        if request_id:
            event["request_id"] = request_id
        with self._lock:
            self._state.last_action = event
            self._state.last_response = event
            self._state.events.insert(0, event)
            self._state.events = self._state.events[:_MAX_EVENTS]
        self._save()

    def record_repeatable_action(self, *, query: str, response: str = "", intent: str = "") -> None:
        event = {
            "time": datetime.now().isoformat(),
            "query": query,
            "response": response,
            "intent": intent,
            "status": "completed",
        }
        with self._lock:
            self._state.last_repeatable_action = event
        self._save()

    def record_artifact(self, kind: str, data: dict[str, Any], *, label: str = "") -> None:
        artifact = {
            "time": datetime.now().isoformat(),
            "kind": kind,
            "label": label or kind,
            "data": dict(data or {}),
        }
        with self._lock:
            self._state.artifacts.insert(0, artifact)
            self._state.artifacts = self._state.artifacts[:_MAX_ARTIFACTS]
        self._save()

    def clear(self) -> None:
        with self._lock:
            self._state = AssistantState()
        self._save()


_store: AssistantStateStore | None = None
_lock = threading.Lock()


def get_assistant_state() -> AssistantStateStore:
    global _store
    if _store is None:
        with _lock:
            if _store is None:
                _store = AssistantStateStore()
    return _store


def reset_assistant_state() -> None:
    global _store
    with _lock:
        _store = AssistantStateStore()
