"""
Tests for FRIDAY TaskController and Authoritative TaskState Lifecycle.
Verifies:
1. 12-State TaskState Lifecycle and transitions
2. Task creation and tracking
3. Immediate cancellation and barge-in handling
4. Step and Task timeout enforcement
5. End-to-end task execution with verification and completion
"""

import asyncio
import pytest
import time
from unittest.mock import AsyncMock, patch

from backend.agent.state import TaskContext, TaskPlan, TaskState, TaskStatus, TaskStep, WorldState, SuccessPredicate
from backend.agent.task_controller import TaskController


def test_task_state_lifecycle_transitions():
    """Verify state transitions and audit history recording in TaskContext."""
    task = TaskContext(task_id="task_test_001", goal="Search and play music")
    assert task.state == TaskState.CREATED
    assert len(task.state_transitions) == 0

    task.transition_to(TaskState.UNDERSTANDING)
    assert task.state == TaskState.UNDERSTANDING
    assert len(task.state_transitions) == 1
    assert task.state_transitions[0]["from"] == "created"
    assert task.state_transitions[0]["to"] == "understanding"

    task.transition_to(TaskState.PLANNING, {"model": "qwen"})
    assert task.state == TaskState.PLANNING
    assert task.state_transitions[1]["metadata"]["model"] == "qwen"

    task.transition_to(TaskState.EXECUTING)
    task.transition_to(TaskState.COMPLETED)
    assert task.state == TaskState.COMPLETED
    assert len(task.state_transitions) == 4


def test_task_controller_creation_and_lookup():
    """Verify create_task and get_task functionality."""
    controller = TaskController()
    task = controller.create_task("Open notepad and write notes", timeout_seconds=60.0)

    assert task.task_id.startswith("task_")
    assert task.goal == "Open notepad and write notes"
    assert task.state == TaskState.CREATED
    assert task.timeout_seconds == 60.0

    retrieved = controller.get_task(task.task_id)
    assert retrieved is task
    assert controller.get_task("nonexistent") is None


def test_task_controller_cancellation():
    """Verify task cancellation sets flag, transitions state, and aborts."""
    async def _test():
        controller = TaskController()
        task = controller.create_task("Long running background task")

        # Mock planner to generate a 2-step plan
        mock_planner = AsyncMock()
        mock_plan = TaskPlan(
            goal="Long running background task",
            steps=[
                TaskStep(id="step_1", description="Step 1", action_name="dummy_action"),
                TaskStep(id="step_2", description="Step 2", action_name="dummy_action"),
            ]
        )
        mock_planner.create_plan.return_value = mock_plan
        controller.planner = mock_planner

        # Mock observer and verifier
        mock_obs = AsyncMock()
        mock_obs.capture_world_state.return_value = WorldState()
        controller.observer = mock_obs

        # Schedule cancellation after 50ms
        async def _delayed_cancel():
            await asyncio.sleep(0.05)
            await controller.cancel_task(task.task_id, reason="User interrupted with 'Stop'")

        cancel_coro = _delayed_cancel()

        # In execute_step, sleep for 200ms to allow cancellation to trigger
        async def _mock_step(t, s):
            await asyncio.sleep(0.2)
            return {"success": True}

        with patch.object(controller, "_execute_step", side_effect=_mock_step):
            exec_coro = controller.execute_task(task)
            res, _ = await asyncio.gather(exec_coro, cancel_coro)

        assert res["success"] is False
        assert res["state"] == "cancelled"
        assert task.state == TaskState.CANCELLED
        assert task.cancel_requested is True
        assert "Stop" in str(task.cancellation_reason)

    asyncio.run(_test())


def test_task_controller_timeout():
    """Verify task-level timeout terminates runaway tasks and transitions to FAILED."""
    async def _test():
        controller = TaskController()
        # Task with 100ms timeout
        task = controller.create_task("Hanging task", timeout_seconds=0.1)

        mock_planner = AsyncMock()
        # Mock planner hangs for 500ms
        async def _hanging_plan(*args, **kwargs):
            await asyncio.sleep(0.5)
            return TaskPlan(goal="Hanging task")

        mock_planner.create_plan.side_effect = _hanging_plan
        controller.planner = mock_planner

        mock_obs = AsyncMock()
        mock_obs.capture_world_state.return_value = WorldState()
        controller.observer = mock_obs

        res = await controller.execute_task(task)
        assert res["success"] is False
        assert res["state"] == "failed"
        assert "timeout" in res["error"].lower()
        assert task.state == TaskState.FAILED

    asyncio.run(_test())


def test_task_controller_successful_execution_cycle():
    """Verify full end-to-end task execution with observation, verification, and completion."""
    async def _test():
        controller = TaskController()
        task = controller.create_task("Open Chrome and play music")

        # Plan with 2 steps
        step1 = TaskStep(id="s1", description="Open browser", action_name="browser_navigate", arguments={"url": "https://google.com"})
        step2 = TaskStep(id="s2", description="Play video", action_name="browser_click", arguments={"selector": "#play"})
        term_pred = SuccessPredicate(predicate_type="media_playing")
        plan = TaskPlan(
            goal="Open Chrome and play music",
            steps=[step1, step2],
            terminal_predicates=[term_pred]
        )

        mock_planner = AsyncMock()
        mock_planner.create_plan.return_value = plan
        controller.planner = mock_planner

        mock_obs = AsyncMock()
        mock_obs.capture_world_state.return_value = WorldState()
        controller.observer = mock_obs

        mock_verifier = AsyncMock()
        # Steps verify True, terminal predicates verify True only after all steps execute
        mock_verifier.verify_step.return_value = True
        mock_verifier.check_predicates.side_effect = lambda preds, w: plan.current_step_index >= 2
        controller.verifier = mock_verifier

        # Mock tool call in MCP bridge
        with patch("backend.agent.task_controller.mcp_bridge.call_tool", new_callable=AsyncMock, return_value={"success": True}):
            res = await controller.execute_task(task)

        assert res["success"] is True
        assert res["state"] == "completed"
        assert task.state == TaskState.COMPLETED
        assert task.completed_at is not None
        assert step1.status == TaskStatus.COMPLETED
        assert step2.status == TaskStatus.COMPLETED

    asyncio.run(_test())


def test_task_controller_negative_terminal_predicate_does_not_abort_early():
    """Verify that a compound close plan with window_closed terminal predicates does not abort early."""
    async def _test():
        controller = TaskController()
        task = controller.create_task("Close Task Manager and close Settings")

        step1 = TaskStep(id="s1", description="Close Task Manager", action_name="close_app", arguments={"app_name": "task manager"})
        step2 = TaskStep(id="s2", description="Close Settings", action_name="close_app", arguments={"app_name": "settings"})
        term_preds = [
            SuccessPredicate(predicate_type="window_closed", target="task manager"),
            SuccessPredicate(predicate_type="window_closed", target="settings"),
        ]
        plan = TaskPlan(
            goal="Close Task Manager and close Settings",
            steps=[step1, step2],
            terminal_predicates=term_preds
        )

        mock_planner = AsyncMock()
        mock_planner.create_plan.return_value = plan
        controller.planner = mock_planner

        mock_obs = AsyncMock()
        mock_obs.capture_world_state.return_value = WorldState()
        controller.observer = mock_obs

        mock_verifier = AsyncMock()
        mock_verifier.verify_step.return_value = True
        # Even if check_predicates returns True immediately (vacuous window_closed truth):
        mock_verifier.check_predicates.return_value = True
        controller.verifier = mock_verifier

        with patch("backend.agent.task_controller.mcp_bridge.call_tool", new_callable=AsyncMock, return_value={"success": True}):
            res = await controller.execute_task(task)

        assert res["success"] is True
        assert res["state"] == "completed"
        # Both steps MUST have been executed and completed, not aborted after step 1
        assert step1.status == TaskStatus.COMPLETED
        assert step2.status == TaskStatus.COMPLETED

    asyncio.run(_test())

