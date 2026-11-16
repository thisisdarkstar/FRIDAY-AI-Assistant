"""Deterministic and Neural Intent Routing Engine for FRIDAY AI.

Provides a high-performance, two-tier intent routing architecture:
1. Tier 1: Microsecond Reflex Layer (<0.05ms) for emergency safety,
   negation guards, deactivation/sleep, anaphora pronoun resolution,
   and instant zero-argument commands (mute, lock, time, date).
2. Tier 2: Neural Intent Router (FridayNeuralRouter + 5 Deterministic Safeguards)
   powered by fine-tuned friday:0.5b-ultimate
   for 100% reliable compound multi-app orchestration and natural language.
3. Offline Fallback Layer for basic application open/close if Ollama is unreachable.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import logging
import re
from typing import Any, List, Literal, Optional

from backend.utils.voice_normalization import normalize_intent_text as _shared_normalize_intent_text
from backend.utils.voice_phrases import FRIDAY_SLEEP_PHRASES

logger = logging.getLogger(__name__)

# =============================================================================
# 1. CORE DATA STRUCTURES & SAFETY REGEXES
# =============================================================================

@dataclass(frozen=True)
class SimpleIntentRoute:
    category: str
    canonical_action: str
    target: str | None
    normalized_text: str
    matched_rule: str


_FRIDAY_SLEEP_RE = re.compile(
    r"^(?:"
    r"(?:hey\s+)?friday[\s,]+(?:stand\s+by|rest|sleep|be\s+quiet|take\s+a\s+break|go\s+(?:to\s+)?sleep|stop\s+listening|go\s+dormant|go\s+quiet|snooze)"
    r"|stop\s+(?:listening|responding)(?:\s+(?:for\s+now|please))?"
    r"|(?:stand|be)\s+by(?:\s+friday)?"
    r"|snooze(?:\s+friday)?"
    r"|(?:i(?:'m|\s+am)\s+done(?:\s+for\s+now)?)"
    r"|(?:that(?:'s|\s+is)\s+all\s+for\s+now)"
    r")$",
    re.IGNORECASE,
)

_NEGATION_PREFIX = re.compile(
    r"^(?:don'?t|do not|never|stop|cancel|abort|no)\s+", re.IGNORECASE
)

# Reminder & Timer regexes for quick reflex resolution
_TIMER_RE = re.compile(
    r"^(?:set|create|start)\s+(?:a\s+)?timer\s+(?:for\s+)?(?P<duration>.+)$",
    re.IGNORECASE,
)
_REMINDER_SET_RE = re.compile(
    r"^(?:remind\s+me|set\s+(?:a\s+)?reminder)\s+(?:to\s+)?(?P<reminder>.+)$",
    re.IGNORECASE,
)
_REMINDER_CANCEL_UNAMBIGUOUS_RE = re.compile(
    r"^(?:cancel|delete|remove|clear)\s+(?:(?:a|my|the|all)\s+)?(?:reminder|alarm|timer)\b",
    re.IGNORECASE,
)
_REMINDER_LIST_RE = re.compile(
    r"^(?:show|list|get|what\s+are)\s+(?:all\s+)?(?:my\s+)?(?:reminders|alarms|timers)\b",
    re.IGNORECASE,
)

TARGET_ALIASES = {
    "microsoft edge": "edge",
    "ms edge": "edge",
    "edge browser": "edge",
    "google chrome": "chrome",
    "chrome browser": "chrome",
    "brave browser": "brave",
    "visual studio code": "vscode",
    "vs code": "vscode",
    "whats app": "whatsapp",
}

IGNORED_TARGETS = {"the", "app", "application", "browser", "tab", "window", "it", "that", "this"}

ORDINAL_WORDS = {
    "first": 1, "1st": 1, "one": 1, "1": 1,
    "second": 2, "2nd": 2, "two": 2, "2": 2,
    "third": 3, "3rd": 3, "three": 3, "3": 3,
    "fourth": 4, "4th": 4, "four": 4, "4": 4,
    "fifth": 5, "5th": 5, "five": 5, "5": 5,
}


def _collapse_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _make_route(
    *,
    category: str,
    canonical_action: str,
    normalized_text: str,
    matched_rule: str,
    target: str | None = None,
) -> SimpleIntentRoute:
    return SimpleIntentRoute(
        category=category,
        canonical_action=canonical_action,
        target=target,
        normalized_text=normalized_text,
        matched_rule=matched_rule,
    )


def _normalize_target(target: str | None) -> str | None:
    if not target:
        return None
    cleaned = _collapse_whitespace(target)
    cleaned = re.sub(r"^(?:the|my|this|both)\s+", "", cleaned)
    cleaned = re.sub(r"\s+(?:app|application)\s*$", "", cleaned)
    cleaned = re.sub(r"\s+process\s*$", "", cleaned)
    cleaned = re.sub(r"\s+(?:please|now|right now)$", "", cleaned)
    cleaned = re.sub(r"\s+for\s+(?:me|us)\s*$", "", cleaned)
    cleaned = _collapse_whitespace(cleaned)
    return TARGET_ALIASES.get(cleaned, cleaned)


# =============================================================================
# 2. TEXT NORMALIZATION & NEGATION GUARD
# =============================================================================

def normalize_intent_text(text: str, source: Literal["voice", "text"] = "voice") -> str:
    """Normalize input text by collapsing whitespace, expanding contractions, and cleaning STT noise."""
    normalized = _shared_normalize_intent_text(text, source=source)
    # Collapse contractions
    normalized = re.sub(r"\bwhat's\b", "whats", normalized)
    normalized = re.sub(r"\bthat's\b", "thats", normalized)
    normalized = re.sub(r"\bit's\b", "its", normalized)
    normalized = re.sub(r"\bdon't\b", "dont", normalized)
    normalized = re.sub(r"\bcan't\b", "cant", normalized)
    normalized = re.sub(r"\bi'm\b", "im", normalized)
    # Common STT typos
    normalized = re.sub(r"\bserch\b", "search", normalized)
    normalized = re.sub(r"\bscrenshot\b", "screenshot", normalized)
    normalized = re.sub(r"\bscreenshoot\b", "screenshot", normalized)
    normalized = re.sub(r"\bbrightnes+\b", "brightness", normalized)
    normalized = re.sub(r"\bvolumme\b", "volume", normalized)
    normalized = re.sub(r"\bshutdwon\b", "shutdown", normalized)
    normalized = re.sub(r"\bshut down\b", "shutdown", normalized)
    normalized = re.sub(r"\bcalcuator\b", "calculator", normalized)
    normalized = re.sub(r"\bnotepadd?\b", "notepad", normalized)
    normalized = re.sub(r"\bpls\b", "please", normalized)
    # Remove wake word fragments at start
    normalized = re.sub(r"^(?:frid(?:a(?:y?)?)?|fride)\s+", "", normalized)
    normalized = re.sub(r"^(?:hey\s+)?friday[\s,]+", "", normalized)
    normalized = re.sub(r"\bun\s+mute\b", "unmute", normalized)
    # Strip leading discourse markers
    normalized = re.sub(
        r"^(?:ok(?:ay)?\s+(?:so\s+)?|alright\s+(?:so\s+)?|right\s+so\s+|"
        r"yeah\s+(?:so\s+)?|well\s+(?:then\s+)?|hey\s+(?!friday\b))",
        "", normalized, flags=re.IGNORECASE,
    )
    normalized = re.sub(r"^(?:please\s+)+", "", normalized)
    normalized = re.sub(r"\bgo\s+ahead\s+(?:and\s+)?", "", normalized, flags=re.IGNORECASE)
    normalized = re.sub(r"\bopen\s+up\b", "open", normalized, flags=re.IGNORECASE)
    normalized = re.sub(r"\bclose\s+down\b", "close", normalized, flags=re.IGNORECASE)
    normalized = re.sub(r"\bstart\s+up\b", "start", normalized, flags=re.IGNORECASE)
    return _collapse_whitespace(normalized)


def is_negated_command(text: str) -> bool:
    """Return True if the text represents a command negation ('don't shut down', 'never restart')."""
    t = text.strip().lower()
    # Explicitly exempt media, timer, alarm, and process cancellation commands from whole-sentence negation
    if re.match(r'^(?:stop|pause|halt)\s+(?:music|song|playback|track|audio|timer|alarm|recording)\b', t):
        return False
    if re.match(r'^(?:cancel|abort)\s+(?:timer|alarm|reminder|download|shutdown)\b', t):
        return False
    return bool(_NEGATION_PREFIX.match(t))


# =============================================================================
# 3. ANAPHORA & CONVERSATIONAL CONTEXT RESOLUTION
# =============================================================================

def _history_contents(history: list[dict | str] | None) -> list[str]:
    if not history:
        return []
    contents: list[str] = []
    for item in history:
        if isinstance(item, dict):
            content = item.get("content") or item.get("text") or item.get("goal") or ""
            if content:
                contents.append(str(content).strip().lower())
        elif isinstance(item, str):
            contents.append(item.strip().lower())
    return contents


def extract_recent_opened_app(history: list[dict | str] | None) -> str | None:
    """Scan dialogue/execution history in reverse to find the most recently opened application."""
    for content in reversed(_history_contents(history)):
        user_open = re.search(r"\b(?:open|launch|start)\s+(?P<app>[a-z0-9][a-z0-9\s.\-]+)$", content)
        if user_open:
            app = _normalize_target(user_open.group("app"))
            if app and app not in IGNORED_TARGETS:
                return app

        assistant_open = re.search(r"\b(?P<app>[a-z0-9][a-z0-9\s.\-]+?)\s+is\s+now\s+open\b", content)
        if assistant_open:
            app = _normalize_target(assistant_open.group("app"))
            if app and app not in IGNORED_TARGETS:
                return app

        launch_match = re.search(r"\b(?:launch|started|opened|launched)\s+(?P<app>[a-z0-9][a-z0-9\s.\-]+)", content)
        if launch_match:
            app = _normalize_target(launch_match.group("app"))
            if app and app not in IGNORED_TARGETS:
                return app

        tool_match = re.search(r"\b(?:open_app|launch_app)\s+(?P<app>[a-z0-9][a-z0-9\s.\-]+)", content)
        if tool_match:
            app = _normalize_target(tool_match.group("app"))
            if app and app not in IGNORED_TARGETS:
                return app

    return None


def classify_history_reference(
    prompt_text: str, history: list[dict | str] | None = None
) -> SimpleIntentRoute | None:
    """Resolve anaphoric and pronoun commands ('close it', 'open 2nd result', 'view screenshot') using history."""
    clean = prompt_text.strip().lower()

    # 1. Close / Terminate pronouns ("close it", "quit it", "exit it", "close that")
    if clean in {"close it", "close that", "quit it", "exit it", "kill it", "terminate it", "shut it down", "close this"}:
        app_name = extract_recent_opened_app(history)
        if app_name:
            return _make_route(
                category="apps",
                canonical_action=f"close_app {app_name}",
                target=app_name,
                normalized_text=prompt_text,
                matched_rule="history_close_recent_app",
            )
        return _make_route(
            category="window",
            canonical_action="window close_window",
            normalized_text=prompt_text,
            matched_rule="close_active_window",
        )

    # 2. Window state pronouns ("maximize it", "minimize it", "restore it")
    if clean in {"maximize it", "maximize that", "fullscreen it", "make it full screen", "expand it"}:
        return _make_route(
            category="window",
            canonical_action="window maximize_window",
            normalized_text=prompt_text,
            matched_rule="maximize_active_window",
        )

    if clean in {"minimize it", "minimize that", "hide it"}:
        return _make_route(
            category="window",
            canonical_action="window minimize_window",
            normalized_text=prompt_text,
            matched_rule="minimize_active_window",
        )

    if clean in {"restore it", "restore that", "unmaximize it"}:
        return _make_route(
            category="window",
            canonical_action="window maximize_window",
            normalized_text=prompt_text,
            matched_rule="restore_active_window",
        )

    if not history:
        return None

    recent_contents = _history_contents(history)
    recent_text = " ".join(recent_contents)

    # 3. Screenshot pronoun reference ("open it", "show it", "view it")
    if clean in {"open it", "show it", "view it", "open that", "show that", "view that"} and "screenshot" in recent_text:
        return _make_route(
            category="screenshot",
            canonical_action="screenshot open_latest_screenshot",
            normalized_text=prompt_text,
            matched_rule="history_open_latest_screenshot",
        )

    # 4. Ordinal search result reference ("open the 2nd result", "open first link", "view third result")
    ordinal_match = re.fullmatch(
        r"(?:open|view|show|display)(?:\s+(?:the\s+))?(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|1|2|3|4|5)\s+(?:one|result|link)",
        clean,
    )
    if ordinal_match and any(token in recent_text for token in ("search", "results", "result", "google", "bing")):
        ord_token = ordinal_match.group(1)
        ord_val = ORDINAL_WORDS.get(ord_token, int(ord_token) if ord_token.isdigit() else 1)
        return _make_route(
            category="search",
            canonical_action=f"search open_search_result {ord_val}",
            target=str(ord_val),
            normalized_text=prompt_text,
            matched_rule="history_open_search_result",
        )

    return None


# =============================================================================
# 4. MICROSECOND REFLEX LAYER (<0.05ms)
# =============================================================================

def _route_screenshot_command(text: str) -> SimpleIntentRoute | None:
    # Monitor-specific screenshot reflex
    mon_match = re.search(r'\b(?:screen|monitor|display)\s*(\d+)\b', text)
    if mon_match:
        mon_idx = int(mon_match.group(1))
        return _make_route(
            category="system",
            canonical_action="system capture_monitor_screenshot",
            target=json.dumps({"monitor_index": mon_idx}),
            normalized_text=text,
            matched_rule="capture_monitor_screenshot",
        )
    if re.search(r'\b(?:all\s+(?:monitors|screens|displays)|every\s+screen)\b', text):
        return _make_route(
            category="system",
            canonical_action="system capture_monitor_screenshot",
            target=json.dumps({"all_monitors": True}),
            normalized_text=text,
            matched_rule="capture_monitor_screenshot",
        )

    # Combined take + open patterns
    if re.fullmatch(r"(?:take\s+(?:a\s+|the\s+|my\s+)?screenshot|capture\s+(?:the\s+|my\s+)?screen|screenshot|grab\s+a\s+screenshot)\s+(?:and\s+)?open(?:\s+it)?", text) or \
       re.fullmatch(r"screenshot\s+and\s+open(?:\s+it)?", text):
        return _make_route(
            category="screenshot",
            canonical_action="screenshot take_and_open_screenshot",
            normalized_text=text,
            matched_rule="take_and_open_screenshot",
        )
    # Open/show existing screenshot patterns
    if re.fullmatch(r"(?:open|show|display|view)\s+(?:me\s+)?(?:the\s+|my\s+)?(?:latest|last|recent)\s+screenshot", text) or \
       re.fullmatch(r"(?:open|show|display|view)\s+(?:the\s+|my\s+)?last\s+screenshot", text):
        return _make_route(
            category="screenshot",
            canonical_action="screenshot open_latest_screenshot",
            normalized_text=text,
            matched_rule="open_latest_screenshot",
        )
    return None


def _route_reminder_command(text: str) -> SimpleIntentRoute | None:
    m_timer = _TIMER_RE.match(text)
    if m_timer:
        dur = m_timer.group("duration").strip()
        # Parse duration seconds
        sec = 60
        if "min" in dur or "m" in dur:
            nums = re.findall(r'\d+', dur)
            sec = int(nums[0]) * 60 if nums else 60
        elif "sec" in dur or "s" in dur:
            nums = re.findall(r'\d+', dur)
            sec = int(nums[0]) if nums else 30
        elif "hour" in dur or "h" in dur:
            nums = re.findall(r'\d+', dur)
            sec = int(nums[0]) * 3600 if nums else 3600
        return _make_route(
            category="scheduler",
            canonical_action="scheduler set_timer",
            target=json.dumps({"message": f"Timer ({dur})", "seconds": sec}),
            normalized_text=text,
            matched_rule="set_timer",
        )

    m_rem = _REMINDER_SET_RE.match(text)
    if m_rem:
        rem_str = m_rem.group("reminder").strip()
        # Parse potential time indicator e.g. "to check oven in 10 minutes"
        time_part = "10 minutes"
        msg_part = rem_str
        time_match = re.search(r'\b(?:in\s+\d+\s*(?:mins?|minutes?|hours?|h|m|seconds?|s)|at\s+\d+(?::\d+)?\s*(?:am|pm)?)\b', rem_str, re.IGNORECASE)
        if time_match:
            time_part = time_match.group(0).strip()
            msg_part = rem_str.replace(time_part, "").strip()
            msg_part = re.sub(r'^(?:to\s+)?', '', msg_part).strip() or rem_str
        return _make_route(
            category="scheduler",
            canonical_action="scheduler set_reminder",
            target=json.dumps({"message": msg_part, "time_str": time_part}),
            normalized_text=text,
            matched_rule="set_reminder",
        )

    if _REMINDER_LIST_RE.match(text):
        return _make_route(
            category="scheduler",
            canonical_action="scheduler list_reminders",
            target=None,
            normalized_text=text,
            matched_rule="list_reminders",
        )
    if _REMINDER_CANCEL_UNAMBIGUOUS_RE.match(text):
        return _make_route(
            category="scheduler",
            canonical_action="scheduler cancel_timer",
            target=json.dumps({"target": "active"}),
            normalized_text=text,
            matched_rule="cancel_reminder",
        )
    return None


def _route_instant_reflex(text: str) -> SimpleIntentRoute | None:
    """Instantaneous (<0.05ms) reflexes for single-word commands."""
    # Media Playback Controls
    if text in {"pause", "pause music", "pause song", "pause playback", "pause audio"}:
        return _make_route(category="system", canonical_action="system media_play_pause", normalized_text=text, matched_rule="reflex_media_pause")
    if text in {"resume", "resume music", "resume song", "resume playback", "unpause music", "continue music"}:
        return _make_route(category="system", canonical_action="system media_play_pause", normalized_text=text, matched_rule="reflex_media_resume")
    if text in {"stop music", "stop song", "stop playback", "stop audio"}:
        return _make_route(category="system", canonical_action="system media_stop", normalized_text=text, matched_rule="reflex_media_stop")
    if text in {"next track", "next song", "skip track", "skip song"}:
        return _make_route(category="system", canonical_action="system media_next_track", normalized_text=text, matched_rule="reflex_media_next")
    if text in {"previous track", "prev track", "previous song", "prev song", "last track"}:
        return _make_route(category="system", canonical_action="system media_prev_track", normalized_text=text, matched_rule="reflex_media_prev")

    # Audio Mute / Unmute
    if text in {"mute", "mute audio", "mute sound", "silence audio", "mute system"}:
        return _make_route(category="system", canonical_action="system mute_audio", normalized_text=text, matched_rule="reflex_mute")
    if text in {"unmute", "unmute audio", "unmute sound", "restore sound"}:
        return _make_route(category="system", canonical_action="system unmute_audio", normalized_text=text, matched_rule="reflex_unmute")

    # Screenshot
    if text in {"screenshot", "take screenshot", "take a screenshot", "capture screen"}:
        return _make_route(category="screenshot", canonical_action="screenshot take_screenshot", normalized_text=text, matched_rule="reflex_screenshot")

    # Time / Date / Day
    if text in {"time", "what time is it", "current time", "whats the time"}:
        return _make_route(category="system", canonical_action="system get_time", normalized_text=text, matched_rule="reflex_time")
    if text in {"date", "what is the date", "todays date", "current date", "whats todays date"}:
        return _make_route(category="system", canonical_action="system get_date", normalized_text=text, matched_rule="reflex_date")
    if text in {"day", "what day is it", "what day is today", "what day is it today"}:
        return _make_route(category="system", canonical_action="system get_day", normalized_text=text, matched_rule="reflex_day")

    # Power & Lock
    if text in {"lock", "lock pc", "lock computer", "lock screen"}:
        return _make_route(category="system", canonical_action="system lock", normalized_text=text, matched_rule="reflex_lock")
    if text in {"system info", "system stats", "check system", "pc stats"}:
        return _make_route(category="system", canonical_action="system get_system_info", normalized_text=text, matched_rule="reflex_sysinfo")

    return None


def _route_offline_fallback(text: str) -> list[SimpleIntentRoute]:
    """Basic fallback for simple open/close if neural router is offline/unreachable."""
    m_open = re.fullmatch(r"(?:open|launch|start)\s+(?P<app>[a-zA-Z0-9_\s]+)", text)
    if m_open:
        app = _normalize_target(m_open.group("app"))
        if app and app not in IGNORED_TARGETS:
            return [_make_route(category="apps", canonical_action=f"open_app {app}", target=app, normalized_text=text, matched_rule="offline_launch")]

    m_close = re.fullmatch(r"(?:close|quit|kill|exit)\s+(?P<app>[a-zA-Z0-9_\s]+)", text)
    if m_close:
        app = _normalize_target(m_close.group("app"))
        if app and app not in IGNORED_TARGETS:
            return [_make_route(category="apps", canonical_action=f"close_app {app}", target=app, normalized_text=text, matched_rule="offline_close")]

    return []


# =============================================================================
# 5. PUBLIC ROUTER ENTRYPOINT
# =============================================================================

def route_simple_intents(
    text: str,
    source: Literal["voice", "text"] = "voice",
    history: list[dict | str] | None = None
) -> list[SimpleIntentRoute]:
    """
    Two-Tier Intent Router:
    1. Check Tier 1 Microsecond Reflexes (<0.05ms): History anaphora, sleep, reminders, negation, instant reflexes.
    2. Check Tier 2 Neural Router (friday:0.5b-ultimate + safeguards) for all natural phrasing.
    3. Graceful offline fallback if Ollama is unreachable.
    """
    normalized = normalize_intent_text(text, source=source)
    if not normalized:
        return []

    # 1. Anaphora & history reference check ("close it", "open 2nd result", "maximize it")
    hist_route = classify_history_reference(normalized, history=history)
    if hist_route:
        return [hist_route]

    # 2. FRIDAY_SLEEP emergency deactivation (must run before negation)
    if (
        normalized in FRIDAY_SLEEP_PHRASES
        or normalized in {"you go to sleep", "sleep"}
        or _FRIDAY_SLEEP_RE.match(normalized)
    ):
        return [_make_route(category="system", canonical_action="FRIDAY_SLEEP", normalized_text=normalized, matched_rule="friday_sleep")]

    # 3. Reminder & Timer commands
    if (
        _REMINDER_CANCEL_UNAMBIGUOUS_RE.match(normalized)
        or _REMINDER_LIST_RE.match(normalized)
        or _REMINDER_SET_RE.match(normalized)
        or _TIMER_RE.match(normalized)
    ):
        route = _route_reminder_command(normalized)
        if route:
            return [route]

    # 4. Reject negated whole-input commands ("don't shut down", "never restart")
    if is_negated_command(normalized):
        return []

    # 5. Combined screenshot check ("take a screenshot and open it")
    combined_screenshot = _route_screenshot_command(normalized)
    if combined_screenshot:
        return [combined_screenshot]

    # 6. Microsecond instant reflexes for top single-token voice commands
    reflex = _route_instant_reflex(normalized)
    if reflex:
        return [reflex]

    # 7. Tier 2: Neural Intent Router (friday:0.5b-ultimate + safeguards)
    try:
        from backend.utils.neural_router import FridayNeuralRouter
        neural_router = FridayNeuralRouter.get_instance()
        if neural_router.is_available():
            neural_routes = neural_router.route_intents(text)
            if neural_routes:
                return neural_routes
    except Exception as ex:
        logger.debug(f"[route_simple_intents] Neural router skipped: {ex}")

    # 8. Tier 3: Offline Fallback
    return _route_offline_fallback(normalized)
