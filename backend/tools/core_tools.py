"""
FRIDAY Core Assistant Tools
Exposes reversible action undo, learned behavioral rules, and active window inspection.
"""

from typing import Any, Dict

from backend.core.undo import undo_last, list_undo_history
from backend.memory.learned_rules import add_rule, list_rules, delete_rule
from backend.utils.window_context import get_foreground_window_info


def undo_last_action() -> Dict[str, Any]:
    """Undo the most recent reversible OS or file action (volume, brightness, mute, move, rename)."""
    return undo_last()


def get_undo_history() -> Dict[str, Any]:
    """List recent reversible actions currently on the undo stack."""
    items = list_undo_history()
    return {"success": True, "count": len(items), "history": items}


def add_learned_rule(rule: str, category: str = "general") -> Dict[str, Any]:
    """Teach FRIDAY a permanent behavioral rule or preference (e.g. 'Always open links in Chrome')."""
    return add_rule(rule_text=rule, category=category)


def list_learned_rules(active_only: bool = True) -> Dict[str, Any]:
    """List learned behavioral rules currently stored for FRIDAY."""
    rules = list_rules(active_only=active_only)
    return {"success": True, "count": len(rules), "rules": rules}


def remove_learned_rule(rule_id_or_text: str) -> Dict[str, Any]:
    """Delete a learned behavioral rule by ID or exact rule text."""
    return delete_rule(rule_id_or_text)


def get_active_window_info() -> Dict[str, Any]:
    """Get the title, process name, and coordinates of the currently focused Windows window."""
    info = get_foreground_window_info()
    return {"success": True, **info}


def register_core_tools(bridge: Any) -> None:
    """Register undo, learned rules, and active window tools."""
    bridge.register_manual_tool(
        name="undo_last_action",
        description="Reverse the most recent reversible OS or file action (volume, brightness, mute, file move, or rename).",
        input_schema={"type": "object", "properties": {}},
        handler=undo_last_action,
        server_name="core",
    )
    bridge.register_manual_tool(
        name="add_learned_rule",
        description="Save a persistent behavioral rule or user preference so FRIDAY follows it in all future conversations.",
        input_schema={
            "type": "object",
            "properties": {
                "rule": {"type": "string", "description": "The rule to remember, e.g. 'Always keep answers under 2 sentences'."},
                "category": {"type": "string", "description": "Optional category (general, browser, style, files)."},
            },
            "required": ["rule"],
        },
        handler=add_learned_rule,
        server_name="core",
    )
    bridge.register_manual_tool(
        name="list_learned_rules",
        description="List all active learned behavioral rules.",
        input_schema={"type": "object", "properties": {}},
        handler=list_learned_rules,
        server_name="core",
    )
    bridge.register_manual_tool(
        name="remove_learned_rule",
        description="Remove a learned behavioral rule by its ID or exact text.",
        input_schema={
            "type": "object",
            "properties": {
                "rule_id_or_text": {"type": "string", "description": "Rule ID or exact rule text to remove."},
            },
            "required": ["rule_id_or_text"],
        },
        handler=remove_learned_rule,
        server_name="core",
    )
    bridge.register_manual_tool(
        name="get_active_window_info",
        description="Inspect the currently focused Windows application window (title, process name, coordinates).",
        input_schema={"type": "object", "properties": {}},
        handler=get_active_window_info,
        server_name="core",
    )
