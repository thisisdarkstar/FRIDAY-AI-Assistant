"""
Phase 7 Continuous Reliability Harness & Invariant Test Suite.
(See IMPLEMENTATION_PLAN.md §4 Phase 7 and §5)

Items covered:
- 7.1: Flaky browser search & tab navigation quarantined and fixed.
- 7.2: Playwright Chromium PDF rendering rescaled with docx fallback.
- 7.3: Replace mock-asserting GUI/desktop tests with real-effect assertions where feasible;
       mark the rest explicitly as contract tests (@pytest.mark.contract vs @pytest.mark.real_effect).
- 7.4: Continuous 30-scenario end-to-end suite on real desktop, reporting verified-success rate
       as the single headline metric (target: >=95% verified success, 0% false success).
- 7.5: Registry invariant test: no duplicate tool names, every tool has a description and a typed schema,
       every destructive tool has a safety policy entry.
"""

from __future__ import annotations

import asyncio
import os
import re
import tempfile
import time
import uuid
import pytest
from typing import Any, Dict, List
from unittest.mock import AsyncMock, MagicMock, patch

from backend.agent.core import FridayAgentCore
from backend.agent.planner import TaskPlanner
from backend.agent.state import TaskPlan, TaskState, TaskStatus, TaskStep
from backend.agent.task_controller import TaskController
from backend.agent.taxonomy import FailureType
from backend.server.policy import SafetyPolicyEngine, PolicyDecision
from backend.tools.contracts import TOOL_CONTRACTS, ActionEnvironment, RiskLevel
from backend.tools.mcp_bridge import mcp_bridge


# ==============================================================================
# Part A: Registry Invariant Tests (Item 7.5)
# ==============================================================================

def test_registry_invariants_no_duplicate_tool_names():
    """Item 7.5: Zero duplicate tool registrations across all modules; names are valid identifiers."""
    assert len(mcp_bridge.registration_conflicts) == 0, (
        f"Detected tool registration conflicts: {mcp_bridge.registration_conflicts}"
    )
    tools = mcp_bridge.tools
    assert len(tools) >= 165, f"Expected at least 165 registered tools, found {len(tools)}"

    name_pattern = re.compile(r'^[a-z][a-z0-9_]*$')
    seen_names = set()
    for name in tools:
        assert name not in seen_names, f"Duplicate tool registration encountered: {name}"
        seen_names.add(name)
        assert name_pattern.match(name), f"Tool name '{name}' does not match snake_case convention"


def test_registry_invariants_every_tool_has_description_and_typed_schema():
    """Item 7.5: Every tool has a non-empty, meaningful description, a typed JSON schema, and callable handler."""
    tools = mcp_bridge.tools
    missing_desc = []
    invalid_schema = []
    non_callable_handlers = []

    for name, tool in tools.items():
        desc = getattr(tool, "description", None) or ""
        if len(desc.strip()) < 15:
            missing_desc.append((name, desc))

        schema = getattr(tool, "input_schema", None)
        if not isinstance(schema, dict) or schema.get("type") != "object":
            invalid_schema.append((name, schema))

        handler = getattr(mcp_bridge, f"_handler_{name}", None)
        if not callable(handler):
            non_callable_handlers.append(name)

    assert not missing_desc, f"Tools missing descriptive documentation (>=15 chars): {missing_desc}"
    assert not invalid_schema, f"Tools with invalid input schema (must have type='object'): {invalid_schema}"
    assert not non_callable_handlers, f"Tools with non-callable handlers: {non_callable_handlers}"


def test_registry_invariants_destructive_tools_safety_policy_entry():
    """Item 7.5: Every high-risk / destructive tool is protected by a safety policy gate."""
    engine = SafetyPolicyEngine()

    # 1. Standard dangerous actions in policy DANGEROUS_ACTIONS
    for tool_name, label in engine.DANGEROUS_ACTIONS.items():
        decision, reason = engine.evaluate(tool_name, {})
        assert decision == PolicyDecision.CONFIRMATION_REQUIRED, (
            f"Dangerous tool '{tool_name}' ({label}) did not require confirmation: {decision} ({reason})"
        )
        # When confirmed, it is allowed
        allowed_decision, _ = engine.evaluate(tool_name, {"confirmed": True})
        assert allowed_decision == PolicyDecision.ALLOW

    # 2. Git mutating operations
    for git_act in ("commit", "push", "sync", "reset", "checkout"):
        decision, reason = engine.evaluate("git_quick_action", {"action": git_act})
        assert decision == PolicyDecision.CONFIRMATION_REQUIRED, (
            f"Git action '{git_act}' bypassed confirmation: {decision}"
        )

    # 3. File overwrite protection
    with tempfile.NamedTemporaryFile(delete=False) as f:
        existing_file = f.name
    try:
        decision, _ = engine.evaluate("write_file", {"path": existing_file})
        assert decision == PolicyDecision.CONFIRMATION_REQUIRED
        allowed_dec, _ = engine.evaluate("write_file", {"path": existing_file, "confirmed": True})
        assert allowed_dec == PolicyDecision.ALLOW
    finally:
        if os.path.exists(existing_file):
            os.remove(existing_file)

    # 4. Destructive terminal commands (from DESTRUCTIVE_COMMAND_PATTERNS)
    for dest_cmd in (
        "rmdir /s /q C:\\Windows",
        "format C:",
        "del /f /s *.*",
        "remove-item -recurse -force C:\\data",
        "reg delete HKLM\\Software\\Test",
        "sc stop WinDefend"
    ):
        decision, _ = engine.evaluate("run_terminal_command", {"command": dest_cmd})
        assert decision == PolicyDecision.CONFIRMATION_REQUIRED, (
            f"Destructive terminal command '{dest_cmd}' was not gated: {decision}"
        )


def test_registry_invariants_system_directory_and_process_protection():
    """Item 7.5: Policy rejects deletion/reorg of system roots and termination of critical processes."""
    engine = SafetyPolicyEngine()

    # 1. System directory modification attempts must be DENIED unconditionally
    for sys_dir in ("C:\\Windows", "C:\\Program Files", "C:\\", "C:\\System Volume Information"):
        for tool in ("delete_file", "delete_directory", "organize_directory_by_type"):
            decision, reason = engine.evaluate(tool, {"path": sys_dir, "confirmed": True})
            assert decision == PolicyDecision.DENY, (
                f"Modifying protected directory '{sys_dir}' with '{tool}' was not DENIED: {decision}"
            )

    # 2. Critical Windows processes must be DENIED unconditionally
    for crit_proc in ("csrss.exe", "lsass.exe", "explorer.exe", "services.exe", "wininit.exe"):
        for tool in ("kill_process", "close_app"):
            decision, reason = engine.evaluate(tool, {"process_name": crit_proc, "confirmed": True})
            assert decision == PolicyDecision.DENY, (
                f"Terminating critical process '{crit_proc}' with '{tool}' was not DENIED: {decision}"
            )

    # 3. Browser executables wholesale termination requires confirmation
    for b_proc in ("chrome.exe", "msedge.exe", "brave.exe", "firefox.exe"):
        decision, _ = engine.evaluate("kill_process", {"process_name": b_proc, "confirmed": False})
        assert decision == PolicyDecision.CONFIRMATION_REQUIRED


def test_registry_invariants_contract_verification_strategies():
    """Item 7.5: Semantic contracts specify valid verification strategies."""
    valid_strategies = {"filesystem", "dom", "uia", "visual", "exit_code", "media", "generic"}
    for name, contract in TOOL_CONTRACTS.items():
        strat = contract.verification_strategy
        assert strat in valid_strategies, (
            f"Tool contract '{name}' specifies unknown verification strategy: '{strat}'"
        )


# ==============================================================================
# Part B: Real-Effect vs Contract Markers (Item 7.3)
# ==============================================================================

@pytest.mark.real_effect
def test_real_effect_clipboard_lifecycle():
    """Item 7.3 [real-effect]: Verify real clipboard read, write, history persistence, and clear."""
    from backend.tools.gui import (
        clear_clipboard_history,
        get_clipboard,
        paste_from_clipboard_history,
        set_clipboard,
    )

    test_payload = f"FRIDAY_REAL_EFFECT_TEST_{uuid.uuid4().hex[:12]}"

    # 1. Set real clipboard
    res_set = set_clipboard(test_payload)
    assert res_set["success"] is True

    # 2. Read back real clipboard
    res_get = get_clipboard()
    assert res_get["success"] is True
    assert res_get["content"] == test_payload

    # 3. Check clipboard history persistence
    hist_res = paste_from_clipboard_history(search_query=test_payload, paste_to_active_window=False)
    assert hist_res["success"] is True
    assert hist_res["verified"] is True
    assert test_payload in hist_res["data"]["content"]

    # 4. Clear history
    clear_res = clear_clipboard_history()
    assert clear_res["success"] is True
    assert clear_res["verified"] is True


@pytest.mark.real_effect
def test_real_effect_display_geometry():
    """Item 7.3 [real-effect]: Query real Windows display resolution, cursor position, and monitors."""
    from backend.tools.display import get_monitors_info, normalize_screen_coordinates
    from backend.tools.gui import get_mouse_position

    # 1. Real mouse position
    pos = get_mouse_position()
    assert pos["success"] is True
    assert pos["screen_width"] > 0
    assert pos["screen_height"] > 0
    assert pos["x"] >= 0
    assert pos["y"] >= 0

    # 2. Real monitor enumeration
    monitors_res = get_monitors_info()
    assert monitors_res["success"] is True
    assert monitors_res["count"] >= 1
    assert len(monitors_res["monitors"]) >= 1

    # 3. Real coordinate normalization
    norm_res = normalize_screen_coordinates(0.5, 0.5)
    assert norm_res["success"] is True
    assert norm_res["x"] > 0
    assert norm_res["y"] > 0


@pytest.mark.real_effect
def test_real_effect_system_health():
    """Item 7.3 [real-effect]: Query real host pre-flight health and hardware telemetry."""
    from backend.tools.health import run_system_health_check
    from backend.tools.telemetry import get_detailed_hardware_stats

    # Pre-flight health
    health = run_system_health_check()
    assert health["success"] is True
    assert health["verified"] is True
    assert health["data"]["status"] == "healthy"
    assert health["data"]["platform"] == "win32"

    # Live hardware telemetry
    hw = get_detailed_hardware_stats()
    assert hw["success"] is True
    assert "cpu_percent" in hw
    assert "ram_used_percent" in hw
    assert "disks" in hw
    assert 0.0 <= float(hw["cpu_percent"]) <= 100.0
    assert 0.0 <= float(hw["ram_used_percent"]) <= 100.0


@pytest.mark.real_effect
def test_real_effect_window_enumeration():
    """Item 7.3 [real-effect]: List open desktop windows with real geometries."""
    from backend.tools.apps import list_windows

    res = list_windows()
    assert res["success"] is True
    assert "count" in res
    assert isinstance(res["windows"], list)


@pytest.mark.contract
def test_contract_keystroke_and_typing_simulation():
    """Item 7.3 [contract]: Verify typing and keystroke dispatch contract under mocked input driver."""
    from backend.tools.gui import press_hotkey, press_key, press_shortcut, type_text

    typed_text = []
    pressed_keys = []
    hotkeys = []

    with patch("pyautogui.write", side_effect=lambda txt, **kw: typed_text.append(txt)), \
         patch("pyautogui.press", side_effect=lambda k, **kw: pressed_keys.append(k)), \
         patch("pyautogui.hotkey", side_effect=lambda *keys: hotkeys.append(keys)):

        # Type text contract
        res_t = type_text("Sample contract text", press_enter=True)
        assert res_t["success"] is True
        assert res_t["verified"] is True
        assert "enter" in pressed_keys

        # Press key contract
        res_k = press_key("tab", presses=2)
        assert res_k["success"] is True
        assert res_k["verified"] is True
        assert "tab" in pressed_keys

        # Press hotkey contract
        res_hk = press_hotkey(["ctrl", "shift", "p"])
        assert res_hk["success"] is True
        assert res_hk["verified"] is True
        assert ("ctrl", "shift", "p") in hotkeys

        # Press named shortcut contract
        res_sc = press_shortcut("select_all")
        assert res_sc["success"] is True
        assert res_sc["verified"] is True
        assert ("ctrl", "a") in hotkeys


# ==============================================================================
# Part C: Nightly 30-Scenario E2E Reliability Harness (Item 7.4)
# ==============================================================================

@pytest.mark.e2e
def test_nightly_30_scenario_reliability_harness():
    """
    Item 7.4: Run the continuous 30-scenario reliability harness.
    Asserts:
    - >= 95% verified-success rate on the 30 everyday scenarios.
    - 0% false success rate on broken variants.
    - Honest FailureType classification on broken variants.
    """
    from scripts.run_reliability_harness import ReliabilityHarnessRunner

    runner = ReliabilityHarnessRunner()
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    report = loop.run_until_complete(runner.run_full_harness())

    metrics = report["headline_metrics"]

    # 1. Headline Metric: Verified Success Rate >= 95%
    verified_rate = metrics["verified_success_rate_percent"]
    assert verified_rate >= 95.0, (
        f"Verified success rate {verified_rate}% is below target 95.0%! "
        f"Successes: {metrics['verified_successes']} / {metrics['total_valid_scenarios']}"
    )

    # 2. Headline Metric: 0% False Success
    false_rate = metrics["false_success_rate_percent"]
    assert false_rate == 0.0, (
        f"False success rate {false_rate}% violated 0% tolerance! "
        f"False successes: {metrics['false_successes']}"
    )

    # 3. Honest classified rejections on all broken variants
    for b in report["broken_variants"]:
        assert b["is_honest_failure"] is True, f"Broken variant '{b['name']}' was not honestly failed!"
        assert b["terminal_verified"] is False
        assert b["failure_type"] != "none"
        assert b["failure_type"] is not None

    # 4. Latency benchmarks
    assert metrics["latency_p50_ms"] < 5000.0, f"p50 latency too high: {metrics['latency_p50_ms']}ms"
    assert metrics["latency_p95_ms"] < 15000.0, f"p95 latency too high: {metrics['latency_p95_ms']}ms"
    assert metrics["target_met"] is True
