"""
FRIDAY Autonomous Agent Controller & Perception-Verification Test Suite
Tests:
1. Agent State & Predicate Models
2. UnifiedObserver WorldState Capture
3. GoalVerifier Multi-Modal Predicates
4. SafetyPolicyEngine Destructive Guardrails
5. TaskPlanner Fast-Paths & Intent Classification
6. RecoveryManager Reflexes (Modal Dismissal, Window Refocus)
7. AutonomousAgentController Closed-Loop Verification
8. FridayAgentCore End-to-End Routing
"""

import asyncio
import os
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from backend.agent.state import (
    BrowserState,
    SuccessPredicate,
    TaskPlan,
    TaskStatus,
    TaskStep,
    UIControlInfo,
    WindowInfo,
    WorldState,
)
from backend.agent.observer import UnifiedObserver
from backend.agent.verifier import GoalVerifier
from backend.agent.recovery import RecoveryManager
from backend.agent.planner import TaskPlanner
from backend.agent.controller import AutonomousAgentController
from backend.server.policy import PolicyDecision, SafetyPolicyEngine
from backend.tools.contracts import ActionEnvironment, RiskLevel, SemanticToolContract


# ==========================================
# 1. State Models
# ==========================================

def test_state_models():
    """Verify state dataclasses and serialization."""
    win = WindowInfo(handle=1001, title="Test Notepad", process_name="notepad.exe", is_active=True)
    browser = BrowserState(is_available=True, active_tab_url="https://www.youtube.com/watch?v=123", is_media_playing=True)
    ctrl = UIControlInfo(name="Search", control_type="Edit", automation_id="search_box")

    world = WorldState(
        active_window=win,
        all_windows=[win],
        browser=browser,
        controls=[ctrl],
        visible_text_summary="YouTube Search Results",
    )

    assert world.active_window.title == "Test Notepad"
    assert world.browser.is_available is True
    assert world.browser.is_media_playing is True
    assert len(world.controls) == 1
    assert world.controls[0].automation_id == "search_box"

    # Predicate and Step serialization
    pred = SuccessPredicate(predicate_type="url_contains", target="youtube.com/watch")
    step = TaskStep(
        id="s1",
        description="Navigate to YouTube",
        action_name="browser_navigate",
        arguments={"url": "https://youtube.com"},
        success_predicates=[pred],
    )
    plan = TaskPlan(goal="Play song", terminal_predicates=[pred], steps=[step])

    assert not plan.is_complete
    assert plan.current_step().id == "s1"
    plan.advance()
    assert plan.current_step() is None


# ==========================================
# 2. GoalVerifier Multi-Modal Predicates
# ==========================================

def test_goal_verifier_url_contains():
    async def _test():
        verifier = GoalVerifier()
        world = WorldState(
            browser=BrowserState(is_available=True, active_tab_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        )
        pred_pass = SuccessPredicate(predicate_type="url_contains", target="youtube.com/watch")
        pred_fail = SuccessPredicate(predicate_type="url_contains", target="google.com/search")

        assert await verifier.check_predicates([pred_pass], world) is True
        assert await verifier.check_predicates([pred_fail], world) is False
    asyncio.run(_test())


def test_goal_verifier_window_active():
    async def _test():
        verifier = GoalVerifier()
        world = WorldState(
            active_window=WindowInfo(handle=1, title="Untitled - Notepad", process_name="notepad.exe", is_active=True)
        )
        pred_pass = SuccessPredicate(predicate_type="window_active", target="notepad")
        pred_fail = SuccessPredicate(predicate_type="window_active", target="calculator")

        assert await verifier.check_predicates([pred_pass], world) is True
        assert await verifier.check_predicates([pred_fail], world) is False
    asyncio.run(_test())


def test_goal_verifier_ui_element_visible():
    async def _test():
        verifier = GoalVerifier()
        world = WorldState(
            controls=[UIControlInfo(name="Submit Order", control_type="Button")],
            visible_text_summary="Order Details: Total $10.00",
        )
        pred_ctrl = SuccessPredicate(predicate_type="ui_element_visible", target="Submit Order")
        pred_text = SuccessPredicate(predicate_type="ui_element_visible", target="Order Details")
        pred_missing = SuccessPredicate(predicate_type="ui_element_visible", target="Cancel Order")

        assert await verifier.check_predicates([pred_ctrl], world) is True
        assert await verifier.check_predicates([pred_text], world) is True
        assert await verifier.check_predicates([pred_missing], world) is False
    asyncio.run(_test())


def test_goal_verifier_media_playing():
    async def _test():
        verifier = GoalVerifier()
        world_playing = WorldState(browser=BrowserState(is_available=True, is_media_playing=True))
        world_stopped = WorldState(browser=BrowserState(is_available=True, is_media_playing=False))

        pred = SuccessPredicate(predicate_type="media_playing", expected_value=True)

        assert await verifier.check_predicates([pred], world_playing) is True
        assert await verifier.check_predicates([pred], world_stopped) is False
    asyncio.run(_test())


def test_goal_verifier_file_exists(tmp_path):
    async def _test():
        verifier = GoalVerifier()
        test_file = tmp_path / "report.pdf"
        test_file.write_text("dummy content")

        world = WorldState()
        pred_exists = SuccessPredicate(predicate_type="file_exists", target=str(test_file))
        pred_missing = SuccessPredicate(predicate_type="file_exists", target=str(tmp_path / "missing.pdf"))

        assert await verifier.check_predicates([pred_exists], world) is True
        assert await verifier.check_predicates([pred_missing], world) is False
    asyncio.run(_test())


# ==========================================
# 3. SafetyPolicyEngine Destructive Guardrails
# ==========================================

def test_safety_policy_protected_directories():
    policy = SafetyPolicyEngine()

    assert policy.is_protected_directory("C:\\Windows\\System32") is True
    assert policy.is_protected_directory("C:\\Program Files\\MyApp") is True
    assert policy.is_protected_directory("C:\\") is True
    assert policy.is_protected_directory("D:\\") is True
    assert policy.is_protected_directory("C:\\Users\\demo2\\Downloads\\report.pdf") is False


def test_safety_policy_destructive_operations():
    policy = SafetyPolicyEngine()

    # Blocked without confirmation
    dec, reason = policy.evaluate("shutdown_system", {})
    assert dec == PolicyDecision.CONFIRMATION_REQUIRED

    dec, reason = policy.evaluate("delete_file", {"file_path": "C:\\Users\\demo2\\Downloads\\temp.txt"})
    assert dec == PolicyDecision.CONFIRMATION_REQUIRED

    dec, reason = policy.evaluate("kill_process", {"process_name": "chrome.exe"})
    assert dec == PolicyDecision.CONFIRMATION_REQUIRED

    # Protected root directory deletion blocked permanently
    dec, reason = policy.evaluate("delete_directory", {"directory_path": "C:\\Windows", "confirmed": True})
    assert dec == PolicyDecision.DENY

    # Allowed with explicit confirmation
    dec, reason = policy.evaluate("delete_file", {"file_path": "C:\\Users\\demo2\\Downloads\\temp.txt", "confirmed": True})
    assert dec == PolicyDecision.ALLOW

    # Benign actions allowed directly
    dec, reason = policy.evaluate("launch_app", {"app_name": "notepad"})
    assert dec == PolicyDecision.ALLOW


# ==========================================
# 4. TaskPlanner Fast-Paths & Intent Detection
# ==========================================

def test_task_planner_fast_path_youtube():
    planner = TaskPlanner()
    world = WorldState()

    plan = planner._try_fast_path_plan("search Tiki Tiki Phonk on YouTube and play it", world)
    assert plan is not None
    assert len(plan.steps) == 3
    assert plan.steps[0].action_name == "browser_navigate"
    assert "tiki+tiki+phonk" in plan.steps[0].arguments["url"]
    assert plan.steps[1].action_name == "browser_click"
    assert plan.steps[2].action_name == "browser_wait_media"
    assert any(p.predicate_type == "media_playing" for p in plan.terminal_predicates)


def test_task_planner_fast_path_notepad():
    planner = TaskPlanner()
    world = WorldState()

    plan = planner._try_fast_path_plan("open notepad and write Hello Friday, and save it", world)
    assert plan is not None
    assert len(plan.steps) == 3
    assert plan.steps[0].action_name == "launch_app"
    assert plan.steps[1].action_name == "type_text"
    assert plan.steps[1].arguments["text"] == "Hello Friday"
    assert plan.steps[2].action_name == "press_shortcut"


def test_task_planner_intent_classification():
    planner = TaskPlanner()

    # Autonomous computer-use goals
    assert planner.is_autonomous_intent("Search Tiki Tiki Phonk on YouTube and play it") is True
    assert planner.is_autonomous_intent("play Bohemian Rhapsody on youtube") is True
    assert planner.is_autonomous_intent("open notepad and write test notes") is True
    assert planner.is_autonomous_intent("open chrome and navigate to reddit") is True
    assert planner.is_autonomous_intent("open notepad") is True

    # Informational / conversational queries
    assert planner.is_autonomous_intent("Hello Friday") is False
    assert planner.is_autonomous_intent("What time is it right now?") is False
    assert planner.is_autonomous_intent("Who was Alan Turing?") is False
    assert planner.is_autonomous_intent("How do I bake a cake?") is False


# ==========================================
# 5. RecoveryManager Reflexes
# ==========================================

def test_recovery_manager_modal_dismissal():
    async def _test():
        recovery = RecoveryManager()
        world = WorldState(
            visible_text_summary="We use cookies to enhance your experience. Accept Cookies or Decline"
        )

        with patch("pyautogui.press") as mock_press:
            handled = await recovery.dismiss_modals(world)
            assert handled is True
            mock_press.assert_called_with("escape")
    asyncio.run(_test())


# ==========================================
# 6. AutonomousAgentController Closed-Loop
# ==========================================

def test_autonomous_controller_execution_success():
    """Verify controller executes plan steps, verifies them, and marks task complete."""
    async def _test():
        observer = UnifiedObserver()
        observer.capture_world_state = AsyncMock(
            return_value=WorldState(
                active_window=WindowInfo(handle=1, title="Untitled - Notepad", process_name="notepad.exe", is_active=True)
            )
        )

        verifier = GoalVerifier()
        verifier.verify_step = AsyncMock(return_value=True)
        verifier.check_predicates = AsyncMock(return_value=True)

        planner = TaskPlanner()
        controller = AutonomousAgentController(planner=planner, observer=observer, verifier=verifier)

        from backend.tools.mcp_bridge import mcp_bridge
        with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
            mock_call.return_value = {"success": True, "message": "App launched"}

            res = await controller.execute_goal("open notepad")

            assert res["success"] is True
            assert res["terminal_verified"] is True
            assert "launch_app" in res["executed_actions"]
    asyncio.run(_test())


# ==========================================
# 7. FridayAgentCore Autonomous Routing
# ==========================================

def test_friday_agent_core_autonomous_routing():
    """Verify FridayAgentCore routes autonomous intent to AutonomousAgentController."""
    async def _test():
        from backend.agent.core import FridayAgentCore

        core = FridayAgentCore(provider="ollama", api_base="http://localhost:11434/v1", api_key="test", model_name="test")

        mock_auto_res = {
            "success": True,
            "goal": "search Tiki Tiki Phonk on YouTube and play it",
            "executed_actions": ["browser_navigate", "browser_click", "browser_wait_media"],
            "terminal_verified": True
        }

        with patch("backend.agent.controller.autonomous_controller.execute_goal", new_callable=AsyncMock) as mock_exec:
            mock_exec.return_value = mock_auto_res

            step_res = await core.run_step("search Tiki Tiki Phonk on YouTube and play it")

            assert step_res["success"] is True
            assert step_res.get("autonomous") is True
            assert "YouTube" in step_res["response"]
            assert "browser_navigate" in step_res["tools_called"]
            mock_exec.assert_called_once_with("search Tiki Tiki Phonk on YouTube and play it")
    asyncio.run(_test())


# ==========================================
# 8. Web Service Recognition & Tab Close Safety
# ==========================================

def test_is_web_service_or_url():
    from backend.tools.apps import is_web_service_or_url

    # Web services and URLs
    assert is_web_service_or_url("youtube") is True
    assert is_web_service_or_url("youtube.com") is True
    assert is_web_service_or_url("https://www.youtube.com/watch?v=123") is True
    assert is_web_service_or_url("reddit") is True
    assert is_web_service_or_url("twitter") is True
    assert is_web_service_or_url("x.com") is True
    assert is_web_service_or_url("github.com") is True

    # Desktop apps (NOT web services)
    assert is_web_service_or_url("notepad") is False
    assert is_web_service_or_url("calc") is False
    assert is_web_service_or_url("calc.exe") is False
    assert is_web_service_or_url("vlc") is False
    assert is_web_service_or_url("explorer") is False


def test_close_browser_tab_aborts_safely():
    """Verify close_browser_tab aborts safely when no matching tab is found without sending hotkeys."""
    from backend.tools.apps import close_browser_tab

    with patch("pygetwindow.getAllWindows", return_value=[]), \
         patch("pyautogui.hotkey") as mock_hotkey:
        res = close_browser_tab("nonexistent_site_xyz")
        assert res["success"] is False
        assert "No open browser tab matching" in res["error"]
        mock_hotkey.assert_not_called()


def test_close_browser_tab_closes_verified_window():
    """Verify close_browser_tab focuses window and sends Ctrl+W once when tab is found."""
    from backend.tools.apps import close_browser_tab

    mock_win = MagicMock()
    mock_win.title = "YouTube - Google Chrome"
    mock_win.isMinimized = False

    with patch("pygetwindow.getAllWindows", return_value=[mock_win]), \
         patch("pyautogui.hotkey") as mock_hotkey:
        res = close_browser_tab("youtube")
        assert res["success"] is True
        assert "closed 'youtube' tab" in res["message"].lower()
        mock_win.activate.assert_called_once()
        mock_hotkey.assert_called_once_with("ctrl", "w")


def test_close_window_routes_web_services_to_close_browser_tab():
    """Verify close_window intercepts web services (like YouTube) and calls close_browser_tab instead of terminating windows or processes."""
    from backend.tools.apps import close_window

    with patch("backend.tools.apps.close_browser_tab") as mock_close_tab:
        mock_close_tab.return_value = {"success": True, "message": "Closed tab"}

        res = close_window(title_keyword="youtube")
        assert res["success"] is True
        mock_close_tab.assert_called_once_with(title_or_url="youtube")


def test_close_window_no_match_does_not_fire_alt_f4():
    """Verify close_window returns safe error when no window or process matches, NEVER firing blind Alt+F4."""
    from backend.tools.apps import close_window

    with patch("backend.tools.apps._find_window", return_value=None), \
         patch("psutil.process_iter", return_value=[]), \
         patch("pyautogui.hotkey") as mock_hotkey:
        res = close_window(title_keyword="unmatched_random_app")
        assert res["success"] is False
        assert "No open window or application found matching" in res["error"]
        mock_hotkey.assert_not_called()


def test_close_window_protects_browser_executables():
    """Verify close_window refuses to terminate browser executables."""
    from backend.tools.apps import close_window

    res = close_window(app_name="chrome")
    assert res["success"] is False
    assert "Refused to terminate browser process" in res["error"]

    res_edge = close_window(app_name="msedge")
    assert res_edge["success"] is False
    assert "Refused to terminate browser process" in res_edge["error"]


def test_task_planner_close_tab_fast_paths():
    """Verify TaskPlanner decomposes 'close youtube' and 'close current tab' into safe close_browser_tab steps with max_retries=0."""
    planner = TaskPlanner()
    world = WorldState()

    # 1. Close website tab
    plan_yt = planner._try_fast_path_plan("close youtube", world)
    assert plan_yt is not None
    assert len(plan_yt.steps) == 1
    assert plan_yt.steps[0].action_name == "close_browser_tab"
    assert plan_yt.steps[0].arguments["title_or_url"] == "youtube"
    assert plan_yt.steps[0].max_retries == 0

    # 2. Close current tab
    plan_tab = planner._try_fast_path_plan("close current tab", world)
    assert plan_tab is not None
    assert len(plan_tab.steps) == 1
    assert plan_tab.steps[0].action_name == "close_browser_tab"
    assert plan_tab.steps[0].arguments["title_or_url"] == "current"
    assert plan_tab.steps[0].max_retries == 0


def test_controller_anti_loop_circuit_breaker():
    """Verify controller circuit breaker prevents infinite loop when a step fails verification repeatedly."""
    async def _test():
        observer = UnifiedObserver()
        observer.capture_world_state = AsyncMock(return_value=WorldState())

        verifier = GoalVerifier()
        # Always fail verification
        verifier.verify_step = AsyncMock(return_value=False)
        verifier.check_predicates = AsyncMock(return_value=False)

        planner = TaskPlanner()
        controller = AutonomousAgentController(planner=planner, observer=observer, verifier=verifier)

        from backend.tools.mcp_bridge import mcp_bridge
        with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call:
            mock_call.return_value = {"success": True, "message": "tab closed"}

            res = await controller.execute_goal("close youtube")

            # Must halt early and NOT run 12 iterations
            assert res["success"] is False
            assert len(res["executed_actions"]) <= 2
    asyncio.run(_test())


def test_verifier_negative_predicates():
    """Verify negative predicates like tab_closed and window_not_active."""
    async def _test():
        verifier = GoalVerifier()

        # Target NOT present -> tab_closed should PASS (True)
        world_clean = WorldState(
            active_window=WindowInfo(handle=1, title="Google Search - Google Chrome", process_name="chrome.exe", is_active=True),
            browser=BrowserState(is_available=True, active_tab_url="https://google.com"),
            all_windows=[WindowInfo(handle=1, title="Google Search - Google Chrome", process_name="chrome.exe", is_active=True)]
        )
        pred_tab = SuccessPredicate(predicate_type="tab_closed", target="youtube")
        assert await verifier.check_predicates([pred_tab], world_clean) is True

        # Target PRESENT -> tab_closed should FAIL (False)
        world_with_yt = WorldState(
            active_window=WindowInfo(handle=2, title="YouTube - Google Chrome", process_name="chrome.exe", is_active=True),
            browser=BrowserState(is_available=True, active_tab_url="https://youtube.com/watch"),
            all_windows=[WindowInfo(handle=2, title="YouTube - Google Chrome", process_name="chrome.exe", is_active=True)]
        )
        assert await verifier.check_predicates([pred_tab], world_with_yt) is False

        # window_not_active
        pred_win_inactive = SuccessPredicate(predicate_type="window_not_active", target="youtube")
        assert await verifier.check_predicates([pred_win_inactive], world_clean) is True
        assert await verifier.check_predicates([pred_win_inactive], world_with_yt) is False
    asyncio.run(_test())


def test_scheduler_alarm_and_timer_methods():
    """Verify set_alarm and set_timer in AssistantScheduler."""
    from backend.tools.scheduler import assistant_scheduler

    # Test 12-hour AM/PM alarm
    alarm_am = assistant_scheduler.set_alarm("7:00 AM", message="Morning routine")
    assert alarm_am["success"] is True
    assert "job_id" in alarm_am
    assert "7:00 AM" in alarm_am["message"] or "07:00 AM" in alarm_am["message"]
    assistant_scheduler.cancel_reminder(alarm_am["job_id"])

    # Test 24-hour alarm
    alarm_24 = assistant_scheduler.set_alarm("19:30", message="Evening standup")
    assert alarm_24["success"] is True
    assistant_scheduler.cancel_reminder(alarm_24["job_id"])

    # Test invalid time string
    alarm_bad = assistant_scheduler.set_alarm("not_a_time")
    assert alarm_bad["success"] is False
    assert "error" in alarm_bad

    # Test countdown timer
    timer_res = assistant_scheduler.set_timer("Break time", seconds=60)
    assert timer_res["success"] is True
    assistant_scheduler.cancel_reminder(timer_res["job_id"])


def test_planner_timer_and_alarm_fast_paths():
    """Verify TaskPlanner fast-paths for timer and alarm queries."""
    planner = TaskPlanner()
    world = WorldState()

    # 1. "set a timer for 5 minutes"
    plan_5m = planner._try_fast_path_plan("set a timer for 5 minutes", world)
    assert plan_5m is not None
    assert len(plan_5m.steps) == 1
    assert plan_5m.steps[0].action_name == "set_timer"
    assert plan_5m.steps[0].arguments["seconds"] == 300

    # 2. "timer 30 seconds"
    plan_30s = planner._try_fast_path_plan("timer 30 seconds", world)
    assert plan_30s is not None
    assert len(plan_30s.steps) == 1
    assert plan_30s.steps[0].action_name == "set_timer"
    assert plan_30s.steps[0].arguments["seconds"] == 30

    # 3. "remind me in 10 minutes to drink water"
    plan_remind = planner._try_fast_path_plan("remind me in 10 minutes to drink water", world)
    assert plan_remind is not None
    assert len(plan_remind.steps) == 1
    assert plan_remind.steps[0].action_name == "set_timer"
    assert plan_remind.steps[0].arguments["seconds"] == 600
    assert plan_remind.steps[0].arguments["message"] == "drink water"

    # 4. "set an alarm for 7:00 AM"
    plan_alarm = planner._try_fast_path_plan("set an alarm for 7:00 AM", world)
    assert plan_alarm is not None
    assert len(plan_alarm.steps) == 1
    assert plan_alarm.steps[0].action_name == "set_alarm"
    assert plan_alarm.steps[0].arguments["time_str"] == "7:00 am"

    # 5. "alarm at 8:30 pm called workout"
    plan_alarm_custom = planner._try_fast_path_plan("alarm at 8:30 pm called workout", world)
    assert plan_alarm_custom is not None
    assert len(plan_alarm_custom.steps) == 1
    assert plan_alarm_custom.steps[0].action_name == "set_alarm"
    assert plan_alarm_custom.steps[0].arguments["time_str"] == "8:30 pm"
    assert plan_alarm_custom.steps[0].arguments["message"] == "workout"

    # 6. "pause the timer"
    plan_pause = planner._try_fast_path_plan("pause the timer", world)
    assert plan_pause is not None
    assert len(plan_pause.steps) == 1
    assert plan_pause.steps[0].action_name == "pause_timer"
    assert plan_pause.steps[0].arguments["target"] == "active"

    # 7. "resume the timer"
    plan_resume = planner._try_fast_path_plan("resume the timer", world)
    assert plan_resume is not None
    assert len(plan_resume.steps) == 1
    assert plan_resume.steps[0].action_name == "resume_timer"
    assert plan_resume.steps[0].arguments["target"] == "active"

    # 8. "cancel timer" & "close timer"
    plan_cancel = planner._try_fast_path_plan("cancel timer", world)
    assert plan_cancel is not None
    assert len(plan_cancel.steps) == 1
    assert plan_cancel.steps[0].action_name == "cancel_timer"

    plan_close = planner._try_fast_path_plan("close timer", world)
    assert plan_close is not None
    assert len(plan_close.steps) == 1
    assert plan_close.steps[0].action_name == "cancel_timer"

    plan_cancel_all = planner._try_fast_path_plan("cancel all timers", world)
    assert plan_cancel_all is not None
    assert len(plan_cancel_all.steps) == 1
    assert plan_cancel_all.steps[0].action_name == "cancel_timer"
    assert plan_cancel_all.steps[0].arguments["target"] == "all"


