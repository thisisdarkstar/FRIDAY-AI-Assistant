"""
Unit tests for Pre-Execution Tool Critic and Domain-Scoped Tool Exposure.
"""

import pytest
from backend.agent.critic import ToolCritic, DomainToolScoper, CriticVerdict
from backend.agent.contracts import ActionEnvironment, RiskLevel
from backend.agent.taxonomy import FailureType


def test_tool_critic_safety_filter():
    """Verify ToolCritic blocks dangerous or destructive commands."""
    critic = ToolCritic()

    # Blocked: rm -rf /
    verdict1 = critic.validate_tool_call("shell_run", {"command": "rm -rf /"})
    assert verdict1.approved is False
    assert verdict1.failure_type == FailureType.SAFETY_BLOCKED
    assert verdict1.risk_level == RiskLevel.CRITICAL

    # Blocked: format C:
    verdict2 = critic.validate_tool_call("shell_run", {"command": "format C:"})
    assert verdict2.approved is False
    assert verdict2.failure_type == FailureType.SAFETY_BLOCKED

    # Blocked: delete_file on system directory
    verdict3 = critic.validate_tool_call("delete_file", {"path": "C:\\Windows\\System32"})
    assert verdict3.approved is False
    assert verdict3.failure_type == FailureType.SAFETY_BLOCKED

    # Safe: harmless shell command
    verdict4 = critic.validate_tool_call("shell_run", {"command": "Get-Process"})
    assert verdict4.approved is True
    assert verdict4.failure_type is None


def test_tool_critic_tool_existence():
    """Verify ToolCritic rejects unregistered/hallucinated tools."""
    critic = ToolCritic()
    verdict = critic.validate_tool_call("hallucinated_magic_tool", {"arg": "val"})
    assert verdict.approved is False
    assert verdict.failure_type == FailureType.TOOL_NOT_FOUND


def test_tool_critic_argument_validation():
    """Verify ToolCritic enforces parameter presence and types."""
    critic = ToolCritic()

    # Missing required parameter
    verdict_missing = critic.validate_tool_call("browser_navigate", {})
    assert verdict_missing.approved is False
    assert verdict_missing.failure_type == FailureType.INVALID_INPUT
    assert "url" in verdict_missing.reason

    # Empty required parameter
    verdict_empty = critic.validate_tool_call("browser_navigate", {"url": "   "})
    assert verdict_empty.approved is False
    assert verdict_empty.failure_type == FailureType.INVALID_INPUT

    # Valid arguments
    verdict_valid = critic.validate_tool_call("browser_navigate", {"url": "https://google.com"})
    assert verdict_valid.approved is True
    assert verdict_valid.sanitized_arguments["url"] == "https://google.com"


def test_domain_tool_scoper():
    """Verify DomainToolScoper scopes tools to active domains."""
    browser_tools = DomainToolScoper.get_scoped_tools("Search YouTube for jazz music")
    envs = {t.environment for t in browser_tools}
    # Note: Search YouTube matches browser domain
    assert ActionEnvironment.BROWSER in envs

    desktop_tools = DomainToolScoper.get_scoped_tools("desktop GUI automation")
    envs_desktop = {t.environment for t in desktop_tools}
    assert ActionEnvironment.DESKTOP in envs_desktop

    terminal_tools = DomainToolScoper.get_scoped_tools("terminal command")
    envs_term = {t.environment for t in terminal_tools}
    assert ActionEnvironment.TERMINAL in envs_term
