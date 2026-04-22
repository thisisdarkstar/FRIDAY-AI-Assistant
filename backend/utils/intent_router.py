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
    r"search|find|look\s+up|play|pause|resume|quit|exit|create|write|download|copy|paste|"
    r"reload|refresh|show|give)\b"
)
SYSTEM_INFO_TERMS = frozenset({
    "system info", "system stats", "check system", "check stats", "current system stats",
    "check the system", "system information", "show system info", "show system stats",
    "show my system", "system overview", "computer stats", "pc stats",
    "show system information", "system status", "show me system info",
    "tell me about my system", "how is my system", "system health",
    "my system stats", "give me system info", "display system info",
})
TIME_PATTERNS = frozenset({
    "what time is it",
    "what is the time",
    "what is the current time",
    "whats the time",
    "whats the current time",
    "current time",
    "tell me the time",
    "tell me the current time",
    "tell me what time it is",
    "what time is it right now",
    "give me the time",
    "give me the current time",
    "show me the time",
    "time now",
    "time",
    "what is the time right now",
    "whats the time right now",
    "do you know the time",
    "what is the current time right now",
})
DATE_PATTERNS = frozenset({
    "what is the date",
    "what is the current date",
    "whats the date",
    "whats the current date",
    "what day is it",
    "what day is it today",
    "todays date",
    "today date",
    "current date",
    "what is todays date",
    "tell me the date",
    "tell me the current date",
    "tell me what day it is",
    "what date is it today",
    "what date is it",
    "give me todays date",
    "give me the date",
    "show me the date",
    "whats todays date",
    "what day do we have today",
})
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


FRIDAY_SLEEP_PHRASES: frozenset = frozenset({
    "go to sleep", "friday go to sleep", "friday sleep", "sleep friday",
    "go back to sleep", "goodnight", "good night", "friday goodnight",
    "goodnight friday", "sleep now", "go to sleep now", "time to sleep",
    "friday go to sleep now", "go back to sleep friday",
})

_NEGATION_PREFIX = re.compile(
    r"^(?:don'?t|do not|never|stop|cancel|abort|no)\s+", re.IGNORECASE
)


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
    # Strip trailing punctuation that STT engines (Whisper) commonly append.
    # "go to sleep." must match FRIDAY_SLEEP_PHRASES just like "go to sleep".
    normalized = re.sub(r"[.,!?;:]+$", "", normalized)
    normalized = _collapse_whitespace(normalized)
    return normalized


def is_negated_command(text: str) -> bool:
    """Return True if the text opens with a negation — should not be executed."""
    return bool(_NEGATION_PREFIX.match(text.strip()))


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
    if re.fullmatch(r"(?:close|quit|exit)\s+(?:(?:the|this|my)\s+)?(?:current\s+|active\s+)?(?:browser\s+)?tab", text):
        return _make_route(
            category="window",
            canonical_action="window close_browser_tab",
            normalized_text=text,
            matched_rule="close_tab",
        )

    if re.fullmatch(r"(?:open|create|start)\s+(?:a\s+|another\s+)?new\s+(?:browser\s+)?tab", text) or text in {
        "new tab", "open tab", "open new tab", "open a new tab", "open another tab",
        "create another tab", "open a tab", "create a new tab", "add a new tab", "add new tab",
    }:
        return _make_route(
            category="window",
            canonical_action="window open_new_browser_tab",
            normalized_text=text,
            matched_rule="open_new_tab",
        )

    if re.fullmatch(r"(?:reload|refresh)\s+(?:(?:the|this)\s+)?(?:current\s+)?(?:browser\s+)?(?:tab|page)", text) or text in {
        "reload", "refresh", "reload page", "refresh page", "reload tab", "refresh tab",
    }:
        return _make_route(
            category="window",
            canonical_action="window reload_tab",
            normalized_text=text,
            matched_rule="reload_tab",
        )

    if re.fullmatch(r"(?:switch\s+to\s+|go\s+to\s+)?(?:the\s+)?next\s+(?:browser\s+)?tab", text):
        return _make_route(
            category="window",
            canonical_action="window switch_browser_tab next",
            normalized_text=text,
            matched_rule="next_tab",
        )

    if re.fullmatch(r"(?:switch\s+to\s+|go\s+to\s+)?(?:the\s+)?(?:previous|prev)\s+(?:browser\s+)?tab", text):
        return _make_route(
            category="window",
            canonical_action="window switch_browser_tab previous",
            normalized_text=text,
            matched_rule="previous_tab",
        )

    number_match = re.fullmatch(r"(?:go\s+to|switch\s+to|open)\s+(?:the\s+)?tab\s+(?:number\s+)?(?P<number>\d{1,2})", text)
    if number_match:
        number = number_match.group("number")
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

    if re.fullmatch(r"minimi[sz]e(?:\s+(?:(?:the|this|my)\s+)?(?:current\s+)?window)?", text):
        return _make_route(
            category="window",
            canonical_action="window minimize_window",
            normalized_text=text,
            matched_rule="minimize_window",
        )

    if re.fullmatch(r"(?:maximi[sz]e|expand|restore)(?:\s+(?:(?:the|this|my)\s+)?(?:current\s+)?window)?", text):
        return _make_route(
            category="window",
            canonical_action="window maximize_window",
            normalized_text=text,
            matched_rule="maximize_window",
        )

    if re.fullmatch(r"close\s+(?:(?:the|this|my)\s+)?(?:current\s+)?window", text):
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
    
    # Open/show existing screenshot patterns
    if re.fullmatch(r"(?:open|show|display|view)\s+(?:me\s+)?(?:the\s+)?(?:latest|last)\s+screenshot", text):
        return _make_route(
            category="screenshot",
            canonical_action="screenshot open_last_screenshot",
            normalized_text=text,
            matched_rule="open_last_screenshot",
        )

    # Open screenshot (alias for latest)
    if text in {"open screenshot", "open the screenshot", "open screenshot it", "show screenshot", "show the screenshot", "show last screenshot", "view screenshot"}:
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

    if re.fullmatch(r"(?:take|grab|snap|capture)\s+(?:a|the|one)?\s*(?:quick\s+)?screenshot", text) or text in {
        "screenshot", "take screenshot", "take a screenshot", "take the screenshot",
        "capture screen", "screen capture", "capture the screen", "take a screen capture",
        "take the screen capture", "snap a screenshot", "grab a screenshot",
        "snap screenshot", "quick screenshot",
    }:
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


_POLITE_TIME_PREFIX = r"(?:(?:can|could)\s+you\s+)?(?:please\s+)?"
_TIME_FLEX_RE = re.compile(
    r"^(?:"
    r"what\s+time\s+is\s+it(?:\s+(?:right\s+now|now|please))?|"
    r"(?:whats?|what\s+is)\s+(?:the\s+)?(?:current\s+)?time(?:\s+(?:right\s+now|now|please))?|"
    + _POLITE_TIME_PREFIX + r"(?:tell|give|show)\s+me\s+(?:the\s+)?(?:current\s+)?time(?:\s+(?:right\s+now|now|please))?|"
    r"(?:current\s+)?time\s+(?:now|please|right\s+now)"
    r")$",
    re.IGNORECASE,
)
_DATE_FLEX_RE = re.compile(
    r"^(?:"
    r"what(?:s|\s+is)?\s+(?:the\s+)?(?:current\s+)?date(?:\s+today)?|"
    r"what\s+day\s+is\s+it(?:\s+today)?|"
    r"what\s+date\s+is\s+it(?:\s+today)?|"
    + _POLITE_TIME_PREFIX + r"(?:tell|give|show)\s+me\s+(?:the\s+)?(?:current\s+|todays?\s+)?date|"
    + _POLITE_TIME_PREFIX + r"(?:tell|give|show)\s+me\s+what\s+day\s+it\s+is"
    r")$",
    re.IGNORECASE,
)


def _route_system_info_command(text: str) -> SimpleIntentRoute | None:
    if text in TIME_PATTERNS or re.fullmatch(r"(?:current\s+)?time", text) or _TIME_FLEX_RE.match(text):
        return _make_route(
            category="realtime",
            canonical_action="realtime what is the current time",
            normalized_text=text,
            matched_rule="current_time",
        )

    if text in DATE_PATTERNS or _DATE_FLEX_RE.match(text):
        return _make_route(
            category="realtime",
            canonical_action="realtime what is the current date",
            normalized_text=text,
            matched_rule="current_date",
        )

    if text in SYSTEM_INFO_TERMS or re.fullmatch(r"(?:show\s+me\s+|display\s+)?(?:my\s+)?system\s+(?:info(?:rmation)?|stats?|status|overview|health)", text):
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
    if re.fullmatch(r"mute(?:\s+(?:the\s+)?(?:audio|sound|volume|mic(?:rophone)?))?", text):
        return _make_route(category="system", canonical_action="system mute", normalized_text=text, matched_rule="mute")
    if re.fullmatch(r"un(?:mute|silence)(?:\s+(?:the\s+)?(?:audio|sound|volume|mic(?:rophone)?))?", text):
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

    if text in {"louder", "volume up", "increase volume", "turn up volume", "turn up the volume", "make it louder", "be louder"} or re.fullmatch(
        r"(?:increase|raise|turn\s+up)(?:\s+(?:the\s+)?)?volume",
        text,
    ):
        return _make_route(category="system", canonical_action="system increase volume", normalized_text=text, matched_rule="increase_volume")

    if text in {"quieter", "volume down", "decrease volume", "turn down volume", "turn down the volume", "lower the volume", "make it quieter", "be quieter"} or re.fullmatch(
        r"(?:decrease|lower|turn\s+down)(?:\s+(?:the\s+)?)?volume",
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

    if re.fullmatch(r"shut\s+down(?:\s+(?:my\s+)?(?:computer|pc|laptop|machine|the\s+computer|the\s+pc))?", text) or text in {
        "shutdown", "shutdown pc", "shut down pc", "shut down computer", "shutdown the computer",
        "shutdown computer", "shut down", "shutdown my computer", "shutdown my pc", "shutdown my laptop",
    }:
        return _make_route(category="system", canonical_action="system shutdown", normalized_text=text, matched_rule="shutdown")

    if re.fullmatch(r"restart(?:\s+(?:my\s+)?(?:computer|pc|laptop|machine|the\s+computer|the\s+pc))?", text) or \
       re.fullmatch(r"reboot(?:\s+(?:my\s+)?(?:computer|pc|laptop|machine|the\s+computer|the\s+pc))?", text) or text in {
        "restart", "restart pc", "restart computer", "reboot", "restart the computer",
        "restart my computer", "restart my pc", "restart my laptop",
    }:
        return _make_route(category="system", canonical_action="system restart", normalized_text=text, matched_rule="restart")

    if re.fullmatch(r"lock(?:\s+(?:my\s+)?(?:screen|computer|pc|the\s+screen|the\s+computer|the\s+pc))?", text) or text in {
        "lock", "lock screen", "lock the screen", "lock pc", "lock computer",
        "lock the pc", "sleep", "go to sleep", "lock my pc", "lock my screen",
        "lock my computer",
    }:
        return _make_route(category="system", canonical_action="system lock", normalized_text=text, matched_rule="lock")

    if text in {"hibernate", "hibernation", "sleep mode"}:
        return _make_route(category="system", canonical_action="system hibernate", normalized_text=text, matched_rule="hibernate")

    if re.fullmatch(r"(?:turn|power)\s+off(?:\s+(?:my\s+)?(?:computer|pc|laptop|machine|the\s+computer|the\s+pc))?", text) or text in {
        "power off", "poweroff", "turn off", "turn off computer",
        "turn off my computer", "turn off my pc",
    }:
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


def _route_search_command(text: str) -> SimpleIntentRoute | None:
    """Handle search commands - generic and explicit providers."""
    # youtube search X
    yt_match = re.fullmatch(r"(?:youtube\s+)?search\s+(?:on\s+)?youtube\s+(?P<query>.+)", text)
    if yt_match or text.startswith("youtube search ") or text.startswith("search youtube "):
        query = yt_match.group("query") if yt_match else text.replace("youtube search ", "").replace("search youtube ", "").strip()
        return _make_route(
            category="realtime",
            canonical_action=f"youtube search {query}",
            target=query,
            normalized_text=text,
            matched_rule="youtube_search",
        )
    
    # google search X
    if text.startswith("google search ") or text.startswith("search in google "):
        query = text.replace("google search ", "").replace("search in google ", "").strip()
        return _make_route(
            category="realtime",
            canonical_action=f"google search {query}",
            target=query,
            normalized_text=text,
            matched_rule="google_search",
        )
    
    # bing search X
    if text.startswith("bing search ") or text.startswith("search in bing "):
        query = text.replace("bing search ", "").replace("search in bing ", "").strip()
        return _make_route(
            category="realtime",
            canonical_action=f"bing search {query}",
            target=query,
            normalized_text=text,
            matched_rule="bing_search",
        )
    
    # image search X — must come before generic "find/search" to avoid being swallowed
    _IMAGE_WORDS = frozenset({"image", "images", "photo", "photos", "picture", "pictures", "wallpaper", "wallpapers", "pics"})
    if text.startswith("image search ") or text.startswith("search images "):
        query = text.replace("image search ", "").replace("search images ", "").strip()
        if query:
            return _make_route(
                category="realtime",
                canonical_action=f"realtime image search {query}",
                target=query,
                normalized_text=text,
                matched_rule="image_search",
            )
    if (text.startswith("find ") or text.startswith("search ") or text.startswith("search for ")):
        words = set(text.split())
        if words & _IMAGE_WORDS:
            query = text.replace("search for ", "").replace("search ", "").replace("find ", "").strip()
            for word in _IMAGE_WORDS:
                query = re.sub(rf"\b{word}\b", "", query, flags=re.IGNORECASE).strip()
            query = query or text.replace("search for ", "").replace("search ", "").replace("find ", "").strip()
            if query:
                return _make_route(
                    category="realtime",
                    canonical_action=f"realtime image search {query}",
                    target=query,
                    normalized_text=text,
                    matched_rule="image_search",
                )

    # file search X — must come before generic "find/search"
    _FILE_EXTS = frozenset({"pdf", "doc", "docx", "ppt", "pptx", "xls", "xlsx", "csv", "txt", "zip", "json", "xml", "md", "epub", "rtf"})
    if text.startswith("file search "):
        query = text[len("file search "):].strip()
        if query:
            return _make_route(
                category="realtime",
                canonical_action=f"realtime file search {query}",
                target=query,
                normalized_text=text,
                matched_rule="file_search",
            )
    if text.startswith("search for ") or text.startswith("find "):
        words_lower = set(text.lower().split())
        if words_lower & _FILE_EXTS or "file" in words_lower or "document" in words_lower:
            query = text.replace("search for ", "").replace("find ", "").strip()
            if query:
                return _make_route(
                    category="realtime",
                    canonical_action=f"realtime file search {query}",
                    target=query,
                    normalized_text=text,
                    matched_rule="file_search",
                )

    # generic search X (auto smart provider) — fallback after specific kinds
    if text.startswith("search ") or text.startswith("search for ") or text.startswith("find "):
        query = text.replace("search for ", "").replace("search ", "").replace("find ", "").strip()
        if query:
            return _make_route(
                category="realtime",
                canonical_action=f"realtime search {query}",
                target=query,
                normalized_text=text,
                matched_rule="generic_search",
            )
    
    # search result 1/2/3
    result_match = re.fullmatch(r"(?:open\s+)?result\s+(?P<num>[1-5])", text)
    if result_match:
        num = result_match.group("num")
        return _make_route(
            category="realtime",
            canonical_action=f"search result {num}",
            target=num,
            normalized_text=text,
            matched_rule="search_result",
        )
    
    # open result 1/2/3 (alias)
    open_result_match = re.fullmatch(r"open\s+(?:the\s+)?(?P<num>[1-5])(?:st|nd|rd|th)?\s+result", text)
    if open_result_match:
        num = open_result_match.group("num")
        return _make_route(
            category="realtime",
            canonical_action=f"search result {num}",
            target=num,
            normalized_text=text,
            matched_rule="search_result",
        )
    
    # more results
    if text in {"more results", "show more results", "next results", "more"}:
        return _make_route(
            category="realtime",
            canonical_action="search more results",
            normalized_text=text,
            matched_rule="more_results",
        )
    
    # open that / open the file (after download)
    if text in {"open that", "open the file", "open downloaded", "open last download", "open last downloaded"}:
        return _make_route(
            category="realtime",
            canonical_action="open that",
            normalized_text=text,
            matched_rule="open_downloaded",
        )
    
    return None


_ORDINAL_TO_NUM = {
    "first": "1", "1st": "1",
    "second": "2", "2nd": "2",
    "third": "3", "3rd": "3",
    "fourth": "4", "4th": "4",
    "fifth": "5", "5th": "5",
}


def _route_download_command(text: str) -> SimpleIntentRoute | None:
    """Handle download commands deterministically."""
    # "download result 2" / "download 3"
    result_match = re.fullmatch(r"download\s+(?:result\s+)?(?P<num>[1-5])", text)
    if result_match:
        num = result_match.group("num")
        return _make_route(
            category="download",
            canonical_action=f"download result {num}",
            target=num,
            normalized_text=text,
            matched_rule="download_result_num",
        )

    # "download the first result" / "download second result"
    ordinal_match = re.search(
        r"download\s+(?:the\s+)?(?P<ord>first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)\s+result",
        text,
        re.IGNORECASE,
    )
    if ordinal_match:
        num = _ORDINAL_TO_NUM[ordinal_match.group("ord").lower()]
        return _make_route(
            category="download",
            canonical_action=f"download result {num}",
            target=num,
            normalized_text=text,
            matched_rule="download_result_ordinal",
        )

    # "download X" — query-based download
    if text.startswith("download "):
        query = text[len("download "):].strip()
        if query:
            return _make_route(
                category="download",
                canonical_action=f"download query {query}",
                target=query,
                normalized_text=text,
                matched_rule="download_query",
            )

    return None


_READ_FULL_RE = re.compile(
    r"^(?:read|say|speak|tell me)\s+(?:the\s+)?(?:full|whole|entire|complete|rest\s+of\s+(?:the\s+)?|all\s+of\s+(?:the\s+)?)?(?:response|answer|message|text|result|that|it|again)s?$",
    re.IGNORECASE,
)
_READ_FULL_EXACT = frozenset({
    "read full response",
    "read the full response",
    "read everything",
    "read it all",
    "read all",
    "read again",
    "say it again",
    "read it again",
    "speak it again",
    "repeat that",
    "read the whole thing",
    "read that again",
})


def _route_read_full_response(text: str) -> SimpleIntentRoute | None:
    if text in _READ_FULL_EXACT or _READ_FULL_RE.match(text):
        return _make_route(
            category="tts",
            canonical_action="READ_FULL_RESPONSE",
            normalized_text=text,
            matched_rule="read_full_response",
        )
    return None


# ---------------------------------------------------------------------------
# Clipboard router
# ---------------------------------------------------------------------------

_CLIPBOARD_READ_EXACT = frozenset({
    "read clipboard", "read my clipboard", "show clipboard", "show my clipboard",
    "clipboard", "clipboard content", "clipboard contents",
    "what is on my clipboard", "what's on my clipboard", "whats on my clipboard",
    "what is in my clipboard", "what's in my clipboard", "whats in my clipboard",
    "check clipboard", "paste from clipboard", "what did i copy",
    "display clipboard", "get clipboard", "view clipboard",
})
_CLIPBOARD_WRITE_RE = re.compile(
    r"^(?:copy|add|put|save|write)\s+(?P<text>.+?)\s+(?:to|into?)\s+(?:my\s+)?clipboard$",
    re.IGNORECASE,
)
_CLIPBOARD_HISTORY_EXACT = frozenset({
    "clipboard history", "show clipboard history", "my clipboard history",
    "clipboard log", "past clipboard",
})


def _route_clipboard_command(text: str) -> SimpleIntentRoute | None:
    if text in _CLIPBOARD_READ_EXACT:
        return _make_route(
            category="clipboard",
            canonical_action="clipboard read",
            normalized_text=text,
            matched_rule="clipboard_read",
        )
    if text in _CLIPBOARD_HISTORY_EXACT:
        return _make_route(
            category="clipboard",
            canonical_action="clipboard history",
            normalized_text=text,
            matched_rule="clipboard_history",
        )
    m = _CLIPBOARD_WRITE_RE.match(text)
    if m:
        payload = m.group("text").strip()
        return _make_route(
            category="clipboard",
            canonical_action=f"clipboard write {payload}",
            target=payload,
            normalized_text=text,
            matched_rule="clipboard_write",
        )
    return None


# ---------------------------------------------------------------------------
# Automation router  (safe keyboard shortcuts only — no mouse)
# ---------------------------------------------------------------------------

# Maps plain-English phrases to normalized hotkey strings.
# IMPORTANT: exclude phrases already handled by more-specific routers
# (tab router handles "new tab"/"close tab"; system router handles "lock screen";
#  window router handles "close window"). Only keep shortcuts with NO semantic handler.
_SAFE_HOTKEY_MAP: dict[str, str] = {
    # copy / paste / cut / undo / redo / select
    "copy": "ctrl+c",
    "paste": "ctrl+v",
    "cut": "ctrl+x",
    "undo": "ctrl+z",
    "redo": "ctrl+y",
    "select all": "ctrl+a",
    # find / save
    "find": "ctrl+f",
    "save": "ctrl+s",
    # app switching (no semantic handler — alt+tab has no dedicated router)
    "switch app": "alt+tab",
    "switch application": "alt+tab",
    "switch window": "alt+tab",
    "alt tab": "alt+tab",
    # desktop
    "show desktop": "win+d",
    "minimize all": "win+d",
    # task manager
    "task manager": "ctrl+shift+esc",
    "open task manager": "ctrl+shift+esc",
    # screenshot (Windows Snip — distinct from FRIDAY's screenshot command)
    "snip": "win+shift+s",
    "snipping tool": "win+shift+s",
}

# Explicit ctrl/alt/win+key patterns spoken as "press ctrl c" etc.
_HOTKEY_SPOKEN_RE = re.compile(
    r"^press\s+(?P<combo>"
    r"ctrl\s*\+?\s*(?:shift\s*\+?\s*)?[a-z\d]"
    r"|alt\s*\+?\s*(?:f\d{1,2}|tab|[a-z])"
    r"|win(?:dows)?\s*\+?\s*[a-z\d]"
    r"|ctrl\s*\+?\s*shift\s*\+?\s*esc"
    r")$",
    re.IGNORECASE,
)

_HOTKEY_COMBO_VALUES = frozenset(_SAFE_HOTKEY_MAP.values())

# Conversational patterns: each entry matches a loose spoken form and maps to a hotkey.
# Ordered from most-specific to least-specific so earlier entries win.
def _build_hotkey_patterns() -> list[tuple[re.Pattern, str]]:
    # Vocabulary fragments reused across copy/paste/cut patterns
    demo  = r"(?:this|that|it|these|those)"
    art   = r"(?:the|my|all|of)"
    desc  = r"(?:selected?|highlighted?|current|visible|active|entire|whole)"
    noun  = r"(?:text|content|code|selection|files?|items?|data|line|paragraph|document)"
    loc   = r"(?:here|now|back|in|above|below)"

    copy_re = re.compile(
        rf"^(?:copy|ctrl\s*c)(?:\s+(?:"
        rf"all\s+of\s+(?:this|that)|"
        rf"(?:{art}\s+)?{desc}(?:\s+{noun})?|"
        rf"(?:{art}\s+)?{noun}|"
        rf"{demo}(?:\s+{noun})?|"
        rf"everything|all|visible|current|active"
        rf"))?$",
        re.IGNORECASE,
    )

    paste_re = re.compile(
        rf"^paste(?:\s+(?:"
        rf"what\s+(?:i|you)\s+copied?|"
        rf"{demo}(?:\s+{loc})?|"
        rf"(?:{art}\s+)?{noun}(?:\s+{loc})?|"
        rf"{loc}|"
        rf"everything|all|visible|current|active"
        rf"))?$",
        re.IGNORECASE,
    )

    cut_re = re.compile(
        rf"^cut(?:\s+(?:"
        rf"all\s+of\s+(?:this|that)|"
        rf"(?:{art}\s+)?{desc}(?:\s+{noun})?|"
        rf"(?:{art}\s+)?{noun}|"
        rf"{demo}(?:\s+{noun})?|"
        rf"everything|all"
        rf"))?$",
        re.IGNORECASE,
    )

    save_re = re.compile(
        r"^save(?:\s+(?:"
        r"(?:" + art + r"\s+)?(?:changes?|work|progress|document|file)"
        r"|it|this|now"
        r"))?$",
        re.IGNORECASE,
    )

    return [
        # select all — must come before bare "select"
        (re.compile(r"\bselect\s+all\b", re.IGNORECASE), "ctrl+a"),
        # copy — clipboard router (higher priority) already handles "copy X to clipboard"
        (copy_re, "ctrl+c"),
        # paste
        (paste_re, "ctrl+v"),
        # cut
        (cut_re, "ctrl+x"),
        # undo — broad: "undo that", "undo the last action", "undo what you just did"
        (re.compile(r"^undo(?:\s+.{0,60})?$", re.IGNORECASE), "ctrl+z"),
        # redo
        (re.compile(r"^redo(?:\s+.{0,60})?$", re.IGNORECASE), "ctrl+y"),
        # save
        (save_re, "ctrl+s"),
        # find — narrow to avoid stealing "find python docs" search queries
        (re.compile(
            r"^(?:open\s+)?find(?:\s+(?:in\s+(?:here|this|page|doc(?:ument)?)|bar|box|dialog|something|text))?$",
            re.IGNORECASE,
        ), "ctrl+f"),
        # switch app / alt tab
        (re.compile(r"\b(?:alt\s*tab|switch\s+(?:app(?:lication)?s?|window))\b", re.IGNORECASE), "alt+tab"),
        # show desktop
        (re.compile(r"\bshow\s+desktop\b|\bminimize\s+all\b", re.IGNORECASE), "win+d"),
        # task manager
        (re.compile(r"\btask\s+manager\b", re.IGNORECASE), "ctrl+shift+esc"),
        # snip / snipping tool
        (re.compile(r"\b(?:snip(?:ping\s+tool)?)\b", re.IGNORECASE), "win+shift+s"),
    ]


_HOTKEY_CONVERSATIONAL: list[tuple[re.Pattern, str]] = _build_hotkey_patterns()


def _normalise_combo(raw: str) -> str:
    """e.g. 'ctrl  +  c' → 'ctrl+c', 'win l' → 'win+l'"""
    return re.sub(r"\s*\+\s*|\s+", "+", raw.strip().lower())


def _route_automation_command(text: str) -> SimpleIntentRoute | None:
    def _make_hotkey_route(hotkey: str) -> SimpleIntentRoute:
        return _make_route(
            category="automation",
            canonical_action=f"automation hotkey {hotkey}",
            normalized_text=text,
            matched_rule="safe_hotkey",
        )

    # 1. Exact alias map (fastest path)
    hotkey = _SAFE_HOTKEY_MAP.get(text)
    if hotkey:
        return _make_hotkey_route(hotkey)

    # 2. "press ctrl c" / "press alt tab" explicit spoken combos
    m = _HOTKEY_SPOKEN_RE.match(text)
    if m:
        combo = _normalise_combo(m.group("combo"))
        return _make_hotkey_route(combo)

    # 3. Conversational patterns  ("select all the files in here", "undo that", etc.)
    for pattern, hotkey in _HOTKEY_CONVERSATIONAL:
        if pattern.search(text):
            return _make_hotkey_route(hotkey)

    return None


# ---------------------------------------------------------------------------
# Files router  (named safe directories only)
# ---------------------------------------------------------------------------

_NAMED_DIR_MAP: dict[str, str] = {
    "downloads": "downloads",
    "download": "downloads",
    "documents": "documents",
    "document": "documents",
    "desktop": "desktop",
    "pictures": "pictures",
    "picture": "pictures",
    "photos": "pictures",
    "music": "music",
    "videos": "videos",
    "video": "videos",
    "movies": "videos",
}

_FILES_LIST_RE = re.compile(
    r"^(?:list|show|what(?:'s| is| are)?\s+in|display|view)\s+(?:my\s+)?(?:files?\s+in\s+)?(?P<dir>"
    + "|".join(_NAMED_DIR_MAP)
    + r")(?:\s+files?)?$",
    re.IGNORECASE,
)
_FILES_LIST_EXACT = frozenset({
    "list files", "show files", "list my files", "show my files",
    "list downloads", "show downloads", "my downloads",
})


def _route_files_command(text: str) -> SimpleIntentRoute | None:
    if text in _FILES_LIST_EXACT:
        return _make_route(
            category="files",
            canonical_action="files list downloads",
            normalized_text=text,
            matched_rule="files_list_downloads",
        )
    m = _FILES_LIST_RE.match(text)
    if m:
        dir_key = _NAMED_DIR_MAP.get(m.group("dir").lower(), "downloads")
        return _make_route(
            category="files",
            canonical_action=f"files list {dir_key}",
            normalized_text=text,
            matched_rule="files_list_named_dir",
        )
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
        _route_read_full_response,
        _route_clipboard_command,
        _route_automation_command,
        _route_files_command,
        _route_tab_command,
        _route_window_command,
        _route_screenshot_command,
        _route_system_info_command,
        _route_system_command,
        _route_download_command,
        _route_search_command,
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
    if normalized in FRIDAY_SLEEP_PHRASES or normalized in {"you go to sleep", "sleep"}:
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
