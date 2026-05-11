"""
Morning / startup briefing for FRIDAY.

Called once when the agent starts up. Composes a concise spoken summary:
  - Time-appropriate greeting
  - Pending reminders
  - Weather (uses city from user profile if set)
  - Battery level
  - What we were doing last session
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


def _greeting() -> str:
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning, Boss."
    if hour < 17:
        return "Good afternoon, Boss."
    return "Good evening, Boss."


def _pending_reminders_line() -> str:
    try:
        from backend.tools.reminders import list_reminders
        pending = list_reminders()
        if not pending:
            return ""
        count = len(pending)
        first = pending[0]
        msg = first.get("message", "a reminder")
        try:
            fire_at = datetime.fromisoformat(first["fire_at"])
            when = fire_at.strftime("%I:%M %p")
        except Exception:
            when = "soon"
        if count == 1:
            return f"You have 1 pending reminder: {msg} at {when}."
        return f"You have {count} pending reminders. Next: {msg} at {when}."
    except Exception as exc:
        logger.debug("Briefing: reminders failed: %s", exc)
        return ""


def _weather_line() -> str:
    try:
        from backend.core.user_profile import get_profile
        city = get_profile().get("city", "")
        import requests
        location = city or ""
        resp = requests.get(f"https://wttr.in/{location}?format=j1", timeout=6)
        if resp.status_code == 200:
            data = resp.json()
            current = data.get("current_condition", [{}])[0]
            temp_c = current.get("temp_C", "?")
            desc = current.get("weatherDesc", [{}])[0].get("value", "Unknown")
            loc_name = (
                data.get("nearest_area", [{}])[0]
                .get("areaName", [{}])[0]
                .get("value", city or "your area")
            )
            return f"Weather in {loc_name}: {desc}, {temp_c}°C."
    except Exception as exc:
        logger.debug("Briefing: weather failed: %s", exc)
    return ""


def _battery_line() -> str:
    try:
        import psutil
        batt = psutil.sensors_battery()
        if batt is None:
            return ""
        pct = int(batt.percent)
        charging = batt.power_plugged
        if charging:
            return f"Battery: {pct}%, charging."
        if pct <= 20:
            return f"Battery is low at {pct}%. Please plug in."
        return f"Battery: {pct}%."
    except Exception as exc:
        logger.debug("Briefing: battery failed: %s", exc)
        return ""


def _last_session_line() -> str:
    try:
        from backend.core.session_memory import get_session_memory
        mem = get_session_memory()
        recent = mem.recent_interactions(limit=1)
        if not recent:
            return ""
        last = recent[-1]
        user_msg = str(last.get("user", "")).strip()
        if not user_msg:
            return ""
        snippet = user_msg[:60] + ("…" if len(user_msg) > 60 else "")
        return f"Last session you said: \"{snippet}\"."
    except Exception as exc:
        logger.debug("Briefing: last session failed: %s", exc)
        return ""


def build_startup_briefing(include_weather: bool = True) -> Optional[str]:
    """
    Compose and return the startup briefing string.
    Returns None if everything is empty (no reminders, no battery, no history).
    """
    parts = [_greeting()]

    reminders = _pending_reminders_line()
    if reminders:
        parts.append(reminders)

    if include_weather:
        weather = _weather_line()
        if weather:
            parts.append(weather)

    battery = _battery_line()
    if battery:
        parts.append(battery)

    last = _last_session_line()
    if last:
        parts.append(last)

    if len(parts) == 1:
        # Only greeting - nothing useful to brief
        return None

    return " ".join(parts)
