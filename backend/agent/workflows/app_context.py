"""
App-context routing: maps (app_tag, normalized_voice_command) → hotkey override.

resolve_app_command() is called before the LLM routing path so high-confidence
context-aware commands dispatch instantly without a model round-trip.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Command override table
# (app_tag, normalized_command_fragment) → hotkey list for press_hotkey()
# ---------------------------------------------------------------------------
# Each value is either:
#   list[str]  - passed directly to press_hotkey(*keys)
#   str        - a single key passed to press_key(key)

APP_COMMAND_MAP: dict[tuple[str, str], list[str]] = {
    # ---- Browser ----
    ("browser", "next tab"): ["ctrl", "tab"],
    ("browser", "previous tab"): ["ctrl", "shift", "tab"],
    ("browser", "new tab"): ["ctrl", "t"],
    ("browser", "close tab"): ["ctrl", "w"],
    ("browser", "reopen tab"): ["ctrl", "shift", "t"],
    ("browser", "find"): ["ctrl", "f"],
    ("browser", "find on page"): ["ctrl", "f"],
    ("browser", "zoom in"): ["ctrl", "="],
    ("browser", "zoom out"): ["ctrl", "-"],
    ("browser", "reset zoom"): ["ctrl", "0"],
    ("browser", "hard refresh"): ["ctrl", "shift", "r"],
    ("browser", "refresh"): ["ctrl", "r"],
    ("browser", "open devtools"): ["f12"],  # noqa: E241
    ("browser", "view source"): ["ctrl", "u"],
    ("browser", "focus address bar"): ["ctrl", "l"],
    ("browser", "go back"): ["alt", "left"],
    ("browser", "go forward"): ["alt", "right"],
    ("browser", "duplicate tab"): ["ctrl", "l"],  # focus + enter
    ("browser", "bookmark"): ["ctrl", "d"],
    ("browser", "downloads"): ["ctrl", "j"],
    ("browser", "history"): ["ctrl", "h"],
    ("browser", "settings"): ["alt", "e"],
    # ---- VS Code / editors ----
    ("vscode", "go to file"): ["ctrl", "p"],
    ("vscode", "quick open"): ["ctrl", "p"],
    ("vscode", "command palette"): ["ctrl", "shift", "p"],
    ("vscode", "toggle terminal"): ["ctrl", "`"],
    ("vscode", "new terminal"): ["ctrl", "shift", "`"],
    ("vscode", "split editor"): ["ctrl", "\\"],
    ("vscode", "close editor"): ["ctrl", "w"],
    ("vscode", "format document"): ["shift", "alt", "f"],
    ("vscode", "go to definition"): ["f12"],
    ("vscode", "run"): ["f5"],
    ("vscode", "debug"): ["f5"],
    ("vscode", "stop"): ["shift", "f5"],
    ("vscode", "build"): ["ctrl", "shift", "b"],
    ("vscode", "find"): ["ctrl", "f"],
    ("vscode", "replace"): ["ctrl", "h"],
    ("vscode", "find in files"): ["ctrl", "shift", "f"],
    ("vscode", "toggle sidebar"): ["ctrl", "b"],
    ("vscode", "zen mode"): ["ctrl", "k", "z"],
    ("vscode", "save all"): ["ctrl", "k", "s"],
    ("vscode", "undo"): ["ctrl", "z"],
    ("vscode", "redo"): ["ctrl", "y"],
    ("vscode", "comment line"): ["ctrl", "/"],
    # ---- Explorer ----
    ("explorer", "new folder"): ["ctrl", "shift", "n"],
    ("explorer", "properties"): ["alt", "enter"],
    ("explorer", "rename"): ["f2"],
    ("explorer", "delete"): ["delete"],
    ("explorer", "address bar"): ["alt", "d"],
    ("explorer", "search"): ["ctrl", "f"],
    ("explorer", "go up"): ["alt", "up"],
    ("explorer", "select all"): ["ctrl", "a"],
    ("explorer", "copy"): ["ctrl", "c"],
    ("explorer", "paste"): ["ctrl", "v"],
    ("explorer", "cut"): ["ctrl", "x"],
    ("explorer", "refresh"): ["f5"],
    # ---- Media ----
    ("media", "play"): ["space"],
    ("media", "pause"): ["space"],
    ("media", "play pause"): ["space"],
    ("media", "stop"): ["s"],
    ("media", "fullscreen"): ["f"],
    ("media", "mute"): ["m"],
    ("media", "next"): ["n"],
    ("media", "previous"): ["p"],
    ("media", "volume up"): ["ctrl", "up"],
    ("media", "volume down"): ["ctrl", "down"],
    ("media", "faster"): ["]"],
    ("media", "slower"): ["["],
    ("media", "subtitles"): ["v"],
    # ---- Terminal ----
    ("terminal", "new tab"): ["ctrl", "shift", "t"],
    ("terminal", "close tab"): ["ctrl", "shift", "w"],
    ("terminal", "split"): ["alt", "shift", "d"],
    ("terminal", "find"): ["ctrl", "shift", "f"],
    ("terminal", "copy"): ["ctrl", "shift", "c"],
    ("terminal", "paste"): ["ctrl", "shift", "v"],
    ("terminal", "clear"): ["ctrl", "l"],
    ("terminal", "zoom in"): ["ctrl", "="],
    ("terminal", "zoom out"): ["ctrl", "-"],
}

# Normalized command aliases that map to a canonical key before lookup
_COMMAND_ALIASES: dict[str, str] = {
    "next tab": "next tab",
    "switch tab": "next tab",
    "tab next": "next tab",
    "previous tab": "previous tab",
    "prev tab": "previous tab",
    "tab back": "previous tab",
    "close the tab": "close tab",
    "close current tab": "close tab",
    "new tab": "new tab",
    "open new tab": "new tab",
    "find on page": "find on page",
    "find in page": "find on page",
    "search on page": "find on page",
    "search page": "find on page",
    "go to definition": "go to definition",
    "open definition": "go to definition",
    "play pause": "play pause",
    "toggle play": "play pause",
    "toggle playback": "play pause",
}


def _normalize_command(text: str) -> str:
    """Lower-case, collapse whitespace, remove apostrophes."""
    from backend.utils.voice_normalization import normalize_transcript
    return normalize_transcript(text or "", source="text")


def resolve_app_command(
    user_input: str,
    app_info: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """
    Check if user_input is a known app-specific command for the active app.

    Returns a dict with `hotkey` (list) or `key` (str) and `app_tag` if a
    match is found, or None if no context override applies.

    If app_info is not supplied, get_foreground_app_info() is called.
    """
    if app_info is None:
        try:
            from backend.tools.system import get_foreground_app_info
            app_info = get_foreground_app_info()
        except Exception:
            return None

    if not app_info or not app_info.get("success"):
        return None

    app_tag = app_info.get("app_tag", "generic")
    if app_tag == "generic":
        return None

    normalized = _normalize_command(user_input)
    # Apply aliases first
    normalized = _COMMAND_ALIASES.get(normalized, normalized)

    key = (app_tag, normalized)
    action = APP_COMMAND_MAP.get(key)

    if action is None:
        # Try prefix match (e.g. "zoom in a bit" → "zoom in")
        for (tag, cmd), hotkey in APP_COMMAND_MAP.items():
            if tag == app_tag and normalized.startswith(cmd):
                action = hotkey
                break

    if action is None:
        return None

    result: dict[str, Any] = {
        "app_tag": app_tag,
        "app_name": app_info.get("app_name", ""),
        "window_title": app_info.get("window_title", ""),
        "command": normalized,
        "hotkey": action,
    }

    logger.info(
        "[AppContext] Override: app=%s cmd=%r action=%r",
        app_tag,
        normalized,
        action,
    )
    return result


def dispatch_app_context_command(result: dict[str, Any]) -> str:
    """Execute the hotkey from a resolve_app_command() result. Returns a user-facing message."""
    from backend.tools.automation import press_hotkey

    app_tag = result.get("app_tag", "")
    command = result.get("command", "")
    keys = result["hotkey"]
    outcome = press_hotkey(*keys)

    if outcome.get("success"):
        return f"{command.capitalize()} ({app_tag})."
    return f"Could not perform '{command}': {outcome.get('error', 'unknown error')}"
