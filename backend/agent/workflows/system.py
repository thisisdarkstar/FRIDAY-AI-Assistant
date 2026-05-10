"""System-control workflow helpers for FRIDAY."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any, Optional


def handle_system(agent: Any, action: str, confirmed: bool = False) -> str:
    """Handle system control commands through the central dispatcher."""
    action_lower = action.lower()

    sleep_phrases = [
        "go to sleep",
        "friday go to sleep",
        "friday sleep",
        "you go to sleep",
        "go back to sleep",
        "sleep friday",
        "goodnight",
        "good night",
    ]
    if any(phrase in action_lower for phrase in sleep_phrases):
        return "FRIDAY_SLEEP"

    dispatched = dispatch_legacy_system_action(agent, action, confirmed=confirmed)
    if dispatched is not None:
        return dispatched

    from backend.tools.system import system_info

    if "info" in action_lower or "system" in action_lower:
        info = system_info()
        if info.get("success"):
            return (
                f"System: {info['platform']} | "
                f"CPU: {info['cpu_percent']}% | "
                f"RAM: {info['memory_percent']}% | "
                f"Battery: {info.get('battery', 'N/A')}%"
            )

    if action_lower == "get_time" or action_lower in ["time", "what time", "tell me the time"]:
        now = datetime.now()
        return f"The current time is {now.strftime('%I:%M %p')}."

    if action_lower == "get_date" or "date" in action_lower:
        now = datetime.now()
        return f"Today's date is {now.strftime('%B %d, %Y')}."

    if action_lower == "get_day" or "day" in action_lower:
        now = datetime.now()
        return f"Today is {now.strftime('%A')}."

    return "System command not recognized."


def dispatch_legacy_system_action(
    agent: Any,
    action_line: str,
    confirmed: bool = False,
) -> Optional[str]:
    """Map old LLM system action names into the central dispatcher."""
    action_lower = action_line.lower().strip()
    dispatch_action = None

    if action_lower.startswith("system "):
        dispatch_action = action_line
    elif action_lower in {"mute", "mute_audio", "mute audio", "mute volume"}:
        dispatch_action = "system mute_audio"
    elif action_lower in {"unmute", "unmute_audio", "unmute audio", "unmute volume"}:
        dispatch_action = "system unmute_audio"
    elif action_lower in {"lock", "lock_pc", "lock screen", "lock the screen"}:
        dispatch_action = "system lock_pc"
    elif action_lower in {"sleep", "sleep_pc", "sleep mode", "put computer to sleep", "put the computer to sleep"}:
        dispatch_action = "system sleep_pc"
    elif action_lower in {"hibernate", "hibernate_pc", "hibernate now"}:
        dispatch_action = "system hibernate_pc"
    elif re.fullmatch(
        r"(?:shutdown|shut down|power\s*off|poweroff)"
        r"(?:\s+(?:my\s+|the\s+)?(?:pc|computer|laptop|machine|system))?",
        action_lower,
    ):
        dispatch_action = "system shutdown_pc"
    elif re.fullmatch(
        r"(?:restart|reboot)"
        r"(?:\s+(?:my\s+|the\s+)?(?:pc|computer|laptop|machine|system))?",
        action_lower,
    ):
        dispatch_action = "system restart_pc"
    elif "volume" in action_lower or action_lower.startswith(
        ("adjust_volume", "increase_volume", "decrease_volume")
    ):
        match = re.search(r"(\d+)", action_lower)
        if match:
            level = max(0, min(100, int(match.group(1))))
            dispatch_action = f"system adjust_volume {level}"
        elif any(word in action_lower for word in ("increase", "up", "louder", "increase_volume")):
            dispatch_action = "system increase_volume"
        elif any(word in action_lower for word in ("decrease", "down", "quieter", "decrease_volume")):
            dispatch_action = "system decrease_volume"
    elif "brightness" in action_lower or action_lower.startswith(
        ("adjust_brightness", "increase_brightness", "decrease_brightness")
    ):
        match = re.search(r"(\d+)", action_lower)
        if any(word in action_lower for word in ("maximum", "max", "full")):
            dispatch_action = "system adjust_brightness 100"
        elif any(word in action_lower for word in ("minimum", "min", "zero")):
            dispatch_action = "system adjust_brightness 0"
        elif match:
            level = max(0, min(100, int(match.group(1))))
            dispatch_action = f"system adjust_brightness {level}"
        elif any(word in action_lower for word in ("increase", "up", "brighter", "increase_brightness")):
            dispatch_action = "system increase_brightness"
        elif any(word in action_lower for word in ("decrease", "down", "dim", "darker", "decrease_brightness")):
            dispatch_action = "system decrease_brightness"

    if dispatch_action is None:
        return None
    return agent.dispatcher.dispatch(dispatch_action, confirmed=confirmed)

