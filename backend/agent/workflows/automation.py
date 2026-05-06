"""GUI automation workflow helpers for FRIDAY."""

from __future__ import annotations

from typing import Any, Dict, Optional


def handle_automation(agent: Any, action: str, confirmed: bool = False) -> str:
    """Handle keyboard hotkeys and GUI automation."""
    raw_action = action.strip()
    action_lower = raw_action.lower()

    if action_lower.startswith("type_generate "):
        from backend.tools.automation import type_via_clipboard

        prompt = raw_action[len("type_generate "):].strip()
        generated = agent._generate_for_typing(prompt)
        if not generated:
            return "Could not generate text \u2014 LLM returned an empty response."
        result = type_via_clipboard(generated)
        if result.get("success"):
            preview = generated[:60].replace("\n", " ")
            restored = " Clipboard restored." if result.get("clipboard_restored") else ""
            ellipsis = "..." if len(generated) > 60 else ""
            return f"Generated and typed ({len(generated)} chars): {preview}{ellipsis}.{restored}"
        return agent._friendly_error_response(result.get("error"))

    for prefix in ("find_double_click", "find_right_click", "find_click"):
        command = prefix.strip()
        if action_lower == command or action_lower.startswith(f"{command} "):
            target = raw_action[len(command):].strip()
            if not target:
                return "What should I click on?"

    dispatched = dispatch_legacy_automation_action(agent, action, confirmed=confirmed)
    if dispatched is not None:
        return dispatched

    return (
        f"Automation command '{action}' not recognised. "
        "Supported: type <text>, click, double click, right click, "
        "click on <element>, scroll up/down, press ctrl+c, etc."
    )


def dispatch_legacy_automation_action(
    agent: Any,
    action_line: str,
    confirmed: bool = False,
) -> Optional[str]:
    """Map old automation action names into the central dispatcher."""
    action = (action_line or "").strip()
    action_lower = action.lower()
    if not action_lower:
        return None

    supported_hotkeys = {
        "ctrl+c",
        "ctrl+v",
        "ctrl+x",
        "ctrl+z",
        "ctrl+y",
        "ctrl+a",
        "ctrl+f",
        "ctrl+s",
        "ctrl+n",
        "ctrl+t",
        "ctrl+w",
        "ctrl+shift+t",
        "ctrl+shift+esc",
        "alt+tab",
        "win+l",
        "win+d",
        "win+shift+s",
        "space",
        "ctrl+l",
    }

    if action_lower.startswith("automation "):
        return agent.dispatcher.dispatch(action, confirmed=confirmed)

    for prefix in ("find_double_click", "find_right_click", "find_click"):
        if action_lower == prefix or action_lower.startswith(f"{prefix} "):
            target = action[len(prefix):].strip()
            if not target:
                return None
            kwargs: Dict[str, Any] = {"text": target}
            if prefix == "find_double_click":
                kwargs["double_click"] = True
            elif prefix == "find_right_click":
                kwargs["right_click"] = True
            return agent.dispatcher.dispatch(
                "automation find_and_click",
                confirmed=confirmed,
                **kwargs,
            )

    for prefix in (
        "mouse_double_click",
        "mouse_right_click",
        "mouse_click",
        "mouse_move",
        "mouse_scroll",
        "type_text",
        "press_key",
    ):
        if action_lower == prefix or action_lower.startswith(f"{prefix} "):
            return agent.dispatcher.dispatch(f"automation {action}", confirmed=confirmed)

    combo = action_lower
    for prefix in ("hotkey ", "press_hotkey "):
        if combo.startswith(prefix):
            combo = combo[len(prefix):].strip()
            break
    if combo in supported_hotkeys:
        return agent.dispatcher.dispatch(f"automation press_hotkey {combo}", confirmed=confirmed)

    return None

