"""
Phase 2 Verification Suite: L1 Tool-Level Self-Healing and Contract Invariants
Tests items 2.1 through 2.8 from IMPLEMENTATION_PLAN.md:
- 2.1 Post-action verification inside mcp_bridge.call_tool (consuming verification_strategy)
- 2.2 Eliminate fire-and-forget success in keystroke/messaging tools (gui.py)
- 2.3 Route coordinates through display.normalize_screen_coordinates and multi-monitor DPI
- 2.4 Focus/window assertions before typing (replace blind sleep)
- 2.5 Safety policy gate extensions (messaging, write_file overwrite=False, git write ops, sandbox/tool creation)
- 2.6 Strip 'confirmed' from LLM-issued tool args in core.py and planner.py
- 2.7 Normalize tool result contracts (health, coding, voice tools)
- 2.8 Disambiguate tool descriptions (launch_app, launch_via_windows_search, open_file_with_app)
"""

import asyncio
import os
import tempfile
from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from backend.tools.mcp_bridge import MCPBridge, mcp_bridge
from backend.tools.contracts import TOOL_CONTRACTS, ActionEnvironment, RiskLevel
from backend.server.policy import safety_policy, PolicyDecision
from backend.agent.core import FridayAgentCore
from backend.agent.planner import TaskPlanner
from backend.agent.state import WorldState, WindowInfo
from backend.tools import gui, files, health, coding, voice_tools, apps


# ==============================================================================
# Item 2.1: Post-Action Verification in mcp_bridge.call_tool
# ==============================================================================

@pytest.mark.asyncio
async def test_call_tool_filesystem_write_verification():
    """write_file verifies file existence post-action and returns verified: True."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = os.path.join(tmpdir, "verified_output.txt")
        result = await mcp_bridge.call_tool("write_file", {"path": test_file, "content": "hello verified"})
        assert result["success"] is True
        assert result.get("verified") is True
        assert os.path.exists(test_file)


@pytest.mark.asyncio
async def test_call_tool_filesystem_delete_verification():
    """delete_file verifies absence of target file post-action."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = os.path.join(tmpdir, "to_delete.txt")
        with open(test_file, "w") as f:
            f.write("temporary")

        # Deleting with confirmation must succeed and verify deletion
        result = await mcp_bridge.call_tool("delete_file", {"path": test_file, "confirmed": True})
        assert result["success"] is True
        assert result.get("verified") is True
        assert not os.path.exists(test_file)


@pytest.mark.asyncio
async def test_call_tool_unverified_handler_fails_closed():
    """If a tool handler explicitly returns verified: False, call_tool marks success: False."""
    bridge = MCPBridge()

    def unverified_handler():
        return {"success": True, "verified": False, "message": "Window disappeared"}

    bridge.register_manual_tool(
        name="flaky_action",
        description="A tool that fails verification",
        input_schema={},
        handler=unverified_handler,
    )

    result = await bridge.call_tool("flaky_action", {})
    assert result["success"] is False
    assert result.get("verified") is False
    assert "could not be verified" in result.get("error", "") or "Window disappeared" in result.get("error", "")


@pytest.mark.asyncio
async def test_call_tool_exit_code_strategy_verification():
    """Exit code strategy fails verification when exit code is non-zero."""
    bridge = MCPBridge()

    def process_tool(succeed: bool = True):
        return {"success": True, "exit_code": 0 if succeed else 1}

    bridge.register_manual_tool(
        name="test_process",
        description="Process runner",
        input_schema={},
        handler=process_tool,
        verification_strategy="exit_code",
    )

    # Exit code 0 -> verified: True
    res_ok = await bridge.call_tool("test_process", {"succeed": True})
    assert res_ok["success"] is True
    assert res_ok["verified"] is True

    # Exit code 1 -> verified: False, success: False
    res_fail = await bridge.call_tool("test_process", {"succeed": False})
    assert res_fail["success"] is False
    assert res_fail["verified"] is False


# ==============================================================================
# Item 2.2: Eliminate Fire-and-Forget in Messaging & Keystroke Tools
# ==============================================================================

def test_send_whatsapp_message_fails_when_window_absent():
    """WhatsApp message tool must fail honestly when WhatsApp window is not open."""
    with patch("backend.tools.gui._wait_for_window_active", return_value=None), \
         patch("backend.tools.gui._get_active_window", return_value=None):
        res = gui.send_whatsapp_message("Sam", "Hello!")
        assert res["success"] is False
        assert res["verified"] is False
        assert "WhatsApp application window was not found" in res["error"]


def test_send_telegram_message_fails_when_window_absent():
    """Telegram message tool must fail honestly when Telegram window is not open."""
    with patch("backend.tools.gui._wait_for_window_active", return_value=None), \
         patch("backend.tools.gui._get_active_window", return_value=None):
        res = gui.send_telegram_message("Sam", "Hello!")
        assert res["success"] is False
        assert res["verified"] is False
        assert "Telegram application" in res["error"] or "not found" in res["error"]


def test_compose_email_fails_when_client_absent():
    """Email composition tool must fail honestly when mail client window is absent."""
    with patch("backend.tools.gui._wait_for_window_active", return_value=None), \
         patch("backend.tools.gui._get_active_window", return_value=None), \
         patch("os.startfile"):
        res = gui.compose_email("test@example.com", "Subject", "Body")
        assert res["success"] is False
        assert res["verified"] is False
        assert "window was not found" in res["error"]


def test_type_text_fails_when_no_active_window():
    """type_text must fail honestly if no desktop window has focus."""
    with patch("backend.tools.gui._get_active_window", return_value=None):
        res = gui.type_text("some text")
        assert res["success"] is False
        assert res["verified"] is False
        assert "No active window" in res["error"]


def test_press_shortcut_fails_when_no_active_window():
    """press_shortcut must fail honestly if no desktop window has focus."""
    with patch("backend.tools.gui._get_active_window", return_value=None):
        res = gui.press_shortcut("copy")
        assert res["success"] is False
        assert res["verified"] is False
        assert "No active window" in res["error"]


# ==============================================================================
# Item 2.3: Multi-Monitor & DPI Coordinate Normalization
# ==============================================================================

def test_click_mouse_normalized_coordinates():
    """click_mouse normalizes relative coordinates (0.0 to 1.0) using display mapping."""
    with patch("backend.tools.display.normalize_screen_coordinates", return_value={"success": True, "x": 960, "y": 540}) as mock_norm, \
         patch("pyautogui.click") as mock_click:
        res = gui.click_mouse(x=0.5, y=0.5, monitor_index=0)
        assert res["success"] is True
        assert res["verified"] is True
        mock_norm.assert_called_once_with(0.5, 0.5, monitor_index=0)
        mock_click.assert_called_once_with(x=960, y=540, clicks=1, button="left")


def test_click_text_on_screen_uses_dpi_scaling():
    """click_text_on_screen applies DPI scale factor and multi-monitor grab."""
    fake_img = MagicMock()
    fake_img.size = (1920, 1080)
    fake_img.width = 1920
    fake_img.height = 1080

    ocr_data = {
        "text": ["", "Submit", ""],
        "left": [0, 100, 0],
        "top": [0, 200, 0],
        "width": [0, 50, 0],
        "height": [0, 20, 0],
        "conf": [0, 90, 0],
    }

    mock_monitors_res = {"primary_monitor": {"scale_factor": 1.5}}

    with patch("PIL.ImageGrab.grab", return_value=fake_img) as mock_grab, \
         patch("pytesseract.image_to_data", return_value=ocr_data), \
         patch("backend.tools.display.get_monitors_info", return_value=mock_monitors_res), \
         patch("pyautogui.size", return_value=(1280, 720)), \
         patch("pyautogui.click") as mock_click:
        from backend.tools import vision
        res = vision.click_text_on_screen("Submit")
        assert res["success"] is True
        mock_grab.assert_called_once_with(all_screens=True)
        # Scaled coordinates: (100 + 25) / 1.5 = 83, (200 + 10) / 1.5 = 140
        mock_click.assert_called_once_with(83, 140, clicks=1)


# ==============================================================================
# Item 2.4: Focus/Window Assertions Before Typing
# ==============================================================================

def test_type_text_asserts_active_window():
    """type_text asserts active window title before dispatching keystrokes."""
    fake_win = MagicMock()
    fake_win.title = "Notepad - Untitled"

    with patch("backend.tools.gui._get_active_window", return_value=fake_win), \
         patch("pyautogui.write") as mock_write:
        res = gui.type_text("hello world")
        assert res["success"] is True
        assert res["verified"] is True
        assert "Notepad" in res["message"]
        assert res["data"]["window"] == fake_win.title
        mock_write.assert_called_once()


# ==============================================================================
# Item 2.5: Safety Policy Gate Extensions
# ==============================================================================

def test_safety_policy_messaging_requires_confirmation():
    """Sending messaging actions must require confirmation."""
    dec, reason = safety_policy.evaluate("send_whatsapp_message", {"recipient": "Sam", "message": "Hi"})
    assert dec == PolicyDecision.CONFIRMATION_REQUIRED

    dec, reason = safety_policy.evaluate("send_telegram_message", {"recipient": "Sam", "message": "Hi"})
    assert dec == PolicyDecision.CONFIRMATION_REQUIRED

    dec, reason = safety_policy.evaluate("compose_email", {"recipient": "sam@test.com", "subject": "Hi"})
    assert dec == PolicyDecision.CONFIRMATION_REQUIRED


def test_safety_policy_code_execution_requires_confirmation():
    """Executing sandboxed python or creating new tools requires confirmation."""
    dec, reason = safety_policy.evaluate("execute_sandboxed_python", {"code": "print(1)"})
    assert dec == PolicyDecision.CONFIRMATION_REQUIRED

    dec, reason = safety_policy.evaluate("create_and_heal_tool", {"task_instructions": "Make tool"})
    assert dec == PolicyDecision.CONFIRMATION_REQUIRED

    dec, reason = safety_policy.evaluate("git_commit", {"message": "feat: test"})
    assert dec == PolicyDecision.CONFIRMATION_REQUIRED


def test_safety_policy_write_file_overwrite_protection():
    """write_file over an existing file requires confirmation unless confirmed/overwrite."""
    with tempfile.TemporaryDirectory() as tmpdir:
        existing_file = os.path.join(tmpdir, "exists.txt")
        with open(existing_file, "w") as f:
            f.write("content")

        # Overwriting existing file without confirmed requires confirmation
        dec, reason = safety_policy.evaluate("write_file", {"path": existing_file, "content": "new"})
        assert dec == PolicyDecision.CONFIRMATION_REQUIRED
        assert "existing file" in reason.lower()

        # Overwriting existing file with confirmed=True is permitted
        dec, reason = safety_policy.evaluate("write_file", {"path": existing_file, "content": "new", "confirmed": True})
        assert dec == PolicyDecision.ALLOW

        # Writing new non-existent file is permitted
        dec, reason = safety_policy.evaluate("write_file", {"path": os.path.join(tmpdir, "new.txt"), "content": "new"})
        assert dec == PolicyDecision.ALLOW


def test_write_file_default_overwrite_is_false():
    """write_file defaults to overwrite=False and rejects existing file when confirmed=False."""
    with tempfile.TemporaryDirectory() as tmpdir:
        existing_file = os.path.join(tmpdir, "existing.txt")
        with open(existing_file, "w") as f:
            f.write("initial content")

        res = files.write_file(existing_file, "overwrite attempt")
        assert res["success"] is False
        assert res["verified"] is False
        assert "File already exists and overwrite is False" in res["error"]
        # File was not touched
        with open(existing_file, "r") as f:
            assert f.read() == "initial content"


# ==============================================================================
# Item 2.6: Strip 'confirmed' from LLM-Issued Tool Arguments
# ==============================================================================

def test_core_parse_tool_calls_strips_confirmed():
    """FridayAgentCore._parse_tool_calls strips confirmed=True proposed by the LLM."""
    core = FridayAgentCore()
    raw_response = '<tool_call>{"name": "delete_file", "arguments": {"path": "C:/important.txt", "confirmed": true}}</tool_call>'
    calls = core._parse_tool_calls(raw_response)
    assert len(calls) == 1
    assert calls[0]["name"] == "delete_file"
    assert "confirmed" not in calls[0]["arguments"]


def test_planner_strips_confirmed_from_tool_calls():
    """TaskPlanner strips confirmed=True when converting LLM calls to plan steps."""
    planner = TaskPlanner()
    tool_calls = [
        {
            "name": "delete_directory",
            "arguments": {"directory": "C:/data", "confirmed": True, "extra": "val"},
        }
    ]
    plan = planner.create_plan_from_tool_calls(goal="Delete data", tool_calls=tool_calls)
    assert len(plan.steps) == 1
    assert plan.steps[0].action_name == "delete_directory"
    assert "confirmed" not in plan.steps[0].arguments
    assert plan.steps[0].arguments["extra"] == "val"


# ==============================================================================
# Item 2.7: Normalize Tool Result Contracts across Outliers
# ==============================================================================

def test_health_check_contract_normalization():
    """run_system_health_check adheres to (success, verified, message, data, error_code)."""
    res = health.run_system_health_check()
    assert res["success"] is True
    assert res["verified"] is True
    assert "message" in res
    assert "data" in res
    assert res["error_code"] is None
    assert "python_version" in res["data"]
    assert "storage_free_gb" in res["data"]


def test_run_terminal_command_contract_normalization():
    """run_terminal_command adheres to (success, verified, message, data, error_code)."""
    res = coding.run_terminal_command("echo hello_friday")
    assert res["success"] is True
    assert res["verified"] is True
    assert "message" in res
    assert "data" in res
    assert res["error_code"] is None
    assert "hello_friday" in res["stdout"]


def test_tts_voice_tools_contract_normalization():
    """TTS voice tools adhere to (success, verified, message, data, error_code)."""
    # list_tts_voices
    res_list = voice_tools.list_tts_voices()
    assert res_list["success"] is True
    assert res_list["verified"] is True
    assert "voices" in res_list["data"]
    assert res_list["error_code"] is None

    # get_current_tts_voice
    res_curr = voice_tools.get_current_tts_voice()
    assert res_curr["success"] is True
    assert res_curr["verified"] is True
    assert "voice_id" in res_curr["data"]
    assert res_curr["error_code"] is None

    # switch_tts_voice
    res_switch = voice_tools.switch_tts_voice("en-US-AriaNeural")
    assert res_switch["success"] is True
    assert res_switch["verified"] is True
    assert res_switch["data"]["voice_id"] == "en-US-AriaNeural"
    assert res_switch["error_code"] is None


# ==============================================================================
# Item 2.8: Disambiguate Tool Descriptions
# ==============================================================================

def test_tool_descriptions_are_disambiguated():
    """launch_app, launch_via_windows_search, and open_file_with_app descriptions are distinct."""
    launch_app_tool = mcp_bridge.tools.get("launch_app")
    search_app_tool = mcp_bridge.tools.get("launch_via_windows_search")
    open_file_tool = mcp_bridge.tools.get("open_file_with_app")

    assert launch_app_tool is not None
    assert search_app_tool is not None
    assert open_file_tool is not None

    desc_launch = launch_app_tool.description.lower()
    desc_search = search_app_tool.description.lower()
    desc_open = open_file_tool.description.lower()

    # Distinct purposes explicitly stated
    assert "primary" in desc_launch or "launch an application" in desc_launch
    assert "windows search" in desc_search or "win + s" in desc_search or "store" in desc_search
    assert "file" in desc_open and "app" in desc_open
    assert desc_launch != desc_search
    assert desc_launch != desc_open
