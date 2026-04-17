"""
Deterministic intent routing for simple commands.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Literal

from backend.utils.voice_normalization import normalize_intent_text as _shared_normalize_intent_text


COMMAND_SPLIT_RE = re.compile(r"\s*(?:,|\band then\b|\bthen\b|\band\b)\s*", re.IGNORECASE)
POLITE_COMMAND_PREFIX_RE = re.compile(
    r"^(?:(?:can|could|would|will)\s+(?:you|u)|(?:i\s+need\s+you\s+to|i\s+want\s+you\s+to))\s+"
)
POLITE_COMMAND_VERB_RE = re.compile(
    r"^(?:open|close|launch|start|switch|focus|activate|minimi[sz]e|maximi[sz]e|expand|restore|"
    r"take|capture|set|increase|decrease|raise|lower|mute|unmute|turn|shutdown|restart|lock|sleep|"
    r"search|find|look\s+up|play|pause|resume|quit|exit|create|write|download|copy|paste)\b"
)
SYSTEM_INFO_TERMS = ("system info", "system stats", "check system", "check stats", "current system stats")
TIME_PATTERNS = (
    "what time is it",
    "what is the time",
    "what is the current time",
    "whats the time",
    "whats the current time",
    "current time",
    "tell me the time",
    "time now",
    "time",
)
DATE_PATTERNS = (
    "what is the date",
    "what is the current date",
    "whats the date",
    "whats the current date",
    "what day is it",
    "what day is it today",
    "todays date",
    "today date",
    "current date",
    "what is today's date",
    "today's date",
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
IGNORED_TARGETS = {"the", "app", "application", "browser", "tab", "window"}


@dataclass(frozen=True)
class SimpleIntentRoute:
    category: str
    canonical_action: str
    target: str | None
    normalized_text: str
    matched_rule: str


def _collapse_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def normalize_intent_text(text: str, source: Literal["voice", "text"] = "voice") -> str:
    normalized = _shared_normalize_intent_text(text, source=source)
    normalized = re.sub(r"^(?:hey\s+)?friday[\s,]+", "", normalized)
    normalized = re.sub(r"^(?:please\s+)+", "", normalized)
    stripped = POLITE_COMMAND_PREFIX_RE.sub("", normalized, count=1)
    if stripped != normalized and POLITE_COMMAND_VERB_RE.match(stripped):
        normalized = stripped
    normalized = re.sub(r"(?:\s+please)+$", "", normalized)
    normalized = _collapse_whitespace(normalized)
    return normalized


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
    cleaned = re.sub(r"^(?:the|my|this)\s+", "", cleaned)
    cleaned = re.sub(r"\s+(?:app|application)\s*$", "", cleaned)
    cleaned = re.sub(r"\s+(?:please|now|right now)$", "", cleaned)
    cleaned = _collapse_whitespace(cleaned)
    cleaned = TARGET_ALIASES.get(cleaned, cleaned)
    return cleaned or None


def _extract_target(text: str, pattern: str) -> str | None:
    match = re.fullmatch(pattern, text)
    if not match:
        return None
    return _normalize_target(match.group("target"))


def _route_tab_command(text: str) -> SimpleIntentRoute | None:
    if re.fullmatch(r"(?:close|quit|exit)\s+(?:the\s+)?(?:current\s+|this\s+)?(?:browser\s+)?tab", text):
        return _make_route(
            category="window",
            canonical_action="window close_browser_tab",
            normalized_text=text,
            matched_rule="close_tab",
        )

    if re.fullmatch(r"(?:open|create|start)\s+(?:a\s+|another\s+)?new\s+(?:browser\s+)?tab", text) or text in {"new tab", "open tab", "open new tab", "open a new tab", "open another tab", "create another tab"}:
        return _make_route(
            category="window",
            canonical_action="window open_new_browser_tab",
            normalized_text=text,
            matched_rule="open_new_tab",
        )

    if re.fullmatch(r"(?:switch to\s+|go to\s+)?next tab", text):
        return _make_route(
            category="window",
            canonical_action="window switch_browser_tab next",
            normalized_text=text,
            matched_rule="next_tab",
        )

    if re.fullmatch(r"(?:switch to\s+|go to\s+)?(?:previous|prev) tab", text):
        return _make_route(
            category="window",
            canonical_action="window switch_browser_tab previous",
            normalized_text=text,
            matched_rule="previous_tab",
        )

    if re.fullmatch(r"(?:go to|switch to|open)\s+tab\s+(?P<number>[1-9])", text):
        number = re.fullmatch(r"(?:go to|switch to|open)\s+tab\s+(?P<number>[1-9])", text).group("number")
        return _make_route(
            category="window",
            canonical_action=f"window switch_to_browser_tab {number}",
            normalized_text=text,
            matched_rule="switch_to_tab_number",
            target=number,
        )

    return None


def _route_window_command(text: str) -> SimpleIntentRoute | None:
    if re.fullmatch(r"(?:switch(?:\s+to)?|change)\s+(?:to\s+)?next app", text) or text == "switch app":
        return _make_route(
            category="window",
            canonical_action="window switch_to_app",
            normalized_text=text,
            matched_rule="switch_to_next_app",
        )

    if re.fullmatch(r"(?:go back to\s+)?previous app", text):
        return _make_route(
            category="window",
            canonical_action="window switch_to_previous_app",
            normalized_text=text,
            matched_rule="switch_to_previous_app",
        )

    if re.fullmatch(r"minimi[sz]e(?:\s+(?:the\s+)?window)?", text):
        return _make_route(
            category="window",
            canonical_action="window minimize_window",
            normalized_text=text,
            matched_rule="minimize_window",
        )

    if re.fullmatch(r"(?:maximi[sz]e|expand|restore)(?:\s+(?:the\s+)?window)?", text):
        return _make_route(
            category="window",
            canonical_action="window maximize_window",
            normalized_text=text,
            matched_rule="maximize_window",
        )

    if re.fullmatch(r"close(?:\s+(?:the\s+)?(?:current\s+)?window)", text):
        return _make_route(
            category="window",
            canonical_action="window close_window",
            normalized_text=text,
            matched_rule="close_window",
        )

    activate_target = _extract_target(text, r"(?:switch to|focus on|focus|activate)\s+(?P<target>.+)")
    if activate_target and activate_target not in IGNORED_TARGETS:
        return _make_route(
            category="window",
            canonical_action=f"window activate_app_by_name {activate_target}",
            target=activate_target,
            normalized_text=text,
            matched_rule="activate_app_by_name",
        )

    bring_target = _extract_target(text, r"bring\s+(?P<target>.+?)\s+to\s+front")
    if bring_target and bring_target not in IGNORED_TARGETS:
        return _make_route(
            category="window",
            canonical_action=f"window activate_app_by_name {bring_target}",
            target=bring_target,
            normalized_text=text,
            matched_rule="bring_to_front",
        )

    minimize_target = _extract_target(text, r"minimi[sz]e\s+(?P<target>.+)")
    if minimize_target and minimize_target not in {"window"}:
        return _make_route(
            category="window",
            canonical_action=f"window minimize_app_by_name {minimize_target}",
            target=minimize_target,
            normalized_text=text,
            matched_rule="minimize_app_by_name",
        )

    maximize_target = _extract_target(text, r"(?:maximi[sz]e|expand)\s+(?P<target>.+)")
    if maximize_target and maximize_target not in {"window"}:
        return _make_route(
            category="window",
            canonical_action=f"window maximize_app_by_name {maximize_target}",
            target=maximize_target,
            normalized_text=text,
            matched_rule="maximize_app_by_name",
        )

    return None


def _route_capabilities_command(text: str) -> SimpleIntentRoute | None:
    """Handle capability/help queries."""
    capability_patterns = [
        "what can you do", "what are your capabilities", "what can you help with",
        "help me", "what do you know", "list your commands", "your capabilities",
        "what things can you help with", "what can you help me with",
    ]
    
    for pattern in capability_patterns:
        if pattern in text:
            return _make_route(
                category="general",
                canonical_action="general capabilities",
                normalized_text=text,
                matched_rule="capabilities",
            )
    
    return None


def _route_screenshot_command(text: str) -> SimpleIntentRoute | None:
    # Combined take + open patterns
    if re.fullmatch(r"(?:take\s+(?:a\s+)?screenshot|capture\s+(?:the\s+)?screen|screenshot)\s+(?:and\s+)?open(?:\s+it)?", text):
        return _make_route(
            category="screenshot",
            canonical_action="screenshot take_and_open_screenshot",
            normalized_text=text,
            matched_rule="take_and_open_screenshot",
        )
    
    # Open existing screenshot patterns
    if re.fullmatch(r"open\s+(?:the\s+)?(?:latest|last) screenshot", text):
        return _make_route(
            category="screenshot",
            canonical_action="screenshot open_last_screenshot",
            normalized_text=text,
            matched_rule="open_last_screenshot",
        )
    
    # Open screenshot (alias for latest)
    if text in {"open screenshot", "open the screenshot", "open screenshot it"}:
        return _make_route(
            category="screenshot",
            canonical_action="screenshot open_last_screenshot",
            normalized_text=text,
            matched_rule="open_last_screenshot",
        )
    
    # Close screenshot viewer
    if re.fullmatch(r"close\s+(?:the\s+)?(?:screenshot\s+)?(?:viewer|window|app)", text) or text in {"close screenshot", "close the screenshot"}:
        return _make_route(
            category="screenshot",
            canonical_action="screenshot close_viewer",
            normalized_text=text,
            matched_rule="close_viewer",
        )

    if text in {"screenshot", "take screenshot", "take a screenshot", "capture screen", "screen capture", "capture the screen", "take a screen capture"}:
        return _make_route(
            category="screenshot",
            canonical_action="screenshot take_screenshot",
            normalized_text=text,
            matched_rule="take_screenshot",
        )

    if text in {"delete screenshot", "delete the screenshot"}:
        return _make_route(
            category="screenshot",
            canonical_action="screenshot delete_screenshot",
            normalized_text=text,
            matched_rule="delete_screenshot",
        )

    if text in {"delete all screenshots", "clear screenshots", "delete all screenshot"}:
        return _make_route(
            category="screenshot",
            canonical_action="screenshot delete_all_screenshots",
            normalized_text=text,
            matched_rule="delete_all_screenshots",
        )

    if text in {"list screenshots", "show screenshots", "show all screenshots", "list all screenshots"}:
        return _make_route(
            category="screenshot",
            canonical_action="screenshot list_screenshots",
            normalized_text=text,
            matched_rule="list_screenshots",
        )

    return None


def _route_system_info_command(text: str) -> SimpleIntentRoute | None:
    if text in TIME_PATTERNS or re.fullmatch(r"(?:current\s+)?time", text):
        return _make_route(
            category="realtime",
            canonical_action="realtime what is the current time",
            normalized_text=text,
            matched_rule="current_time",
        )

    if text in DATE_PATTERNS:
        return _make_route(
            category="realtime",
            canonical_action="realtime what is the current date",
            normalized_text=text,
            matched_rule="current_date",
        )

    if text in SYSTEM_INFO_TERMS:
        return _make_route(
            category="system",
            canonical_action="system_info summary",
            normalized_text=text,
            matched_rule="system_info_summary",
            target="summary",
        )

    if "battery" in text and any(term in text for term in ("status", "percent", "level", "battery")):
        return _make_route(
            category="system",
            canonical_action="system_info battery",
            normalized_text=text,
            matched_rule="system_info_battery",
            target="battery",
        )

    if "cpu" in text and any(term in text for term in ("usage", "status", "percent", "stats", "info", "how much")):
        return _make_route(
            category="system",
            canonical_action="system_info cpu",
            normalized_text=text,
            matched_rule="system_info_cpu",
            target="cpu",
        )

    if any(term in text for term in ("ram", "memory")) and any(term in text for term in ("usage", "status", "percent", "stats", "info", "how much")):
        return _make_route(
            category="system",
            canonical_action="system_info memory",
            normalized_text=text,
            matched_rule="system_info_memory",
            target="memory",
        )

    return None


def _route_system_command(text: str) -> SimpleIntentRoute | None:
    if text == "mute" or text == "mute audio":
        return _make_route(category="system", canonical_action="system mute", normalized_text=text, matched_rule="mute")
    if text == "unmute" or text == "unmute audio":
        return _make_route(category="system", canonical_action="system unmute", normalized_text=text, matched_rule="unmute")

    volume_match = re.fullmatch(r"(?:set\s+)?volume(?:\s+to)?\s+(?P<level>\d{1,3})(?:\s*%|percent)?", text)
    if volume_match:
        level = volume_match.group("level")
        return _make_route(
            category="system",
            canonical_action=f"system set volume to {level}",
            normalized_text=text,
            matched_rule="set_volume",
            target=level,
        )

    brightness_match = re.fullmatch(r"(?:set\s+)?brightness(?:\s+to)?\s+(?P<level>\d{1,3})(?:\s*%|percent)?", text)
    if brightness_match:
        level = brightness_match.group("level")
        return _make_route(
            category="system",
            canonical_action=f"system set brightness to {level}",
            normalized_text=text,
            matched_rule="set_brightness",
            target=level,
        )

    if text in {"louder", "volume up", "increase volume", "turn up volume", "turn up the volume"} or re.fullmatch(
        r"(?:increase|raise|turn up)(?:\s+(?:the\s+)?)?volume",
        text,
    ):
        return _make_route(category="system", canonical_action="system increase volume", normalized_text=text, matched_rule="increase_volume")

    if text in {"quieter", "volume down", "decrease volume", "turn down volume", "turn down the volume", "lower the volume"} or re.fullmatch(
        r"(?:decrease|lower|turn down)(?:\s+(?:the\s+)?)?volume",
        text,
    ):
        return _make_route(category="system", canonical_action="system decrease volume", normalized_text=text, matched_rule="decrease_volume")

    if text in {"brightness up", "increase brightness", "brighter", "raise brightness", "make it brighter"} or re.fullmatch(
        r"(?:increase|raise|brighten)(?:\s+(?:the\s+)?)?brightness",
        text,
    ):
        return _make_route(category="system", canonical_action="system increase brightness", normalized_text=text, matched_rule="increase_brightness")

    if text in {"brightness down", "decrease brightness", "lower brightness", "dim the screen", "make it darker", "darker"} or re.fullmatch(
        r"(?:decrease|lower|dim)(?:\s+(?:the\s+)?)?brightness",
        text,
    ):
        return _make_route(category="system", canonical_action="system decrease brightness", normalized_text=text, matched_rule="decrease_brightness")

    if text in {"shutdown", "shutdown pc", "shut down pc", "shut down computer", "shutdown the computer", "shutdown computer", "shut down"}:
        return _make_route(category="system", canonical_action="system shutdown", normalized_text=text, matched_rule="shutdown")
    
    if text in {"restart", "restart pc", "restart computer", "reboot", "restart the computer"}:
        return _make_route(category="system", canonical_action="system restart", normalized_text=text, matched_rule="restart")
    
    if text in {"lock", "lock screen", "lock the screen", "lock pc", "lock computer", "lock the pc", "sleep", "go to sleep"}:
        return _make_route(category="system", canonical_action="system lock", normalized_text=text, matched_rule="lock")
    
    if text in {"hibernate", "hibernation", "sleep mode"}:
        return _make_route(category="system", canonical_action="system hibernate", normalized_text=text, matched_rule="hibernate")
    
    if text in {"power off", "poweroff", "turn off", "turn off computer"}:
        return _make_route(category="system", canonical_action="system shutdown", normalized_text=text, matched_rule="shutdown")

    volume_max_match = re.fullmatch(r"(?:set\s+)?volume\s+to\s+(?:maximum|max|full)(?:\s*percent)?", text)
    if volume_max_match:
        return _make_route(category="system", canonical_action="system set volume to 100", normalized_text=text, matched_rule="set_volume_max")
    volume_min_match = re.fullmatch(r"(?:set\s+)?volume\s+to\s+(?:minimum|min|zero)(?:\s*percent)?", text)
    if volume_min_match:
        return _make_route(category="system", canonical_action="system set volume to 0", normalized_text=text, matched_rule="set_volume_min")

    brightness_max_match = re.fullmatch(r"(?:set\s+)?brightness\s+to\s+(?:maximum|max|full)(?:\s*percent)?", text)
    if brightness_max_match:
        return _make_route(category="system", canonical_action="system set brightness to 100", normalized_text=text, matched_rule="set_brightness_max")
    brightness_min_match = re.fullmatch(r"(?:set\s+)?brightness\s+to\s+(?:minimum|min|zero)(?:\s*percent)?", text)
    if brightness_min_match:
        return _make_route(category="system", canonical_action="system set brightness to 0", normalized_text=text, matched_rule="set_brightness_min")

    if text in {"maximum volume", "full volume", "max volume", "volume maximum", "volume full", "volume max"}:
        return _make_route(category="system", canonical_action="system set volume to 100", normalized_text=text, matched_rule="volume_max")
    if text in {"minimum volume", "min volume", "volume minimum", "volume min", "volume zero"}:
        return _make_route(category="system", canonical_action="system set volume to 0", normalized_text=text, matched_rule="volume_min")

    if text in {"maximum brightness", "full brightness", "max brightness", "brightness maximum", "brightness full", "brightness max"}:
        return _make_route(category="system", canonical_action="system set brightness to 100", normalized_text=text, matched_rule="brightness_max")
    if text in {"minimum brightness", "min brightness", "brightness minimum", "brightness min", "brightness zero"}:
        return _make_route(category="system", canonical_action="system set brightness to 0", normalized_text=text, matched_rule="brightness_min")
    
    # FRIDAY sleep now handled at top level in route_simple_intents
    
    return None


def _route_open_close_command(text: str) -> SimpleIntentRoute | None:
    open_target = _extract_target(text, r"(?:open|launch|start)\s+(?P<target>.+)")
    if open_target and open_target not in IGNORED_TARGETS and "tab" not in open_target:
        return _make_route(
            category="open",
            canonical_action=f"open_app {open_target}",
            target=open_target,
            normalized_text=text,
            matched_rule="open_app",
        )

    close_target = _extract_target(text, r"(?:close|quit|exit)\s+(?P<target>.+)")
    if close_target and close_target not in IGNORED_TARGETS and "tab" not in close_target and "window" not in close_target:
        return _make_route(
            category="close",
            canonical_action=f"close_app {close_target}",
            target=close_target,
            normalized_text=text,
            matched_rule="close_app",
        )

    return None


def route_simple_intent(text: str, source: Literal["voice", "text"] = "voice") -> SimpleIntentRoute | None:
    normalized = normalize_intent_text(text, source=source)
    if not normalized:
        return None

    for router in (
        _route_capabilities_command,
        _route_tab_command,
        _route_window_command,
        _route_screenshot_command,
        _route_system_info_command,
        _route_system_command,
        _route_open_close_command,
    ):
        route = router(normalized)
        if route:
            return route
    return None


def route_simple_intents(text: str, source: Literal["voice", "text"] = "voice") -> list[SimpleIntentRoute]:
    normalized = normalize_intent_text(text, source=source)
    if not normalized:
        return []

    # Check for combined screenshot patterns BEFORE splitting
    combined_screenshot = _route_screenshot_command(normalized)
    if combined_screenshot:
        return [combined_screenshot]
    
    # Check for FRIDAY sleep commands first
    friday_sleep_phrases = {"go to sleep", "friday go to sleep", "friday sleep", "sleep friday", "go back to sleep", "goodnight", "good night", "friday goodnight"}
    if normalized in friday_sleep_phrases:
        return [_make_route(category="system", canonical_action="FRIDAY_SLEEP", normalized_text=normalized, matched_rule="friday_sleep")]
    if normalized in {"you go to sleep", "sleep"}:
        return [_make_route(category="system", canonical_action="FRIDAY_SLEEP", normalized_text=normalized, matched_rule="friday_sleep")]
    
    segments = [part.strip() for part in COMMAND_SPLIT_RE.split(normalized) if part.strip()]
    if len(segments) > 1:
        routes = _route_multi_segment(segments, source=source)
        return [route for route in routes if route]

    route = route_simple_intent(normalized, source=source)
    return [route] if route else []


def _route_multi_segment(segments: list[str], source: str) -> list[SimpleIntentRoute | None]:
    """Route multiple segments, handling continuation patterns like 'open X and Y'."""
    if len(segments) < 2:
        return []

    routes = []
    first_action = None

    for i, segment in enumerate(segments):
        route = route_simple_intent(segment, source=source)
        if route:
            routes.append(route)
            if first_action is None:
                first_action = route.canonical_action.split()[0]
        elif first_action:
            target_match = re.fullmatch(r"[a-zA-Z0-9\s\-]+", segment)
            if target_match:
                target = segment.strip()
                if target:
                    routes.append(_make_route(
                        category=route.canonical_action.split()[0] if route else "open",
                        canonical_action=f"{first_action} {target}",
                        target=target,
                        normalized_text=segment,
                        matched_rule="continuation",
                    ))
        else:
            routes.append(None)
    return routes
