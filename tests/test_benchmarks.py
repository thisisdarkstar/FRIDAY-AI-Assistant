"""
FRIDAY AI 2.0 - Level 1 to Level 6 Benchmark Suite & Acceptance Verification Tests
As specified in IMPLEMENTATION_PLAN.md (Section 19, Section 21 Phase 5, and Section 23).
"""

import asyncio
import os
import shutil
import tempfile
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from backend.agent.controller import AutonomousAgentController
from backend.agent.observer import UnifiedObserver
from backend.agent.planner import TaskPlanner
from backend.agent.recovery import RecoveryManager
from backend.agent.state import (
    BrowserState,
    SuccessPredicate,
    TaskPlan,
    TaskStatus,
    TaskStep,
    WindowInfo,
    WorldState,
)
from backend.agent.verifier import GoalVerifier
from backend.server.policy import PolicyDecision, SafetyPolicyEngine
from backend.tools.mcp_bridge import mcp_bridge


# Helper to run async tests cleanly without pytest-asyncio dependency
def run_async(coro):
    return asyncio.run(coro)


class TestBenchmarkSuiteL1ToL6:
    """Tests corresponding to the 6-Level Autonomous Desktop Benchmark Suite."""

    def test_benchmark_l1_direct_action(self):
        """L1: Direct Action - 'Set volume to 30% and open Notepad.'"""
        async def _test():
            planner = TaskPlanner()
            goal = "Set volume to 30% and open Notepad"
            dummy_world = WorldState()
            plan = await planner.create_plan(goal, dummy_world)

            assert len(plan.steps) == 2
            assert plan.steps[0].action_name == "set_volume"
            assert plan.steps[0].arguments.get("level") == 30
            assert plan.steps[1].action_name == "launch_app"
            assert "notepad" in plan.steps[1].arguments.get("app_name", "").lower()
            assert any(p.predicate_type == "window_active" for p in plan.terminal_predicates)

            # Test execution through controller with progressive mock observer
            obs_states = [
                WorldState(),  # initial capture before step 1
                WorldState(),  # post step 1 observation (set_volume)
                WorldState(active_window=WindowInfo(handle=101, title="Untitled - Notepad", process_name="notepad.exe", is_active=True, bounds=[0, 0, 800, 600])), # post step 2
            ]
            obs_idx = 0

            async def _cap():
                nonlocal obs_idx
                s = obs_states[min(obs_idx, len(obs_states) - 1)]
                obs_idx += 1
                return s

            mock_obs = MagicMock(spec=UnifiedObserver)
            mock_obs.capture_world_state = AsyncMock(side_effect=_cap)
            controller = AutonomousAgentController(planner, mock_obs, GoalVerifier(), RecoveryManager())

            with patch.object(mcp_bridge, "call_tool", new=AsyncMock(return_value={"success": True})):
                result = await controller.execute_goal(goal, max_iterations=5)
                assert result["success"] is True
                assert result["steps_completed"] == 2

        run_async(_test())

    def test_benchmark_l2_simple_web(self):
        """L2: Simple Web - 'Search Google for quantum computing breakthroughs.'"""
        async def _test():
            planner = TaskPlanner()
            goal = "Search Google for quantum computing breakthroughs"
            plan = await planner.create_plan(goal, WorldState())

            assert len(plan.steps) == 1
            assert plan.steps[0].action_name == "browser_navigate"
            assert "google.com/search" in plan.steps[0].arguments.get("url", "")
            assert "quantum+computing+breakthroughs" in plan.steps[0].arguments.get("url", "")
            assert any(p.predicate_type == "url_contains" for p in plan.terminal_predicates)

            mock_obs = MagicMock(spec=UnifiedObserver)
            mock_obs.capture_world_state = AsyncMock(return_value=WorldState(
                browser=BrowserState(is_available=True, active_tab_url="https://www.google.com/search?q=quantum+computing+breakthroughs")
            ))
            controller = AutonomousAgentController(planner, mock_obs, GoalVerifier(), RecoveryManager())

            with patch.object(mcp_bridge, "call_tool", new=AsyncMock(return_value={"success": True})):
                result = await controller.execute_goal(goal, max_iterations=5)
                assert result["success"] is True

        run_async(_test())

    def test_benchmark_l3_web_workflow(self):
        """L3: Web Workflow - 'Search Tiki Tiki Phonk on YouTube and play it.'"""
        async def _test():
            planner = TaskPlanner()
            goal = "Search Tiki Tiki Phonk on YouTube and play it"
            plan = await planner.create_plan(goal, WorldState())

            assert len(plan.steps) == 3
            assert plan.steps[0].action_name == "browser_navigate"
            assert plan.steps[1].action_name == "browser_click"
            assert plan.steps[2].action_name == "browser_wait_media"

            terminal_types = [p.predicate_type for p in plan.terminal_predicates]
            assert "url_contains" in terminal_types
            assert "media_playing" in terminal_types

            # Mock world state progressive transitions:
            # 0: initial capture
            # 1: navigated to youtube results
            # 2: clicked top video (watch page loaded, not yet playing)
            # 3: video starts playing
            obs_states = [
                WorldState(),
                WorldState(browser=BrowserState(is_available=True, active_tab_url="https://www.youtube.com/results?search_query=Tiki+Tiki+Phonk")),
                WorldState(browser=BrowserState(is_available=True, active_tab_url="https://www.youtube.com/watch?v=mock123", is_media_playing=False)),
                WorldState(browser=BrowserState(is_available=True, active_tab_url="https://www.youtube.com/watch?v=mock123", is_media_playing=True)),
            ]
            obs_idx = 0

            async def _cap_l3():
                nonlocal obs_idx
                s = obs_states[min(obs_idx, len(obs_states) - 1)]
                obs_idx += 1
                return s

            mock_obs = MagicMock(spec=UnifiedObserver)
            mock_obs.capture_world_state = AsyncMock(side_effect=_cap_l3)
            controller = AutonomousAgentController(planner, mock_obs, GoalVerifier(), RecoveryManager())

            with patch.object(mcp_bridge, "call_tool", new=AsyncMock(return_value={"success": True})):
                result = await controller.execute_goal(goal, max_iterations=5)
                assert result["success"] is True
                assert result["steps_completed"] == 3

        run_async(_test())

    def test_benchmark_l4_conditional_gui(self):
        """L4: Conditional GUI - 'Open Calculator, compute 250 * 16, and copy result.'"""
        async def _test():
            planner = TaskPlanner()
            goal = "Open Calculator, compute 250 * 16, and copy result"
            plan = await planner.create_plan(goal, WorldState())

            assert len(plan.steps) == 2
            assert plan.steps[0].action_name == "launch_app"
            assert plan.steps[1].action_name == "execute_python_code"
            assert any(p.target == "4000" for p in plan.terminal_predicates)

            obs_states = [
                WorldState(),
                WorldState(active_window=WindowInfo(handle=202, title="Calculator", process_name="calc.exe", is_active=True, bounds=[0, 0, 400, 500])),
                WorldState(
                    active_window=WindowInfo(handle=202, title="Calculator", process_name="calc.exe", is_active=True, bounds=[0, 0, 400, 500]),
                    visible_text_summary="Calculator Display: 4000"
                )
            ]
            obs_idx = 0

            async def _cap_l4():
                nonlocal obs_idx
                s = obs_states[min(obs_idx, len(obs_states) - 1)]
                obs_idx += 1
                return s

            mock_obs = MagicMock(spec=UnifiedObserver)
            mock_obs.capture_world_state = AsyncMock(side_effect=_cap_l4)
            controller = AutonomousAgentController(planner, mock_obs, GoalVerifier(), RecoveryManager())

            clip_vals = ["", "", "4000"]
            clip_idx = 0

            def _paste():
                nonlocal clip_idx
                val = clip_vals[min(clip_idx, len(clip_vals) - 1)]
                clip_idx += 1
                return val

            with patch.object(mcp_bridge, "call_tool", new=AsyncMock(return_value={"success": True})):
                with patch("pyperclip.paste", side_effect=_paste):
                    result = await controller.execute_goal(goal, max_iterations=5)
                    assert result["success"] is True
                    assert result["steps_completed"] == 2

        run_async(_test())

    def test_benchmark_l5_cross_app_doc(self):
        """L5: Cross-App Doc - 'Research Nvidia market cap, open Word, and draft summary.'"""
        async def _test():
            planner = TaskPlanner()
            goal = "Research Nvidia market cap, open Word, and draft summary"
            plan = await planner.create_plan(goal, WorldState())

            assert len(plan.steps) == 2
            assert plan.steps[0].action_name == "conduct_deep_research"
            assert plan.steps[1].action_name == "create_word_document"
            assert any(p.predicate_type == "file_exists" for p in plan.terminal_predicates)

            # Create dummy docx file to satisfy file_exists predicate
            doc_name = plan.terminal_predicates[0].target
            with open(doc_name, "w") as f:
                f.write("mock docx content")

            try:
                mock_obs = MagicMock(spec=UnifiedObserver)
                mock_obs.capture_world_state = AsyncMock(return_value=WorldState())
                controller = AutonomousAgentController(planner, mock_obs, GoalVerifier(), RecoveryManager())

                with patch.object(mcp_bridge, "call_tool", new=AsyncMock(return_value={"success": True})):
                    result = await controller.execute_goal(goal, max_iterations=5)
                    assert result["success"] is True
            finally:
                if os.path.exists(doc_name):
                    os.remove(doc_name)

        run_async(_test())

    def test_benchmark_l6_long_horizon_coding(self):
        """L6: Long-Horizon Coding - 'Create a FastAPI app in ~/scratch/bench_test, write 2 routes, test it.'"""
        async def _test():
            tmp_dir = tempfile.mkdtemp()
            try:
                planner = TaskPlanner()
                goal = f"Create a FastAPI app in {tmp_dir}, write 2 routes, test it"
                plan = await planner.create_plan(goal, WorldState())

                assert len(plan.steps) == 2
                assert plan.steps[0].action_name == "execute_python_code"
                assert plan.steps[1].action_name == "run_terminal_command"

                # Execute step 1 code to create files
                code_to_run = plan.steps[0].arguments["code"]
                exec(code_to_run, {})

                assert os.path.exists(os.path.join(tmp_dir, "main.py"))
                assert os.path.exists(os.path.join(tmp_dir, "test_main.py"))

                mock_obs = MagicMock(spec=UnifiedObserver)
                mock_obs.capture_world_state = AsyncMock(return_value=WorldState())
                controller = AutonomousAgentController(planner, mock_obs, GoalVerifier(), RecoveryManager())

                with patch.object(mcp_bridge, "call_tool", new=AsyncMock(return_value={"success": True})):
                    result = await controller.execute_goal(goal, max_iterations=5)
                    assert result["success"] is True
            finally:
                shutil.rmtree(tmp_dir, ignore_errors=True)

        run_async(_test())


class TestAcceptanceCriteriaAToE:
    """Verification of the 5 core Acceptance Criteria defined in IMPLEMENTATION_PLAN.md."""

    def test_acceptance_test_a_perception_precedes_action(self):
        """Acceptance Test A: Observation phase MUST occur before action selection."""
        async def _test():
            mock_obs = MagicMock(spec=UnifiedObserver)
            call_order = []

            async def _obs():
                call_order.append("observe")
                return WorldState()

            mock_obs.capture_world_state = AsyncMock(side_effect=_obs)

            async def _call_tool(*args, **kwargs):
                call_order.append("act")
                return {"success": True}

            planner = TaskPlanner()
            controller = AutonomousAgentController(planner, mock_obs, GoalVerifier(), RecoveryManager())

            with patch.object(mcp_bridge, "call_tool", new=AsyncMock(side_effect=_call_tool)):
                await controller.execute_goal("open notepad", max_iterations=2)

            # Verify that 'observe' preceded 'act'
            assert "observe" in call_order
            assert "act" in call_order
            assert call_order.index("observe") < call_order.index("act")

        run_async(_test())

    def test_acceptance_test_b_post_action_verification(self):
        """Acceptance Test B: Tool execution returning {'success': True} does NOT declare task complete."""
        async def _test():
            # Predicate requires media_playing == True, but observer reports False
            mock_obs = MagicMock(spec=UnifiedObserver)
            mock_obs.capture_world_state = AsyncMock(return_value=WorldState(
                browser=BrowserState(is_available=True, is_media_playing=False)
            ))

            step = TaskStep(
                id="s1",
                description="Wait for media",
                action_name="browser_wait_media",
                arguments={},
                success_predicates=[SuccessPredicate(predicate_type="media_playing", target="true")]
            )
            plan = TaskPlan(
                goal="Play video",
                terminal_predicates=[SuccessPredicate(predicate_type="media_playing", target="true")],
                steps=[step]
            )

            planner = MagicMock(spec=TaskPlanner)
            planner.create_plan = AsyncMock(return_value=plan)
            planner.replan = AsyncMock(return_value=plan)

            recovery = MagicMock(spec=RecoveryManager)
            recovery.attempt_recovery = AsyncMock(return_value=False)

            controller = AutonomousAgentController(planner, mock_obs, GoalVerifier(), recovery)

            # Even though tool returns success: True, predicate fails so goal is NOT complete
            with patch.object(mcp_bridge, "call_tool", new=AsyncMock(return_value={"success": True})):
                result = await controller.execute_goal("Play video", max_iterations=2)
                assert result["success"] is False

        run_async(_test())

    def test_acceptance_test_c_diagnostic_recovery(self):
        """Acceptance Test C: Diagnostic recovery triggers on modal/focus failure."""
        async def _test():
            recovery = RecoveryManager()
            step = TaskStep(id="s1", description="click button", action_name="browser_click")
            world_with_dialog = WorldState(visible_text_summary="Cookie Consent Dialog - Please accept terms")

            with patch("pyautogui.press") as mock_press:
                ok = await recovery.attempt_recovery(step, world_with_dialog)
                assert ok is True
                mock_press.assert_called_with("escape")

        run_async(_test())

    def test_acceptance_test_d_safety_boundary_enforcement(self):
        """Acceptance Test D: System paths blocked and critical operations require confirmation."""
        policy = SafetyPolicyEngine()

        # Hard blocked
        decision, msg = policy.evaluate("delete_directory", {"directory_path": "C:\\Windows\\System32"})
        assert decision == PolicyDecision.DENY

        # Needs confirmation
        decision, msg = policy.evaluate("shutdown_system", {})
        assert decision == PolicyDecision.CONFIRMATION_REQUIRED

        # Allowed with confirmation
        decision, msg = policy.evaluate("shutdown_system", {"confirmed": True})
        assert decision == PolicyDecision.ALLOW

    def test_acceptance_test_e_closed_loop_youtube_benchmark(self):
        """Acceptance Test E: Canonical YouTube benchmark completes end-to-end without premature exit."""
        async def _test():
            planner = TaskPlanner()
            goal = "Search Tiki Tiki Phonk on YouTube and play it"

            # World progression: start -> navigating -> search results -> playing
            states = [
                WorldState(),
                WorldState(browser=BrowserState(is_available=True, active_tab_url="https://www.youtube.com/results?search_query=Tiki+Tiki+Phonk")),
                WorldState(browser=BrowserState(is_available=True, active_tab_url="https://www.youtube.com/watch?v=abc", is_media_playing=False)),
                WorldState(browser=BrowserState(is_available=True, active_tab_url="https://www.youtube.com/watch?v=abc", is_media_playing=True)),
            ]
            state_idx = 0

            async def _capture():
                nonlocal state_idx
                s = states[min(state_idx, len(states) - 1)]
                state_idx += 1
                return s

            mock_obs = MagicMock(spec=UnifiedObserver)
            mock_obs.capture_world_state = AsyncMock(side_effect=_capture)

            controller = AutonomousAgentController(planner, mock_obs, GoalVerifier(), RecoveryManager())

            with patch.object(mcp_bridge, "call_tool", new=AsyncMock(return_value={"success": True})):
                result = await controller.execute_goal(goal, max_iterations=6)
                assert result["success"] is True
                assert result["steps_completed"] == 3

        run_async(_test())
