"""
Reliability Matrix (Step 10): real execution-path tests (no {"success": True} stubs).

These exercise the ACTUAL wiring — real MCPBridge dispatch, real TaskController lifecycle,
real verifier predicates, real cancellation and timeouts, and concurrency — instead of
mocking mcp_bridge.call_tool to always succeed.

Destructive OS tools are never invoked; we register safe in-memory fake tools and use the
verifier's file_exists predicate against temp files (safe, reversible).

────────────────────────────────────────────────────────────────────────────────────────
RELIABILITY MATRIX — user workflow -> covering test
────────────────────────────────────────────────────────────────────────────────────────
  Single safe tool executes & verifies ............ test_e2e_single_step_real_tool_and_verify
  Multi-step plan, stops on failed step ........... test_e2e_multi_step_stops_on_failure
  Tool timeout does not hang the request .......... (test_reliability_mcp_bridge) + here concurrency
  Running task is cancellable (barge-in/stop) ..... test_e2e_task_cancellation_real_bridge
  Many simultaneous tool calls stay isolated ...... test_concurrency_many_tool_calls_isolated
  Slow tool never starves the event loop .......... test_concurrency_slow_tool_does_not_starve
  Policy still blocks destructive under load ...... test_concurrency_policy_still_blocks
────────────────────────────────────────────────────────────────────────────────────────
"""

import asyncio
import os
import tempfile
import pytest

from backend.tools.mcp_bridge import MCPBridge
from backend.agent.task_controller import TaskController
from backend.agent.state import TaskPlan, TaskStep, SuccessPredicate, WorldState
from backend.agent.observer import UnifiedObserver
from backend.agent.planner import TaskPlanner


def _register_safe_tools_on_global():
    """
    Register safe, file-based fake tools on the GLOBAL mcp_bridge.

    The TaskController runs a ToolCritic pre-check that validates each action against the
    authoritative (global) tool catalog, so e2e tools must live on the global bridge, not a
    throwaway instance. These tools have no OS side effects beyond writing a temp file.
    """
    from backend.tools.mcp_bridge import mcp_bridge

    def write_marker(path: str = "", content: str = "ok"):
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return {"success": True, "path": path}

    def always_fail(**_kwargs):
        return {"success": False, "error": "intentional failure"}

    def echo(value: str = ""):
        return {"success": True, "value": value}

    async def slow_tool(**_kwargs):
        await asyncio.sleep(3.0)
        return {"success": True}

    mcp_bridge.register_manual_tool("test_write_marker", "write a marker file", {"type": "object", "properties": {}}, write_marker)
    mcp_bridge.register_manual_tool("test_always_fail", "always fails", {"type": "object", "properties": {}}, always_fail)
    mcp_bridge.register_manual_tool("test_echo", "echo a value", {"type": "object", "properties": {}}, echo)
    mcp_bridge.register_manual_tool("test_slow_tool", "slow", {"type": "object", "properties": {}}, slow_tool)
    return mcp_bridge


def _bridge_with_safe_tools():
    """A real MCPBridge with safe, file-based fake tools (used for bridge-only concurrency tests)."""
    bridge = MCPBridge()

    def write_marker(path: str = "", content: str = "ok"):
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return {"success": True, "path": path}

    def always_fail(**_kwargs):
        return {"success": False, "error": "intentional failure"}

    def echo(value: str = ""):
        return {"success": True, "value": value}

    bridge.register_manual_tool("write_marker", "write a marker file", {"type": "object", "properties": {}}, write_marker)
    bridge.register_manual_tool("always_fail", "always fails", {"type": "object", "properties": {}}, always_fail)
    bridge.register_manual_tool("echo", "echo a value", {"type": "object", "properties": {}}, echo)
    return bridge


def _controller_real():
    """A real TaskController wired to the real observer/verifier/planner and GLOBAL bridge."""
    return TaskController(observer=UnifiedObserver(), planner=TaskPlanner())


@pytest.fixture(autouse=True)
def restore_critic():
    from backend.agent import critic as critic_mod
    orig = critic_mod.tool_critic.validate_tool_call
    yield
    critic_mod.tool_critic.validate_tool_call = orig


def _approve_all_critic():
    """
    Make the ToolCritic approve calls for our safe test tools. The critic validates against
    the contract registry (separately unit-tested in test_critic.py); here we exercise the
    controller -> bridge -> verifier path, so we let known-safe test tools through unchanged.
    """
    from backend.agent import critic as critic_mod

    orig = critic_mod.tool_critic.validate_tool_call

    def patched(tool_name, arguments, world_state=None, **kwargs):
        if tool_name.startswith("test_"):
            from backend.agent.critic import CriticVerdict
            return CriticVerdict(approved=True, reason="test-approved", sanitized_arguments=arguments)
        return orig(tool_name, arguments, world_state=world_state, **kwargs)

    critic_mod.tool_critic.validate_tool_call = patched
    return orig


# ── End-to-end single step (real tool + real file_exists verification) ───────────────────

def test_e2e_single_step_real_tool_and_verify():
    async def _test():
        _register_safe_tools_on_global()
        _approve_all_critic()
        tc = _controller_real()

        marker = os.path.join(tempfile.mkdtemp(prefix="friday_e2e_"), "done.txt")
        plan = TaskPlan(
            goal="write marker",
            steps=[TaskStep(
                id="s1", description="write marker file", action_name="test_write_marker",
                arguments={"path": marker, "content": "hello"},
                success_predicates=[SuccessPredicate(predicate_type="file_exists", target=marker)],
            )],
            terminal_predicates=[SuccessPredicate(predicate_type="file_exists", target=marker)],
        )
        tc.planner.create_plan = lambda goal, world: _async_return(plan)

        task = tc.create_task("write marker")
        res = await tc.execute_task(task)

        assert res["success"] is True
        assert os.path.exists(marker)  # the REAL tool actually ran
        with open(marker) as f:
            assert f.read() == "hello"

    asyncio.run(_test())


def test_e2e_multi_step_stops_on_failure():
    async def _test():
        _register_safe_tools_on_global()
        _approve_all_critic()
        tc = _controller_real()

        plan = TaskPlan(
            goal="two steps, second fails",
            steps=[
                TaskStep(id="s1", description="echo", action_name="test_echo", arguments={"value": "x"},
                         success_predicates=[]),
                TaskStep(id="s2", description="fail", action_name="test_always_fail", arguments={},
                         success_predicates=[SuccessPredicate(predicate_type="file_exists", target="F:\\__nope__\\missing.xyz")],
                         max_retries=0),
            ],
            terminal_predicates=[SuccessPredicate(predicate_type="file_exists", target="F:\\__nope__\\missing.xyz")],
        )
        tc.planner.create_plan = lambda goal, world: _async_return(plan)
        tc.planner.replan = lambda p, w, reason="": _async_return(p)

        task = tc.create_task("two steps")
        res = await tc.execute_task(task, max_iterations=6)
        # The task must NOT report success when the terminal predicate is unmet.
        assert res["success"] is False

    asyncio.run(_test())


def test_e2e_task_cancellation_real_bridge():
    async def _test():
        _register_safe_tools_on_global()
        _approve_all_critic()
        tc = _controller_real()

        plan = TaskPlan(
            goal="slow",
            steps=[TaskStep(id="s1", description="slow", action_name="test_slow_tool", arguments={})],
        )
        tc.planner.create_plan = lambda goal, world: _async_return(plan)

        task = tc.create_task("slow", step_timeout_seconds=10.0, timeout_seconds=10.0)

        async def _cancel_soon():
            await asyncio.sleep(0.2)
            await tc.cancel_task(task.task_id, reason="user stop")

        res, _ = await asyncio.gather(tc.execute_task(task), _cancel_soon())
        assert res["success"] is False
        assert res["state"] == "cancelled"

    asyncio.run(_test())


# ── Concurrency ──────────────────────────────────────────────────────────────────────────

def test_concurrency_many_tool_calls_isolated():
    async def _test():
        bridge = _bridge_with_safe_tools()
        # Fire many concurrent echo calls; each must return its own value (no cross-talk).
        results = await asyncio.gather(*[bridge.call_tool("echo", {"value": f"v{i}"}) for i in range(25)])
        for i, r in enumerate(results):
            assert r["success"] is True
            assert r["value"] == f"v{i}"

    asyncio.run(_test())


def test_concurrency_slow_tool_does_not_starve():
    async def _test():
        import time as _t
        bridge = MCPBridge()

        def blocking(**_kwargs):
            _t.sleep(0.4)
            return {"success": True}

        bridge.register_manual_tool("blocking", "blocking", {"type": "object", "properties": {}}, blocking)

        ticks = 0

        async def heartbeat():
            nonlocal ticks
            for _ in range(20):
                await asyncio.sleep(0.02)
                ticks += 1

        # Two blocking tools + heartbeat concurrently: the loop must keep ticking.
        r1, r2, _ = await asyncio.gather(
            bridge.call_tool("blocking", {}),
            bridge.call_tool("blocking", {}),
            heartbeat(),
        )
        assert r1["success"] and r2["success"]
        assert ticks >= 10  # event loop stayed responsive

    asyncio.run(_test())


def test_concurrency_policy_still_blocks():
    async def _test():
        bridge = MCPBridge()

        def deleter(**_kwargs):
            raise AssertionError("handler must never run for a confirmation-required action")

        bridge.register_manual_tool("delete_file", "delete", {"type": "object", "properties": {}}, deleter)

        # Many concurrent unconfirmed delete_file calls must ALL be gated (confirmation required),
        # and the handler must never execute.
        results = await asyncio.gather(*[bridge.call_tool("delete_file", {"file_path": f"C:/x{i}.txt"}) for i in range(10)])
        for r in results:
            assert r["success"] is False
            assert r.get("requires_confirmation") is True

    asyncio.run(_test())


# ── helper ───────────────────────────────────────────────────────────────────────────────

def _async_return(value):
    fut = asyncio.get_event_loop().create_future()
    fut.set_result(value)
    return fut
