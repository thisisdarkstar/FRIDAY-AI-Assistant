"""Typed action plan contract shared by routing and model classification."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import shlex
from typing import Any


_GROUPED_INTENTS = {
    "automation",
    "clipboard",
    "code",
    "content",
    "download",
    "files",
    "memory",
    "reminder",
    "screenshot",
    "search",
    "system",
    "window",
}

_CONFIRMATION_TOOLS = {
    "delete_all_screenshots",
    "delete_file",
    "delete_screenshot",
    "delete_screenshot_index",
    "hibernate_pc",
    "restart_pc",
    "shutdown_pc",
    "sleep_pc",
}

_CONFIRMATION_ACTIONS = {
    "screenshot delete_all_screenshots",
    "screenshot delete_screenshot",
    "system hibernate_pc",
    "system restart_pc",
    "system shutdown_pc",
    "system sleep_pc",
}

_DESTRUCTIVE_KEYS = {"backspace", "delete"}


@dataclass(frozen=True)
class ActionPlan:
    """A typed, inspectable representation of a canonical action string."""

    canonical_action: str
    intent: str
    tool: str
    args: tuple[str, ...] = ()
    confidence: str = "medium"
    requires_confirmation: bool = False
    source: str = "unknown"
    reason: str | None = None

    def as_dict(self) -> dict[str, Any]:
        """Return a JSON-friendly representation for logs/API diagnostics."""
        data = asdict(self)
        data["args"] = list(self.args)
        return data


def _split_action(action: str) -> list[str]:
    try:
        return shlex.split(action)
    except ValueError:
        return action.split()


def _requires_confirmation(canonical_action: str, intent: str, tool: str, args: tuple[str, ...]) -> bool:
    normalized = canonical_action.lower().strip()
    if normalized in _CONFIRMATION_ACTIONS:
        return True
    if tool in _CONFIRMATION_TOOLS:
        return True
    if intent == "automation" and tool == "press_key" and args:
        return args[0].lower() in _DESTRUCTIVE_KEYS
    return False


def action_plan_from_canonical(
    canonical_action: str,
    *,
    confidence: str = "medium",
    source: str = "unknown",
    reason: str | None = None,
) -> ActionPlan:
    """Parse a canonical action string into an ActionPlan."""
    canonical_action = (canonical_action or "").strip()
    parts = _split_action(canonical_action)
    if not parts:
        return ActionPlan(
            canonical_action="",
            intent="invalid",
            tool="invalid",
            confidence=confidence,
            source=source,
            reason=reason,
        )

    intent = parts[0]
    if intent in _GROUPED_INTENTS and len(parts) > 1:
        tool = parts[1]
        args = tuple(parts[2:])
    else:
        tool = intent
        args = tuple(parts[1:])

    return ActionPlan(
        canonical_action=canonical_action,
        intent=intent,
        tool=tool,
        args=args,
        confidence=confidence,
        requires_confirmation=_requires_confirmation(canonical_action, intent, tool, args),
        source=source,
        reason=reason,
    )


def action_plans_from_canonical(
    actions: tuple[str, ...] | list[str],
    *,
    confidence: str = "medium",
    source: str = "unknown",
    reason: str | None = None,
) -> tuple[ActionPlan, ...]:
    """Build typed action plans for a sequence of canonical action strings."""
    return tuple(
        action_plan_from_canonical(
            action,
            confidence=confidence,
            source=source,
            reason=reason,
        )
        for action in actions
    )
