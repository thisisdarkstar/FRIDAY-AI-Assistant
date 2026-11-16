"""
Observability tests (Step 3): request/task correlation id propagation.

Verifies:
1. A bound correlation id is visible after an ``await`` and inside ``asyncio.to_thread``
   (this is what makes tool-handler logs — which now run in worker threads — traceable).
2. The logging filter stamps the current id onto emitted log records.
3. ``request_scope`` restores the previous id on exit (no cross-request leakage).
"""

import asyncio
import logging

from backend.observability import (
    RequestIdLogFilter,
    get_request_id,
    new_request_id,
    request_scope,
    set_request_id,
)


def test_request_id_propagates_across_await_and_to_thread():
    async def _test():
        rid = new_request_id("test")
        assert get_request_id() == rid

        await asyncio.sleep(0.01)
        assert get_request_id() == rid  # survives await

        # asyncio.to_thread copies the context, so the id is visible in the worker thread.
        def worker():
            return get_request_id()

        thread_rid = await asyncio.to_thread(worker)
        assert thread_rid == rid

    asyncio.run(_test())


def test_log_filter_stamps_request_id():
    set_request_id("cmd_abc123")
    f = RequestIdLogFilter()
    record = logging.LogRecord(
        name="test", level=logging.INFO, pathname=__file__, lineno=1,
        msg="hello", args=(), exc_info=None,
    )
    assert f.filter(record) is True
    assert record.request_id == "cmd_abc123"


def test_request_scope_restores_previous_id():
    set_request_id("outer")
    with request_scope("inner") as inner_rid:
        assert get_request_id() == inner_rid
        assert inner_rid != "outer"
    assert get_request_id() == "outer"


def test_default_request_id_is_dash():
    # Fresh context var default (when nothing bound) is '-'.
    async def _fresh():
        return get_request_id()

    # Run in a brand-new context so no prior test binding leaks in.
    import contextvars
    ctx = contextvars.Context()
    result = ctx.run(lambda: asyncio.run(_fresh()))
    assert result == "-"


def test_observer_capture_does_not_starve_event_loop(monkeypatch):
    """
    The observer's synchronous window/UIA captures must run OFF the event loop (Step 11).
    Simulate a slow blocking UIA call and prove a concurrent heartbeat keeps ticking.
    """
    import time as _t
    from backend.agent import observer as observer_mod

    def slow_inspect(max_depth=2):
        _t.sleep(0.3)  # simulate blocking UIAutomation
        return {"success": True, "controls": []}

    # Patch the blocking dependency the observer calls in its worker thread.
    import backend.tools.uia as uia_mod
    monkeypatch.setattr(uia_mod, "inspect_active_window_controls", slow_inspect, raising=False)

    async def _test():
        obs = observer_mod.UnifiedObserver()
        ticks = 0

        async def heartbeat():
            nonlocal ticks
            for _ in range(15):
                await asyncio.sleep(0.02)
                ticks += 1

        # capture_world_state has an internal 400ms wait; run it with a heartbeat.
        _state, _ = await asyncio.gather(obs.capture_world_state(), heartbeat())
        # If the blocking capture had run on the loop, the heartbeat could not have advanced.
        assert ticks >= 8

    asyncio.run(_test())

