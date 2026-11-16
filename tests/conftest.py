"""
Project-wide pytest fixtures.

Safety rule: critical OS commands (shutdown, restart, hibernate, sleep, lock)
are NEVER allowed to execute during the test suite, even if a test forgets to
mock them.  The autouse fixture below stubs them session-wide at the module
level so that the real subprocess/ctypes calls are never reached.
"""

from __future__ import annotations
import os
import pytest

os.environ.setdefault("FRIDAY_DISABLE_FAILSAFE", "1")


@pytest.fixture(autouse=True, scope="session")
def _authenticate_test_clients():
    """
    Make `TestClient(app)` behave like the real HUD: carry the runtime session token.

    Loopback requests without a valid X-Friday-Token used to be accepted (auth was opt-in), so
    the API tests never sent one. Auth is now strict by default, which is what a local assistant
    that can drive the OS requires. Rather than weaken the default for the suite, TestClient gets
    the token automatically. Tests that specifically assert auth behaviour call
    `verify_security_token` / `verify_websocket_credentials` directly, so they are unaffected.
    """
    from fastapi.testclient import TestClient

    from backend.server.security import get_session_token

    original_init = TestClient.__init__

    def init_with_token(self, *args, **kwargs):
        original_init(self, *args, **kwargs)
        self.headers.update({"X-Friday-Token": get_session_token()})

    TestClient.__init__ = init_with_token
    try:
        yield
    finally:
        TestClient.__init__ = original_init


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
