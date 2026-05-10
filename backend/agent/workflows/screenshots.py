"""Screenshot workflow helpers for the FRIDAY agent."""

from __future__ import annotations

from typing import Any, Optional


def handle_screenshot(agent: Any, action: str, confirmed: bool = False) -> str:
    """Handle screenshot commands for a FridayAgent-like coordinator."""
    from backend.tools.screenshot import open_screenshot, take_screenshot

    action_lower = action.lower()

    # Handle canonical actions from intent router.
    if "list_screenshots" in action:
        return list_screenshots_summary()

    if "take_and_open" in action:
        result = take_screenshot()
        if result.get("success"):
            agent.last_screenshot_path = result.get("path")
            open_screenshot()
            return "Screenshot taken and opening."
        return "Screenshot failed."

    if "open_last" in action or (action == "screenshot open_last_screenshot"):
        result = open_screenshot()
        if result.get("success"):
            return "Opening latest screenshot."
        return "No screenshots found."

    if "close_viewer" in action:
        from backend.tools.apps import close_window

        result = close_window()
        if result.get("success"):
            return "Closed screenshot viewer."
        return "No screenshot viewer to close."

    if "delete_all" in action:
        return agent.dispatcher.dispatch(
            "screenshot delete_all_screenshots",
            confirmed=confirmed,
        )

    if "delete" in action_lower and "screenshot" in action_lower:
        return agent.dispatcher.dispatch(
            "screenshot delete_screenshot",
            confirmed=confirmed,
        )

    if "open" in action_lower and "screenshot" in action_lower:
        result = open_screenshot()
        if result.get("success"):
            return "Opening screenshot."
        return "No screenshot to open."

    if "take" in action_lower or "capture" in action_lower or action_lower.strip() == "screenshot":
        result = take_screenshot()
        if result.get("success"):
            return "Screenshot taken."
        return "Screenshot failed."

    return "Did not take screenshot. Use 'take a screenshot' to capture."


def list_screenshots_summary() -> str:
    """Return a compact human-readable screenshot list."""
    from backend.tools.screenshot import list_screenshots

    result = list_screenshots()
    if result.get("success"):
        files = result.get("files", [])
        count = result.get("count", 0)
        if count == 0:
            return "No screenshots found."

        lines = [f"Found {count} screenshot(s):"]
        for screenshot_file in files:
            idx = screenshot_file.get("index", "?")
            name = screenshot_file.get("name", "unknown")
            lines.append(f"{idx}. {name}")
        return "\n".join(lines)
    return "Failed to list screenshots."


def dispatch_legacy_screenshot_action(
    agent: Any,
    action_line: str,
    confirmed: bool = False,
) -> Optional[str]:
    """Map old LLM screenshot action names into the central dispatcher."""
    screenshot_actions = {
        "take_screenshot": "screenshot take_screenshot",
        "take_screenshot_and_open": "screenshot take_and_open_screenshot",
        "open_last_screenshot": "screenshot open_latest_screenshot",
        "delete_screenshot": "screenshot delete_screenshot",
        "delete_all_screenshots": "screenshot delete_all_screenshots",
        "list_screenshots": "screenshot list_screenshots",
        "list_screenshot": "screenshot list_screenshots",
        "take_picture": "screenshot take_picture",
    }

    dispatch_action = screenshot_actions.get(action_line)
    if dispatch_action is None and action_line.startswith("open_screenshot "):
        filename = action_line[len("open_screenshot "):].strip()
        if filename:
            dispatch_action = f"screenshot open_latest_screenshot {filename}"

    if dispatch_action is None:
        return None
    return agent.dispatcher.dispatch(dispatch_action, confirmed=confirmed)
