"""
FRIDAY Autonomous Agent Controller
The core closed-loop execution engine orchestrating:
Goal -> Observe -> Plan -> Act -> Observe -> Verify -> Recover/Replan -> Complete.
"""

import asyncio
import json
import logging
import time
from typing import Any, Dict, Optional
from backend.agent.observer import UnifiedObserver, unified_observer
from backend.agent.planner import TaskPlanner, task_planner
from backend.agent.recovery import RecoveryManager, recovery_manager
from backend.agent.state import TaskPlan, TaskStatus, TaskStep, WorldState
from backend.agent.verifier import GoalVerifier, goal_verifier
from backend.tools.mcp_bridge import mcp_bridge

logger = logging.getLogger(__name__)

NON_RETRYABLE_ACTIONS = {
    "close_browser_tab",
    "close_window",
    "close_app",
    "kill_process",
    "delete_file",
    "delete_directory",
    "press_hotkey",
    "press_shortcut",
    "browser_tab_action",
}


class AutonomousAgentController:
    """
    Closed-loop computer-use agent controller.
    Ensures tasks are verified through observation before reporting completion.
    """

    def __init__(
        self,
        planner: Optional[TaskPlanner] = None,
        observer: Optional[UnifiedObserver] = None,
        verifier: Optional[GoalVerifier] = None,
        recovery: Optional[RecoveryManager] = None,
    ):
        self.planner = planner or task_planner
        self.observer = observer or unified_observer
        self.verifier = verifier or goal_verifier
        self.recovery = recovery or recovery_manager

    def _sanitize_step_retries(self, step: TaskStep):
        """Enforce 0 retries for destructive or closing actions to prevent repetitive spam loops."""
        if step.action_name in ("close_browser_tab", "close_window", "close_app", "kill_process", "delete_file", "delete_directory"):
            step.max_retries = 0
        elif step.action_name in ("press_hotkey", "press_shortcut"):
            args_str = str(step.arguments).lower()
            if any(k in args_str for k in ("w", "f4", "q", "delete")):
                step.max_retries = 0
        elif step.action_name == "browser_tab_action":
            act = str(step.arguments.get("action", "")).lower()
            if act in ("close", "close_tab"):
                step.max_retries = 0

    async def execute_goal(self, goal: str, max_iterations: int = 12) -> Dict[str, Any]:
        """
        Execute a natural-language goal end-to-end with continuous perception and verification.
        """
        clean_goal = str(goal).strip()
        logger.info(f"=== [Controller] STARTING AUTONOMOUS GOAL: '{clean_goal}' ===")
        t0 = time.perf_counter()

        # Notify UI via WebSocket
        try:
            from backend.server.websocket_manager import ws_manager
            await ws_manager.broadcast("status", {"state": "thinking", "goal": clean_goal})
        except Exception:
            pass

        # 1. Initial Desktop & Browser Observation
        world_state = await self.observer.capture_world_state()

        # 2. Synthesize Structured Plan with Success Predicates
        plan: TaskPlan = await self.planner.create_plan(clean_goal, world_state)
        logger.info(
            f"[Controller] Plan initialized with {len(plan.steps)} steps and "
            f"{len(plan.terminal_predicates)} terminal predicate(s)."
        )

        iteration = 0
        executed_actions = []
        last_failed_sig = None
        stagnation_count = 0

        while iteration < max_iterations and not plan.is_complete:
            iteration += 1
            step = plan.current_step()

            # If all steps executed, perform terminal verification
            if not step:
                if plan.terminal_predicates:
                    if await self.verifier.check_predicates(plan.terminal_predicates, world_state):
                        plan.is_complete = True
                        logger.info("[Controller] All steps completed and terminal predicates satisfied.")
                        break
                    else:
                        logger.warning("[Controller] All steps completed but terminal predicates failed. Replanning...")
                        old_step_count = len(plan.steps)
                        plan = await self.planner.replan(plan, world_state, reason="Terminal predicates not satisfied")
                        if len(plan.steps) <= old_step_count or not plan.current_step():
                            logger.error("[Controller] Terminal predicates failed and replan could not generate new steps. Task failed.")
                            plan.is_complete = False
                            break
                        continue
                else:
                    plan.is_complete = not any(s.status == TaskStatus.FAILED for s in plan.steps)
                    break

            # Enforce non-retryable boundaries
            self._sanitize_step_retries(step)

            logger.info(f"[Controller Turn {iteration}] Step {plan.current_step_index + 1}/{len(plan.steps)}: '{step.description}' ({step.action_name})")
            step.status = TaskStatus.IN_PROGRESS

            # Broadcast step to UI
            try:
                from backend.server.websocket_manager import ws_manager
                await ws_manager.broadcast("tool_call", {
                    "tool": step.action_name,
                    "arguments": step.arguments,
                    "description": step.description
                })
            except Exception:
                pass

            # 3. Action Execution via MCP Bridge
            action_res = await mcp_bridge.call_tool(step.action_name, step.arguments)
            step.result = action_res
            executed_actions.append(step.action_name)
            logger.info(f"[Controller Turn {iteration}] Action result: {str(action_res)[:180]}")

            # 4. Mandatory Post-Action Settling & Observation
            await asyncio.sleep(0.6)  # Give OS/browser time to paint
            world_state = await self.observer.capture_world_state()

            # 5. Step-Level Verification
            step_verified = await self.verifier.verify_step(step, world_state)
            if step_verified:
                step.status = TaskStatus.COMPLETED
                logger.info(f"[Controller Turn {iteration}] Step '{step.description}' VERIFIED.")
                plan.advance()
                last_failed_sig = None
                stagnation_count = 0
            else:
                logger.warning(f"[Controller Turn {iteration}] Step '{step.description}' VERIFICATION FAILED.")

                # Anti-loop circuit breaker: detect if the same action+args fails twice consecutively
                step_sig = (step.action_name, json.dumps(step.arguments, sort_keys=True, default=str))
                if step_sig == last_failed_sig:
                    stagnation_count += 1
                    if stagnation_count >= 2:
                        logger.error(
                            f"[Controller] Loop circuit breaker triggered: step '{step.action_name}' repeated failure. "
                            f"Aborting execution loop to prevent destructive spam."
                        )
                        step.status = TaskStatus.FAILED
                        break
                else:
                    last_failed_sig = step_sig
                    stagnation_count = 1

                step.retries_taken += 1
                old_step_id = step.id
                if step.retries_taken <= step.max_retries:
                    step.status = TaskStatus.RECOVERING
                    rec_ok = await self.recovery.attempt_recovery(step, world_state)
                    if rec_ok:
                        logger.info(f"[Controller] Recovery reflex succeeded. Retrying step '{step.description}'...")
                    else:
                        plan = await self.planner.replan(plan, world_state, reason=f"Failed to verify step: {step.description}")
                        if plan.current_step() and plan.current_step().id == old_step_id:
                            logger.warning(f"[Controller] Replan did not advance or replace step '{step.description}'. Advancing past failed step.")
                            plan.advance()
                else:
                    step.status = TaskStatus.FAILED
                    plan = await self.planner.replan(plan, world_state, reason="Max retries exceeded")
                    if plan.current_step() and plan.current_step().id == old_step_id:
                        logger.warning(f"[Controller] Replan did not advance or replace failed step '{step.description}'. Advancing past failed step.")
                        plan.advance()

            # 6. Check Terminal Predicates Early (Short-Circuit on Early Success)
            if plan.terminal_predicates:
                if await self.verifier.check_predicates(plan.terminal_predicates, world_state):
                    logger.info("[Controller] Terminal goal predicates satisfied early! Completing task.")
                    plan.is_complete = True
                    break

        dur_ms = int((time.perf_counter() - t0) * 1000)
        logger.info(
            f"=== [Controller] GOAL {'ACCOMPLISHED' if plan.is_complete else 'INCOMPLETE'} "
            f"({dur_ms}ms | Steps: {plan.current_step_index}/{len(plan.steps)}) ==="
        )

        return {
            "success": plan.is_complete,
            "goal": clean_goal,
            "steps_completed": plan.current_step_index,
            "total_steps": len(plan.steps),
            "executed_actions": executed_actions,
            "duration_ms": dur_ms,
            "terminal_verified": plan.is_complete
        }


# Global controller instance
autonomous_controller = AutonomousAgentController()
