"""
Time-aware system scheduling for FRIDAY.

Lets users schedule recurring system actions tied to clock times:
  - "set quiet hours from 10pm to 8am"  → mute at 10pm, unmute at 8am daily
  - "dim screen after 9pm"              → set brightness 20 at 9pm daily
  - "bright screen at 7am"             → set brightness 80 at 7am daily
  - "show scheduled tasks"             → list all scheduled system actions
  - "cancel quiet hours"               → remove the scheduled pair

Schedules are stored in data/system_schedule.json and re-armed on startup.
"""

from __future__ import annotations

import json
import logging
import re
import threading
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

_DATA_FILE = Path(__file__).parent.parent.parent.parent / "data" / "system_schedule.json"
_lock = threading.Lock()
_active_timers: dict[str, threading.Timer] = {}


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

def _load() -> list[dict[str, Any]]:
    try:
        if _DATA_FILE.exists():
            return json.loads(_DATA_FILE.read_text(encoding="utf-8"))
    except Exception as exc:
        logger.warning("[schedule] Could not load: %s", exc)
    return []


def _save(entries: list[dict[str, Any]]) -> None:
    try:
        _DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        _DATA_FILE.write_text(json.dumps(entries, indent=2), encoding="utf-8")
    except Exception as exc:
        logger.warning("[schedule] Could not save: %s", exc)


# ---------------------------------------------------------------------------
# Timer helpers
# ---------------------------------------------------------------------------

def _seconds_until_next(hour: int, minute: int) -> float:
    now = datetime.now()
    target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)
    return (target - now).total_seconds()


def _fire_scheduled_action(entry_id: str) -> None:
    with _lock:
        entries = _load()
        entry = next((e for e in entries if e.get("id") == entry_id), None)
    if not entry:
        return

    action = entry.get("action", "")
    logger.info("[schedule] Firing scheduled action: %s", action)

    # Execute the action via the dispatcher
    try:
        from backend.tools.system import (
            mute_audio, unmute_audio, set_volume, set_brightness,
        )
        if action == "mute":
            mute_audio()
        elif action == "unmute":
            unmute_audio()
        elif action.startswith("volume "):
            level = int(action.split()[1])
            set_volume(level)
        elif action.startswith("brightness "):
            level = int(action.split()[1])
            set_brightness(level)
    except Exception as exc:
        logger.warning("[schedule] Action execution failed: %s", exc)

    # Toast + TTS notification
    try:
        label = entry.get("label", action)
        from backend.utils.notify import send as toast_send
        toast_send("FRIDAY Schedule", f"Scheduled: {label}")
    except Exception:
        pass

    # Re-arm for next day
    hour = int(entry.get("hour", 0))
    minute = int(entry.get("minute", 0))
    delay = _seconds_until_next(hour, minute)
    timer = threading.Timer(delay, _fire_scheduled_action, args=(entry_id,))
    timer.daemon = True
    timer.start()
    _active_timers[entry_id] = timer


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def add_scheduled_action(
    label: str,
    action: str,
    hour: int,
    minute: int,
    group: str = "",
) -> dict[str, Any]:
    entry_id = str(uuid.uuid4())[:8]
    entry: dict[str, Any] = {
        "id": entry_id,
        "label": label,
        "action": action,
        "hour": hour,
        "minute": minute,
        "group": group,
        "created_at": datetime.now().isoformat(),
    }
    with _lock:
        entries = _load()
        entries.append(entry)
        _save(entries)

    delay = _seconds_until_next(hour, minute)
    timer = threading.Timer(delay, _fire_scheduled_action, args=(entry_id,))
    timer.daemon = True
    timer.start()
    _active_timers[entry_id] = timer
    logger.info("[schedule] Scheduled '%s' at %02d:%02d (id=%s)", label, hour, minute, entry_id)
    return entry


def list_scheduled_actions() -> list[dict[str, Any]]:
    with _lock:
        return _load()


def cancel_scheduled_group(group: str) -> int:
    with _lock:
        entries = _load()
        to_cancel = [e for e in entries if e.get("group") == group]
        remaining = [e for e in entries if e.get("group") != group]
        _save(remaining)
    for e in to_cancel:
        eid = e.get("id", "")
        timer = _active_timers.pop(eid, None)
        if timer:
            timer.cancel()
    return len(to_cancel)


def cancel_scheduled_action(entry_id: str) -> bool:
    with _lock:
        entries = _load()
        before = len(entries)
        entries = [e for e in entries if e.get("id") != entry_id]
        _save(entries)
    timer = _active_timers.pop(entry_id, None)
    if timer:
        timer.cancel()
    return len(entries) < before


def restore_scheduled_on_startup() -> int:
    """Re-arm all scheduled actions from disk. Call once at startup."""
    entries = list_scheduled_actions()
    count = 0
    for entry in entries:
        eid = str(entry.get("id", ""))
        if not eid:
            continue
        try:
            hour = int(entry.get("hour", 0))
            minute = int(entry.get("minute", 0))
            delay = _seconds_until_next(hour, minute)
            timer = threading.Timer(delay, _fire_scheduled_action, args=(eid,))
            timer.daemon = True
            timer.start()
            _active_timers[eid] = timer
            count += 1
        except Exception as exc:
            logger.warning("[schedule] Could not restore %s: %s", eid, exc)
    if count:
        logger.info("[schedule] Restored %d scheduled action(s)", count)
    return count


# ---------------------------------------------------------------------------
# Natural language parsing
# ---------------------------------------------------------------------------

_TIME_RE = re.compile(
    r"(?P<hour>\d{1,2})(?::(?P<minute>\d{2}))?\s*(?P<meridiem>am|pm)?",
    re.IGNORECASE,
)


def _parse_clock_time(text: str) -> Optional[tuple[int, int]]:
    text = re.sub(r"\ba\.m\.?", "am", text.lower())
    text = re.sub(r"\bp\.m\.?", "pm", text)
    m = _TIME_RE.search(text)
    if not m:
        return None
    hour = int(m.group("hour"))
    minute = int(m.group("minute") or 0)
    meridiem = (m.group("meridiem") or "").lower()
    if meridiem == "pm" and hour < 12:
        hour += 12
    elif meridiem == "am" and hour == 12:
        hour = 0
    if 0 <= hour <= 23 and 0 <= minute <= 59:
        return hour, minute
    return None


# Patterns for schedule commands
_QUIET_HOURS_RE = re.compile(
    r"(?:set\s+)?quiet\s+hours?\s+(?:from\s+)?(?P<start>.+?)\s+(?:to|until|till)\s+(?P<end>.+)",
    re.IGNORECASE,
)
_DIM_SCREEN_RE = re.compile(
    r"(?:dim|darken)\s+(?:the\s+)?(?:screen|display)\s+(?:after|at|from)\s+(?P<time>.+)",
    re.IGNORECASE,
)
_BRIGHT_SCREEN_RE = re.compile(
    r"(?:brighten|brighten\s+up|full\s+brightness|bright(?:en)?)\s+(?:the\s+)?(?:screen|display)?\s*(?:at|from|after)\s+(?P<time>.+)",
    re.IGNORECASE,
)
_VOLUME_SCHEDULE_RE = re.compile(
    r"(?:set\s+)?volume\s+to\s+(?P<level>\d+)\s+(?:at|from|after)\s+(?P<time>.+)",
    re.IGNORECASE,
)
_BRIGHTNESS_SCHEDULE_RE = re.compile(
    r"(?:set\s+)?brightness\s+to\s+(?P<level>\d+)\s+(?:at|from|after)\s+(?P<time>.+)",
    re.IGNORECASE,
)
_CANCEL_SCHEDULE_RE = re.compile(
    r"(?:cancel|remove|delete|stop)\s+(?P<group>quiet\s+hours?|dim\s+schedule|brightness\s+schedule|volume\s+schedule|scheduled\s+\w+)",
    re.IGNORECASE,
)


def handle_schedule_command(text: str) -> Optional[str]:
    """
    Parse and execute a time-aware schedule command.
    Returns a response string if the command matched, None otherwise.
    """
    text_lower = text.lower().strip()

    if text_lower in {
        "show scheduled tasks", "show schedule", "list scheduled tasks",
        "list schedule", "my schedule", "scheduled actions", "what's scheduled",
        "whats scheduled", "show scheduled actions",
    }:
        entries = list_scheduled_actions()
        if not entries:
            return "No scheduled actions, Boss."
        lines = []
        for e in entries:
            h = int(e.get("hour", 0))
            mn = int(e.get("minute", 0))
            time_str = datetime.now().replace(hour=h, minute=mn).strftime("%I:%M %p")
            lines.append(f"• {e['label']} at {time_str}")
        return "Scheduled actions:\n" + "\n".join(lines)

    # Cancel a schedule group
    m = _CANCEL_SCHEDULE_RE.match(text)
    if m:
        group_raw = m.group("group").strip().lower()
        group = re.sub(r"\s+", "_", group_raw)
        removed = cancel_scheduled_group(group)
        if removed:
            return f"Cancelled {removed} scheduled action(s) for '{group_raw}', Boss."
        return f"No scheduled actions found for '{group_raw}', Boss."

    # Quiet hours: mute at start, unmute at end
    m = _QUIET_HOURS_RE.match(text)
    if m:
        start_time = _parse_clock_time(m.group("start"))
        end_time = _parse_clock_time(m.group("end"))
        if not start_time or not end_time:
            return "I couldn't parse those times, Boss. Try: 'set quiet hours from 10pm to 8am'."
        add_scheduled_action(
            label="Quiet hours start (mute)",
            action="mute",
            hour=start_time[0],
            minute=start_time[1],
            group="quiet_hours",
        )
        add_scheduled_action(
            label="Quiet hours end (unmute)",
            action="unmute",
            hour=end_time[0],
            minute=end_time[1],
            group="quiet_hours",
        )
        start_str = datetime.now().replace(hour=start_time[0], minute=start_time[1]).strftime("%I:%M %p")
        end_str = datetime.now().replace(hour=end_time[0], minute=end_time[1]).strftime("%I:%M %p")
        return f"Quiet hours set: mute at {start_str}, unmute at {end_str}. Repeats daily, Boss."

    # Dim screen at time
    m = _DIM_SCREEN_RE.match(text)
    if m:
        t = _parse_clock_time(m.group("time"))
        if not t:
            return "I couldn't parse that time, Boss."
        add_scheduled_action(
            label="Dim screen (brightness 20)",
            action="brightness 20",
            hour=t[0],
            minute=t[1],
            group="brightness_schedule",
        )
        time_str = datetime.now().replace(hour=t[0], minute=t[1]).strftime("%I:%M %p")
        return f"Screen will dim to 20% at {time_str} every day, Boss."

    # Bright screen at time
    m = _BRIGHT_SCREEN_RE.match(text)
    if m:
        t = _parse_clock_time(m.group("time"))
        if not t:
            return "I couldn't parse that time, Boss."
        add_scheduled_action(
            label="Full brightness",
            action="brightness 80",
            hour=t[0],
            minute=t[1],
            group="brightness_schedule",
        )
        time_str = datetime.now().replace(hour=t[0], minute=t[1]).strftime("%I:%M %p")
        return f"Screen brightness will go to 80% at {time_str} every day, Boss."

    # Set volume to N at time
    m = _VOLUME_SCHEDULE_RE.match(text)
    if m:
        level = min(100, max(0, int(m.group("level"))))
        t = _parse_clock_time(m.group("time"))
        if not t:
            return "I couldn't parse that time, Boss."
        add_scheduled_action(
            label=f"Set volume to {level}",
            action=f"volume {level}",
            hour=t[0],
            minute=t[1],
            group="volume_schedule",
        )
        time_str = datetime.now().replace(hour=t[0], minute=t[1]).strftime("%I:%M %p")
        return f"Volume will be set to {level} at {time_str} every day, Boss."

    # Set brightness to N at time
    m = _BRIGHTNESS_SCHEDULE_RE.match(text)
    if m:
        level = min(100, max(0, int(m.group("level"))))
        t = _parse_clock_time(m.group("time"))
        if not t:
            return "I couldn't parse that time, Boss."
        add_scheduled_action(
            label=f"Set brightness to {level}",
            action=f"brightness {level}",
            hour=t[0],
            minute=t[1],
            group="brightness_schedule",
        )
        time_str = datetime.now().replace(hour=t[0], minute=t[1]).strftime("%I:%M %p")
        return f"Brightness will be set to {level} at {time_str} every day, Boss."

    return None
