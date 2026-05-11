"""Shared constants for FRIDAY agent orchestration."""

from __future__ import annotations

import re

from backend.utils.voice_phrases import FRIDAY_SLEEP_PHRASES

SAFE_BRAIN_ACTION_PREFIXES = (
    "open_app ",
    "close_app ",
    "open_url ",
    "system ",
    "system_info ",
    "realtime ",
    "google search ",
    "bing search ",
    "youtube search ",
    "download ",
    "window ",
    "screenshot ",
    "find_element_with_vision ",
    "browser_",
    "code ",
    "clipboard ",
    "automation ",
    "files ",
    "reminder ",
    "memory ",
    "weather",
    "content ",
    "FRIDAY_SLEEP",
)

NON_EXECUTABLE_PREFIXES = (
    "general ",
    "chat ",
    "capability_query ",
)

CONVERSATIONAL_MODES = frozenset({
    "greeting",
    "conversational_query",
    "conversational_reference",
})

CAPABILITY_MODES = frozenset({"capability_query"})

CAPABILITY_QUERY_RE = re.compile(
    r"\b(?:what\s+can\s+you|list\s+your|your\s+capabilities|what\s+do\s+you\s+do)\b"
)

SLEEP_PHRASES = FRIDAY_SLEEP_PHRASES

ORDINAL_INDEX = {
    "first": 1,
    "1st": 1,
    "second": 2,
    "2nd": 2,
    "third": 3,
    "3rd": 3,
    "fourth": 4,
    "4th": 4,
    "fifth": 5,
    "5th": 5,
}

CONFIRMATION_TOOL_LABELS = {
    "shutdown_pc": "shut down this computer",
    "restart_pc": "restart this computer",
    "write_file": "overwrite {target}",
    "delete_file": "delete {target}",
    "delete_screenshot": "delete the latest screenshot",
    "delete_all_screenshots": "delete all screenshots",
    "cancel_all_reminders": "cancel all pending reminders",
    "press_key": "press {target}",
    "press_hotkey": "press {target}",
}
