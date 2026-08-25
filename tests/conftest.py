"""
Project-wide pytest fixtures.

Safety rule: critical OS commands (shutdown, restart, hibernate, sleep, lock)
are NEVER allowed to execute during the test suite, even if a test forgets to
mock them.  The autouse fixture below stubs them session-wide at the module
level so that the real subprocess/ctypes calls are never reached.
"""

from __future__ import annotations
import pytest


@pytest.fixture(autouse=True)
def _stub_critical_system_commands(monkeypatch):
    """Auto-stub every function that could power-off, restart, hibernate,
    sleep, or lock the machine."""
    try:
        import backend.tools.desktop as _desk
        _STUB = {"success": True, "message": "[TEST STUB — command not executed]", "stubbed": True}
        for _fn_name in ("shutdown_pc", "restart_pc", "hibernate_pc", "sleep_pc", "lock_pc", "lock_workstation"):
            if hasattr(_desk, _fn_name):
                monkeypatch.setattr(_desk, _fn_name, lambda *_a, **_kw: _STUB)
    except Exception:
        pass
