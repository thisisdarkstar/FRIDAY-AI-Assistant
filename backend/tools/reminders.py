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
from typing import Any, Optional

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

# Matches "every 30 minutes", "every hour", "every day at 9am", "every week", "daily", "hourly"
_RECURRENCE_RE = re.compile(
    r"every\s+(?:(?P<n>\d+)\s+)?(?P<unit>second|minute|hour|day|week)s?"
    r"(?:\s+at\s+(?P<at_time>\d{1,2}(?::\d{2})?\s*(?:am|pm)?))?",
    re.IGNORECASE,
)
_RECURRENCE_ALIASES = re.compile(
    r"\b(?P<alias>daily|hourly|weekly|minutely)\b",
    re.IGNORECASE,
)

# Matches "1 and a half hours", "2 and half minutes", "half an hour", "half a minute"
_FRACTIONAL_INTERVAL_RE = re.compile(
    r"(?:(?P<whole>\d+)\s+and\s+(?:a\s+)?half|half(?:\s+an?)?)\s+(?P<unit>second|minute|hour|day)s?",
    re.IGNORECASE,
)


def _normalize_fractional_interval(text: str) -> str:
    """Convert 'X and a half units' / 'half an unit' to whole-unit equivalents."""
    def _replace(m: re.Match) -> str:
        whole = int(m.group("whole")) if m.group("whole") else 0
        unit = m.group("unit").lower()
        if unit == "hour":
            return f"{whole * 60 + 30} minutes"
        if unit == "minute":
            return f"{whole * 60 + 30} seconds"
        if unit == "day":
            return f"{whole * 24 + 12} hours"
        return m.group(0)
    return _FRACTIONAL_INTERVAL_RE.sub(_replace, text)


def parse_recurrence(text: str) -> Optional[dict[str, Any]]:
    """
    Parse a recurring schedule from natural-language text.

    Returns a dict with keys:
      - unit: "second" | "minute" | "hour" | "day" | "week"
      - n: int (interval, e.g. 30 for "every 30 minutes")
      - at_time: str | None  (e.g. "9am" for "every day at 9am")
    Returns None if no recurrence pattern is found.
    """
    text = _normalize_fractional_interval(text)
    text_lower = text.lower().strip()

    alias_match = _RECURRENCE_ALIASES.search(text_lower)
    if alias_match:
        alias = alias_match.group("alias")
        unit_map = {"daily": "day", "hourly": "hour", "weekly": "week", "minutely": "minute"}
        return {"unit": unit_map[alias], "n": 1, "at_time": None}

    m = _RECURRENCE_RE.search(text)
    if m:
        n = int(m.group("n") or 1)
        unit = m.group("unit").lower().rstrip("s")
        at_time = (m.group("at_time") or "").strip() or None
        return {"unit": unit, "n": n, "at_time": at_time}

    return None


def _next_recurrence(recurrence: dict[str, Any], from_dt: Optional[datetime] = None) -> datetime:
    """Compute the next fire time based on a recurrence dict."""
    from_dt = from_dt or datetime.now()
    unit = recurrence.get("unit", "hour")
    n = int(recurrence.get("n") or 1)
    at_time_str = recurrence.get("at_time")

    delta_map = {
        "second": timedelta(seconds=n),
        "minute": timedelta(minutes=n),
        "hour": timedelta(hours=n),
        "day": timedelta(days=n),
        "week": timedelta(weeks=n),
    }
    delta = delta_map.get(unit, timedelta(hours=n))

    if at_time_str and unit in {"day", "week"}:
        # Try to place next fire at the specified clock time on the next occurrence day
        try:
            next_base = from_dt + delta
            parsed_at = parse_reminder_time(f"at {at_time_str}")
            if parsed_at:
                next_fire = next_base.replace(
                    hour=parsed_at.hour,
                    minute=parsed_at.minute,
                    second=0,
                    microsecond=0,
                )
                return next_fire
        except Exception:
            pass

    return from_dt + delta


def parse_reminder_time(text: str) -> datetime | None:
    """Parse a natural-language time expression into a future datetime."""
    text = _normalize_fractional_interval(text)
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
    # Use finditer so we can skip invalid matches (e.g., "for 30 minutes at 8am" skips hour=30)
    _DUR_UNITS = {"minute", "second", "hour", "day"}
    for m in _TIME_OF_DAY_RE.finditer(text):
        hour = int(m.group(1))
        if hour > 23:
            continue  # Not a valid clock hour - try next match
        # If the number is immediately followed by a duration unit, treat as relative duration
        # e.g. "for 5 minutes" → fire in 5 minutes, not at 5am
        rest_after = text[m.end():].strip()
        dur_m = re.match(r"^(?P<u>minute|second|hour|day)s?\b", rest_after, re.IGNORECASE)
        if dur_m:
            unit = dur_m.group("u").lower()
            delta = {
                "minute": timedelta(minutes=hour),
                "second": timedelta(seconds=hour),
                "hour": timedelta(hours=hour),
                "day": timedelta(days=hour),
            }.get(unit, timedelta(minutes=hour))
            return now + delta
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

    # TTS - explicitly read the current voice setting so background-thread
    # reminders use the same voice the user has selected, not a stale default.
    try:
        import os as _os
        from backend.core.tts import speak
        voice_id = _os.getenv("TTS_DEFAULT_VOICE") or None
        speak(f"Reminder, Boss: {message}", summarize=False, voice=voice_id)
    except Exception:
        pass

    # Check for recurrence - reschedule instead of marking fired
    with _store_lock:
        reminders = _load()
        recurrence = None
        for r in reminders:
            if r.get("id") == reminder_id:
                recurrence = r.get("recurrence")
                break

        if recurrence:
            next_fire = _next_recurrence(recurrence)
            for r in reminders:
                if r.get("id") == reminder_id:
                    r["fire_at"] = next_fire.isoformat()
                    r["last_fired_at"] = datetime.now().isoformat()
                    break
            _save(reminders)
            _active_timers.pop(reminder_id, None)
            # Re-arm the timer for next occurrence
            timer = threading.Timer(
                _seconds_until(next_fire), _fire_reminder, args=(reminder_id, message)
            )
            timer.daemon = True
            timer.start()
            _active_timers[reminder_id] = timer
            logger.info("[Reminder] Recurring '%s' rescheduled for %s", message, next_fire.isoformat())
        else:
            # One-shot: mark as fired
            for r in reminders:
                if r.get("id") == reminder_id:
                    r["fired"] = True
            _save(reminders)
            _active_timers.pop(reminder_id, None)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def add_reminder(
    message: str,
    fire_at: datetime,
    recurrence: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Schedule a new reminder. Returns the reminder dict."""
    rid = str(uuid.uuid4())[:8]
    delay = _seconds_until(fire_at)
    reminder: dict[str, Any] = {
        "id": rid,
        "message": message,
        "fire_at": fire_at.isoformat(),
        "fired": False,
        "created_at": datetime.now().isoformat(),
    }
    if recurrence:
        reminder["recurrence"] = recurrence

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
