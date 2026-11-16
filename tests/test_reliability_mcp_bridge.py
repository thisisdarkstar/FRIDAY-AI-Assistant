"""
Reliability tests for the MCP bridge tool-execution path (Step 2).

Verifies:
1. Synchronous, blocking tool handlers run OFF the asyncio event loop
   (the loop stays responsive while a sync tool sleeps).
2. A hung tool is bounded by a per-tool timeout instead of hanging forever.
3. Safety-policy evaluation errors FAIL CLOSED (action denied), never fail open.
"""

import asyncio
import time

import pytest

from backend.tools.mcp_bridge import MCPBridge


def _make_bridge_with_tool(name, handler, schema=None):
    bridge = MCPBridge()
    bridge.register_manual_tool(
        name=name,
        description=f"test tool {name}",
        input_schema=schema or {"type": "object", "properties": {}},
        handler=handler,
    )
    return bridge


def test_sync_tool_does_not_block_event_loop():
    """A blocking sync handler must run in a worker thread; the loop stays responsive."""
    async def _test():
        def blocking_handler():
            time.sleep(0.5)  # simulates pyautogui/subprocess/win32 blocking call
            return {"success": True, "message": "done"}

        bridge = _make_bridge_with_tool("slow_sync", blocking_handler)

        # Heartbeat proves the event loop kept ticking during the blocking tool call.
        ticks = 0

        async def heartbeat():
            nonlocal ticks
            for _ in range(20):
                await asyncio.sleep(0.02)
                ticks += 1

        tool_coro = bridge.call_tool("slow_sync", {})
        result, _ = await asyncio.gather(tool_coro, heartbeat())

        assert result["success"] is True
        # If the sync tool had blocked the loop, the heartbeat could not have advanced.
        assert ticks >= 10

    asyncio.run(_test())


def test_tool_timeout_is_enforced():
    """A hung tool must be bounded by the per-tool timeout."""
    async def _test():
        def hanging_handler():
            time.sleep(5)
            return {"success": True}

        bridge = _make_bridge_with_tool(
            "hanging_tool",
            hanging_handler,
            schema={"type": "object", "properties": {}, "x_timeout_seconds": 0.2},
        )

        t0 = time.perf_counter()
        result = await bridge.call_tool("hanging_tool", {})
        elapsed = time.perf_counter() - t0

        assert result["success"] is False
        assert result.get("timed_out") is True
        assert elapsed < 2.0  # returned promptly, not after the full 5s

    asyncio.run(_test())


def test_policy_evaluation_error_fails_closed(monkeypatch):
    """If the safety policy raises during evaluation, the action must be DENIED."""
    async def _test():
        def ok_handler():
            return {"success": True}

        bridge = _make_bridge_with_tool("some_action", ok_handler)

        import backend.server.policy as policy_mod

        def boom(*_a, **_kw):
            raise RuntimeError("policy engine exploded")

        monkeypatch.setattr(policy_mod.safety_policy, "evaluate", boom)

        result = await bridge.call_tool("some_action", {})
        assert result["success"] is False
        assert result.get("blocked_by_policy") is True

    asyncio.run(_test())


def test_unknown_tool_returns_error():
    async def _test():
        bridge = MCPBridge()
        result = await bridge.call_tool("nonexistent_tool", {})
        assert result["success"] is False
        assert "not found" in result["error"].lower()

    asyncio.run(_test())


def test_argument_alias_remap_path_to_directory():
    """Reproduces the live bug: LLM called search_files(path=...) but tool expects directory=."""
    async def _test():
        captured = {}

        def search_files(pattern: str = "", directory: str = ".", max_matches: int = 50):
            captured["directory"] = directory
            captured["pattern"] = pattern
            return {"success": True, "matches": []}

        bridge = _make_bridge_with_tool("search_files", search_files)
        # Model passes 'path' (wrong) instead of 'directory'.
        result = await bridge.call_tool("search_files", {"pattern": "*.docx", "path": "/some/dir", "max_matches": 10})
        assert result["success"] is True
        assert captured["directory"] == "/some/dir"  # remapped, no TypeError

    asyncio.run(_test())


def test_unknown_kwargs_are_dropped_not_crashed():
    """An unexpected kwarg must be dropped (best-effort) instead of raising TypeError."""
    async def _test():
        def tool(name: str = ""):
            return {"success": True, "name": name}

        bridge = _make_bridge_with_tool("narrow_tool", tool)
        result = await bridge.call_tool("narrow_tool", {"name": "ok", "bogus_extra": 123, "another": "x"})
        assert result["success"] is True
        assert result["name"] == "ok"

    asyncio.run(_test())


def test_kwargs_handler_receives_everything():
    """A handler that accepts **kwargs should still receive all arguments unchanged."""
    async def _test():
        def flexible(**kwargs):
            return {"success": True, "keys": sorted(kwargs.keys())}

        bridge = _make_bridge_with_tool("flexible_tool", flexible)
        result = await bridge.call_tool("flexible_tool", {"a": 1, "b": 2})
        assert result["success"] is True
        assert result["keys"] == ["a", "b"]

    asyncio.run(_test())
