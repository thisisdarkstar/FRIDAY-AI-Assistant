"""
Reminder and timer store for FRIDAY.

Reminders are persisted to data/reminders.json and fire via threading.Timer.
When a reminder fires it speaks via TTS and shows a Windows toast notification.
"""

from __future__ import annotations

import json
import logging
import re
import threading
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_DATA_FILE = Path(__file__).parent.parent.parent / "data" / "reminders.json"
_store_lock = threading.Lock()
_active_timers: dict[str, threading.Timer] = {}


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

def _load() -> list[dict[str, Any]]:
    try:
        if _DATA_FILE.exists():
            return json.loads(_DATA_FILE.read_text(encoding="utf-8"))
    except Exception as exc:
        logger.warning("Could not load reminders: %s", exc)
    return []


def _save(reminders: list[dict[str, Any]]) -> None:
    try:
        _DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        _DATA_FILE.write_text(json.dumps(reminders, indent=2), encoding="utf-8")
    except Exception as exc:
        logger.warning("Could not save reminders: %s", exc)


# ---------------------------------------------------------------------------
# Natural-language time parsing
# ---------------------------------------------------------------------------

_TIME_OF_DAY_RE = re.compile(
    r"(?:(?:at|for)\s+)?(\d{1,2})(?::(\d{2}))?\s*(am|pm)?",
    re.IGNORECASE,
)
_RELATIVE_RE = re.compile(
    r"in\s+(\d+)\s+(second|minute|hour|day)s?",
    re.IGNORECASE,
)


def parse_reminder_time(text: str) -> datetime | None:
    """Parse a natural-language time expression into a future datetime."""
    text = text.lower().strip()
    # Normalize STT variants: "a.m."/"a.m" → "am", "p.m."/"p.m" → "pm"
    text = re.sub(r"\ba\.m\.?", "am", text)
    text = re.sub(r"\bp\.m\.?", "pm", text)
    now = datetime.now()

    # "in X minutes/hours/seconds/days"
    m = _RELATIVE_RE.search(text)
    if m:
        amount = int(m.group(1))
        unit = m.group(2)
        delta = {
            "second": timedelta(seconds=amount),
            "minute": timedelta(minutes=amount),
            "hour":   timedelta(hours=amount),
            "day":    timedelta(days=amount),
        }.get(unit, timedelta(minutes=amount))
        return now + delta

    # "at 9am", "at 14:30", "at 9:30 pm"
    m = _TIME_OF_DAY_RE.search(text)
    if m:
        hour = int(m.group(1))
        minute = int(m.group(2) or 0)
        meridiem = (m.group(3) or "").lower()
        if meridiem == "pm" and hour < 12:
            hour += 12
        elif meridiem == "am" and hour == 12:
            hour = 0
        target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        return target

    return None


def _seconds_until(dt: datetime) -> float:
    return max(0.0, (dt - datetime.now()).total_seconds())


def _start_timer(reminder_id: str, message: str, fire_at: datetime) -> threading.Timer:
    delay = _seconds_until(fire_at)
    timer = threading.Timer(delay, _fire_reminder, args=(reminder_id, message))
    timer.daemon = True
    timer.start()
    _active_timers[reminder_id] = timer
    return timer


# ---------------------------------------------------------------------------
# Fire callback
# ---------------------------------------------------------------------------

def _fire_reminder(reminder_id: str, message: str) -> None:
    logger.info("[Reminder] Firing: %s", message)

    # Toast notification
    try:
        from backend.utils.notify import send as toast_send
        toast_send("FRIDAY Reminder", message)
    except Exception:
        pass

    # TTS — explicitly read the current voice setting so background-thread
    # reminders use the same voice the user has selected, not a stale default.
    try:
        import os as _os
        from backend.core.tts import speak
        voice_id = _os.getenv("TTS_DEFAULT_VOICE") or None
        speak(f"Reminder, Boss: {message}", summarize=False, voice=voice_id)
    except Exception:
        pass

    # Mark as fired in store
    with _store_lock:
        reminders = _load()
        for r in reminders:
            if r.get("id") == reminder_id:
                r["fired"] = True
        _save(reminders)
        _active_timers.pop(reminder_id, None)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def add_reminder(message: str, fire_at: datetime) -> dict[str, Any]:
    """Schedule a new reminder. Returns the reminder dict."""
    rid = str(uuid.uuid4())[:8]
    delay = _seconds_until(fire_at)
    reminder = {
        "id": rid,
        "message": message,
        "fire_at": fire_at.isoformat(),
        "fired": False,
        "created_at": datetime.now().isoformat(),
    }

    with _store_lock:
        reminders = _load()
        reminders.append(reminder)
        _save(reminders)

    _start_timer(rid, message, fire_at)
    logger.info("[Reminder] Scheduled '%s' in %.0fs (id=%s)", message, delay, rid)
    return reminder


def list_reminders(include_fired: bool = False) -> list[dict[str, Any]]:
    """Return pending (or all) reminders."""
    with _store_lock:
        reminders = _load()
    if include_fired:
        return reminders
    return [r for r in reminders if not r.get("fired")]


def cancel_reminder(reminder_id: str) -> bool:
    """Cancel a reminder by id. Returns True if found and cancelled."""
    timer = _active_timers.pop(reminder_id, None)
    if timer:
        timer.cancel()

    with _store_lock:
        reminders = _load()
        before = len(reminders)
        reminders = [r for r in reminders if r.get("id") != reminder_id]
        _save(reminders)
        return len(reminders) < before


def reschedule_reminder(reminder_id: str, fire_at: datetime) -> dict[str, Any] | None:
    """Move a pending reminder to a new fire time and re-arm its timer."""
    target: dict[str, Any] | None = None
    with _store_lock:
        reminders = _load()
        for reminder in reminders:
            if reminder.get("id") == reminder_id and not reminder.get("fired"):
                reminder["fire_at"] = fire_at.isoformat()
                reminder["updated_at"] = datetime.now().isoformat()
                target = dict(reminder)
                break
        if target is None:
            return None
        _save(reminders)

    timer = _active_timers.pop(reminder_id, None)
    if timer:
        timer.cancel()
    _start_timer(reminder_id, str(target.get("message") or "Reminder"), fire_at)
    logger.info("[Reminder] Rescheduled id=%s to %s", reminder_id, fire_at.isoformat())
    return target


def snooze_reminder(reminder_id: str, minutes: int = 10) -> dict[str, Any] | None:
    """Snooze a pending reminder by a relative number of minutes."""
    return reschedule_reminder(reminder_id, datetime.now() + timedelta(minutes=max(1, minutes)))


def cancel_all_reminders(include_fired: bool = False) -> int:
    """Cancel pending reminders. Returns the number of reminders removed."""
    with _store_lock:
        reminders = _load()
        if include_fired:
            removed = len(reminders)
            remaining: list[dict[str, Any]] = []
            remove_ids = {str(r.get("id")) for r in reminders if r.get("id")}
        else:
            remove_ids = {str(r.get("id")) for r in reminders if r.get("id") and not r.get("fired")}
            remaining = [r for r in reminders if r.get("fired")]
            removed = len(reminders) - len(remaining)

        for reminder_id in remove_ids:
            timer = _active_timers.pop(reminder_id, None)
            if timer:
                timer.cancel()

        _save(remaining)
        return removed


def restore_on_startup() -> int:
    """Re-arm any pending reminders that survived a restart. Returns count re-armed."""
    reminders = list_reminders(include_fired=False)
    count = 0
    now = datetime.now()
    for r in reminders:
        if r.get("fired"):
            continue
        try:
            fire_at = datetime.fromisoformat(r["fire_at"])
        except (KeyError, ValueError):
            continue

        if fire_at <= now:
            # Missed while offline - fire immediately with a note
            msg = f"[Missed] {r['message']}"
            timer = threading.Timer(2, _fire_reminder, args=(r["id"], msg))
        else:
            delay = _seconds_until(fire_at)
            timer = threading.Timer(delay, _fire_reminder, args=(r["id"], r["message"]))

        timer.daemon = True
        timer.start()
        _active_timers[r["id"]] = timer
        count += 1

    if count:
        logger.info("[Reminder] Re-armed %d reminder(s) from disk", count)
    return count
