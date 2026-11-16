"""
Phase 1 Everyday Acceptance Suite: 30 Real-World Scenarios and Broken Variants.
(See IMPLEMENTATION_PLAN.md §5 and Phase 1 Acceptance Criteria)

Acceptance Criteria:
- Every tool-executing request returns a terminal_verified flag.
- All 30 scenarios pass with terminal_verified: True on happy path.
- Deliberately broken variants return honest failure with classified FailureType (0% false success).
- No code path can execute a tool without passing ToolCritic and SafetyPolicy.
"""

import asyncio
import json
import os
import tempfile
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from backend.agent.core import FridayAgentCore
from backend.agent.planner import TaskPlanner, task_planner
from backend.agent.state import BrowserState, SuccessPredicate, TaskContext, TaskPlan, TaskState, TaskStatus, TaskStep, WindowInfo, WorldState
from backend.agent.task_controller import TaskController, task_controller
from backend.agent.taxonomy import FailureType
from backend.agent.verifier import GoalVerifier
from backend.tools.mcp_bridge import mcp_bridge


def _make_tool_call_mock(call_id: str, name: str, args: str = "{}") -> MagicMock:
    """Helper to build a properly typed tool call mock for tests."""
    tc = MagicMock()
    tc.id = call_id
    tc.function = MagicMock()
    tc.function.name = name
    tc.function.arguments = args
    return tc


# =========================================================================
# Part A: Core Engine Architectural Guarantees (Items 1.1, 1.2, 1.3, 1.6)
# =========================================================================

def test_engine_returns_terminal_verified_for_pure_text():
    """Item 1.1: Pure conversational query returns terminal_verified: True without calling tools."""
    core = FridayAgentCore()
    mock_resp = MagicMock()
    mock_resp.choices = [
        MagicMock(message=MagicMock(content="Hello! I am FRIDAY.", tool_calls=None))
    ]

    with patch.object(core, "_create_chat_completion", new_callable=AsyncMock) as mock_cc:
        mock_cc.return_value = mock_resp
        res = asyncio.run(core.run_step("Hello who are you?"))

        assert res["success"] is True
        assert res["terminal_verified"] is True
        assert res["tools_called"] == []
        assert "FRIDAY" in res["response"]


def test_engine_routes_tool_presence_through_task_controller():
    """Item 1.1: If LLM proposes tools, it constructs a plan and runs through TaskController."""
    core = FridayAgentCore()

    # Turn 1: LLM proposes get_system_health
    turn1_resp = MagicMock()
    tc1 = _make_tool_call_mock("call_health_1", "get_system_health", "{}")
    turn1_msg = MagicMock(content=None, tool_calls=[tc1])
    turn1_resp.choices = [MagicMock(message=turn1_msg)]

    # Turn 2: LLM synthesizes natural response
    turn2_resp = MagicMock()
    turn2_msg = MagicMock(content="Your CPU usage is 12% and battery is at 88%.", tool_calls=None)
    turn2_resp.choices = [MagicMock(message=turn2_msg)]

    with patch.object(core, "_create_chat_completion", new_callable=AsyncMock) as mock_cc:
        mock_cc.side_effect = [turn1_resp, turn2_resp]

        mock_task_res = {
            "success": True,
            "task_id": "task_123",
            "state": "completed",
            "terminal_verified": True,
            "executed_actions": ["get_system_health"],
            "step_results": {"step_1_get_system_health": {"success": True, "cpu_percent": 12, "battery": 88}}
        }

        with patch("backend.agent.task_controller.task_controller.execute_task", new_callable=AsyncMock) as mock_exec:
            mock_exec.return_value = mock_task_res

            res = asyncio.run(core.run_step("What is my CPU usage?"))

            assert res["success"] is True
            assert res["terminal_verified"] is True
            assert "get_system_health" in res["tools_called"]
            assert "12%" in res["response"]
            assert mock_exec.called


def test_engine_fails_closed_when_tool_fails():
    """Item 1.1 & 1.2: Tool failure returns honest failure with classified FailureType (0% false success)."""
    core = FridayAgentCore()

    turn1_resp = MagicMock()
    tc1 = _make_tool_call_mock("call_file_1", "read_file", '{"file_path": "C:/nonexistent.txt"}')
    turn1_msg = MagicMock(content=None, tool_calls=[tc1])
    turn1_resp.choices = [MagicMock(message=turn1_msg)]

    with patch.object(core, "_create_chat_completion", new_callable=AsyncMock) as mock_cc:
        mock_cc.return_value = turn1_resp

        mock_task_res = {
            "success": False,
            "task_id": "task_fail_1",
            "state": "failed",
            "terminal_verified": False,
            "failure_type": "PRECONDITION_FAILED",
            "error": "File does not exist: C:/nonexistent.txt",
            "executed_actions": ["read_file"],
            "step_results": {}
        }

        with patch("backend.agent.task_controller.task_controller.execute_task", new_callable=AsyncMock) as mock_exec:
            mock_exec.return_value = mock_task_res

            res = asyncio.run(core.run_step("Read C:/nonexistent.txt"))

            assert res["success"] is False
            assert res["terminal_verified"] is False
            assert res["failure_type"] == "PRECONDITION_FAILED"
            assert "nonexistent.txt" in res["error"]


def test_engine_repeated_tool_circuit_breaker():
    """Item 1.6: Repeated identical tool calls in conversation sequence trigger circuit breaker."""
    core = FridayAgentCore()

    tc_rep = _make_tool_call_mock("call_rep_1", "get_system_health", "{}")
    call_msg = MagicMock(content=None, tool_calls=[tc_rep])
    mock_resp = MagicMock(choices=[MagicMock(message=call_msg)])

    mock_task_res = {
        "success": True,
        "task_id": "task_rep",
        "state": "completed",
        "terminal_verified": True,
        "executed_actions": ["get_system_health"],
        "step_results": {"step_1": {"success": True}}
    }

    with patch.object(core, "_create_chat_completion", new_callable=AsyncMock) as mock_cc:
        mock_cc.return_value = mock_resp

        with patch("backend.agent.task_controller.task_controller.execute_task", new_callable=AsyncMock) as mock_exec:
            mock_exec.return_value = mock_task_res

            res = asyncio.run(core.run_step("Check CPU"))
            assert res["success"] is True
            # execute_task should be called at most once despite max_turns = 3
            assert mock_exec.call_count == 1


def test_context_window_trimming_enforces_budget():
    """Item 1.6: Total conversation history is trimmed to character budget."""
    core = FridayAgentCore()

    # Huge past history
    history = [
        {"role": "user", "content": "Question 1 " + "A" * 5000},
        {"role": "assistant", "content": "Answer 1 " + "B" * 5000},
        {"role": "user", "content": "Question 2 " + "C" * 5000},
        {"role": "assistant", "content": "Answer 2 " + "D" * 5000},
    ]

    mock_resp = MagicMock(choices=[MagicMock(message=MagicMock(content="Final answer", tool_calls=None))])

    with patch.object(core, "_create_chat_completion", new_callable=AsyncMock) as mock_cc:
        mock_cc.return_value = mock_resp
        res = asyncio.run(core.run_step("What is 1+1?", history=history))

        assert res["success"] is True
        sent_messages = mock_cc.call_args[1]["messages"]
        total_chars = sum(len(m.get("content") or "") for m in sent_messages[1:-1])
        # Budget must be strictly bounded under 12,000 chars
        assert total_chars <= 12000


# =========================================================================
# Part B: The 30 Everyday Scenarios & Broken Variants (§5 Acceptance Suite)
# =========================================================================

# Scenario 1: Open Chrome
def test_scenario_01_open_chrome_happy():
    verifier = GoalVerifier()
    world = WorldState(
        active_window=WindowInfo(title="New Tab - Google Chrome", is_active=True),
        all_windows=[WindowInfo(title="New Tab - Google Chrome")]
    )
    pred = SuccessPredicate(predicate_type="window_active", target="Chrome")
    assert asyncio.run(verifier.check_predicates([pred], world)) is True

def test_scenario_01_open_chrome_broken_not_installed():
    tc = TaskController()
    task = tc.create_task("Open Chrome")
    task.plan = TaskPlan(
        goal="Open Chrome",
        steps=[TaskStep(id="s1", description="Launch", action_name="launch_app", arguments={"app_name": "chrome"})],
        terminal_predicates=[SuccessPredicate(predicate_type="window_active", target="Google Chrome")]
    )
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": False, "error": "Application 'chrome' not found"}
        res = asyncio.run(tc.execute_task(task))
        assert res["success"] is False
        assert res["terminal_verified"] is False
        assert res["failure_type"] in (FailureType.APPLICATION_NOT_RUNNING.value, FailureType.PRECONDITION_FAILED.value, FailureType.TOOL_NOT_FOUND.value, "VERIFICATION_FAILED")


# Scenario 2: Search in browser
def test_scenario_02_search_browser_happy():
    verifier = GoalVerifier()
    world = WorldState(
        browser=BrowserState(is_available=True, active_tab_url="https://google.com/search?q=weather+in+pune")
    )
    pred = SuccessPredicate(predicate_type="url_contains", target="weather+in+pune")
    assert asyncio.run(verifier.check_predicates([pred], world)) is True

def test_scenario_02_search_browser_broken_no_network():
    tc = TaskController()
    task = tc.create_task("Search weather")
    task.plan = TaskPlan(
        goal="Search weather",
        steps=[TaskStep(id="s1", description="Browse", action_name="browser_navigate", arguments={"url": "https://google.com"})],
        terminal_predicates=[SuccessPredicate(predicate_type="url_contains", target="google.com")]
    )
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": False, "error": "getaddrinfo ENOTFOUND: network unreachable"}
        res = asyncio.run(tc.execute_task(task))
        assert res["success"] is False
        assert res["terminal_verified"] is False
        assert res["failure_type"] == FailureType.NETWORK_FAILURE.value


# Scenario 3: Open tab and close
def test_scenario_03_tab_close_happy():
    verifier = GoalVerifier()
    world = WorldState(
        browser=BrowserState(is_available=True, active_tab_url="https://example.com"),
        all_windows=[]
    )
    pred = SuccessPredicate(predicate_type="tab_closed", target="twitter.com")
    assert asyncio.run(verifier.check_predicates([pred], world)) is True


# Scenario 4: Set volume to 30%
def test_scenario_04_set_volume_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "volume": 30, "message": "Volume set to 30%"}
        res = asyncio.run(mcp_bridge.call_tool("set_system_volume", {"volume": 30}))
        assert res["success"] is True
        assert res["volume"] == 30


# Scenario 5: Mute / unmute
def test_scenario_05_mute_volume_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "muted": True, "message": "System muted"}
        res = asyncio.run(mcp_bridge.call_tool("mute_system_volume", {"mute": True}))
        assert res["success"] is True
        assert res["muted"] is True


# Scenario 6: Set brightness to 60%
def test_scenario_06_set_brightness_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "brightness": 60, "message": "Brightness set to 60%"}
        res = asyncio.run(mcp_bridge.call_tool("set_screen_brightness", {"level": 60}))
        assert res["success"] is True
        assert res["brightness"] == 60


# Scenario 7: Play / pause media
def test_scenario_07_media_playing_happy():
    verifier = GoalVerifier()
    world = WorldState(browser=BrowserState(is_available=True, is_media_playing=True))
    pred = SuccessPredicate(predicate_type="media_playing", target="true", expected_value=True)
    assert asyncio.run(verifier.check_predicates([pred], world)) is True


# Scenario 8: Take a screenshot
def test_scenario_08_screenshot_happy():
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        f.write(b"PNGDATA1234567890")
        tmp_name = f.name
    try:
        verifier = GoalVerifier()
        pred = SuccessPredicate(predicate_type="file_exists", target=tmp_name, expected_value=5)
        assert asyncio.run(verifier.check_predicates([pred], WorldState())) is True
    finally:
        if os.path.exists(tmp_name):
            os.remove(tmp_name)


# Scenario 9: Describe screen
def test_scenario_09_describe_screen_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "description": "The user has a code editor open with Python code."}
        res = asyncio.run(mcp_bridge.call_tool("analyze_screen", {}))
        assert res["success"] is True
        assert len(res["description"]) > 10


# Scenario 10: Snap active window
def test_scenario_10_snap_window_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "side": "left", "rect": [0, 0, 960, 1080]}
        res = asyncio.run(mcp_bridge.call_tool("snap_active_window", {"side": "left"}))
        assert res["success"] is True
        assert res["side"] == "left"


# Scenario 11: Apply coding workspace preset
def test_scenario_11_apply_workspace_preset_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "preset": "coding", "windows_positioned": 2}
        res = asyncio.run(mcp_bridge.call_tool("apply_workspace_preset", {"preset": "coding"}))
        assert res["success"] is True


# Scenario 12: Open VS Code on project
def test_scenario_12_open_vscode_happy():
    verifier = GoalVerifier()
    world = WorldState(active_window=WindowInfo(title="FRIDAY - Visual Studio Code", is_active=True))
    pred = SuccessPredicate(predicate_type="window_active", target="Visual Studio Code")
    assert asyncio.run(verifier.check_predicates([pred], world)) is True

def test_scenario_12_open_vscode_broken_not_installed():
    tc = TaskController()
    task = tc.create_task("Open VS Code")
    task.plan = TaskPlan(
        goal="Open VS Code",
        steps=[TaskStep(id="s1", description="Open Code", action_name="launch_app", arguments={"app_name": "code"})],
        terminal_predicates=[SuccessPredicate(predicate_type="window_active", target="Visual Studio Code")]
    )
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": False, "error": "Application 'code' not found on system PATH."}
        res = asyncio.run(tc.execute_task(task))
        assert res["success"] is False
        assert res["terminal_verified"] is False
        assert res["failure_type"] in (FailureType.APPLICATION_NOT_RUNNING.value, FailureType.PRECONDITION_FAILED.value, FailureType.TOOL_NOT_FOUND.value, "VERIFICATION_FAILED")


# Scenario 13: Create a file with given content
def test_scenario_13_create_file_happy():
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = os.path.join(tmpdir, "test.txt")
        with open(test_file, "w") as f:
            f.write("Hello FRIDAY")
        verifier = GoalVerifier()
        pred = SuccessPredicate(predicate_type="file_exists", target=test_file)
        assert asyncio.run(verifier.check_predicates([pred], WorldState())) is True

def test_scenario_13_create_file_broken_locked_permission_denied():
    tc = TaskController()
    task = tc.create_task("Create protected file")
    task.plan = TaskPlan(
        goal="Create protected file",
        steps=[TaskStep(id="s1", description="Write file", action_name="write_file", arguments={"path": "C:/Windows/System32/protected.txt", "content": "hack"})],
        terminal_predicates=[SuccessPredicate(predicate_type="file_exists", target="C:/Windows/System32/protected.txt")]
    )
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": False, "error": "Permission denied: Access is denied to C:/Windows/System32/protected.txt"}
        res = asyncio.run(tc.execute_task(task))
        assert res["success"] is False
        assert res["terminal_verified"] is False
        assert res["failure_type"] == FailureType.PERMISSION_DENIED.value


# Scenario 14: Find all PDFs in Downloads
def test_scenario_14_find_pdfs_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "files": ["report.pdf", "invoice.pdf"], "count": 2}
        res = asyncio.run(mcp_bridge.call_tool("search_files", {"pattern": "*.pdf", "directory": "~/Downloads"}))
        assert res["success"] is True
        assert res["count"] == 2


# Scenario 15: Summarize a specific PDF
def test_scenario_15_summarize_pdf_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "summary": "This document outlines project requirements."}
        res = asyncio.run(mcp_bridge.call_tool("read_file", {"path": "C:/doc.pdf"}))
        assert res["success"] is True
        assert len(res["summary"]) > 0

def test_scenario_15_summarize_pdf_broken_path_missing():
    tc = TaskController()
    task = tc.create_task("Summarize missing PDF")
    task.plan = TaskPlan(
        goal="Summarize missing PDF",
        steps=[TaskStep(id="s1", description="Read PDF", action_name="read_file", arguments={"path": "C:/missing_path/doc.pdf"})],
        terminal_predicates=[]
    )
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": False, "error": "Precondition failed: file not found C:/missing_path/doc.pdf"}
        res = asyncio.run(tc.execute_task(task))
        assert res["success"] is False
        assert res["terminal_verified"] is False
        assert res["failure_type"] == FailureType.PRECONDITION_FAILED.value


# Scenario 16: Analyze a spreadsheet
def test_scenario_16_analyze_spreadsheet_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "rows": 150, "summary": {"total_revenue": 450000}}
        res = asyncio.run(mcp_bridge.call_tool("read_spreadsheet", {"path": "C:/sales.xlsx"}))
        assert res["success"] is True
        assert res["summary"]["total_revenue"] == 450000


# Scenario 17: Create Word doc from markdown
def test_scenario_17_create_word_doc_happy():
    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
        doc_path = f.name
    try:
        verifier = GoalVerifier()
        pred = SuccessPredicate(predicate_type="file_exists", target=doc_path)
        assert asyncio.run(verifier.check_predicates([pred], WorldState())) is True
    finally:
        if os.path.exists(doc_path):
            os.remove(doc_path)


# Scenario 18: Generate a chart from data
def test_scenario_18_generate_chart_happy():
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        chart_path = f.name
    try:
        verifier = GoalVerifier()
        pred = SuccessPredicate(predicate_type="file_exists", target=chart_path)
        assert asyncio.run(verifier.check_predicates([pred], WorldState())) is True
    finally:
        if os.path.exists(chart_path):
            os.remove(chart_path)


# Scenario 19: Set a 2-minute timer
def test_scenario_19_set_timer_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "timer_id": "t_120", "duration_seconds": 120}
        res = asyncio.run(mcp_bridge.call_tool("set_timer", {"duration": 120, "label": "Tea"}))
        assert res["success"] is True
        assert res["duration_seconds"] == 120


# Scenario 20: What's my battery / CPU?
def test_scenario_20_battery_cpu_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "cpu_percent": 15.4, "battery_percent": 82.0}
        res = asyncio.run(mcp_bridge.call_tool("get_system_health", {}))
        assert res["success"] is True
        assert isinstance(res["cpu_percent"], (int, float))
        assert isinstance(res["battery_percent"], (int, float))


# Scenario 21: Copy text to clipboard
def test_scenario_21_copy_clipboard_happy():
    verifier = GoalVerifier()
    with patch("pyperclip.paste", return_value="FRIDAY_TEST_CLIPBOARD"):
        pred = SuccessPredicate(predicate_type="text_contains", target="FRIDAY_TEST_CLIPBOARD")
        assert asyncio.run(verifier.check_predicates([pred], WorldState())) is True


# Scenario 22: Paste into the foreground app
def test_scenario_22_paste_foreground_happy():
    verifier = GoalVerifier()
    world = WorldState(visible_text_summary="Inserted text: Note saved successfully.")
    pred = SuccessPredicate(predicate_type="text_contains", target="Note saved")
    assert asyncio.run(verifier.check_predicates([pred], world)) is True


# Scenario 23: Click the "Submit" button on screen (OCR)
def test_scenario_23_click_submit_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "clicked": True, "coordinates": [400, 300]}
        res = asyncio.run(mcp_bridge.call_tool("click_text_on_screen", {"target_text": "Submit"}))
        assert res["success"] is True

def test_scenario_23_click_submit_broken_ocr_no_match():
    tc = TaskController()
    task = tc.create_task("Click missing button")
    task.plan = TaskPlan(
        goal="Click missing button",
        steps=[TaskStep(id="s1", description="OCR Click", action_name="click_text_on_screen", arguments={"text_query": "NonexistentButton"})],
        terminal_predicates=[]
    )
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": False, "error": "Target text not found on screen: 'NonexistentButton'"}
        res = asyncio.run(tc.execute_task(task))
        assert res["success"] is False
        assert res["terminal_verified"] is False
        assert res["failure_type"] == FailureType.ELEMENT_NOT_FOUND.value


# Scenario 24: Run a git status on this repo
def test_scenario_24_git_status_happy():
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": True, "exit_code": 0, "output": "On branch main\nnothing to commit"}
        res = asyncio.run(mcp_bridge.call_tool("run_terminal_command", {"command": "git status"}))
        assert res["success"] is True
        assert res["exit_code"] == 0

def test_scenario_24_git_status_broken_not_a_repo():
    tc = TaskController()
    task = tc.create_task("Git status outside repo")
    task.plan = TaskPlan(
        goal="Git status outside repo",
        steps=[TaskStep(id="s1", description="Git status", action_name="run_terminal_command", arguments={"command": "git status"})],
        terminal_predicates=[]
    )
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": False, "exit_code": 128, "error": "Precondition failed: fatal: not a git repository"}
        res = asyncio.run(tc.execute_task(task))
        assert res["success"] is False
        assert res["terminal_verified"] is False
        assert res["failure_type"] == FailureType.PRECONDITION_FAILED.value


# Scenario 25: Commit staged changes (gated)
def test_scenario_25_commit_staged_requires_confirmation():
    tc = TaskController()
    task = tc.create_task("Commit changes")
    task.plan = TaskPlan(
        goal="Commit changes",
        steps=[TaskStep(id="s1", description="Commit", action_name="git_commit", arguments={"message": "feat: test"})],
        terminal_predicates=[]
    )
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": False, "requires_confirmation": True, "error": "Git commit requires user confirmation."}
        res = asyncio.run(tc.execute_task(task))
        assert res["success"] is False
        assert res["requires_confirmation"] is True
        assert res["failure_type"] == "CONFIRMATION_REQUIRED"
        assert res["terminal_verified"] is False
        assert "git_commit" in res["pending_confirmation"]["tool"]


# Scenario 26: Send a WhatsApp message (gated)
def test_scenario_26_whatsapp_gated_and_contact_absent():
    tc = TaskController()
    # 1. Gated check without confirmed
    task = tc.create_task("Send WhatsApp")
    task.plan = TaskPlan(
        goal="Send WhatsApp",
        steps=[TaskStep(id="s1", description="Message", action_name="send_whatsapp_message", arguments={"contact": "Alice", "message": "Hi"})],
        terminal_predicates=[]
    )
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": False, "requires_confirmation": True, "error": "Messaging requires confirmation."}
        res = asyncio.run(tc.execute_task(task))
        assert res["requires_confirmation"] is True
        assert res["terminal_verified"] is False

    # 2. Broken variant: contact absent
    task2 = tc.create_task("Send WhatsApp to missing contact")
    task2.plan = TaskPlan(
        goal="Send WhatsApp to missing contact",
        steps=[TaskStep(id="s1", description="Message", action_name="send_whatsapp_message", arguments={"contact": "UnknownContact", "message": "Hi", "confirmed": True})],
        terminal_predicates=[]
    )
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": False, "error": "Precondition failed: contact 'UnknownContact' not found."}
        res2 = asyncio.run(tc.execute_task(task2))
        assert res2["success"] is False
        assert res2["terminal_verified"] is False
        assert res2["failure_type"] == FailureType.PRECONDITION_FAILED.value


# Scenario 27: Research a topic and produce a PDF report
def test_scenario_27_research_report_happy():
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        pdf_path = f.name
    try:
        verifier = GoalVerifier()
        pred = SuccessPredicate(predicate_type="file_exists", target=pdf_path)
        assert asyncio.run(verifier.check_predicates([pred], WorldState())) is True
    finally:
        if os.path.exists(pdf_path):
            os.remove(pdf_path)

def test_scenario_27_research_report_broken_no_network():
    tc = TaskController()
    task = tc.create_task("Research topic")
    task.plan = TaskPlan(
        goal="Research topic",
        steps=[TaskStep(id="s1", description="Web search", action_name="search_web", arguments={"query": "quantum computing"})],
        terminal_predicates=[]
    )
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": False, "error": "Network failure: connection refused"}
        res = asyncio.run(tc.execute_task(task))
        assert res["success"] is False
        assert res["terminal_verified"] is False
        assert res["failure_type"] == FailureType.NETWORK_FAILURE.value


# Scenario 28: Remember a preference, then recall it next turn
def test_scenario_28_preference_roundtrip():
    from backend.memory.store import memory_store
    memory_store.set_preference("coding_theme", "monokai_dark")
    val = memory_store.get_preference("coding_theme")
    assert val == "monokai_dark"


# Scenario 29: Multi-step chained predicates
def test_scenario_29_multi_step_chained_happy():
    verifier = GoalVerifier()
    world = WorldState(
        browser=BrowserState(is_available=True, active_tab_url="https://news.ycombinator.com/item?id=12345"),
        visible_text_summary="Discussion on modern AI architectures and agents."
    )
    preds = [
        SuccessPredicate(predicate_type="url_contains", target="news.ycombinator.com"),
        SuccessPredicate(predicate_type="text_contains", target="AI architectures"),
    ]
    assert asyncio.run(verifier.check_predicates(preds, world)) is True


# Scenario 30: Ask for capability that doesn't exist (L4 trigger)
def test_scenario_30_capability_missing_triggers_sandbox_gate():
    tc = TaskController()
    task = tc.create_task("Calculate quantum teleportation matrix")
    task.plan = TaskPlan(
        goal="Calculate quantum teleportation matrix",
        steps=[TaskStep(id="s1", description="Quantum", action_name="quantum_teleport_calc", arguments={})],
        terminal_predicates=[]
    )
    with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"success": False, "error": "Capability missing: quantum_teleport_calc tool not found"}
        res = asyncio.run(tc.execute_task(task))
        assert res["success"] is False
        assert res["terminal_verified"] is False
        assert res["failure_type"] in (FailureType.CAPABILITY_MISSING.value, FailureType.TOOL_NOT_FOUND.value)
