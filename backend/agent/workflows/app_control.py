"""App, URL, and window legacy-dispatch helpers."""

from __future__ import annotations

from typing import Any, Optional


def dispatch_legacy_window_action(
    agent: Any,
    action_line: str,
    confirmed: bool = False,
) -> Optional[str]:
    """Map old LLM window action names into the central dispatcher."""
    direct_actions = {
        "close_current_window": "window close_window",
        "minimize_window": "window minimize_window",
        "maximize_window": "window maximize_window",
        "close_window": "window close_window",
        "close_browser_tab": "window close_browser_tab",
        "list_windows": "window list_windows",
        "get_active_window": "window get_active_window",
        "open_new_browser_tab": "window open_new_browser_tab",
        "reload_tab": "window reload_tab",
        "browser_back": "window browser_back",
        "browser_forward": "window browser_forward",
        "focus_address_bar": "window focus_address_bar",
        "copy_current_url": "window copy_current_url",
        "switch_to_app": "window switch_to_app",
        "switch_to_previous_app": "window switch_to_previous_app",
    }
    prefixed_actions = (
        "switch_browser_tab",
        "switch_to_browser_tab",
        "browser_find_text",
        "browser_zoom",
        "activate_app_by_name",
        "minimize_app_by_name",
        "maximize_app_by_name",
        "close_app_by_name",
        "open_new_browser_tab",
        "move_window",
        "resize_window",
    )

    dispatch_action = None
    if action_line.startswith("window "):
        dispatch_action = action_line
    elif action_line in direct_actions:
        dispatch_action = direct_actions[action_line]
    else:
        for prefix in prefixed_actions:
            if action_line.startswith(f"{prefix} "):
                dispatch_action = f"window {action_line}"
                break

    if dispatch_action is None:
        return None
    return agent.dispatcher.dispatch(dispatch_action, confirmed=confirmed)


def dispatch_legacy_app_action(
    agent: Any,
    action_line: str,
    confirmed: bool = False,
) -> Optional[str]:
    """Map old LLM app/url action names into the central dispatcher."""
    action = (action_line or "").strip()
    action_lower = action.lower()
    dispatch_action = None

    if action_lower.startswith("open_url "):
        target = action[len("open_url "):].strip()
        if target:
            dispatch_action = f"open_url {target}"
    elif action_lower.startswith("open_app "):
        target = action[len("open_app "):].strip()
        if target:
            dispatch_action = f"open_app {target}"
    elif action_lower.startswith("close_app "):
        target = action[len("close_app "):].strip()
        if target:
            dispatch_action = f"close_app {target}"
    elif action_lower.startswith("open "):
        target = action[len("open "):].strip()
        if target and target not in {"that", "the file", "downloaded", "last download"}:
            dispatch_action = f"open_app {target}"
    elif action_lower.startswith("close "):
        target = action[len("close "):].strip()
        if target:
            dispatch_action = f"close_app {target}"

    if dispatch_action is None:
        return None
    return agent.dispatcher.dispatch(dispatch_action, confirmed=confirmed)
