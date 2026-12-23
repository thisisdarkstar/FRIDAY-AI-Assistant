"""
FRIDAY Task Controller
Authoritative Execution & Lifecycle Boundary for Autonomous Tasks.
Implements:
- 12-State Authoritative Task Lifecycle (TaskState)
- Per-task and per-step execution timeouts
- Async Cancellation Token & Instant Barge-in Interruption
- Real-time WebSocket Telemetry Broadcasting
- Deterministic Step Execution, Observation, Verification, and Replanning
"""

import asyncio
import json
import logging
import time
import uuid
from typing import Any, Dict, List, Optional

from backend.agent.observer import UnifiedObserver, unified_observer
from backend.agent.planner import TaskPlanner, task_planner
from backend.agent.recovery import RecoveryManager, recovery_manager
from backend.agent.state import TaskContext, TaskPlan, TaskState, TaskStatus, TaskStep, WorldState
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


class TaskController:
    """
    Authoritative Task Controller for FRIDAY.
    Owns the full lifecycle of an autonomous task, ensuring deterministic boundaries,
    per-step/task timeouts, instant cancellation, and verified completions.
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

        self.tasks: Dict[str, TaskContext] = {}
        self.active_task: Optional[TaskContext] = None
        self.execution_mode: str = "drive"  # "dry_run" | "guide" | "drive"
        self._lock: Optional[asyncio.Lock] = None
        self._cancel_event: Optional[asyncio.Event] = None

    def set_execution_mode(self, mode: str) -> str:
        """Switch TaskController execution mode: 'dry_run', 'guide', or 'drive'."""
        norm = str(mode or "drive").strip().lower()
        if norm not in ("dry_run", "guide", "drive"):
            raise ValueError(f"Invalid execution_mode '{mode}'. Expected 'dry_run', 'guide', or 'drive'.")
        self.execution_mode = norm
        return self.execution_mode

    @property
    def lock(self) -> asyncio.Lock:
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None
        if self._lock is None or getattr(self._lock, "_loop", None) not in (loop, None):
            self._lock = asyncio.Lock()
        return self._lock

    @property
    def cancel_event(self) -> asyncio.Event:
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None
        if self._cancel_event is None or getattr(self._cancel_event, "_loop", None) not in (loop, None):
            self._cancel_event = asyncio.Event()
        return self._cancel_event

    # =========================================================================
    # 1. Telemetry & State Broadcasting
    # =========================================================================

    async def _broadcast_state_change(self, task: TaskContext, extra: Optional[Dict[str, Any]] = None) -> None:
        """Broadcast state transition event to WebSocket clients."""
        payload = {
            "task_id": task.task_id,
            "goal": task.goal,
            "state": task.state.value if hasattr(task.state, "value") else str(task.state),
            "created_at": task.created_at,
            "started_at": task.started_at,
            "completed_at": task.completed_at,
            "cancel_requested": task.cancel_requested,
            "last_error": task.last_error,
            "last_failure_type": task.last_failure_type,
            "recovery_history": list(task.recovery_history),
            "extra": extra or {},
        }
        try:
            from backend.server.websocket_manager import ws_manager
            await ws_manager.broadcast("task_state_changed", payload)
        except Exception:
            pass

    # =========================================================================
    # 2. Task Lifecycle Management
    # =========================================================================

    def create_task(
        self,
        goal: str,
        timeout_seconds: float = 120.0,
        step_timeout_seconds: float = 30.0,
    ) -> TaskContext:
        """Instantiate a new task with unique ID and authoritative state."""
        clean_goal = str(goal).strip()
        task_id = f"task_{int(time.time())}_{uuid.uuid4().hex[:6]}"
        task = TaskContext(
            task_id=task_id,
            goal=clean_goal,
            state=TaskState.CREATED,
            timeout_seconds=timeout_seconds,
            step_timeout_seconds=step_timeout_seconds,
        )
        self.tasks[task_id] = task
        logger.info(f"[TaskController] Created task '{task_id}': '{clean_goal}'")
        return task

    def get_task(self, task_id: str) -> Optional[TaskContext]:
        """Lookup task by ID."""
        return self.tasks.get(task_id)

    def get_active_task(self) -> Optional[TaskContext]:
        """Return the currently executing task if any."""
        return self.active_task

    async def cancel_task(self, task_id: Optional[str] = None, reason: str = "User requested cancellation") -> Dict[str, Any]:
        """
        Cancel a running task or the active task immediately.
        Signals cancellation token, halts active steps, and broadcasts state update.
        """
        target_task = self.tasks.get(task_id) if task_id else self.active_task
        if not target_task:
            return {"success": False, "message": "No task found to cancel."}

        target_task.cancel_requested = True
        target_task.cancellation_reason = reason
        target_task.completed_at = time.time()
        target_task.transition_to(TaskState.CANCELLED, {"reason": reason})

        self.cancel_event.set()
        await self._broadcast_state_change(target_task, {"reason": reason})

        logger.info(f"[TaskController] Task '{target_task.task_id}' CANCELLED. Reason: {reason}")
        return {
            "success": True,
            "task_id": target_task.task_id,
            "state": "cancelled",
            "message": f"Task '{target_task.task_id}' cancelled: {reason}",
        }

    async def cancel_current_task(self, reason: str = "User requested cancellation") -> Dict[str, Any]:
        """Convenience method for voice barge-in or UI stop button."""
        return await self.cancel_task(task_id=None, reason=reason)

    # =========================================================================
    # 3. Step Execution & Verification Loop
    # =========================================================================

    def _sanitize_step_retries(self, step: TaskStep) -> None:
        """Enforce 0 retries for destructive or closing actions to prevent loops."""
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

    async def _execute_step(self, task: TaskContext, step: TaskStep, world_state: Any = None) -> Dict[str, Any]:
        """Execute a single action step with per-step timeout, ToolCritic validation, and instant cancellation check."""
        if task.cancel_requested or (self._cancel_event is not None and self._cancel_event.is_set()):
            raise asyncio.CancelledError(task.cancellation_reason or "Cancelled before step execution")

        step.status = TaskStatus.IN_PROGRESS
        action_name = step.action_name
        arguments = step.arguments

        # Pre-execution Tool Critic check (FAIL-CLOSED)
        try:
            from backend.agent.critic import tool_critic
            verdict = tool_critic.validate_tool_call(action_name, arguments, world_state)
            if not verdict.approved:
                logger.warning(f"[TaskController] [{task.task_id}] Step '{step.id}' rejected by ToolCritic: {verdict.reason}")
                step.status = TaskStatus.FAILED
                step.error = verdict.reason
                res = {
                    "success": False,
                    "error": verdict.reason,
                    "failure_type": verdict.failure_type.value if verdict.failure_type else "CRITIC_REJECTED",
                    "blocked_by_critic": True,
                }
                step.result = res
                return res
            arguments = verdict.sanitized_arguments
        except Exception as ex:
            logger.error(f"[TaskController] [{task.task_id}] Critic validation error for '{action_name}' — failing closed: {ex}")
            step.status = TaskStatus.FAILED
            step.error = f"Critic validation error: {ex}"
            res = {
                "success": False,
                "error": step.error,
                "failure_type": "CRITIC_ERROR",
                "blocked_by_critic": True,
            }
            step.result = res
            return res

        logger.info(f"[TaskController] [{task.task_id}] Executing step: '{step.description}' ({action_name})")

        try:
            from backend.server.websocket_manager import ws_manager
            await ws_manager.broadcast("tool_call", {
                "tool": action_name,
                "name": action_name,
                "arguments": arguments,
                "task_id": task.task_id,
                "step_id": step.id,
            })
        except Exception:
            pass

        # Respect TaskController execution_mode ('dry_run' never dispatches OS input)
        if self.execution_mode == "dry_run":
            sim_result = {
                "success": True,
                "verified": True,
                "dry_run": True,
                "message": f"[dry_run] Simulated {action_name} with args {arguments}",
                "data": {"action": action_name, "arguments": arguments},
            }
            step.result = sim_result
            return sim_result

        tool_task = asyncio.create_task(mcp_bridge.call_tool(action_name, arguments))
        cancel_waiter = asyncio.create_task(self.cancel_event.wait())

        # Resolve step timeout: honour long-running tool timeouts if defined, otherwise task default
        step_timeout = max(task.step_timeout_seconds, mcp_bridge._resolve_tool_timeout(action_name))

        done, pending = await asyncio.wait(
            [tool_task, cancel_waiter],
            timeout=step_timeout,
            return_when=asyncio.FIRST_COMPLETED,
        )

        for p in pending:
            p.cancel()

        if cancel_waiter in done:
            raise asyncio.CancelledError(task.cancellation_reason or "Task was cancelled during step execution")

        if tool_task not in done:
            raise asyncio.TimeoutError(f"Step '{step.id}' exceeded step timeout of {step_timeout}s")

        result = tool_task.result()
        step.result = result

        try:
            from backend.server.websocket_manager import ws_manager
            await ws_manager.broadcast("tool_result", {
                "tool": action_name,
                "name": action_name,
                "success": result.get("success", True) if isinstance(result, dict) else True,
                "result": result,
                "task_id": task.task_id,
                "step_id": step.id,
            })
        except Exception:
            pass

        return result

    # =========================================================================
    # 4. Master Task Execution Entrypoint
    # =========================================================================

    async def execute_task(self, task: TaskContext, max_iterations: int = 15) -> Dict[str, Any]:
        """
        Execute an autonomous task from start to completion.
        Enforces:
        CREATED -> UNDERSTANDING -> PLANNING -> EXECUTING (with observation/verification/recovery) -> COMPLETED/FAILED/CANCELLED.
        """
        async with self.lock:
            self.active_task = task
            self.cancel_event.clear()
            task.started_at = time.time()
            try:
                from backend.utils.input_guard import input_guard
                input_guard.begin_session()
            except Exception:
                pass

            try:
                # Wrap the entire workflow in task-level timeout
                return await asyncio.wait_for(
                    self._run_task_lifecycle(task, max_iterations),
                    timeout=task.timeout_seconds,
                )
            except asyncio.TimeoutError:
                task.last_error = f"Task exceeded maximum timeout of {task.timeout_seconds}s"
                task.completed_at = time.time()
                task.transition_to(TaskState.FAILED, {"error": "timeout"})
                await self._broadcast_state_change(task, {"error": task.last_error})
                logger.error(f"[TaskController] Task '{task.task_id}' TIMEOUT after {task.timeout_seconds}s")
                return {
                    "success": False,
                    "task_id": task.task_id,
                    "state": "failed",
                    "error": task.last_error,
                    "terminal_verified": False,
                    "failure_type": "TIMEOUT",
                    "duration_ms": int((time.time() - task.started_at) * 1000),
                }
            except asyncio.CancelledError as e:
                task.completed_at = time.time()
                task.transition_to(TaskState.CANCELLED, {"reason": str(e)})
                await self._broadcast_state_change(task, {"reason": str(e)})
                logger.info(f"[TaskController] Task '{task.task_id}' CANCELLED.")
                return {
                    "success": False,
                    "task_id": task.task_id,
                    "state": "cancelled",
                    "message": task.cancellation_reason or "Task was cancelled",
                    "terminal_verified": False,
                    "failure_type": "CANCELLED",
                    "duration_ms": int((time.time() - task.started_at) * 1000),
                }
            finally:
                self.active_task = None

    async def _run_task_lifecycle(self, task: TaskContext, max_iterations: int) -> Dict[str, Any]:
        """Inner lifecycle loop driven by explicit state transitions."""
        t0 = task.started_at or time.time()

        # Phase 1: Understanding & Initial World State
        task.transition_to(TaskState.UNDERSTANDING)
        await self._broadcast_state_change(task)
        world_state = await self.observer.capture_world_state()

        if task.cancel_requested or self._cancel_event.is_set():
            raise asyncio.CancelledError(task.cancellation_reason)

        # Phase 2: Planning
        task.transition_to(TaskState.PLANNING)
        await self._broadcast_state_change(task)
        if task.plan is not None and task.plan.steps:
            plan = task.plan
        else:
            # Build conversation/task history context for pronoun and anaphora resolution
            recent_history: List[Dict[str, Any]] = list(task.history)
            if not recent_history and hasattr(self, "tasks"):
                for past_task in list(self.tasks.values())[-5:]:
                    if past_task.task_id != task.task_id and past_task.goal:
                        recent_history.append({"goal": past_task.goal})
            plan = await self.planner.create_plan(task.goal, world_state, history=recent_history)
            task.plan = plan

        logger.info(
            f"[TaskController] [{task.task_id}] Plan generated with {len(plan.steps)} steps and "
            f"{len(plan.terminal_predicates)} terminal predicate(s)."
        )

        iteration = 0
        last_failed_sig = None
        stagnation_count = 0
        while iteration < max_iterations and not plan.is_complete:
            iteration += 1

            if task.cancel_requested or self._cancel_event.is_set():
                raise asyncio.CancelledError(task.cancellation_reason)

            step = plan.current_step()

            # Terminal verification check when all plan steps exhausted
            if not step:
                if plan.terminal_predicates:
                    task.transition_to(TaskState.VERIFYING)
                    await self._broadcast_state_change(task)
                    if await self.verifier.check_predicates(plan.terminal_predicates, world_state):
                        plan.is_complete = True
                        logger.info(f"[TaskController] [{task.task_id}] Terminal predicates verified!")
                        break
                    else:
                        task.transition_to(TaskState.RECOVERING)
                        await self._broadcast_state_change(task)
                        old_step_count = len(plan.steps)
                        plan = await self.planner.replan(plan, world_state, reason="Terminal predicates not satisfied")
                        task.plan = plan
                        if len(plan.steps) <= old_step_count or not plan.current_step():
                            logger.error(f"[TaskController] [{task.task_id}] Replanning failed to generate new steps.")
                            plan.is_complete = False
                            break
                        continue
                else:
                    plan.is_complete = not any(s.status == TaskStatus.FAILED for s in plan.steps)
                    break

            # Step Execution Cycle
            self._sanitize_step_retries(step)

            # 1. Resolving capabilities / preconditions
            task.transition_to(TaskState.RESOLVING_CAPABILITIES, {"step_id": step.id, "action": step.action_name})
            await self._broadcast_state_change(task)

            # 2. Executing step
            task.transition_to(TaskState.EXECUTING, {"step_id": step.id, "action": step.action_name})
            await self._broadcast_state_change(task)

            # Broadcast progress at start of step (Phase 5 Item 5.2)
            try:
                from backend.server.websocket_manager import ws_manager
                await ws_manager.broadcast("task_progress", {
                    "task_id": task.task_id,
                    "goal": task.goal,
                    "step_index": plan.current_step_index + 1,
                    "total_steps": len(plan.steps),
                    "step_id": step.id,
                    "description": step.description,
                    "action_name": step.action_name,
                    "status": "executing",
                })
            except Exception:
                pass

            prev_world_state = world_state
            try:
                await self._execute_step(task, step, world_state)
            except asyncio.CancelledError:
                raise
            except Exception as ex:
                logger.error(f"[TaskController] [{task.task_id}] Step '{step.id}' threw exception: {ex}")
                step.error = str(ex)
                step.status = TaskStatus.FAILED

            # 1. Gate: Requires Human Confirmation
            if isinstance(step.result, dict) and step.result.get("requires_confirmation") and not step.arguments.get("confirmed"):
                task.last_error = step.result.get("error") or "Confirmation required"
                task.last_failure_type = "CONFIRMATION_REQUIRED"
                step.status = TaskStatus.FAILED
                task.transition_to(TaskState.FAILED, {"reason": "confirmation_required"})
                await self._broadcast_state_change(task)
                duration_ms = int((time.time() - t0) * 1000)
                prompt_text = step.result.get("error") or step.result.get("message") or f"This action ('{step.action_name}') needs your confirmation before I proceed."
                return {
                    "success": False,
                    "task_id": task.task_id,
                    "state": "waiting_for_confirmation",
                    "goal": task.goal,
                    "duration_ms": duration_ms,
                    "requires_confirmation": True,
                    "pending_confirmation": {
                        "tool": step.action_name,
                        "arguments": step.arguments,
                        "prompt": prompt_text,
                    },
                    "failure_type": "CONFIRMATION_REQUIRED",
                    "executed_actions": [s.action_name for s in plan.steps if s.status == TaskStatus.COMPLETED],
                    "step_results": {s.id: s.result for s in plan.steps if s.result is not None},
                    "terminal_verified": False,
                    "error": prompt_text,
                    "final_world_state": world_state.model_dump(),
                }

            # 2. Gate: Blocked by ToolCritic or SafetyPolicy (fail closed)
            if isinstance(step.result, dict) and step.result.get("blocked_by_critic"):
                step.status = TaskStatus.FAILED
                task.last_error = step.result.get("error") or "Blocked by tool critic"
                task.last_failure_type = step.result.get("failure_type") or "CRITIC_REJECTED"
                task.transition_to(TaskState.FAILED, {"reason": task.last_error})
                await self._broadcast_state_change(task)
                break

            if isinstance(step.result, dict) and step.result.get("blocked_by_policy"):
                step.status = TaskStatus.FAILED
                task.last_error = step.result.get("error") or "Blocked by safety policy"
                task.last_failure_type = "SAFETY_BLOCKED"
                task.transition_to(TaskState.FAILED, {"reason": task.last_error})
                await self._broadcast_state_change(task)
                break

            # 3. Waiting for observation (DOM settling & visual render)
            task.transition_to(TaskState.WAITING_FOR_OBSERVATION, {"step_id": step.id})
            await self._broadcast_state_change(task)
            await asyncio.sleep(0.5)
            if task.cancel_requested or self._cancel_event.is_set():
                raise asyncio.CancelledError(task.cancellation_reason)

            world_state = await self.observer.capture_world_state()

            # 4. Verifying step outcome
            task.transition_to(TaskState.VERIFYING, {"step_id": step.id})
            await self._broadcast_state_change(task)
            step_verified = await self.verifier.verify_step(step, world_state, prev_world_state)

            if step_verified:
                step.status = TaskStatus.COMPLETED
                logger.info(f"[TaskController] [{task.task_id}] Step '{step.id}' verified successfully.")
                try:
                    from backend.server.websocket_manager import ws_manager
                    await ws_manager.broadcast("task_progress", {
                        "task_id": task.task_id,
                        "goal": task.goal,
                        "step_index": plan.current_step_index + 1,
                        "total_steps": len(plan.steps),
                        "step_id": step.id,
                        "description": step.description,
                        "action_name": step.action_name,
                        "status": "completed",
                    })
                except Exception:
                    pass
                plan.advance()
                last_failed_sig = None
                stagnation_count = 0
            else:
                logger.warning(f"[TaskController] [{task.task_id}] Step '{step.id}' verification failed.")

                # Anti-loop circuit breaker: detect if the same action+args fails twice consecutively
                step_sig = (step.action_name, json.dumps(step.arguments, sort_keys=True, default=str))
                if step_sig == last_failed_sig:
                    stagnation_count += 1
                    if stagnation_count >= 2:
                        logger.error(
                            f"[TaskController] [{task.task_id}] Loop circuit breaker triggered: "
                            f"step '{step.action_name}' repeated failure. Aborting execution loop."
                        )
                        step.status = TaskStatus.FAILED
                        task.last_error = f"Loop circuit breaker triggered on repeated failure of '{step.action_name}'"
                        if not task.last_failure_type:
                            task.last_failure_type = "VERIFICATION_FAILED"
                        task.transition_to(TaskState.FAILED, {"reason": task.last_error})
                        await self._broadcast_state_change(task)
                        break
                else:
                    last_failed_sig = step_sig
                    stagnation_count = 1
                from backend.agent.taxonomy import classify_failure
                err_input = step.error or (step.result.get("error") if isinstance(step.result, dict) else None) or "Verification failed"
                diagnosis = classify_failure(
                    error_input=err_input,
                    action_name=step.action_name,
                    step_id=step.id,
                    attempt_number=step.retries_taken + 1
                )
                task.last_failure_type = diagnosis.failure_type.value
                logger.info(
                    f"[TaskController] [{task.task_id}] Failure classified as {diagnosis.failure_type.value}: "
                    f"strategy={diagnosis.recommended_strategy}"
                )

                if not diagnosis.can_retry:
                    step.status = TaskStatus.FAILED
                    task.last_error = f"Non-retryable failure: {diagnosis.failure_type.value} ({diagnosis.error_message})"
                    task.last_failure_type = diagnosis.failure_type.value
                    task.transition_to(TaskState.FAILED, {"reason": task.last_error})
                    await self._broadcast_state_change(task)
                    break

                step.retries_taken += 1
                if step.retries_taken <= step.max_retries:
                    task.transition_to(
                        TaskState.RECOVERING,
                        {"step_id": step.id, "attempt": step.retries_taken, "strategy": diagnosis.recommended_strategy}
                    )
                    await self._broadcast_state_change(task)
                    recovery_ok = await self.recovery.attempt_recovery(step, world_state)
                    task.recovery_history.append({
                        "step_id": step.id,
                        "action_name": step.action_name,
                        "attempt": step.retries_taken,
                        "strategy": diagnosis.recommended_strategy,
                        "failure_type": diagnosis.failure_type.value,
                        "success": bool(recovery_ok),
                        "timestamp": time.time(),
                    })
                    if task.cancel_requested or self.cancel_event.is_set():
                        raise asyncio.CancelledError(task.cancellation_reason)
                    if not recovery_ok:
                        plan = await self.planner.replan(
                            plan, world_state, reason=f"Step '{step.description}' failed: {diagnosis.failure_type.value}"
                        )
                        task.plan = plan
                else:
                    step.status = TaskStatus.FAILED
                    task.recovery_history.append({
                        "step_id": step.id,
                        "action_name": step.action_name,
                        "attempt": step.retries_taken,
                        "strategy": "replan",
                        "failure_type": diagnosis.failure_type.value,
                        "success": False,
                        "timestamp": time.time(),
                    })
                    task.transition_to(TaskState.RECOVERING, {"step_id": step.id, "replan": True})
                    await self._broadcast_state_change(task)
                    plan = await self.planner.replan(plan, world_state, reason=f"Max retries exceeded for step {step.id}")
                    task.plan = plan

            if task.cancel_requested or self.cancel_event.is_set():
                raise asyncio.CancelledError(task.cancellation_reason)

            # Check if all planned steps are complete (with zero failed steps) and terminal predicates are met.
            # Never terminate early while operational steps (like typing text, clicking, saving) are still pending or failed.
            has_pending_steps = any(s.status == TaskStatus.PENDING for s in plan.steps)
            has_failed_steps = any(s.status == TaskStatus.FAILED for s in plan.steps)
            if not has_pending_steps and not has_failed_steps and len(plan.terminal_predicates) > 0:
                if await self.verifier.check_predicates(plan.terminal_predicates, world_state):
                    logger.info(f"[TaskController] [{task.task_id}] Terminal predicates satisfied!")
                    plan.is_complete = True
                    break

        # Final Transition
        task.completed_at = time.time()
        duration_ms = int((task.completed_at - t0) * 1000)

        # Collect the action names of steps that actually executed (verified or attempted),
        # so callers can synthesize honest, evidence-based responses.
        executed_actions = [
            s.action_name
            for s in plan.steps
            if s.status in (TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.IN_PROGRESS, TaskStatus.RECOVERING)
        ]

        step_results = {s.id: s.result for s in plan.steps if s.result is not None}

        if plan.is_complete:
            task.transition_to(TaskState.COMPLETED, {"duration_ms": duration_ms})
            await self._broadcast_state_change(task)
            logger.info(f"[TaskController] [{task.task_id}] Task COMPLETED successfully in {duration_ms}ms.")
            return {
                "success": True,
                "task_id": task.task_id,
                "state": "completed",
                "goal": task.goal,
                "duration_ms": duration_ms,
                "steps_completed": plan.current_step_index,
                "total_steps": len(plan.steps),
                "executed_actions": executed_actions,
                "step_results": step_results,
                "terminal_verified": True,
                "recovery_history": list(task.recovery_history),
                "final_world_state": world_state.model_dump(),
            }
        else:
            task.transition_to(TaskState.FAILED, {"duration_ms": duration_ms})
            await self._broadcast_state_change(task)
            logger.error(f"[TaskController] [{task.task_id}] Task FAILED in {duration_ms}ms.")
            return {
                "success": False,
                "task_id": task.task_id,
                "state": "failed",
                "goal": task.goal,
                "duration_ms": duration_ms,
                "steps_completed": plan.current_step_index,
                "total_steps": len(plan.steps),
                "executed_actions": executed_actions,
                "step_results": step_results,
                "terminal_verified": False,
                "failure_type": task.last_failure_type or "VERIFICATION_FAILED",
                "recovery_history": list(task.recovery_history),
                "error": task.last_error or "One or more steps failed or could not be verified",
                "final_world_state": world_state.model_dump(),
            }

    async def execute_goal(
        self,
        goal: str,
        timeout_seconds: float = 120.0,
        step_timeout_seconds: float = 30.0,
        max_iterations: int = 15,
    ) -> Dict[str, Any]:
        """High-level shortcut creating and executing a task in one call."""
        task = self.create_task(goal, timeout_seconds=timeout_seconds, step_timeout_seconds=step_timeout_seconds)
        return await self.execute_task(task, max_iterations=max_iterations)


# Global Singleton Instance
task_controller = TaskController()
