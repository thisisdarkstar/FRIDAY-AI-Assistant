"""
Deterministic intent routing for simple commands.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Literal

from backend.utils.voice_normalization import normalize_intent_text as _shared_normalize_intent_text
from backend.utils.voice_phrases import FRIDAY_SLEEP_PHRASES
from backend.core.action_plan import ActionPlan, action_plan_from_canonical


COMMAND_SPLIT_RE = re.compile(
    r"\s*(?:,|\band\s+then\b|\band\s+also\b|\bthen\b|\band\b|\balong\s+with\b|\bas\s+well\s+as\b)\s*",
    re.IGNORECASE,
)
POLITE_COMMAND_PREFIX_RE = re.compile(
    r"^(?:(?:can|could|would|will)\s+(?:you|u)|(?:i\s+need\s+you\s+to|i\s+want\s+you\s+to))\s+"
)
POLITE_COMMAND_VERB_RE = re.compile(
    r"^(?:open|close|launch|start|switch|focus|activate|minimi[sz]e|maximi[sz]e|expand|restore|"
    r"take|capture|set|increase|decrease|raise|lower|mute|unmute|turn|shutdown|restart|lock|sleep|"
    r"search|find|look\s+up|play|pause|resume|quit|exit|create|write|download|copy|paste|delete|remove|"
    r"reload|refresh|show|give)\b"
)
# Matches gerund forms of common command verbs at the start of a segment so that
# constructs like "would you mind opening X" can be accepted after polite-prefix
# stripping and routed identically to their base-verb equivalents.
_LEADING_GERUND_RE = re.compile(
    r"^(?:open|clos|launch|start|quit|exit|terminat|kill|minimiz|minimis|maximiz|maximis|"
    r"switch|focus|search|find|show|creat|writ|download|cop|past|reload|refresh|"
    r"muting|unmuting|turn|tak|captur|set|increas|decreas)(?:ing|ting|ying|ping)\b",
    re.IGNORECASE,
)
SYSTEM_INFO_TERMS = frozenset({
    "system info", "system stats", "check system", "check stats", "current system stats",
    "check the system", "system information", "show system info", "show system stats",
    "show my system", "system overview", "computer stats", "pc stats",
    "show system information", "system status", "show me system info",
    "tell me about my system", "how is my system", "system health",
    "my system stats", "give me system info", "display system info",
    # Additional variants
    "check my pc", "system check", "computer health", "check computer",
    "check pc health", "system performance", "pc performance",
    "system report", "computer report", "show system report",
    "how is my computer doing", "how is my pc doing",
    "get system info", "give me system stats",
    "system details", "computer details",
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
    # Additional variants
    "check the time", "get the time", "give me time",
    "time please", "what time please", "could you tell me the time",
    "do you have the time", "have you got the time",
    "its what time", "its time", "what the time",
    "tell me what time it is now", "what is time now",
    "what time it is",
    "what time is now",
    "what hour is it",
})

DATE_PATTERNS = frozenset({
    "what is the date",
    "what is the current date",
    "whats the date",
    "whats the current date",
    "todays date",
    "today date",
    "current date",
    "what is todays date",
    "tell me the date",
    "tell me the current date",
    "what date is it today",
    "what date is it",
    "give me todays date",
    "give me the date",
    "show me the date",
    "whats todays date",
    "what date is today",
    "what is the date today",
    # Additional variants
    "check the date", "get the date", "give me date",
    "date please", "what date please", "could you tell me the date",
    "do you have the date", "have you got the date",
    "what month are we in", "what month is it",
    "current month", "this month", "what year is it",
})

DAY_PATTERNS = frozenset({
    "what day is it",
    "what day is it today",
    "what day is today",
    "what day do we have today",
    "what day are we on",
    "what day are we",
    "tell me what day it is",
    "tell me the day",
    "what is today",
    "what is today's day",
    "whats today",
    "what day of the week is it",
    "day of the week",
    "current day",
    "what's the day",
    "whats the day",
    "today is what day",
    "what is the day today",
    "which day is today",
    "which day is it",
    "day today",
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
    response_label: str | None = None

    @property
    def action_plan(self) -> ActionPlan:
        """Typed plan view for the canonical action."""
        return action_plan_from_canonical(
            self.canonical_action,
            confidence="high",
            source=f"deterministic:{self.matched_rule}",
            reason=self.category,
        )

# Regex for FRIDAY_SLEEP paraphrases that can't be covered by exact phrases.
# Note: "stop" alone is in the negation prefix set, but "stop listening" is
# specifically a FRIDAY-directed deactivation request, not a command negation.
_FRIDAY_SLEEP_RE = re.compile(
    r"^(?:"
    r"(?:hey\s+)?friday[\s,]+(?:stand\s+by|rest|sleep|be\s+quiet|take\s+a\s+break|go\s+(?:to\s+)?sleep|stop\s+listening|go\s+dormant|go\s+quiet|snooze)"
    r"|go\s+to\s+sleep(?:\s+now)?\s+friday"   # "go to sleep friday", "go to sleep now friday"
    r"|good\s*night\s+friday"                  # "goodnight friday" with space variants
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


def _collapse_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def normalize_intent_text(text: str, source: Literal["voice", "text"] = "voice") -> str:
    normalized = _shared_normalize_intent_text(text, source=source)
    # Collapse contractions so frozenset and regex patterns don't need apostrophe variants
    normalized = re.sub(r"\bwhat's\b", "whats", normalized)
    normalized = re.sub(r"\bwhat're\b", "what are", normalized)
    normalized = re.sub(r"\bwhat've\b", "what have", normalized)
    normalized = re.sub(r"\bthat's\b", "thats", normalized)
    normalized = re.sub(r"\bit's\b", "its", normalized)
    normalized = re.sub(r"\bdon't\b", "dont", normalized)
    normalized = re.sub(r"\bcan't\b", "cant", normalized)
    normalized = re.sub(r"\bi'm\b", "im", normalized)
    # Common STT typos and corruptions
    normalized = re.sub(r"\bserch\b", "search", normalized)
    normalized = re.sub(r"\bscrenshot\b", "screenshot", normalized)
    normalized = re.sub(r"\bscreenshoot\b", "screenshot", normalized)
    normalized = re.sub(r"\bscreenshot\b", "screenshot", normalized)  # idempotent guard
    normalized = re.sub(r"\bselec\b", "select", normalized)
    normalized = re.sub(r"\bbrightnes+\b", "brightness", normalized)
    normalized = re.sub(r"\bvolumme\b", "volume", normalized)
    normalized = re.sub(r"\bshutdwon\b", "shutdown", normalized)
    normalized = re.sub(r"\bshut down\b", "shutdown", normalized)
    normalized = re.sub(r"\bpow+er\s*off\b", "poweroff", normalized)
    normalized = re.sub(r"\brestat\b", "restart", normalized)
    normalized = re.sub(r"\bcalcuator\b", "calculator", normalized)
    normalized = re.sub(r"\bnotepadd?\b", "notepad", normalized)
    normalized = re.sub(r"\bcan u\b", "can you", normalized)
    normalized = re.sub(r"\bi want u\b", "i want you", normalized)
    normalized = re.sub(r"\bi need u\b", "i need you", normalized)
    normalized = re.sub(r"\bturn down d volume\b", "turn down the volume", normalized)
    normalized = re.sub(r"\bpls\b", "please", normalized)
    # Web Speech/STT sometimes hears "tab" as "time" in browser-tab commands.
    # Keep this context-bound so ordinary phrases like "next time" stay conversational.
    normalized = re.sub(
        r"\b((?:go|switch)\s+to\s+(?:the\s+)?(?:previous|prev|next))\s+time\b",
        r"\1 tab",
        normalized,
        flags=re.IGNORECASE,
    )
    # Web Speech can hear "files here" as "file share" in paste/copy/select flows.
    normalized = re.sub(
        r"\b((?:paste|copy|cut|select)\b.*\b)files?\s+share\b",
        r"\1files here",
        normalized,
        flags=re.IGNORECASE,
    )
    # Remove filler words that STT inserts mid-command
    normalized = re.sub(r"\s+\buh+\b\s+", " ", normalized)
    normalized = re.sub(r"\s+\bum+\b\s+", " ", normalized)
    normalized = re.sub(r"\s+\blike\b\s+", " ", normalized)
    # Remove partial wake-word fragments at start (e.g. "frid open chrome")
    normalized = re.sub(r"^(?:frid(?:a(?:y?)?)?|fride)\s+", "", normalized)
    normalized = re.sub(r"^(?:hey\s+)?friday[\s,]+", "", normalized)
    normalized = re.sub(r"\bun\s+mute\b", "unmute", normalized)
    normalized = re.sub(r"\bun\s+silence\b", "unsilence", normalized)
    # Strip leading discourse markers / interjections that precede a real command
    normalized = re.sub(
        r"^(?:ok(?:ay)?\s+(?:so\s+)?|alright\s+(?:so\s+)?|right\s+so\s+|"
        r"yeah\s+(?:so\s+)?|well\s+(?:then\s+)?|hey\s+(?!friday\b))",
        "", normalized, flags=re.IGNORECASE,
    )
    normalized = re.sub(r"^(?:please\s+)+", "", normalized)
    # Strip "go ahead (and)" used as a filler before the real action verb
    normalized = re.sub(r"\bgo\s+ahead\s+(?:and\s+)?", "", normalized, flags=re.IGNORECASE)
    # Normalize phrasal-verb particles so they don't leak into app names
    normalized = re.sub(r"\bopen\s+up\b", "open", normalized, flags=re.IGNORECASE)
    normalized = re.sub(r"\bclose\s+down\b", "close", normalized, flags=re.IGNORECASE)
    normalized = re.sub(r"\bstart\s+up\b", "start", normalized, flags=re.IGNORECASE)
    # Polite-prefix strip: "can/could/would/will you …" → bare command
    stripped = POLITE_COMMAND_PREFIX_RE.sub("", normalized, count=1)
    if stripped != normalized:
        # Drop "please" or "mind" that may immediately follow the polite subject,
        # e.g. "could you please open" / "would you mind opening"
        stripped = re.sub(r"^(?:please|mind)\s+", "", stripped, flags=re.IGNORECASE)
        # Drop "go ahead (and)" that may follow, e.g. "can you go ahead and open"
        stripped = re.sub(r"^go\s+ahead\s+(?:and\s+)?", "", stripped, flags=re.IGNORECASE)
        if POLITE_COMMAND_VERB_RE.match(stripped) or _LEADING_GERUND_RE.match(stripped):
            normalized = stripped
    normalized = re.sub(r"(?:\s+please)+$", "", normalized)
    # Strip trailing punctuation that STT engines (Whisper) commonly append.
    # "go to sleep." must match FRIDAY_SLEEP_PHRASES just like "go to sleep".
    normalized = re.sub(r"[.,!?;:]+$", "", normalized)
    normalized = _collapse_whitespace(normalized)
    return normalized


def is_negated_command(text: str) -> bool:
    """Return True if the text opens with a negation - should not be executed."""
    return bool(_NEGATION_PREFIX.match(text.strip()))


def _make_route(
    *,
    category: str,
    canonical_action: str,
    normalized_text: str,
    matched_rule: str,
    target: str | None = None,
    response_label: str | None = None,
) -> SimpleIntentRoute:
    return SimpleIntentRoute(
        category=category,
        canonical_action=canonical_action,
        target=target,
        normalized_text=normalized_text,
        matched_rule=matched_rule,
        response_label=response_label,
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
        "open a browser tab",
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

    if re.fullmatch(
        r"(?:go\s+)?back|browser\s+back|back\s+(?:page|tab)|go\s+back\s+(?:a\s+page|one\s+page|page)|(?:previous|last)\s+page",
        text,
    ):
        return _make_route(
            category="window",
            canonical_action="window browser_back",
            normalized_text=text,
            matched_rule="browser_back",
        )

    if re.fullmatch(
        r"(?:go\s+)?forward|browser\s+forward|forward\s+(?:page|tab)|go\s+forward\s+(?:a\s+page|one\s+page|page)|go\s+to\s+next\s+page",
        text,
    ):
        return _make_route(
            category="window",
            canonical_action="window browser_forward",
            normalized_text=text,
            matched_rule="browser_forward",
        )

    if (
        text in {
            "address bar", "url bar", "omnibox", "focus address bar",
            "open address bar", "select address bar", "go to address bar",
            "focus url bar", "open url bar", "select url bar", "go to url bar",
        }
        or re.fullmatch(
            r"(?:focus|open|select|go\s+to|show)\s+(?:(?:the|this|current)\s+)?(?:address|url)\s+bar",
            text,
        )
    ):
        return _make_route(
            category="window",
            canonical_action="window focus_address_bar",
            normalized_text=text,
            matched_rule="focus_address_bar",
        )

    if (
        text in {
            "copy current url", "copy page url", "copy page link",
            "copy this link", "copy this url", "copy address",
            "copy current address", "copy browser url",
        }
        or re.fullmatch(
            r"copy\s+(?:(?:the|this|current|active)\s+)?(?:page\s+)?(?:url|link|address)",
            text,
        )
    ):
        return _make_route(
            category="window",
            canonical_action="window copy_current_url",
            normalized_text=text,
            matched_rule="copy_current_url",
        )

    find_patterns = (
        r"(?:find|search)\s+(?:on|in)\s+(?:(?:this|the|current)\s+)?(?:page|tab)(?:\s+for)?\s+(?P<query>.+)",
        r"(?:find|search)\s+(?:(?:this|the|current)\s+)?(?:page|tab)\s+(?:for\s+)?(?P<query>.+)",
        r"(?:find|search)\s+(?:for\s+)?(?P<query>.+?)\s+(?:on|in)\s+(?:(?:this|the|current)\s+)?(?:page|tab)",
    )
    for pattern in find_patterns:
        match = re.fullmatch(pattern, text)
        if not match:
            continue
        query = _collapse_whitespace(match.group("query"))
        query = re.sub(r"^(?:for|the\s+text|text)\s+", "", query, flags=re.IGNORECASE)
        query = _collapse_whitespace(query)
        if query:
            return _make_route(
                category="window",
                canonical_action=f"window browser_find_text {query}",
                target=query,
                normalized_text=text,
                matched_rule="browser_find_text",
            )

    if re.fullmatch(r"(?:zoom\s+in|increase\s+zoom|make\s+(?:the\s+)?page\s+bigger)", text):
        return _make_route(
            category="window",
            canonical_action="window browser_zoom in",
            normalized_text=text,
            matched_rule="browser_zoom_in",
        )

    if re.fullmatch(r"(?:zoom\s+out|decrease\s+zoom|make\s+(?:the\s+)?page\s+smaller)", text):
        return _make_route(
            category="window",
            canonical_action="window browser_zoom out",
            normalized_text=text,
            matched_rule="browser_zoom_out",
        )

    if re.fullmatch(r"(?:reset\s+(?:page\s+)?zoom|zoom\s+reset|default\s+zoom)", text):
        return _make_route(
            category="window",
            canonical_action="window browser_zoom reset",
            normalized_text=text,
            matched_rule="browser_zoom_reset",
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

    number_match = re.fullmatch(r"(?:go\s+to|switch\s+to|open)\s+(?:the\s+)?(?:browser\s+)?tab\s+(?:number\s+)?(?P<number>\d{1,2})", text)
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
    if (
        text in {
            "active window",
            "current window",
            "focused window",
            "active app",
            "current app",
            "focused app",
            "active application",
            "current application",
            "focused application",
        }
        or re.fullmatch(
            r"(?:what|which)\s+(?:window|app|application)\s+(?:am\s+i\s+(?:on|in|using)|is\s+(?:active|focused|current))",
            text,
        )
        or re.fullmatch(
            r"(?:what|which)\s+is\s+(?:the\s+)?(?:active|focused|current)\s+(?:window|app|application)",
            text,
        )
        or re.fullmatch(
            r"(?:show|tell\s+me)\s+(?:the\s+)?(?:active|focused|current)\s+(?:window|app|application)",
            text,
        )
    ):
        return _make_route(
            category="window",
            canonical_action="window get_active_window",
            normalized_text=text,
            matched_rule="get_active_window",
        )

    if re.fullmatch(r"(?:switch(?:\s+to)?|change)\s+(?:to\s+)?next app", text) or text in {"switch app", "next app"}:
        canonical_action = "window switch_to_app alt+tab" if text == "switch app" else "window switch_to_app"
        return _make_route(
            category="window",
            canonical_action=canonical_action,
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

    bring_target = _extract_target(text, r"bring\s+(?P<target>.+?)\s+to\s+(?:the\s+)?front")
    if bring_target and bring_target not in IGNORED_TARGETS:
        return _make_route(
            category="window",
            canonical_action=f"window activate_app_by_name {bring_target}",
            target=bring_target,
            normalized_text=text,
            matched_rule="bring_to_front",
        )
    
    # Generic window activation
    if text in {"switch to next window", "next window", "switch window"}:
        return _make_route(category="window", canonical_action="window switch_to_app", normalized_text=text, matched_rule="switch_to_app")
    if text in {"switch to previous window", "previous window"}:
        return _make_route(category="window", canonical_action="window switch_to_previous_app", normalized_text=text, matched_rule="switch_to_previous_app")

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
                canonical_action=f"capability_query {text}",
                normalized_text=text,
                matched_rule="capabilities",
            )
    
    return None


def _route_browser_dom_command(text: str) -> SimpleIntentRoute | None:
    """Route DOM/CDP browser commands that require a real browser session."""
    # "what page am I on", "what site is this"
    if text in {
        "what page am i on",
        "what page is this",
        "what site am i on",
        "what site is this",
        "what url is this",
        "what is the current url",
        "current page",
        "current url",
        "current tab url",
    }:
        return _make_route(
            category="browser",
            canonical_action="browser_get_page_info",
            normalized_text=text,
            matched_rule="browser_get_page_info",
        )

    # "check browser connection", "is browser connected"
    if text in {
        "check browser connection",
        "is browser connected",
        "browser status",
        "browser connection",
    }:
        return _make_route(
            category="browser",
            canonical_action="browser_connect_check",
            normalized_text=text,
            matched_rule="browser_connect_check",
        )

    # "go to <url>", "navigate to <url>", "open <url>" (url-looking target)
    _nav_match = re.fullmatch(
        r"(?:go\s+to|navigate\s+to|open\s+url)\s+(?P<url>\S+)",
        text,
    )
    if _nav_match:
        url = _nav_match.group("url")
        return _make_route(
            category="browser",
            canonical_action=f"browser_navigate {url}",
            target=url,
            normalized_text=text,
            matched_rule="browser_navigate",
        )

    # "click the <text> button/link/…" using DOM
    _click_match = re.fullmatch(
        r"(?:dom\s+)?click\s+(?:the\s+)?(?P<text>.+?)\s+(?:button|link|element|option|tab|item)",
        text,
    )
    if _click_match:
        elem_text = _click_match.group("text").strip()
        return _make_route(
            category="browser",
            canonical_action=f"browser_click_selector {elem_text}",
            target=elem_text,
            normalized_text=text,
            matched_rule="browser_click_selector",
        )

    # "fill in <label> with <value>", "type <value> in <label>"
    _fill_match = re.fullmatch(
        r"(?:fill\s+(?:in\s+)?|type\s+in\s+)(?:the\s+)?(?P<label>.+?)\s+(?:with|field)\s+(?P<value>.+)",
        text,
    )
    if _fill_match:
        label = _fill_match.group("label").strip()
        value = _fill_match.group("value").strip()
        return _make_route(
            category="browser",
            canonical_action=f"browser_fill_field {label} field={value}",
            target=label,
            normalized_text=text,
            matched_rule="browser_fill_field",
        )

    # "read the page", "read page content", "get page text"
    if text in {
        "read the page",
        "read page",
        "read page content",
        "get page text",
        "get page content",
        "read this page",
        "what does the page say",
    }:
        return _make_route(
            category="browser",
            canonical_action="browser_get_page_text",
            normalized_text=text,
            matched_rule="browser_get_page_text",
        )

    return None


def _route_screenshot_command(text: str) -> SimpleIntentRoute | None:
    if (
        text in {
            "describe screen",
            "describe my screen",
            "describe the screen",
            "describe this screen",
            "read screen",
            "read the screen",
            "read my screen",
            "summarize screen",
            "summarize the screen",
            "what is on my screen",
            "whats on my screen",
            "what is on the screen",
            "whats on the screen",
            "what can you see on my screen",
        }
        or re.fullmatch(r"(?:describe|read|summarize)\s+(?:what(?:s|\s+is)\s+on\s+)?(?:my\s+|the\s+|this\s+)?screen", text)
        or re.fullmatch(r"what(?:s|\s+is)\s+(?:currently\s+)?on\s+(?:my\s+|the\s+)?screen", text)
    ):
        return _make_route(
            category="screenshot",
            canonical_action="screenshot describe_screen",
            normalized_text=text,
            matched_rule="describe_screen",
        )

    # Vision-powered description phrases
    _vision_describe_phrases = {
        "what do you see",
        "what can you see",
        "what do you see on my screen",
        "what do i have open",
        "describe what you see",
        "describe what you can see",
        "look at my screen",
        "analyse my screen",
        "analyze my screen",
    }
    if text in _vision_describe_phrases or re.fullmatch(
        r"(?:use\s+vision\s+to\s+)?describe\s+(?:what(?:s|\s+is)\s+on\s+)?(?:my\s+|the\s+|this\s+)?screen\s+(?:in\s+detail|with\s+vision|using\s+(?:ai|vision))",
        text,
    ):
        return _make_route(
            category="screenshot",
            canonical_action="screenshot describe_screen_with_vision",
            normalized_text=text,
            matched_rule="describe_screen_with_vision",
        )

    # Vision-powered element finding: "find the save button", "locate the close icon"
    _vision_find_match = re.fullmatch(
        r"(?:find|locate|where\s+is)\s+(?:the\s+)?(?P<element>.+?)"
        r"\s+(?:button|icon|link|field|input|box|menu|checkbox|option|tab|item|element)",
        text,
    )
    if _vision_find_match:
        element = _vision_find_match.group("element").strip()
        full_element = text  # pass full phrase so vision LLM has full context
        return _make_route(
            category="screenshot",
            canonical_action=f"find_element_with_vision {full_element}",
            target=element,
            normalized_text=text,
            matched_rule="find_element_with_vision",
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
            matched_rule="open_last_screenshot",
        )

    screenshot_index_match = re.fullmatch(
        r"(?:open|show|display|view)\s+(?:me\s+)?(?:the\s+)?(?:(?P<ord>first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)\s+)?screenshot(?:\s+(?:number\s+)?(?P<num>[1-9]\d*))?",
        text,
        re.IGNORECASE,
    )
    if screenshot_index_match and (screenshot_index_match.group("ord") or screenshot_index_match.group("num")):
        index = screenshot_index_match.group("num") or _ORDINAL_TO_NUM[screenshot_index_match.group("ord").lower()]
        return _make_route(
            category="screenshot",
            canonical_action=f"screenshot open_screenshot_index {index}",
            target=index,
            normalized_text=text,
            matched_rule="open_screenshot_index",
        )

    # Open screenshot (alias for latest)
    if text in {"open screenshot", "open the screenshot", "open screenshot it", "show screenshot", "show the screenshot", "show last screenshot", "view screenshot"}:
        return _make_route(
            category="screenshot",
            canonical_action="screenshot open_latest_screenshot",
            normalized_text=text,
            matched_rule="open_last_screenshot",
        )
    
    # Close screenshot viewer
    if re.fullmatch(r"close\s+(?:the\s+)?(?:viewer|screenshot(?:\s+(?:viewer|window|app))?)", text) or text in {"close screenshot", "close the screenshot"}:
        return _make_route(
            category="screenshot",
            canonical_action="screenshot close_viewer",
            normalized_text=text,
            matched_rule="close_viewer",
        )

    if re.fullmatch(r"(?:take|grab|snap|capture|get|take\s+a)\s+(?:a|the|my|one)?\s*(?:quick\s+)?(?:screenshot|screen\s+capture|screen\s+shot|capture\s+of\s+screen)", text) or \
       re.fullmatch(r"capture\s+(?:the\s+|my\s+)?screen", text) or \
       text in {"screenshot", "take screenshot", "take a screenshot", "take the screenshot", "capture screen", "screen capture"}:
        return _make_route(
            category="screenshot",
            canonical_action="screenshot take_screenshot",
            normalized_text=text,
            matched_rule="take_screenshot",
        )

    if re.fullmatch(r"(?:delete|remove|clear)(?:\s+(?:the\s+|my\s+)?(?:last|latest|recent))?\s+screenshot", text) or \
       text in {"delete screenshot", "delete the screenshot"}:
        return _make_route(
            category="screenshot",
            canonical_action="screenshot delete_screenshot",
            normalized_text=text,
            matched_rule="delete_screenshot",
        )

    screenshot_delete_index_match = re.fullmatch(
        r"(?:delete|remove|clear)\s+(?:the\s+)?(?:(?P<ord>first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)\s+)?screenshot(?:\s+(?:number\s+)?(?P<num>[1-9]\d*))?",
        text,
        re.IGNORECASE,
    )
    if screenshot_delete_index_match and (
        screenshot_delete_index_match.group("ord") or screenshot_delete_index_match.group("num")
    ):
        index = screenshot_delete_index_match.group("num") or _ORDINAL_TO_NUM[screenshot_delete_index_match.group("ord").lower()]
        return _make_route(
            category="screenshot",
            canonical_action=f"screenshot delete_screenshot_index {index}",
            target=index,
            normalized_text=text,
            matched_rule="delete_screenshot_index",
        )

    if re.fullmatch(r"(?:delete|remove|clear)\s+(?:all\s+)?screenshots", text) or \
       text in {"delete all screenshots", "clear screenshots", "delete all screenshot"}:
        return _make_route(
            category="screenshot",
            canonical_action="screenshot delete_all_screenshots",
            normalized_text=text,
            matched_rule="delete_all_screenshots",
        )

    if re.fullmatch(r"(?:list|show|display|view)\s+(?:my\s+|all\s+)?screenshots", text) or \
       text in {"list screenshots", "show screenshots", "show all screenshots", "list all screenshots"}:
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
    r"(?:current\s+)?time\s+(?:now|please|right\s+now)|"
    r"what\s+(?:is\s+the\s+)?(?:current\s+)?hour(?:\s+(?:now|right\s+now))?|"
    r"what\s+hour\s+is\s+it(?:\s+(?:now|right\s+now))?|"
    r"(?:do\s+you\s+know\s+)?(?:the\s+)?(?:exact\s+)?time\s+(?:please|now|right\s+now)|"
    r"how\s+late\s+is\s+it"
    r")$",
    re.IGNORECASE,
)
_DATE_FLEX_RE = re.compile(
    r"^(?:"
    r"what(?:s|\s+is)?\s+(?:the\s+)?(?:current\s+)?date(?:\s+today)?|"
    r"what\s+date\s+is\s+it(?:\s+today)?|"
    + _POLITE_TIME_PREFIX + r"(?:tell|give|show)\s+me\s+(?:the\s+)?(?:current\s+|todays?\s+)?date|"
    r"(?:whats?|what\s+is)\s+today'?s\s+date|"
    r"what\s+(?:month|year)\s+(?:is\s+it|are\s+we\s+in)(?:\s+today)?|"
    r"(?:is\s+)?today\s+the\s+\d{1,2}(?:st|nd|rd|th)?"
    r")$",
    re.IGNORECASE,
)
_DAY_FLEX_RE = re.compile(
    r"^(?:"
    r"what\s+day\s+is\s+it(?:\s+today)?|"
    r"what\s+day\s+is\s+today|"
    r"which\s+day\s+(?:is\s+it|is\s+today)|"
    + _POLITE_TIME_PREFIX + r"(?:tell|give|show)\s+me\s+(?:the\s+)?(?:current\s+)?day|"
    + _POLITE_TIME_PREFIX + r"(?:tell|give|show)\s+me\s+what\s+day\s+it\s+is|"
    r"(?:whats?|what\s+is)\s+today|"
    r"what\s+is\s+today'?s\s+day|"
    r"what\s+day\s+(?:of\s+the\s+week\s+)?(?:is\s+it|are\s+we\s+on)(?:\s+today)?|"
    r"(?:whats?|what\s+is)\s+(?:the\s+)?day\s+(?:of\s+the\s+week\s+)?(?:today|now)?|"
    r"(?:is\s+)?today\s+what\s+day"
    r")$",
    re.IGNORECASE,
)


_WEATHER_RE = re.compile(
    r"^(?:(?:(?:whats|what(?:'s|\s+is))\s+(?:the\s+)?|how(?:'s|\s+is)\s+(?:the\s+)?|get\s+(?:the\s+)?|show\s+(?:me\s+)?(?:the\s+)?|check\s+(?:the\s+)?|current\s+)?)"
    r"(?:weather|forecast|temperature|temp|humidity|rain|raining|snow|snowing|wind|sunny|cloudy)"
    r"(?:\s+(?:in|at|for|of)\s+(?P<city>[a-z][a-z\s\-]+?))?(?:\s+(?:today|now|right now|currently|tomorrow))?$",
    re.IGNORECASE,
)
_WEATHER_QUESTION_RE = re.compile(
    r"^(?:will\s+it|is\s+it|does\s+it)\s+(?:rain(?:ing)?|snow(?:ing)?|(?:be\s+)?(?:hot|cold|warm|sunny|cloudy|windy))"
    r"(?:\s+(?:today|tomorrow|this\s+week))?(?:\s+in\s+(?P<city>[a-z][a-z\s\-]+?))?$",
    re.IGNORECASE,
)


def _route_weather_command(text: str) -> SimpleIntentRoute | None:
    m = _WEATHER_RE.match(text) or _WEATHER_QUESTION_RE.match(text)
    if not m:
        return None
    city = (m.group("city") or "").strip()
    canonical = f"weather {city}" if city else "weather"
    return _make_route(
        category="weather",
        canonical_action=canonical,
        target=city or None,
        normalized_text=text,
        matched_rule="weather",
    )


def _route_system_info_command(text: str) -> SimpleIntentRoute | None:
    if text in TIME_PATTERNS or re.fullmatch(r"(?:current\s+)?time", text) or _TIME_FLEX_RE.match(text):
        return _make_route(
            category="system",
            canonical_action="system get_time",
            normalized_text=text,
            matched_rule="current_time",
        )

    if text in DATE_PATTERNS or _DATE_FLEX_RE.match(text):
        return _make_route(
            category="system",
            canonical_action="system get_date",
            normalized_text=text,
            matched_rule="current_date",
        )

    if text in DAY_PATTERNS or _DAY_FLEX_RE.match(text):
        return _make_route(
            category="system",
            canonical_action="system get_day",
            normalized_text=text,
            matched_rule="current_day",
        )

    _SYSINFO_HEALTH_RE = re.compile(
        r"(?:hows?|how\s+is)\s+(?:my\s+)?(?:pc|laptop|computer|system|machine)|"
        r"check\s+(?:my\s+)?(?:pc|laptop|computer|system|machine)(?:\s+health)?|"
        r"(?:show\s+me\s+|display\s+)?(?:my\s+)?system\s+(?:info(?:rmation)?|stats?|status|overview|health)",
        re.IGNORECASE,
    )
    if text in SYSTEM_INFO_TERMS or _SYSINFO_HEALTH_RE.search(text):
        return _make_route(
            category="system",
            canonical_action="system system_info summary",
            normalized_text=text,
            matched_rule="system_info_summary",
            target="summary",
        )

    if re.search(r"\bbattery\b", text):
        return _make_route(
            category="system",
            canonical_action="system system_info battery",
            normalized_text=text,
            matched_rule="system_info_battery",
            target="battery",
        )

    if re.search(r"\bcpu\b|\bprocessor\b", text):
        return _make_route(
            category="system",
            canonical_action="system system_info cpu",
            normalized_text=text,
            matched_rule="system_info_cpu",
            target="cpu",
        )

    if re.search(r"\b(?:ram|memory)\b", text):
        return _make_route(
            category="system",
            canonical_action="system system_info memory",
            normalized_text=text,
            matched_rule="system_info_memory",
            target="memory",
        )

    if re.search(r"\b(?:disk|storage|drive|hard\s+drive|ssd|space)\b", text):
        return _make_route(
            category="system",
            canonical_action="system system_info disk",
            normalized_text=text,
            matched_rule="system_info_disk",
            target="disk",
        )

    return None


def _route_system_command(text: str) -> SimpleIntentRoute | None:
    # File Explorer commands
    if re.fullmatch(r"(?:open\s+)?(?:file\s+)?explorer|open\s+(?:the\s+|my\s+)?files?|file\s+manager", text, re.IGNORECASE) or \
       text in {"explorer", "file explorer", "open file explorer", "open explorer", "open files", "open files explorer", 
              "open my files", "open the files", "open file manager", "open the file manager", "file manager", "files"}:
        return _make_route(category="apps", canonical_action="open_app explorer", normalized_text=text, matched_rule="open_explorer")

    if re.fullmatch(r"(?:mute|silence)(?:\s+(?:the\s+|my\s+|this\s+)?(?:audio|sound|volume|mic(?:rophone)?|it|everything))?", text):
        return _make_route(category="system", canonical_action="system mute_audio", normalized_text=text, matched_rule="mute")
    if re.fullmatch(r"un(?:mute|silence)(?:\s+(?:the\s+|my\s+|this\s+)?(?:audio|sound|volume|mic(?:rophone)?))?", text):
        return _make_route(category="system", canonical_action="system unmute_audio", normalized_text=text, matched_rule="unmute")

    volume_match = re.fullmatch(r"(?:set\s+)?(?:the\s+|my\s+|this\s+)?volume(?:\s+to)?\s+(?P<level>\d{1,3})(?:\s*(?:%|percent))?", text)
    if volume_match:
        level = str(max(0, min(100, int(volume_match.group("level")))))
        return _make_route(
            category="system",
            canonical_action=f"system adjust_volume {level}",
            normalized_text=text,
            matched_rule="set_volume",
            target=level,
        )

    brightness_match = re.fullmatch(r"(?:set\s+)?(?:the\s+|my\s+|this\s+)?brightness(?:\s+to)?\s+(?P<level>\d{1,3})(?:\s*(?:%|percent))?", text)
    if brightness_match:
        level = str(max(0, min(100, int(brightness_match.group("level")))))
        return _make_route(
            category="system",
            canonical_action=f"system adjust_brightness {level}",
            normalized_text=text,
            matched_rule="set_brightness",
            target=level,
        )

    if text in {"louder", "volume up", "increase volume", "turn up volume", "turn up the volume", "make it louder", "be louder", 
                "volume louder", "turn it up", "make louder", "louder please", "up volume"} or re.fullmatch(
        r"(?:increase|raise|turn\s+up)(?:\s+(?:the\s+|my\s+)?)?volume",
        text,
    ):
        return _make_route(category="system", canonical_action="system increase_volume", normalized_text=text, matched_rule="increase_volume")

    if text in {"quieter", "volume down", "decrease volume", "turn down volume", "turn down the volume", "lower the volume", "make it quieter", "be quieter",
                "down volume", "quieter please", "lower volume", "turn it down"} or re.fullmatch(
        r"(?:decrease|lower|turn\s+down)(?:\s+(?:the\s+|my\s+)?)?volume",
        text,
    ):
        return _make_route(category="system", canonical_action="system decrease_volume", normalized_text=text, matched_rule="decrease_volume")

    if text in {"brightness up", "increase brightness", "brighter", "raise brightness", "make it brighter", "make the screen brighter", "screen brighter",
                "turn brightness up", "up brightness", "brightness brighter", "turn it brighter", "brighter please",
                "increase screen brightness", "make screen brighter"} or re.fullmatch(
        r"(?:increase|raise|brighten|make|turn\s+up)(?:\s+(?:the\s+|my\s+|this\s+)?)?(?:screen\s+)?brighter", text) or re.fullmatch(
        r"(?:increase|raise|brighten)(?:\s+(?:the\s+|my\s+|this\s+)?)?brightness",
        text,
    ):
        return _make_route(category="system", canonical_action="system increase_brightness", normalized_text=text, matched_rule="increase_brightness")

    if text in {"brightness down", "decrease brightness", "lower brightness", "dim the screen", "make it darker", "darker", "dim screen", "down brightness",
                "turn brightness down", "turn it darker", "dimmer please", "darker please", "lower screen brightness",
                "decrease screen brightness", "make screen darker"} or re.fullmatch(
        r"(?:decrease|lower|dim|make)(?:\s+(?:the\s+|my\s+|this\s+)?)?(?:screen\s+)?(?:darker|dimmer)", text) or re.fullmatch(
        r"(?:decrease|lower|dim)(?:\s+(?:the\s+|my\s+|this\s+)?)?brightness",
        text,
    ):
        return _make_route(category="system", canonical_action="system decrease_brightness", normalized_text=text, matched_rule="decrease_brightness")

    if re.fullmatch(r"(?:shut\s*down|turn\s+off|power\s*off)(?:\s+(?:my\s+|the\s+|this\s+)?(?:computer|pc|laptop|machine|system))?", text) or \
       text in {"shutdown", "shutdown pc", "poweroff"}:
        return _make_route(category="system", canonical_action="system shutdown_pc", normalized_text=text, matched_rule="shutdown")

    if re.fullmatch(r"restart(?:\s+(?:my\s+|the\s+)?(?:computer|pc|laptop|machine|system))?", text) or \
       re.fullmatch(r"reboot(?:\s+(?:my\s+|the\s+)?(?:computer|pc|laptop|machine|system))?", text) or \
       text in {"restart", "restart pc", "reboot"}:
        return _make_route(category="system", canonical_action="system restart_pc", normalized_text=text, matched_rule="restart")

    if re.fullmatch(r"lock(?:\s+(?:my\s+|the\s+)?(?:screen|computer|pc|laptop|machine|system))?", text) or \
       text in {"lock", "lock screen", "lock pc"}:
        return _make_route(category="system", canonical_action="system lock_pc", normalized_text=text, matched_rule="lock")

    # PC sleep - distinct from hibernate and from FRIDAY sleep (handled earlier)
    if re.fullmatch(
        r"(?:put\s+)?(?:(?:my\s+|the\s+)?(?:computer|pc|laptop|machine|system)\s+)?(?:to\s+)?sleep(?:\s+(?:now|mode))?",
        text,
    ) or text in {"sleep mode", "pc sleep", "computer sleep", "sleep the pc", "sleep the computer"}:
        return _make_route(category="system", canonical_action="system sleep_pc", normalized_text=text, matched_rule="sleep_pc")

    if re.fullmatch(r"hibernate(?:\s+now)?", text) or \
       re.fullmatch(r"hibernation(?:\s+mode)?", text) or \
       text in {"hibernate", "hibernation"}:
        return _make_route(category="system", canonical_action="system hibernate_pc", normalized_text=text, matched_rule="hibernate")

    volume_max_match = re.fullmatch(r"(?:set\s+)?(?:the\s+|my\s+|this\s+)?volume\s+to\s+(?:maximum|max|full)(?:\s*percent)?", text)
    if volume_max_match:
        return _make_route(category="system", canonical_action="system adjust_volume 100", normalized_text=text, matched_rule="set_volume_max")
    volume_min_match = re.fullmatch(r"(?:set\s+)?(?:the\s+|my\s+|this\s+)?volume\s+to\s+(?:minimum|min|zero|nothing)(?:\s*percent)?", text)
    if volume_min_match:
        return _make_route(category="system", canonical_action="system adjust_volume 0", normalized_text=text, matched_rule="set_volume_min")

    brightness_max_match = re.fullmatch(r"(?:set\s+)?(?:the\s+|my\s+|this\s+)?brightness\s+to\s+(?:maximum|max|full)(?:\s*percent)?", text)
    if brightness_max_match:
        return _make_route(category="system", canonical_action="system adjust_brightness 100", normalized_text=text, matched_rule="set_brightness_max")
    brightness_min_match = re.fullmatch(r"(?:set\s+)?(?:the\s+|my\s+|this\s+)?brightness\s+to\s+(?:minimum|min|zero|lowest)(?:\s*percent)?", text)
    if brightness_min_match:
        return _make_route(category="system", canonical_action="system adjust_brightness 0", normalized_text=text, matched_rule="set_brightness_min")

    if text in {"maximum volume", "full volume", "max volume", "volume maximum", "volume full", "volume max"} or re.fullmatch(
        r"(?:the\s+|my\s+|this\s+)?volume\s+(?:at\s+|is\s+)?(?:max(?:imum)?|full)", text
    ):
        return _make_route(category="system", canonical_action="system adjust_volume 100", normalized_text=text, matched_rule="volume_max")
    if text in {"minimum volume", "min volume", "volume minimum", "volume min", "volume zero"} or re.fullmatch(
        r"(?:the\s+|my\s+|this\s+)?volume\s+(?:at\s+|is\s+)?(?:min(?:imum)?|zero|lowest)", text
    ):
        return _make_route(category="system", canonical_action="system adjust_volume 0", normalized_text=text, matched_rule="volume_min")

    if text in {"maximum brightness", "full brightness", "max brightness", "brightness maximum", "brightness full", "brightness max"} or re.fullmatch(
        r"(?:the\s+|my\s+|this\s+)?brightness\s+(?:at\s+|is\s+)?(?:max(?:imum)?|full)", text
    ):
        return _make_route(category="system", canonical_action="system adjust_brightness 100", normalized_text=text, matched_rule="brightness_max")
    if text in {"minimum brightness", "min brightness", "brightness minimum", "brightness min", "brightness zero"} or re.fullmatch(
        r"(?:the\s+|my\s+|this\s+)?brightness\s+(?:at\s+|is\s+)?(?:min(?:imum)?|zero|lowest)", text
    ):
        return _make_route(category="system", canonical_action="system adjust_brightness 0", normalized_text=text, matched_rule="brightness_min")
    
    # FRIDAY sleep now handled at top level in route_simple_intents
    
    return None


def _route_search_command(text: str) -> SimpleIntentRoute | None:
    """Handle search commands - generic and explicit providers."""
    if re.fullmatch(r"find\s+(?:it\s+in\s+your\s+heart|your\s+inner\s+peace|myself)", text):
        return None

    # Robust provider detection (e.g., "search on google for spaceX")
    provider_match = re.search(r"\b(?P<provider>google|bing|youtube|image|file)\b", text)
    if provider_match and ("search" in text or "find" in text or "look up" in text):
        p = provider_match.group("provider")
        # Extract the part AFTER "search/find" and AFTER the provider name
        # Simplified: just extract everything and strip noise
        query = text
        for word in ["search", "find", "look up", "on", "in", "the", "for", p]:
            query = re.sub(rf"\b{word}\b", "", query, flags=re.IGNORECASE).strip()
        
        if query:
            if p == "youtube":
                return _make_route(category="search", canonical_action=f"search youtube_search {query}", target=query, normalized_text=text, matched_rule="youtube_search")
            if p == "google":
                return _make_route(category="search", canonical_action=f"search search {query}", target=query, normalized_text=text, matched_rule="google_search")
            if p == "bing":
                return _make_route(category="search", canonical_action=f"search bing_search {query}", target=query, normalized_text=text, matched_rule="bing_search")
            if p == "image":
                return _make_route(category="search", canonical_action=f"search image_search {query}", target=query, normalized_text=text, matched_rule="image_search")
            if p == "file":
                return _make_route(category="search", canonical_action=f"search file_search {query}", target=query, normalized_text=text, matched_rule="file_search")

    # Generic search patterns
    query_match = re.match(r"(?:search|find|look\s+up|search\s+for|find\s+me)(?:\s+(?:on|in|the))*\s+(?P<query>.+)", text)
    if query_match:
        query = query_match.group("query").strip()
        query = re.sub(r"^(?:for|the|in|on)\s+", "", query)
        
        # Check for image/file keywords in generic search
        _IMAGE_WORDS = frozenset({"image", "images", "photo", "photos", "picture", "pictures", "wallpaper", "wallpapers", "pics"})
        _FILE_EXTS = frozenset({"pdf", "doc", "docx", "ppt", "pptx", "xls", "xlsx", "csv", "txt", "zip", "json", "xml", "md", "epub", "rtf"})
        
        words = set(query.lower().split())
        query_lower = query.lower()
        explicit_image_request = (
            re.search(r"\b(?:images?|photos?|pictures?|wallpapers?)\s+of\b", query_lower)
            or query_lower.startswith(("image ", "images ", "photo ", "photos ", "picture ", "pictures ", "wallpaper ", "wallpapers"))
            or query_lower in {"wallpaper", "wallpapers"}
        )
        if words & _IMAGE_WORDS and explicit_image_request:
            for word in _IMAGE_WORDS:
                query = re.sub(rf"\b{word}\b", "", query, flags=re.IGNORECASE).strip()
            query = re.sub(r"^(?:of|for|the)\s+", "", query, flags=re.IGNORECASE).strip()
            return _make_route(category="search", canonical_action=f"search image_search {query}", target=query, normalized_text=text, matched_rule="image_search")
        
        if words & _FILE_EXTS:
            return _make_route(category="search", canonical_action=f"search file_search {query}", target=query, normalized_text=text, matched_rule="file_search")

        return _make_route(category="search", canonical_action=f"search search {query}", target=query, normalized_text=text, matched_rule="generic_search")

    return None


def _route_search_result_command(text: str) -> SimpleIntentRoute | None:
    """Handle result selection after search."""
    # Try ordinal phrasings first to avoid hitting open_app
    ordinal_match = re.fullmatch(
        r"(?:open|view|show|display|select)(?:\s+(?:me\s+)?(?:the\s+))?(?P<num>first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)(?:\s+result)?",
        text,
        re.IGNORECASE,
    )
    if ordinal_match:
        num_str = ordinal_match.group("num").lower()
        num = _ORDINAL_TO_NUM.get(num_str, num_str)
        return _make_route(
            category="search",
            canonical_action=f"search open_search_result {num}",
            target=num,
            normalized_text=text,
            matched_rule="search_result_ordinal",
        )

    result_match = re.fullmatch(r"(?:open\s+)?result\s+(?P<num>[1-5])", text)
    if result_match:
        num = result_match.group("num")
        return _make_route(
            category="search",
            canonical_action=f"search open_search_result {num}",
            target=num,
            normalized_text=text,
            matched_rule="search_result",
        )
    
    # open result 1/2/3 (alias)
    open_result_match = re.fullmatch(r"open\s+(?:the\s+)?(?P<num>[1-5])(?:st|nd|rd|th)?\s+result", text)
    if open_result_match:
        num = open_result_match.group("num")
        return _make_route(
            category="search",
            canonical_action=f"search open_search_result {num}",
            target=num,
            normalized_text=text,
            matched_rule="search_result",
        )
    
    if text in {"show more results", "more results", "next page", "see more"}:
        return _make_route(
            category="search",
            canonical_action="search more_results",
            normalized_text=text,
            matched_rule="more_results",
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
    if text in {"download more ram"}:
        return None

    # "download result 2" / "download 3"
    result_match = re.fullmatch(r"download\s+(?:result\s+)?(?P<num>[1-5])", text)
    if result_match:
        num = result_match.group("num")
        return _make_route(
            category="download",
            canonical_action=f"download download_from_cache {num}",
            target=num,
            normalized_text=text,
            matched_rule="download_result_num",
        )

    # "download the first result" / "download second result" / "download the second one"
    ordinal_match = re.search(
        r"download\s+(?:the\s+)?(?P<ord>first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)(?:\s+(?:result|one))?",
        text,
        re.IGNORECASE,
    )
    if ordinal_match:
        num = _ORDINAL_TO_NUM[ordinal_match.group("ord").lower()]
        return _make_route(
            category="download",
            canonical_action=f"download download_from_cache {num}",
            target=num,
            normalized_text=text,
            matched_rule="download_result_ordinal",
        )

    # "download X" - query-based download
    if text.startswith("download "):
        query = text[len("download "):].strip()
        if query:
            return _make_route(
                category="download",
                canonical_action=f"download download_from_query {query}",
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
# Memory recall router
# ---------------------------------------------------------------------------

_MEMORY_RECALL_EXACT = frozenset({
    "what did we talk about",
    "what did we discuss",
    "what have we talked about",
    "recall our conversation",
    "do you remember",
    "do you remember what i asked",
    "do you remember what i asked you",
    "do you remember what i said",
    "do you recall what i asked",
    "do you recall what i said",
    "remember what i asked",
    "remember what i said",
    "recall our last conversation",
    "what was i asking earlier",
    "what was i asking about",
    "what were we talking about",
    "show me our conversation",
    "show conversation history",
    "conversation history",
    "what did i say",
    "what did i ask",
    "remind me what we talked about",
})
_MEMORY_RECALL_RE = re.compile(
    r"^(?:what|remind\s+me)\s+(?:did\s+we|have\s+we|were\s+we)\s+"
    r"(?:talk|talked|talking|discuss|discussed|discussing)\s+about"
    r"(?:\s+(?:earlier|before|last\s+time|recently|just\s+now))?$",
    re.IGNORECASE,
)
_MEMORY_SEARCH_RE = re.compile(
    r"^(?:what\s+did\s+(?:we|i)\s+(?:say|talk|discuss|ask)\s+about\s+|"
    r"find\s+(?:our\s+)?conversation\s+about\s+|"
    r"recall\s+(?:our\s+)?conversation\s+about\s+)"
    r"(?P<topic>.+)$",
    re.IGNORECASE,
)
_MEMORY_DO_YOU_REMEMBER_RE = re.compile(
    r"^do\s+(?:you\s+)?(?:remember|recall)\b",
    re.IGNORECASE,
)


def _route_memory_recall_command(text: str) -> SimpleIntentRoute | None:
    m = _MEMORY_SEARCH_RE.match(text)
    if m:
        topic = m.group("topic").strip()
        return _make_route(
            category="memory",
            canonical_action=f"memory search {topic}",
            target=topic,
            normalized_text=text,
            matched_rule="memory_search",
        )
    if text in _MEMORY_RECALL_EXACT or _MEMORY_RECALL_RE.match(text) or _MEMORY_DO_YOU_REMEMBER_RE.match(text):
        return _make_route(
            category="memory",
            canonical_action="memory recent",
            normalized_text=text,
            matched_rule="memory_recent",
        )
    return None


# ---------------------------------------------------------------------------
# Clipboard router
# ---------------------------------------------------------------------------

_CLIPBOARD_READ_EXACT = frozenset({
    "read clipboard", "read my clipboard", "show clipboard", "show my clipboard",
    "show me my clipboard", "read the clipboard",
    "clipboard", "clipboard content", "clipboard contents",
    "what is on my clipboard", "what's on my clipboard", "whats on my clipboard",
    "what is in my clipboard", "what's in my clipboard", "whats in my clipboard",
    "check clipboard", "paste from clipboard", "what did i copy",
    "display clipboard", "get clipboard", "view clipboard",
    # Additional variants
    "check my clipboard", "view my clipboard", "show me clipboard",
    "what do i have in clipboard", "whats in the clipboard",
    "access clipboard", "retrieve clipboard", "grab clipboard",
    "open clipboard", "open my clipboard",
})
_CLIPBOARD_WRITE_RE = re.compile(
    r"^(?:copy|add|put|save|write)\s+(?P<text>.+?)\s+(?:to|into?)\s+(?:my\s+|the\s+)?clipboard$",
    re.IGNORECASE,
)
_CLIPBOARD_WRITE_COLON_RE = re.compile(
    r"^(?:copy|add|put|save|write)\s+(?:this\s+text|text|that|this)\s+(?:to|into?)\s+(?:my\s+|the\s+)?clipboard:\s*(?P<text>.+)$",
    re.IGNORECASE,
)
_CLIPBOARD_WRITE_FILES_RE = re.compile(
    r"^(?:copy|copy files|copy the files|copy these files|copy all files|copy files here|copy to clipboard)(?:\s+(?:to|into?)\s+(?:my\s+|the\s+)?clipboard)?$",
    re.IGNORECASE,
)
_CLIPBOARD_PASTE_HERE_RE = re.compile(
    r"^(?:paste|paste here|paste it here|paste files here|paste the files here|paste content here|paste into here|paste this|paste that)$",
    re.IGNORECASE,
)
_CLIPBOARD_HISTORY_EXACT = frozenset({
    "clipboard history", "show clipboard history", "my clipboard history",
    "show my clipboard history", "clipboard log", "past clipboard",
    # Additional variants
    "clipboard log", "clipboard items", "clipboard entries",
    "view clipboard history", "show clipboard log",
    "past clipboard items", "clipboard history list",
})
_CLIPBOARD_SUMMARIZE_EXACT = frozenset({
    "summarize clipboard", "summarise clipboard", "summarize my clipboard",
    "summarise my clipboard", "tldr clipboard", "tl;dr clipboard",
    "clipboard summary", "summarize what i copied", "summarize what's on my clipboard",
    "summarize the clipboard", "sum up clipboard",
})
_CLIPBOARD_SEARCH_EXACT = frozenset({
    "search clipboard", "search what i copied", "look up clipboard",
    "google clipboard", "search my clipboard", "search this clipboard content",
    "search for this", "search for it", "look this up",
})
_CLIPBOARD_TRANSLATE_RE = re.compile(
    r"^translate\s+(?:my\s+)?clipboard(?:\s+(?:to|into)\s+(?P<lang>\w+))?$",
    re.IGNORECASE,
)


def _route_clipboard_command(text: str) -> SimpleIntentRoute | None:
    if text in _CLIPBOARD_SUMMARIZE_EXACT:
        return _make_route(
            category="clipboard",
            canonical_action="clipboard summarize",
            normalized_text=text,
            matched_rule="clipboard_summarize",
        )
    if text in _CLIPBOARD_SEARCH_EXACT:
        return _make_route(
            category="clipboard",
            canonical_action="clipboard search",
            normalized_text=text,
            matched_rule="clipboard_search",
        )
    m = _CLIPBOARD_TRANSLATE_RE.match(text)
    if m:
        lang = (m.group("lang") or "English").capitalize()
        return _make_route(
            category="clipboard",
            canonical_action=f"clipboard translate to {lang}",
            normalized_text=text,
            matched_rule="clipboard_translate",
        )
    if text in _CLIPBOARD_READ_EXACT:
        return _make_route(
            category="clipboard",
            canonical_action="clipboard read_clipboard",
            normalized_text=text,
            matched_rule="clipboard_read",
        )
    if text in _CLIPBOARD_HISTORY_EXACT:
        return _make_route(
            category="clipboard",
            canonical_action="clipboard clipboard_history",
            normalized_text=text,
            matched_rule="clipboard_history",
        )
    # Handle "copy files" / "copy the files"
    if _CLIPBOARD_WRITE_FILES_RE.match(text):
        return _make_route(
            category="clipboard",
            canonical_action="clipboard copy_files",
            normalized_text=text,
            matched_rule="copy_files",
        )
    # Handle "paste here" / "paste here"
    if _CLIPBOARD_PASTE_HERE_RE.match(text):
        return _make_route(
            category="clipboard",
            canonical_action="clipboard paste_files",
            normalized_text=text,
            matched_rule="paste_files",
        )
    m = _CLIPBOARD_WRITE_COLON_RE.match(text)
    if not m:
        m = _CLIPBOARD_WRITE_RE.match(text)
    if m:
        payload = m.group("text").strip()
        return _make_route(
            category="clipboard",
            canonical_action=f"clipboard write_clipboard {payload}",
            target=payload,
            normalized_text=text,
            matched_rule="clipboard_write",
        )
    return None


# ---------------------------------------------------------------------------
# Automation router  (safe keyboard shortcuts only - no mouse)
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
    # app/editor workflows
    "command palette": "ctrl+shift+p",
    "open command palette": "ctrl+shift+p",
    "show command palette": "ctrl+shift+p",
    "quick open": "ctrl+p",
    "go to file": "ctrl+p",
    "open quick file": "ctrl+p",
    "open integrated terminal": "ctrl+`",
    "show integrated terminal": "ctrl+`",
    "hide integrated terminal": "ctrl+`",
    "toggle integrated terminal": "ctrl+`",
    "toggle terminal panel": "ctrl+`",
    "toggle sidebar": "ctrl+b",
    "show sidebar": "ctrl+b",
    "hide sidebar": "ctrl+b",
    "format document": "shift+alt+f",
    "format file": "shift+alt+f",
    "format code": "shift+alt+f",
    # media playback toggle; most players use Space for play/pause
    "play": "space",
    "pause": "space",
    "resume": "space",
    "unpause": "space",
    "space": "space",
    "spacebar": "space",
    "space key": "space",
    "press spacebar": "space",
    "press space key": "space",
    "backspace": "backspace",
    "backspace key": "backspace",
    "press backspace": "backspace",
    "press backspace key": "backspace",
    "hit backspace": "backspace",
    "tab key": "tab",
    "press tab": "tab",
    "press tab key": "tab",
    "hit tab": "tab",
    "hit tab key": "tab",
    "shift tab": "shift+tab",
    "press shift tab": "shift+tab",
    "press shift+tab": "shift+tab",
    "escape": "esc",
    "escape key": "esc",
    "esc": "esc",
    "esc key": "esc",
    "press escape": "esc",
    "press escape key": "esc",
    "press esc": "esc",
    "hit escape": "esc",
    "hit esc": "esc",
    "delete key": "delete",
    "del key": "delete",
    "press delete": "delete",
    "press delete key": "delete",
    "press del": "delete",
    "hit delete": "delete",
    "enter": "enter",
    "enter key": "enter",
    "press enter": "enter",
    "press enter key": "enter",
    "hit enter": "enter",
    "hit enter key": "enter",
    "return key": "enter",
    "press return": "enter",
    "press return key": "enter",
    "hit return": "enter",
    "up arrow": "up",
    "arrow up": "up",
    "up key": "up",
    "press up": "up",
    "press up arrow": "up",
    "press arrow up": "up",
    "down arrow": "down",
    "arrow down": "down",
    "down key": "down",
    "press down": "down",
    "press down arrow": "down",
    "press arrow down": "down",
    "left arrow": "left",
    "arrow left": "left",
    "left key": "left",
    "press left": "left",
    "press left arrow": "left",
    "press arrow left": "left",
    "right arrow": "right",
    "arrow right": "right",
    "right key": "right",
    "press right": "right",
    "press right arrow": "right",
    "press arrow right": "right",
    "home key": "home",
    "press home": "home",
    "press home key": "home",
    "end key": "end",
    "press end": "end",
    "press end key": "end",
    "page up": "pageup",
    "pageup": "pageup",
    "pg up": "pageup",
    "pgup": "pageup",
    "page up key": "pageup",
    "press page up": "pageup",
    "press pageup": "pageup",
    "press pg up": "pageup",
    "press pgup": "pageup",
    "page down": "pagedown",
    "pagedown": "pagedown",
    "pg down": "pagedown",
    "pgdown": "pagedown",
    "page down key": "pagedown",
    "press page down": "pagedown",
    "press pagedown": "pagedown",
    "press pg down": "pagedown",
    "press pgdown": "pagedown",
    "play pause": "space",
    "play or pause": "space",
    "toggle play pause": "space",
    "toggle playback": "space",
    "pause playback": "space",
    "resume playback": "space",
    # app switching (no semantic handler - alt+tab has no dedicated router)
    "switch application": "alt+tab",
    "switch window": "alt+tab",
    "alt tab": "alt+tab",
    # desktop
    "show desktop": "win+d",
    "minimize all": "win+d",
    # task manager
    "task manager": "ctrl+shift+esc",
    "open task manager": "ctrl+shift+esc",
    # screenshot (Windows Snip - distinct from FRIDAY's screenshot command)
    "snip": "win+shift+s",
    "snipping tool": "win+shift+s",
}

# Explicit ctrl/alt/win+key patterns spoken as "press ctrl c" etc.
_HOTKEY_SPOKEN_RE = re.compile(
    r"^press\s+(?P<combo>"
    r"ctrl\s*\+?\s*(?:shift\s*\+?\s*)?[a-z\d]"
    r"|alt\s*\+?\s*(?:f\d{1,2}|tab|[a-z])"
    r"|shift\s*\+?\s*alt\s*\+?\s*[a-z\d]"
    r"|win(?:dows)?\s*\+?\s*[a-z\d]"
    r"|ctrl\s*\+?\s*shift\s*\+?\s*esc"
    r"|shift\s*\+?\s*tab"
    r"|space|backspace|tab|enter|return|esc(?:ape)?|delete|del|home|end"
    r"|page\s*up|page\s*down|pg\s*up|pg\s*down|pageup|pagedown|pgup|pgdown"
    r"|(?:arrow\s+)?(?:up|down|left|right)(?:\s+arrow)?"
    r")$",
    re.IGNORECASE,
)

_ALLOWED_SPOKEN_HOTKEY_COMBOS = frozenset({
    "ctrl+c", "ctrl+v", "ctrl+x", "ctrl+z", "ctrl+y", "ctrl+a",
    "ctrl+f", "ctrl+s", "ctrl+n", "ctrl+t", "ctrl+w", "ctrl+p", "ctrl+b", "ctrl+`",
    "ctrl+shift+t", "ctrl+shift+esc", "ctrl+shift+p", "shift+alt+f", "shift+tab",
    "alt+tab", "win+l", "win+d", "win+shift+s",
    "space", "enter", "backspace", "tab", "esc", "delete",
    "up", "down", "left", "right", "home", "end", "pageup", "pagedown",
})
_HOTKEY_COMBO_VALUES = frozenset(_SAFE_HOTKEY_MAP.values()) | _ALLOWED_SPOKEN_HOTKEY_COMBOS

# Conversational patterns: each entry matches a loose spoken form and maps to a hotkey.
# Ordered from most-specific to least-specific so earlier entries win.
def _build_hotkey_patterns() -> list[tuple[re.Pattern, str]]:
    # Vocabulary fragments reused across copy/paste/cut/delete patterns
    demo  = r"(?:this|that|it|them|these|those)"
    art   = r"(?:the|my|all|of)"
    desc  = r"(?:selected?|highlighted?|current|visible|active|entire|whole)"
    noun  = r"(?:text|content|code|selection|files?|items?|data|line|paragraph|document)"
    loc   = r"(?:in\s+here|inside\s+here|into\s+here|over\s+here|here|there|now|back|in|above|below)"
    place = r"(?:\s+(?:in|inside|from|on)\s+(?:here|there|this|that|this\s+folder|current\s+folder|this\s+window|this\s+page))?"

    copy_re = re.compile(
        rf"^(?:copy|ctrl\s*c)(?:\s+(?:"
        rf"all\s+of\s+(?:this|that)|"
        rf"all\s+(?:the\s+)?{noun}(?:\s+{loc})?|"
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
        rf"all\s+(?:the\s+)?{noun}(?:\s+{loc})?|"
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
        rf"all\s+(?:the\s+)?{noun}(?:\s+{loc})?|"
        rf"(?:{art}\s+)?{desc}(?:\s+{noun})?|"
        rf"(?:{art}\s+)?{noun}|"
        rf"{demo}(?:\s+{noun})?|"
        rf"everything|all"
        rf"))?$",
        re.IGNORECASE,
    )

    delete_re = re.compile(
        rf"^(?:delete|remove)(?:\s+(?:"
        rf"(?:{art}\s+)?(?:selected?|highlighted?|current)\s+{noun}(?:\s+{loc})?|"
        rf"{demo}(?:\s+{noun})?|"
        rf"selection|selected\s+items?|selected\s+files?|highlighted\s+items?|highlighted\s+files?"
        rf"))$",
        re.IGNORECASE,
    )

    select_re = re.compile(
        rf"^select\s+(?:"
        rf"all\s+of\s+(?:this|that)|"
        rf"all(?:\s+(?:the\s+)?)?{noun}{place}|"
        rf"(?:{art}\s+)?{desc}(?:\s+{noun})?{place}|"
        rf"(?:{art}\s+)?{noun}{place}|"
        rf"{demo}(?:\s+{noun})?{place}|"
        rf"everything|all|visible|current|active"
        rf")$",
        re.IGNORECASE,
    )

    save_re = re.compile(
        r"^save(?:\s+(?:"
        r"(?:" + art + r"\s+)?(?:changes?|work|progress|document|file)"
        r"|it|this|now"
        r"))?$",
        re.IGNORECASE,
    )

    media_toggle_re = re.compile(
        r"^(?:"
        r"(?:toggle\s+)?(?:play\s*/?\s*pause|play\s+pause|play\s+or\s+pause|playback)|"
        r"(?:play|pause|resume|unpause)(?:\s+(?:the\s+)?(?:video|audio|music|media|playback|friday))?"
        r")$",
        re.IGNORECASE,
    )

    return [
        # select all - must come before bare "select"
        (re.compile(r"\bselect\s+all\b", re.IGNORECASE), "ctrl+a"),
        # select a visible/current group before a following copy/cut/paste action
        (select_re, "ctrl+a"),
        # copy - clipboard router (higher priority) already handles "copy X to clipboard"
        (copy_re, "ctrl+c"),
        # paste
        (paste_re, "ctrl+v"),
        # cut
        (cut_re, "ctrl+x"),
        # delete selected/current UI items, usually Explorer files
        (delete_re, "delete"),
        # undo - broad: "undo that", "undo the last action", "undo what you just did"
        (re.compile(r"^undo(?:\s+.{0,60})?$", re.IGNORECASE), "ctrl+z"),
        # redo
        (re.compile(r"^redo(?:\s+.{0,60})?$", re.IGNORECASE), "ctrl+y"),
        # save
        (save_re, "ctrl+s"),
        # media play/pause toggle
        (media_toggle_re, "space"),
        # find - narrow to avoid stealing "find python docs" search queries
        (re.compile(
            r"^(?:open\s+)?find(?:\s+(?:in\s+(?:here|this|page|doc(?:ument)?)|bar|box|dialog|something|text))?$",
            re.IGNORECASE,
        ), "ctrl+f"),
        # switch app / alt tab
        (re.compile(r"\b(?:alt\s*tab|switch\s+(?:app(?:lication)?s|windows?))\b", re.IGNORECASE), "alt+tab"),
        # show desktop
        (re.compile(r"\bshow\s+desktop\b|\bminimize\s+all\b", re.IGNORECASE), "win+d"),
        # task manager
        (re.compile(r"\btask\s+manager\b", re.IGNORECASE), "ctrl+shift+esc"),
        # snip / snipping tool
        (re.compile(r"\b(?:snip(?:ping\s+tool)?)\b", re.IGNORECASE), "win+shift+s"),
    ]


_HOTKEY_CONVERSATIONAL: list[tuple[re.Pattern, str]] = _build_hotkey_patterns()

# ---------------------------------------------------------------------------
# GUI input patterns (type, click, scroll, find-and-click)
# ---------------------------------------------------------------------------
_GUI_TYPE_RE = re.compile(
    r"^(?:please\s+)?type\s+(?:out\s+|in\s+|the\s+(?:text\s+|phrase\s+|word\s+|words\s+)?)?(?P<text>.+)$",
    re.IGNORECASE,
)

# Content-type nouns that signal the user wants generated text, not literal typing.
_GENERATE_CONTENT_WORDS = frozenset({
    "email", "emails", "message", "messages", "paragraph", "paragraphs",
    "letter", "letters", "memo", "memos", "note", "notes", "essay", "essays",
    "summary", "summaries", "report", "reports", "article", "articles",
    "story", "stories", "draft", "response", "reply", "introduction",
    "conclusion", "description", "explanation", "overview", "post", "caption",
    "tweet", "bio", "speech", "proposal", "announcement", "poem", "verse",
    "review", "cover", "document", "text", "content", "application",
    "applications", "notice", "notices", "invitation", "invitations",
    "resignation", "complaint", "apology", "request",
})

# Prepositions / connectors after which a topic follows
_GENERATE_TOPIC_PREPS = frozenset({
    "about", "regarding", "on", "for", "explaining", "describing", "concerning",
    "to",
})


def _is_type_generate_request(text: str) -> bool:
    """Return True when 'type <text>' means 'generate and type', not 'type literally'."""
    t = text.lower().strip()
    tokens = t.split()
    if not tokens:
        return False
    if tokens[0] == "me" and len(tokens) > 1:
        tokens = tokens[1:]

    # "about something" - always generative
    if tokens[0] == "about":
        return True

    first = tokens[0]

    # Article + content word: "a/an email", "a short report", "a professional apology message"
    if first in ("a", "an", "the") and len(tokens) > 1:
        if any(tok in _GENERATE_CONTENT_WORDS for tok in tokens[1:5]):
            return True

    # Bare content word: "email to John", "message about X"
    if first in _GENERATE_CONTENT_WORDS:
        return True

    # Any content word paired with a topic preposition anywhere in the text
    # "quick email about ...", "friendly message regarding ..."
    for i, tok in enumerate(tokens):
        if tok in _GENERATE_CONTENT_WORDS:
            # Check if a preposition follows anywhere after it
            if any(p in tokens[i:] for p in _GENERATE_TOPIC_PREPS):
                return True

    # "the history of", "an overview of", "the story of" etc.
    bigrams = [f"{tokens[i]} {tokens[i+1]}" for i in range(len(tokens) - 1)]
    if any(bg in {"history of", "overview of", "story of", "summary of",
                  "explanation of", "description of", "details of"} for bg in bigrams):
        return True

    return False


_CODE_GENERATION_HINT_RE = re.compile(
    r"\b(?:code|script|program|function|class|module|package|library|api|"
    r"website|(?:web|desktop|mobile)\s+(?:app|application)|react|node(?:\.js)?|flask|django)\b|"
    r"\b(?:python|javascript|js|typescript|ts|java|c\+\+|c#|html|css|powershell|batch|bash|shell|sql)\s+"
    r"(?:code|script|program|function|class|module|app|application|tool|api)\b|"
    r"\b(?:code|script|program|function|class|module|app|application|tool|api)\s+"
    r"(?:in|using|with)\s+(?:python|javascript|js|typescript|ts|java|c\+\+|c#|html|css|powershell|batch|bash|shell|sql)\b",
    re.IGNORECASE,
)
_CODE_PASTE_HINT_RE = re.compile(
    r"\b(?:code|script|program|function|class|module|package|library|api|"
    r"react|node(?:\.js)?|flask|django|"
    r"(?:web|desktop|mobile)\s+(?:app|application)|website)\b",
    re.IGNORECASE,
)
_CODE_LANGUAGE_START_RE = re.compile(
    r"^(?:a\s+|an\s+|the\s+)?"
    r"(?:python|javascript|js|typescript|ts|java|c\+\+|c#|html|css|powershell|batch|bash|shell|sql|"
    r"assembly|asm|golang|go|rust|kotlin|swift|ruby|php|lua|matlab|vba|dart|scala)\b",
    re.IGNORECASE,
)
_PROSE_APPLICATION_RE = re.compile(
    r"\b(?:job|leave|college|school|university|formal|sick|medical|resignation|loan|bank|admission)\s+application\b|"
    r"\bapplication\s+(?:for|to)\s+(?:a\s+|an\s+|the\s+)?"
    r"(?:job|leave|college|school|university|admission|loan|bank|manager|principal|teacher)\b",
    re.IGNORECASE,
)
_DESTINATION_PHRASE = (
    r"here|"
    r"in\s+(?:this|the)\s+(?:window|field|box|document|page|app|application|editor|notepad|word|gmail|email|file)|"
    r"into\s+(?:this|the)\s+(?:window|field|box|document|page|app|application|editor|notepad|word|gmail|email|file)|"
    r"on\s+(?:this|the)\s+(?:window|page|screen|document|app|application|file)"
)
_CODE_AND_TYPE_RE = re.compile(
    r"^(?:please\s+)?(?:write|type|paste|insert|put|generate|create)\s+(?:me\s+)?"
    r"(?P<prompt>.+?)\s+(?:(?:and|then)\s+)*(?:type|paste|insert|put|write)\s+"
    r"(?:(?:it|that|this|the\s+(?:code|script|program|function))\s+)?"
    r"(?P<destination>" + _DESTINATION_PHRASE + r")$",
    re.IGNORECASE,
)
_CODE_PASTE_RE = re.compile(
    r"^(?:please\s+)?(?:write|type|paste|insert|put|generate|create)\s+(?:me\s+)?"
    r"(?P<before>.+?)\s+(?P<destination>" + _DESTINATION_PHRASE + r")"
    r"(?:\s+(?P<after>.+))?$",
    re.IGNORECASE,
)
_WRITE_AND_TYPE_RE = re.compile(
    r"^(?:please\s+)?(?:write|compose|draft|prepare|generate)\s+(?:me\s+)?(?P<prompt>.+?)\s+"
    r"(?:(?:and|then)\s+)*(?:type|paste|insert|put|write)\s+"
    r"(?:(?:it|that|this|the\s+(?:draft|text|content|email|application))\s+)?"
    r"(?P<destination>here|in\s+(?:this|the)\s+(?:window|field|box|document|page|app|application|editor|notepad|word|gmail|email)|"
    r"into\s+(?:this|the)\s+(?:window|field|box|document|page|app|application|editor|notepad|word|gmail|email)|"
    r"on\s+(?:this|the)\s+(?:window|page|screen|document|app|application))$",
    re.IGNORECASE,
)
_WRITE_HERE_RE = re.compile(
    r"^(?:please\s+)?(?:write|compose|draft|prepare|generate)\s+(?:me\s+)?(?P<prompt>.+?)\s+"
    r"(?P<destination>here|in\s+(?:this|the)\s+(?:window|field|box|document|page|app|application|editor|notepad|word|gmail|email)|"
    r"into\s+(?:this|the)\s+(?:window|field|box|document|page|app|application|editor|notepad|word|gmail|email)|"
    r"on\s+(?:this|the)\s+(?:window|page|screen|document|app|application))$",
    re.IGNORECASE,
)
_WRITE_DEST_MIDDLE_RE = re.compile(
    r"^(?:please\s+)?(?:write|compose|draft|prepare|generate)\s+(?:me\s+)?"
    r"(?P<before>.+?)\s+(?P<destination>" + _DESTINATION_PHRASE + r")"
    r"(?:\s+(?P<after>.+))?$",
    re.IGNORECASE,
)
_CONTENT_WRITE_RE = re.compile(
    r"^(?:please\s+)?(?:write|compose|draft|prepare)\s+(?:me\s+)?(?P<prompt>.+)$",
    re.IGNORECASE,
)


def _looks_like_code_paste_prompt(prompt: str) -> bool:
    if _PROSE_APPLICATION_RE.search(prompt):
        return False
    return bool(_CODE_PASTE_HINT_RE.search(prompt) or _CODE_LANGUAGE_START_RE.search(prompt))


def _route_code_paste_command(text: str) -> SimpleIntentRoute | None:
    match = _CODE_AND_TYPE_RE.match(text)
    if match:
        prompt = _collapse_whitespace(match.group("prompt"))
        if prompt and _looks_like_code_paste_prompt(prompt):
            return _make_route(
                category="code",
                canonical_action=f"code paste {prompt}",
                target=prompt,
                normalized_text=text,
                matched_rule="code_paste",
            )

    match = _CODE_PASTE_RE.match(text)
    if not match:
        return None

    before = _collapse_whitespace(match.group("before"))
    after = _collapse_whitespace(match.group("after") or "")
    prompt = _collapse_whitespace(f"{before} {after}".strip())
    prompt = re.sub(r"^(?:the\s+)?(?:code|script)\s*$", "code", prompt, flags=re.IGNORECASE).strip()

    if not prompt or not _looks_like_code_paste_prompt(prompt):
        return None

    return _make_route(
        category="code",
        canonical_action=f"code paste {prompt}",
        target=prompt,
        normalized_text=text,
        matched_rule="code_paste",
    )


_CODE_GENERATE_VERBS_RE = re.compile(
    r"^(?:please\s+)?(?:write|create|build|generate|develop|make|implement|design|code)\s+(?:me\s+|us\s+)?",
    re.IGNORECASE,
)
_CODE_TYPE_RE = re.compile(
    r"\b(?:code|script|program|function|class|module|api|algorithm|bot|tool|snippet|"
    r"macro|query|cli|extension|plugin|library|package|app|application|website|web\s*app)\b",
    re.IGNORECASE,
)
_CODE_LANG_ANY_RE = re.compile(
    r"\b(?:python|javascript|js|typescript|ts|java|c\+\+|c#|html|css|powershell|batch|bash|shell|sql|"
    r"assembly|asm|golang|go|rust|kotlin|swift|ruby|php|lua|matlab|vba|dart|scala)\b",
    re.IGNORECASE,
)
_CODE_GENERATE_EXCLUDE_RE = re.compile(
    r"\b(?:folder|directory|email|letter|essay|story|report|resume|cover\s+letter|blog|post|article|message)\b",
    re.IGNORECASE,
)


def _route_code_generate_command(text: str) -> SimpleIntentRoute | None:
    """Catch 'write/generate/build X code/program/script/function' without a destination.

    Runs AFTER _route_code_paste_command so destination-bearing requests are
    already handled by that router.
    """
    if not _CODE_GENERATE_VERBS_RE.match(text):
        return None
    # Must name a code artifact type OR a programming language.
    if not (_CODE_TYPE_RE.search(text) or _CODE_LANG_ANY_RE.search(text)):
        return None
    # Don't steal prose/document drafting requests.
    if _CODE_GENERATE_EXCLUDE_RE.search(text):
        return None
    if _PROSE_APPLICATION_RE.search(text):
        return None
    return _make_route(
        category="code",
        canonical_action=f"code {text}",
        target=text,
        normalized_text=text,
        matched_rule="code_generate",
    )


def _is_generated_writing_prompt(prompt: str) -> bool:
    """True for prose/document drafting, false for software/code generation."""
    p = prompt.lower().strip()
    if not p:
        return False
    if _CODE_GENERATION_HINT_RE.search(p):
        return False
    return _is_type_generate_request(p)


def _route_generated_write_command(text: str) -> SimpleIntentRoute | None:
    for pattern in (_WRITE_AND_TYPE_RE, _WRITE_HERE_RE):
        match = pattern.match(text)
        if not match:
            continue
        prompt = _collapse_whitespace(match.group("prompt"))
        if _is_generated_writing_prompt(prompt):
            return _make_route(
                category="automation",
                canonical_action=f"automation type_generate {prompt}",
                target=prompt,
                normalized_text=text,
                matched_rule="gui_write_generate",
            )

    match = _WRITE_DEST_MIDDLE_RE.match(text)
    if match:
        before = _collapse_whitespace(match.group("before"))
        after = _collapse_whitespace(match.group("after") or "")
        prompt = _collapse_whitespace(f"{before} {after}".strip())
        if _is_generated_writing_prompt(prompt):
            return _make_route(
                category="automation",
                canonical_action=f"automation type_generate {prompt}",
                target=prompt,
                normalized_text=text,
                matched_rule="gui_write_generate",
            )

    match = _CONTENT_WRITE_RE.match(text)
    if match:
        prompt = _collapse_whitespace(match.group("prompt"))
        if _is_generated_writing_prompt(prompt):
            return _make_route(
                category="content",
                canonical_action=f"content generate {prompt}",
                target=prompt,
                normalized_text=text,
                matched_rule="content_generate",
            )

    return None
_GUI_COORD_RE = re.compile(
    r"^(?P<action>double[\s\-]click|right[\s\-]click|click|move\s+(?:mouse\s+)?(?:to\s+)?)"
    r"\s+at\s+(?P<x>\d+)[,\s]+(?P<y>\d+)$",
    re.IGNORECASE,
)
_GUI_SCROLL_RE = re.compile(
    r"^scroll\s+(?P<dir>up|down)(?:\s+(?P<n>\d+)(?:\s+times?)?)?$",
    re.IGNORECASE,
)
_GUI_FIND_CLICK_RE = re.compile(
    r"^(?P<verb>double[\s\-]click|right[\s\-]click|click)\s+on\s+"
    r"(?:the\s+)?(?P<target>.+?)(?:\s+button|\s+link|\s+icon|\s+item)?$",
    re.IGNORECASE,
)
_GUI_CLICK_EXACT = frozenset({
    "click", "left click", "single click", "click here",
    "double click", "double-click", "double click here",
    "right click", "right-click", "right click here",
    "context menu", "open context menu", "show context menu",
})


def _route_gui_input_command(text: str) -> SimpleIntentRoute | None:
    code_paste = _route_code_paste_command(text)
    if code_paste:
        return code_paste

    generated_write = _route_generated_write_command(text)
    if generated_write:
        return generated_write

    # type text (literal) OR type <generative prompt>
    m = _GUI_TYPE_RE.match(text)
    if m:
        typed = m.group("text").strip()
        if _is_type_generate_request(typed):
            return _make_route(
                category="automation",
                canonical_action=f"automation type_generate {typed}",
                target=typed,
                normalized_text=text,
                matched_rule="gui_type_generate",
            )
        return _make_route(
            category="automation",
            canonical_action=f"automation type_text {typed}",
            target=typed,
            normalized_text=text,
            matched_rule="gui_type",
        )

    # coordinate-based click / move
    m = _GUI_COORD_RE.match(text)
    if m:
        verb = m.group("action").lower().replace("-", "").replace(" ", "_").strip("_")
        x, y = m.group("x"), m.group("y")
        if "double" in verb:
            action_name = "mouse_double_click"
        elif "right" in verb:
            action_name = "mouse_right_click"
        elif "move" in verb:
            action_name = "mouse_move"
        else:
            action_name = "mouse_click"
        return _make_route(
            category="automation",
            canonical_action=f"automation {action_name} {x} {y}",
            target=f"{x},{y}",
            normalized_text=text,
            matched_rule="gui_click_coords",
        )

    # click on <element> - OCR-based
    m = _GUI_FIND_CLICK_RE.match(text)
    if m:
        verb = m.group("verb").lower()
        target = m.group("target").strip()
        if "double" in verb:
            action_name = "find_double_click"
        elif "right" in verb:
            action_name = "find_right_click"
        else:
            action_name = "find_click"
        return _make_route(
            category="automation",
            canonical_action=f"automation {action_name} {target}",
            target=target,
            normalized_text=text,
            matched_rule="gui_find_click",
        )

    # scroll up / down
    m = _GUI_SCROLL_RE.match(text)
    if m:
        direction = m.group("dir").lower()
        n = int(m.group("n") or 500)
        return _make_route(
            category="automation",
            canonical_action=f"automation mouse_scroll {direction} {n}",
            target=direction,
            normalized_text=text,
            matched_rule="gui_scroll",
        )

    # bare click / double-click / right-click at current mouse position
    if text in _GUI_CLICK_EXACT:
        if "double" in text:
            action_name = "mouse_double_click"
        elif "right" in text or "context" in text:
            action_name = "mouse_right_click"
        else:
            action_name = "mouse_click"
        return _make_route(
            category="automation",
            canonical_action=f"automation {action_name}",
            target=None,
            normalized_text=text,
            matched_rule="gui_click_bare",
        )

    return None


def _normalise_combo(raw: str) -> str:
    """e.g. 'ctrl  +  c' → 'ctrl+c', 'win l' → 'win+l'"""
    combo = re.sub(r"\s*\+\s*|\s+", "+", raw.strip().lower())
    aliases = {
        "return": "enter",
        "escape": "esc",
        "delete": "delete",
        "del": "delete",
        "page+up": "pageup",
        "pg+up": "pageup",
        "page+down": "pagedown",
        "pg+down": "pagedown",
        "arrow+up": "up",
        "up+arrow": "up",
        "arrow+down": "down",
        "down+arrow": "down",
        "arrow+left": "left",
        "left+arrow": "left",
        "arrow+right": "right",
        "right+arrow": "right",
    }
    return aliases.get(combo, combo)


_MEDIA_PAUSE_RE = re.compile(r"\b(?:pause|stop)\b", re.IGNORECASE)
_MEDIA_RESUME_RE = re.compile(r"\b(?:resume|unpause|play|start)\b", re.IGNORECASE)
_MEDIA_OBJ_RE = re.compile(r"\b(video|audio|music|media|playback)\b", re.IGNORECASE)

_HOTKEY_RESPONSE_LABELS: dict[str, str] = {
    "ctrl+c": "Copied.",
    "ctrl+v": "Pasted.",
    "ctrl+x": "Cut.",
    "ctrl+z": "Undone.",
    "ctrl+y": "Redone.",
    "ctrl+s": "Saved.",
    "ctrl+a": "Selected all.",
    "ctrl+f": "Opened find.",
    "ctrl+shift+esc": "Opened Task Manager.",
    "win+d": "Showing desktop.",
    "win+shift+s": "Opening Snipping Tool.",
    "alt+tab": "Switching app.",
    "delete": "Deleted.",
}


def _derive_hotkey_response_label(text: str, hotkey: str) -> str | None:
    if hotkey == "space":
        obj_m = _MEDIA_OBJ_RE.search(text)
        obj_suffix = (" the " + obj_m.group(1).lower()) if obj_m else ""
        if _MEDIA_PAUSE_RE.search(text):
            return f"Paused{obj_suffix}."
        if _MEDIA_RESUME_RE.search(text):
            return f"Resumed{obj_suffix}."
        return "Toggled playback."
    return _HOTKEY_RESPONSE_LABELS.get(hotkey)


def _route_automation_command(text: str) -> SimpleIntentRoute | None:
    safe_single_keys = {
        "delete", "enter", "backspace", "tab", "esc",
        "up", "down", "left", "right", "home", "end", "pageup", "pagedown",
    }

    def _make_hotkey_route(hotkey: str) -> SimpleIntentRoute:
        label = _derive_hotkey_response_label(text, hotkey)
        if hotkey in safe_single_keys:
            return _make_route(
                category="automation",
                canonical_action=f"automation press_key {hotkey}",
                normalized_text=text,
                matched_rule="safe_key",
                response_label=label,
            )
        return _make_route(
            category="automation",
            canonical_action=f"automation press_hotkey {hotkey}",
            normalized_text=text,
            matched_rule="safe_hotkey",
            response_label=label,
        )

    # 1. Exact alias map (fastest path)
    hotkey = _SAFE_HOTKEY_MAP.get(text)
    if hotkey:
        return _make_hotkey_route(hotkey)

    # 2. "press ctrl c" / "press alt tab" explicit spoken combos
    m = _HOTKEY_SPOKEN_RE.match(text)
    if m:
        combo = _normalise_combo(m.group("combo"))
        if combo in _HOTKEY_COMBO_VALUES:
            return _make_hotkey_route(combo)
        return None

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
    r"^(?:list|show|what(?:'s|s| is| are)?\s+(?:in|on|inside)|display|view)\s+(?:my\s+)?(?:files?\s+(?:in|on|inside)\s+)?(?P<dir>"
    + "|".join(_NAMED_DIR_MAP)
    + r")(?:\s+(?:files?|folder))?$",
    re.IGNORECASE,
)
_FILES_LIST_EXACT = frozenset({
    "list files", "show files", "list my files", "show my files",
    "list downloads", "show downloads", "my downloads",
})

_FILES_CREATE_FOLDER_RE = re.compile(
    r"^(?:create|make|new)\s+(?:a\s+)?(?:folder|directory)"
    r"(?:\s+(?:called|named))?\s+(?P<name>.+?)(?:\s+(?:in|on|at|inside|under)\s+(?P<location>.+))?$",
    re.IGNORECASE,
)
_FILES_CREATE_FOLDER_BARE = frozenset({
    "create folder", "make folder", "new folder",
    "create directory", "make directory", "new directory",
    "create a folder", "make a folder", "new a folder",
    "create a directory", "make a directory",
})


# ---------------------------------------------------------------------------
# Reminder router
# ---------------------------------------------------------------------------

_REMINDER_SET_RE = re.compile(
    r"^(?:set\s+(?:a\s+)?(?:reminder|alarm|timer)|remind\s+me|"
    r"(?:add|create)\s+(?:a\s+)?reminder)\s+"
    r"(?:to\s+|that\s+|about\s+|for\s+)?"
    r"(?:(?P<message>.+?)\s+)?"
    r"(?:in\s+\d+\s+(?:second|minute|hour|day)s?|"
    r"(?:at|for)\s+\d{1,2}(?::\d{2})?\s*(?:a\.?m\.?|p\.?m\.?)?|"
    r"every\s+(?:\d+\s+(?:and\s+(?:a\s+)?half\s+)?|half\s+(?:an?\s+)?)?(?:second|minute|hour|day|week)s?"
    r"(?:\s+at\s+\d{1,2}(?::\d{2})?\s*(?:am|pm)?)?|"
    r"daily|hourly|weekly|minutely).*$",
    re.IGNORECASE,
)
_TIMER_RE = re.compile(
    r"^(?:set\s+(?:a\s+)?timer\s+(?:for\s+)?|start\s+(?:a\s+)?timer\s+(?:for\s+)?)"
    r"(?P<duration>\d+)\s+(?P<unit>second|minute|hour)s?$",
    re.IGNORECASE,
)
_REMINDER_LIST_RE = re.compile(
    r"^(?:"
    r"(?:show|list|display)\s+(?:me\s+)?(?:(?:all|my|the)\s+)*(?:reminders?|alarms?|timers?)\b.*|"
    r"tell\s+me\s+(?:(?:about|all|total|how\s+many)\s+)*(?:(?:all|my|the)\s+)*(?:reminders?|alarms?|timers?)\b.*|"
    r"how\s+many\s+reminders?\b.*|"
    r"what\s+(?:are\s+)?(?:(?:all|my|the)\s+)*(?:reminders?|alarms?|timers?)\b.*|"
    r"what\s+(?:reminders?|alarms?|timers?)\s+do\s+i\s+have.*"
    r")$",
    re.IGNORECASE,
)
_REMINDER_SNOOZE_RE = re.compile(
    r"^(?:snooze|delay|postpone)\s+(?:(?:my|the)\s+)?(?:reminder|alarm|timer)\b.+",
    re.IGNORECASE,
)
_REMINDER_RESCHEDULE_RE = re.compile(
    r"^(?:reschedule|move|change)\s+(?:(?:my|the)\s+)?(?:reminder|alarm|timer)\b.+",
    re.IGNORECASE,
)
_REMINDER_CANCEL_RE = re.compile(
    r"^(?:cancel|delete|remove|clear)\s+(?:(?:my\s+)?(?:reminders?|alarms?|timers?)\s+)?(?P<ref>.+)$",
    re.IGNORECASE,
)
# Unambiguous cancel: requires "reminder/alarm/timer" explicitly so "cancel search"
# doesn't bypass the negation guard in route_simple_intents.
_REMINDER_CANCEL_UNAMBIGUOUS_RE = re.compile(
    r"^(?:cancel|delete|remove|clear)\s+(?:(?:a|my|the|all)\s+)?(?:reminders?|alarms?|timers?)\b",
    re.IGNORECASE,
)


def _route_reminder_command(text: str) -> SimpleIntentRoute | None:
    if _REMINDER_SNOOZE_RE.match(text):
        return _make_route(
            category="reminder",
            canonical_action=f"reminder {text}",
            normalized_text=text,
            matched_rule="snooze_reminder",
        )
    if _REMINDER_RESCHEDULE_RE.match(text):
        return _make_route(
            category="reminder",
            canonical_action=f"reminder {text}",
            normalized_text=text,
            matched_rule="reschedule_reminder",
        )
    if _TIMER_RE.match(text):
        return _make_route(
            category="reminder",
            canonical_action=f"reminder set_timer {text}",
            normalized_text=text,
            matched_rule="set_timer",
        )
    if _REMINDER_SET_RE.match(text):
        return _make_route(
            category="reminder",
            canonical_action=f"reminder set {text}",
            normalized_text=text,
            matched_rule="set_reminder",
        )
    if _REMINDER_LIST_RE.match(text):
        return _make_route(
            category="reminder",
            canonical_action="reminder list",
            normalized_text=text,
            matched_rule="list_reminders",
        )
    m = _REMINDER_CANCEL_RE.match(text)
    if m and re.search(r'\b(?:reminders?|alarms?|timers?)\b', text, re.IGNORECASE):
        ref = m.group("ref").strip()
        return _make_route(
            category="reminder",
            canonical_action=f"reminder cancel {ref}",
            target=ref,
            normalized_text=text,
            matched_rule="cancel_reminder",
        )
    return None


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
    if text in _FILES_CREATE_FOLDER_BARE:
        return _make_route(
            category="files",
            canonical_action="files create folder",
            normalized_text=text,
            matched_rule="files_create_folder_bare",
        )
    m = _FILES_CREATE_FOLDER_RE.match(text)
    if m:
        name = m.group("name").strip()
        location = (m.group("location") or "").strip()
        action = f"files create folder {name}"
        if location:
            action += f" in {location}"
        return _make_route(
            category="files",
            canonical_action=action,
            target=name,
            normalized_text=text,
            matched_rule="files_create_folder",
        )
    return None


_URL_RE = re.compile(
    r"^(?:https?://|www\.)\S+|"        # explicit scheme or www.
    r"^\S+\.(?:com|org|net|io|co|uk|edu|gov|dev|app|ai)\b",  # bare TLD patterns
    re.IGNORECASE,
)

# Words that should never be treated as URLs (extracted targets from 'open X')
_URL_EXCLUDE = {"explorer", "files", "file explorer", "file manager", "my files", "the files"}
_OPEN_APP_FALSE_TARGETS = frozenset({"your mind"})
_CLOSE_APP_FALSE_TARGETS = frozenset({"call", "enough", "it", "that", "this"})
_QUERY_CONTINUATION_PREFIXES = (
    "search search ",
    "search image_search ",
    "search file_search ",
    "search bing_search ",
    "search youtube_search ",
    "download download_from_query ",
)

_OPEN_RECENT_DOWNLOAD_RE = re.compile(
    r"open\s+(?:"
    r"it|that|this|"
    r"(?:that|this|the)\s+file|"
    r"(?:the\s+)?downloaded(?:\s+file)?|"
    r"(?:the\s+)?last\s+download|"
    r"(?:the\s+)?last\s+downloaded\s+file"
    r")$",
    re.IGNORECASE,
)


def _route_contextual_reference_command(text: str) -> SimpleIntentRoute | None:
    if _OPEN_RECENT_DOWNLOAD_RE.fullmatch(text):
        return _make_route(
            category="open",
            canonical_action="open downloaded",
            normalized_text=text,
            matched_rule="open_recent_download_reference",
        )
    return None


def _route_open_close_command(text: str) -> SimpleIntentRoute | None:
    open_target = _extract_target(text, r"(?:open(?:ing)?|launch(?:ing)?|start(?:ing)?)\s+(?P<target>.+)")
    if open_target and open_target not in IGNORED_TARGETS and "tab" not in open_target:
        if open_target in _OPEN_APP_FALSE_TARGETS:
            return None
        # Skip known file explorer patterns - route to open_app explorer
        if open_target.lower() in _URL_EXCLUDE:
            return _make_route(
                category="apps",
                canonical_action="open_app explorer",
                target=open_target,
                normalized_text=text,
                matched_rule="open_explorer",
            )
        
        # Route URL-like targets to open_url rather than open_app
        if _URL_RE.match(open_target):
            url = open_target if open_target.startswith("http") else f"https://{open_target}"
            return _make_route(
                category="open",
                canonical_action=f"open_url {url}",
                target=url,
                normalized_text=text,
                matched_rule="open_url",
            )
        return _make_route(
            category="open",
            canonical_action=f"open_app {open_target}",
            target=open_target,
            normalized_text=text,
            matched_rule="open_app",
        )

    close_target = _extract_target(text, r"(?:clos(?:e|ing)|quit(?:ting)?|exit(?:ing)?|kill(?:ing)?|terminat(?:e|ing)|stop(?:ping)?)\s+(?P<target>.+)")
    if close_target and close_target not in IGNORED_TARGETS and "tab" not in close_target and "window" not in close_target:
        if close_target in _CLOSE_APP_FALSE_TARGETS:
            return None
        return _make_route(
            category="close",
            canonical_action=f"close_app {close_target}",
            target=close_target,
            normalized_text=text,
            matched_rule="close_app",
        )

    return None


def _append_query_continuation(route: SimpleIntentRoute, addition: str) -> SimpleIntentRoute | None:
    """Extend a search/download query when a split segment is just more query text."""
    extra = _collapse_whitespace(addition)
    if not extra:
        return None

    for prefix in _QUERY_CONTINUATION_PREFIXES:
        if route.canonical_action.startswith(prefix):
            query = route.canonical_action[len(prefix):].strip()
            if not query:
                return None
            merged_query = _collapse_whitespace(f"{query} and {extra}")
            return _make_route(
                category=route.category,
                canonical_action=f"{prefix}{merged_query}",
                target=merged_query,
                normalized_text=_collapse_whitespace(f"{route.normalized_text} and {extra}"),
                matched_rule=f"{route.matched_rule}_continued",
            )

    return None


def route_simple_intent(text: str, source: Literal["voice", "text"] = "voice") -> SimpleIntentRoute | None:
    normalized = normalize_intent_text(text, source=source)
    if not normalized:
        return None

    for router in (
        _route_capabilities_command,
        _route_read_full_response,
        _route_memory_recall_command,
        _route_code_paste_command,
        _route_code_generate_command,
        _route_gui_input_command,
        _route_automation_command,
        _route_clipboard_command,
        _route_files_command,
        _route_tab_command,
        _route_window_command,
        _route_screenshot_command,
        _route_browser_dom_command,
        _route_weather_command,
        _route_reminder_command,
        _route_system_info_command,
        _route_contextual_reference_command,
        _route_system_command,
        _route_download_command,
        _route_search_result_command,
        _route_search_command,
        _route_open_close_command,
    ):
        route = router(normalized)
        if route:
            return route
    return None


_VOICE_FILLER_PREFIX_RE = re.compile(r"^(?:okay|ok|please|well)\s+", re.IGNORECASE)


def route_simple_intents(text: str, source: Literal["voice", "text"] = "voice") -> list[SimpleIntentRoute]:
    normalized = normalize_intent_text(text, source=source)
    if not normalized:
        return []

    # For voice input, try routing after stripping common filler prefixes so
    # "okay open whatsapp" reaches the same handler as "open whatsapp".
    if source == "voice":
        _stripped = _VOICE_FILLER_PREFIX_RE.sub("", normalized).strip()
        if _stripped and _stripped != normalized:
            _stripped_route = route_simple_intent(_stripped, source=source)
            if _stripped_route:
                return [_stripped_route]

    # FRIDAY_SLEEP must be checked BEFORE negation - "stop listening" is a
    # deactivation command, not a negated action, and must not be swallowed by
    # the ^stop\s+ negation prefix.
    if (
        normalized in FRIDAY_SLEEP_PHRASES
        or normalized in {"you go to sleep", "sleep"}
        or _FRIDAY_SLEEP_RE.match(normalized)
    ):
        return [_make_route(category="system", canonical_action="FRIDAY_SLEEP", normalized_text=normalized, matched_rule="friday_sleep")]

    # Reminder commands must be checked BEFORE negation - "cancel reminder X"
    # and "cancel the morning alarm" are both swallowed by the ^cancel\s+
    # negation prefix otherwise. Only bypass negation when "reminder/alarm/timer"
    # is explicitly present so generic "cancel search for cats" still falls through.
    _reminder_kw_present = bool(re.search(r'\b(?:reminders?|alarms?|timers?)\b', normalized, re.IGNORECASE))
    if (
        _REMINDER_CANCEL_UNAMBIGUOUS_RE.match(normalized)
        or (_REMINDER_CANCEL_RE.match(normalized) and _reminder_kw_present)
        or _REMINDER_LIST_RE.match(normalized)
        or _REMINDER_SET_RE.match(normalized)
        or _TIMER_RE.match(normalized)
    ):
        route = _route_reminder_command(normalized)
        if route:
            return [route]

    # Reject negated whole-input commands ("don't shut down", "never restart")
    if is_negated_command(normalized):
        return []

    # Check for combined screenshot patterns BEFORE splitting
    combined_screenshot = _route_screenshot_command(normalized)
    if combined_screenshot and combined_screenshot.matched_rule == "take_and_open_screenshot":
        return [combined_screenshot]

    # Keep "write python code and type it here" style requests together so they
    # use the coding agent and paste into the focused editor.
    code_paste = _route_code_paste_command(normalized)
    if code_paste:
        return [code_paste]

    # Standalone code generation WITHOUT an explicit destination (e.g. "write a
    # python script to sort a list") is intentionally NOT caught here.  Those
    # queries go to the brain so it can ask whether the user wants the code
    # pasted at the cursor or saved as a file.  _route_code_generate_command
    # is still active inside route_simple_intent (singular) which the brain
    # calls after classification.

    # Keep "write an email and type it here" together; otherwise the generic
    # command splitter would separate the draft request from its destination.
    generated_write = _route_generated_write_command(normalized)
    if generated_write and generated_write.matched_rule == "gui_write_generate":
        return [generated_write]

    segments = [part.strip() for part in COMMAND_SPLIT_RE.split(normalized) if part.strip()]
    if len(segments) > 1:
        routes = _route_multi_segment(segments, source=source)
        return [route for route in routes if route]

    route = route_simple_intent(normalized, source=source)
    # code_generate routes must go through the brain so it can ask the user
    # whether to paste or save the generated code.  Only code_paste routes
    # (which have an explicit destination) are allowed through here.
    if route and getattr(route, "matched_rule", None) == "code_generate":
        return []
    return [route] if route else []


def _route_multi_segment(segments: list[str], source: str) -> list[SimpleIntentRoute | None]:
    """Route multiple segments, handling continuation patterns like 'open X and Y'."""
    if len(segments) < 2:
        return []

    routes: list[SimpleIntentRoute] = []
    continuation_action: str | None = None
    continuation_category: str | None = None

    for index, segment in enumerate(segments):
        cleaned = _collapse_whitespace(segment)
        if not cleaned:
            continue

        # Strip residual connector words left over after splitting (e.g. "also" from "and also")
        cleaned = re.sub(r"^(?:also|additionally|likewise)\s+", "", cleaned, flags=re.IGNORECASE).strip()
        if not cleaned:
            continue

        # Skip negated segments - never execute "and don't restart" or similar
        if is_negated_command(cleaned):
            continue

        if cleaned == "select":
            next_segment = _collapse_whitespace(segments[index + 1]) if index + 1 < len(segments) else ""
            if re.match(r"^(?:copy|cut|paste|delete|remove|ctrl\s*[cvx])\b", next_segment, flags=re.IGNORECASE):
                routes.append(
                    _make_route(
                        category="automation",
                        canonical_action="automation press_hotkey ctrl+a",
                        normalized_text=cleaned,
                        matched_rule="select_before_clipboard_action",
                    )
                )
                continuation_action = None
                continuation_category = None
                continue

        if (
            routes
            and routes[-1].category == "screenshot"
            and routes[-1].canonical_action == "screenshot take_screenshot"
            and re.fullmatch(r"open(?:\s+it)?", cleaned)
        ):
            previous = routes[-1]
            routes[-1] = _make_route(
                category="screenshot",
                canonical_action="screenshot take_and_open_screenshot",
                normalized_text=f"{previous.normalized_text} and {cleaned}",
                matched_rule="take_and_open_screenshot_merged",
            )
            continuation_action = None
            continuation_category = None
            continue

        if (
            cleaned in {"delete", "remove"}
            and routes
            and routes[-1].canonical_action == "automation press_hotkey ctrl+a"
        ):
            routes.append(
                _make_route(
                    category="automation",
                    canonical_action="automation press_key delete",
                    normalized_text=cleaned,
                    matched_rule="delete_after_select",
                )
            )
            continuation_action = None
            continuation_category = None
            continue

        route = route_simple_intent(cleaned, source=source)
        if route:
            canonical_action = route.canonical_action
            route_category = route.category

            # Keep open_app/close_app canonical_action as-is so _execute_deterministic_route
            # can dispatch them correctly.  Only update continuation so subsequent verbless
            # segments ("open chrome and notepad") inherit the right action prefix.
            if canonical_action.startswith("open_app ") or canonical_action.startswith("open_url "):
                route_category = "apps"
                continuation_action = "open_app"
                continuation_category = "apps"
            elif canonical_action.startswith("close_app "):
                route_category = "apps"
                continuation_action = "close_app"
                continuation_category = "apps"
            elif canonical_action.startswith("automation press_hotkey "):
                continuation_action = None
                continuation_category = "automation"
            else:
                parts = canonical_action.split()
                if len(parts) >= 2 and parts[0] in {"system", "search", "download", "files", "clipboard", "automation", "window", "screenshot"}:
                    continuation_action = f"{parts[0]} {parts[1]}"
                    continuation_category = parts[0]
                else:
                    continuation_action = None
                    continuation_category = route.category

            routes.append(
                _make_route(
                    category=route_category,
                    canonical_action=canonical_action,
                    target=route.target,
                    normalized_text=route.normalized_text,
                    matched_rule=route.matched_rule,
                )
            )
            continue

        if continuation_action:
            if routes and continuation_category in {"search", "download"}:
                continued_query = _append_query_continuation(routes[-1], cleaned)
                if continued_query:
                    routes[-1] = continued_query
                    continue

            target = _normalize_target(cleaned)
            if target and target not in IGNORED_TARGETS:
                routes.append(
                    _make_route(
                        category=continuation_category or "apps",
                        canonical_action=f"{continuation_action} {target}",
                        target=target,
                        normalized_text=cleaned,
                        matched_rule="continuation",
                    )
                )
                continue

        return []

    return routes
