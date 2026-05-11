"""Daily assistant workflows: time, reminders, memory recall, and weather."""

from __future__ import annotations

import logging
import re
from datetime import datetime
from typing import Any

logger = logging.getLogger(__name__)


def _clean_reminder_reference(value: str) -> str:
    value = re.sub(
        r"^(?:(?:my|the|a|an)\s+)?(?:reminder|alarm|timer)\s+",
        "",
        value.strip(),
        flags=re.IGNORECASE,
    )
    return re.sub(r"\s+", " ", value).strip()


def _normalize_reschedule_time(connector: str, value: str) -> str:
    value = value.strip()
    connector = connector.lower().strip()
    if connector in {"for", "by", "in"}:
        return value if value.lower().startswith("in ") else f"in {value}"
    if connector in {"at", "to", "until"}:
        return value if value.lower().startswith(("at ", "in ")) else f"at {value}"
    return value


def _parse_reminder_move(action: str) -> tuple[str, str, str] | None:
    """Return (mode, reference, time text) for snooze/reschedule requests."""
    action = action.strip()
    mode_match = re.match(r"^(snooze|delay|postpone|reschedule|move|change)\b\s*(?P<body>.*)$", action, flags=re.IGNORECASE)
    if not mode_match:
        return None

    verb = mode_match.group(1).lower()
    mode = "snooze" if verb in {"snooze", "delay", "postpone"} else "reschedule"
    body = _clean_reminder_reference(mode_match.group("body"))

    time_match = re.search(
        r"\b(?P<connector>for|by|until|to|at|in)\s+(?P<time>\d+\s+(?:second|minute|hour|day)s?|\d{1,2}(?::\d{2})?\s*(?:am|pm)?)$",
        body,
        flags=re.IGNORECASE,
    )
    if time_match:
        ref = body[:time_match.start()].strip()
        time_text = _normalize_reschedule_time(time_match.group("connector"), time_match.group("time"))
        return mode, _clean_reminder_reference(ref), time_text

    if mode == "snooze":
        return mode, body, "in 10 minutes"
    return None


def _match_pending_reminders(pending: list[dict[str, Any]], ref: str) -> list[dict[str, Any]]:
    ref_lower = ref.lower().strip()
    if not ref_lower:
        def sort_key(reminder: dict[str, Any]) -> str:
            return str(reminder.get("fire_at") or "")
        return sorted(pending, key=sort_key)[:1]
    return [
        reminder
        for reminder in pending
        if str(reminder.get("id", "")).lower().startswith(ref_lower)
        or ref_lower in str(reminder.get("message", "")).lower()
    ]


def handle_time(query: str) -> str:
    """Handle local time/date/day queries."""
    query_lower = query.lower()
    now = datetime.now()
    time_str = now.strftime("%I:%M %p")
    date_str = now.strftime("%B %d, %Y")
    day_str = now.strftime("%A")

    if "date" in query_lower or "month" in query_lower or "year" in query_lower:
        return f"Today's date is {date_str}."
    if "day" in query_lower or "today" in query_lower:
        return f"Today is {day_str}."
    return f"The current time is {time_str}."


def handle_reminder(agent: Any, action: str, confirmed: bool = False) -> str:
    """Handle reminder/timer set, list, and cancel commands."""
    from backend.tools.reminders import (
        add_reminder,
        cancel_all_reminders,
        cancel_reminder,
        list_reminders,
        parse_recurrence,
        parse_reminder_time,
        reschedule_reminder,
    )

    action_lower = action.lower().strip()

    if action_lower == "list":
        pending = list_reminders()
        if not pending:
            return "No pending reminders, Boss."
        lines = []
        for reminder in pending:
            try:
                fire_at = datetime.fromisoformat(reminder["fire_at"])
                time_str = fire_at.strftime("%I:%M %p, %b %d")
            except Exception:
                time_str = reminder.get("fire_at", "?")
            recurrence = reminder.get("recurrence")
            recur_label = ""
            if recurrence:
                unit = recurrence.get("unit", "hour")
                n = recurrence.get("n", 1)
                recur_label = f" [repeats every {n} {unit}{'s' if n != 1 else ''}]"
            lines.append(f"\u2022 {reminder['message']} \u2014 {time_str}{recur_label}")
        return "Pending reminders:\n" + "\n".join(lines)

    if action_lower.startswith(("snooze ", "delay ", "postpone ", "reschedule ", "move ", "change ")):
        parsed = _parse_reminder_move(action)
        if not parsed:
            return "I couldn't figure out the new time for that reminder, Boss."
        mode, ref, time_text = parsed
        fire_at = parse_reminder_time(time_text)
        if not fire_at:
            return "I couldn't figure out the new time for that reminder, Boss."

        pending = list_reminders()
        if not pending:
            return "No pending reminders, Boss."
        matches = _match_pending_reminders(pending, ref)
        if not matches:
            return f"No reminder matching '{ref}' found, Boss."
        if len(matches) > 1:
            return f"I found {len(matches)} reminders matching '{ref}'. Please include the reminder ID."

        target = matches[0]
        updated = reschedule_reminder(str(target.get("id")), fire_at)
        if not updated:
            return "That reminder is no longer available."
        time_str = fire_at.strftime("%I:%M %p, %b %d")
        message = str(updated.get("message") or target.get("message") or "reminder")
        verb = "Snoozed" if mode == "snooze" else "Rescheduled"
        return f"{verb} reminder: {message}. New time: {time_str}."

    if action_lower.startswith("cancel "):
        ref = action[len("cancel "):].strip()
        ref_lower = ref.lower().strip()
        # Normalise "all the reminders" → "all reminders" etc. before set lookup
        ref_lower_norm = re.sub(r"\ball\s+the\s+", "all ", ref_lower)
        pending = list_reminders()
        if ref_lower_norm in {
            "all",
            "all reminder",
            "all reminders",
            "all alarm",
            "all alarms",
            "all timer",
            "all timers",
            "reminders",
            "alarms",
            "timers",
        }:
            if not pending:
                return "No pending reminders, Boss."
            if not confirmed:
                return "CONFIRMATION_REQUIRED:cancel_all_reminders"
            cancelled = cancel_all_reminders()
            if cancelled == 1:
                return "Cancelled 1 pending reminder."
            return f"Cancelled {cancelled} pending reminders."

        matches = [
            reminder
            for reminder in pending
            if str(reminder.get("id", "")).startswith(ref)
            or ref_lower in str(reminder.get("message", "")).lower()
        ]
        if not matches:
            return f"No reminder matching '{ref}' found, Boss."
        if len(matches) > 1:
            from backend.core.interaction_session import InteractionChoice

            choices = []
            payload_matches = []
            for index, reminder in enumerate(matches[:5], start=1):
                reminder_id = str(reminder.get("id") or "")
                message = str(reminder.get("message") or "Reminder")
                try:
                    fire_at = datetime.fromisoformat(str(reminder.get("fire_at")))
                    time_str = fire_at.strftime("%I:%M %p, %b %d")
                except Exception:
                    time_str = str(reminder.get("fire_at") or "?")
                choices.append(
                    InteractionChoice(
                        reminder_id,
                        f"{index}. {message}",
                        (str(index), message, reminder_id),
                        time_str,
                    )
                )
                payload_matches.append(
                    {
                        "id": reminder_id,
                        "message": message,
                        "fire_at": reminder.get("fire_at"),
                    }
                )
            choices.append(
                InteractionChoice(
                    "cancel",
                    "Cancel",
                    ("no", "never mind", "nevermind"),
                    "Do nothing",
                )
            )
            prompt = f"I found {len(matches)} reminders matching '{ref}'. Which one should I cancel?"
            agent.interactions.set(
                "reminder_cancel_choice",
                prompt,
                payload={"ref": ref, "matches": payload_matches},
                choices=choices,
            )
            return prompt
        target = matches[0]
        cancel_reminder(target["id"])
        return f"Cancelled reminder: {target['message']}."

    from backend.tools.reminders import _next_recurrence as _next_recur, _normalize_fractional_interval

    raw = action
    if raw.lower().startswith("set_timer "):
        raw = raw[len("set_timer "):]
        # "set/start a timer for N unit" → "in N unit" so _RELATIVE_RE catches it
        raw = re.sub(
            r'^(?:(?:set|start)\s+)?(?:a\s+)?timer\s+(?:for\s+)?',
            "in ",
            raw,
            flags=re.IGNORECASE,
        ).strip()
    elif raw.lower().startswith("set "):
        raw = raw[len("set "):]
        # Fractional timers hit _REMINDER_SET_RE and arrive here - normalize the same way
        _timer = re.sub(
            r'^(?:(?:set|start)\s+)?(?:a\s+)?timer\s+(?:for\s+)?',
            "in ",
            raw,
            flags=re.IGNORECASE,
        ).strip()
        if _timer.startswith("in "):
            raw = _timer

    # Normalize a.m./p.m. variants for both time parsing and message extraction
    raw = re.sub(r"\ba\.m\.?", "am", raw, flags=re.IGNORECASE)
    raw = re.sub(r"\bp\.m\.?", "pm", raw, flags=re.IGNORECASE)

    # Detect recurring schedule before one-shot time parsing
    recurrence = parse_recurrence(raw)

    # Normalize fractional intervals before stripping recurrence tokens so that
    # "every 1 and half hours" becomes "every 90 minutes" and is stripped correctly.
    raw_for_time = re.sub(
        r"\b(?:every\s+(?:\d+\s+)?(?:second|minute|hour|day|week)s?(?:\s+at\b)?|daily|hourly|weekly|minutely)\b",
        " ",
        _normalize_fractional_interval(raw),
        flags=re.IGNORECASE,
    ).strip()

    fire_at = parse_reminder_time(raw_for_time if raw_for_time.strip() else raw)

    if not fire_at:
        if recurrence:
            # No explicit first-fire time - schedule first occurrence now + interval
            fire_at = _next_recur(recurrence)
        else:
            return (
                "I couldn't figure out the time for that reminder, Boss. "
                "Try: 'remind me to drink water in 30 minutes', 'set alarm at 9am', "
                "or 'remind me every day at 8am to take medicine'."
            )

    message = re.sub(
        r"\s*(in\s+\d+\s+(?:second|minute|hour|day)s?|(?:at|for)\s+\d{1,2}(?::\d{2})?\s*(?:am|pm)?)\s*",
        " ",
        raw_for_time,
        flags=re.IGNORECASE,
    ).strip()
    # Strip common leading verb/noun phrases — ordered from most to least specific.
    # The "(?:a\s+)?(?:reminder|alarm|timer)..." branch handles cases where "set "
    # was already stripped from raw, leaving "a reminder to …" at the front.
    # The "me\s+to\s+" branch handles LLM outputs like "set me to …" after "set" strip.
    message = re.sub(
        r"^(?:"
        r"set\s+(?:a\s+)?(?:reminder|alarm|timer)\s+(?:to\s+|that\s+|about\s+|for\s+)?|"
        r"(?:a\s+)?(?:reminder|alarm|timer)\s+(?:to\s+|that\s+|about\s+|for\s+)?|"
        r"remind\s+me\s+(?:to\s+)?|"
        r"me\s+to\s+|"
        r"timer\s+for\s+"
        r")",
        "",
        message,
        flags=re.IGNORECASE,
    ).strip()
    # Strip any stray leading preposition remaining after partial cleanup
    message = re.sub(r"^(?:to|for|about)\s+", "", message, flags=re.IGNORECASE).strip()
    if not message or re.match(
        r"^(?:(?:set\s+)?(?:a\s+|an\s+)?(?:reminder|alarm|timer)|remind(?:\s+me)?|add|create|set|for|a)\s*$",
        message,
        re.IGNORECASE,
    ):
        message = "Reminder"

    # Capitalise first letter for display
    message = message[0].upper() + message[1:] if message else "Reminder"

    reminder = add_reminder(message, fire_at, recurrence=recurrence)
    time_str = fire_at.strftime("%I:%M %p")
    delta_s = (fire_at - datetime.now()).total_seconds()
    if delta_s < 60:
        n = int(delta_s)
        delta_str = f"in {n} second{'s' if n != 1 else ''}"
    elif delta_s < 3600:
        n = int(delta_s // 60)
        delta_str = f"in {n} minute{'s' if n != 1 else ''}"
    else:
        delta_str = f"at {time_str}"

    if recurrence:
        unit = recurrence.get("unit", "hour")
        n = recurrence.get("n", 1)
        recur_label = f"every {n} {unit}{'s' if n != 1 else ''}" if n > 1 else f"every {unit}"
        return f"Recurring reminder set — {message}, {recur_label}, first firing {delta_str}."

    return f"Reminder set, Boss — {message}, {delta_str}."


def handle_memory_recall(agent: Any, action: str) -> str:
    """Handle memory recall commands: recent history or keyword search."""
    if action.startswith("search "):
        topic = action[len("search "):].strip()
        matches = agent._mem.find_past_conversation(topic, limit=5)
        if not matches:
            return f"I don't have any record of us discussing '{topic}', Boss."
        lines = []
        for entry in matches:
            role = entry.get("role", "")
            content = str(entry.get("content", ""))[:120].replace("\n", " ")
            if role == "user":
                lines.append(f"You asked: {content}")
            elif role == "assistant":
                lines.append(f"I said: {content}")
        return "Here's what I found:\n" + "\n".join(lines)

    recent = agent._mem.recent_interactions(limit=6)
    if not recent:
        return "No conversation history yet this session, Boss."
    lines = []
    for entry in recent:
        role = entry.get("role", "")
        content = str(entry.get("content", ""))[:100].replace("\n", " ")
        if role == "user":
            lines.append(f"You: {content}")
        elif role == "assistant":
            lines.append(f"Me: {content}")
    return "Here's what we talked about recently:\n" + "\n".join(lines)


def handle_weather(query: str) -> str:
    """Handle weather queries using wttr.in."""
    import requests

    query_lower = query.lower()
    city = ""

    for word in ["in", "at", "for"]:
        if word in query_lower:
            parts = query_lower.split(word)
            if len(parts) > 1:
                city = parts[1].strip()
                break

    city = (
        city.replace("weather", "")
        .replace("temperature", "")
        .replace("how is", "")
        .replace("what is", "")
        .strip()
    )
    location = city if city else ""

    try:
        url = f"https://wttr.in/{location}?format=j1"
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            current = data.get("current_condition", [{}])[0]

            temp_c = current.get("temp_C", "N/A")
            temp_f = current.get("temp_F", "N/A")
            weather = current.get("weatherDesc", [{}])[0].get("value", "Unknown")
            humidity = current.get("humidity", "N/A")
            location_name = (
                data.get("nearest_area", [{}])[0]
                .get("areaName", [{}])[0]
                .get("value", location or "Your location")
            )

            return (
                f"Weather in {location_name}: {weather}. "
                f"Temperature: {temp_c}\u00b0C ({temp_f}\u00b0F). Humidity: {humidity}%."
            )
        return "Could not fetch weather data."
    except Exception:
        logger.exception("Weather error")
        return "Weather service is currently unavailable."
