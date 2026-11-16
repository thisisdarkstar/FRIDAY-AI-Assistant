"""
Phase 0 hardening regression tests (see IMPLEMENTATION_PLAN.md §Phase 0).

Each test pins down a defect that shipped and must not come back:
  0.1  /ws accepted commands with no authentication at all.
  0.2  Auth was opt-in; token-less loopback requests were accepted by default.
  0.3  OS-driving routes (voice/tts/timers) had no auth dependency.
  0.4  The Groq vision model ID was hardcoded and had been decommissioned upstream.
  0.5  Duplicate tool registrations silently replaced earlier tools.
  0.6  History pruning existed but was never called in production.
  0.7  /api/sandbox/heal passed kwargs the synthesizer does not accept.
  0.8  pyautogui FAILSAFE was disabled, removing the only abort for runaway automation.
  0.9  A tool-timeout override keyed a tool name that is not registered.
  0.10 The wake word loaded unrelated models and its detector had no callers.
"""

import inspect
import os
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException


# --- 0.5 / 0.9: registry invariants -------------------------------------------------

def test_no_duplicate_tool_registrations():
    """A duplicate name silently overwrites the earlier tool and orphans its handler."""
    from backend.tools.registry import default_registry

    assert default_registry.registration_conflicts == [], (
        f"Duplicate tool registrations detected: {default_registry.registration_conflicts}"
    )


def test_tool_timeout_overrides_reference_real_tools():
    """A timeout keyed to an unregistered name is dead config; the tool keeps the 60s default."""
    from backend.tools.registry import default_registry

    registered = set(default_registry.tools)
    dead_keys = [k for k in default_registry.LONG_RUNNING_TOOL_TIMEOUTS if k not in registered]
    assert dead_keys == [], f"Timeout overrides reference unregistered tools: {dead_keys}"


def test_crawler_tool_timeout_is_applied():
    """The crawler is registered as `crawl_webpage`; it must get the long timeout."""
    from backend.tools.registry import default_registry

    assert "crawl_webpage" in default_registry.tools
    assert default_registry._resolve_tool_timeout("crawl_webpage") == 180.0


def test_system_prompt_only_advertises_registered_tools():
    """The prompt previously told the model to call `crawl_page_markdown`, which never existed."""
    import re

    from backend.agent.core import friday_agent
    from backend.tools.registry import default_registry

    prompt = friday_agent._build_system_prompt()
    assert prompt, "System prompt is empty"

    registered = set(default_registry.tools)
    # Only check backticked identifiers that look like tool names (snake_case, has an underscore).
    candidates = {m for m in re.findall(r"`([a-z][a-z0-9_]{3,})`", prompt) if "_" in m}
    # Identifiers that appear in the prompt but are not tools (env vars, args, placeholders).
    ignore = {
        "friday_strict_auth",
        "groq_api_key",
        "llm_provider",
        "vision_model",
        "tool_name",
        "task_goal",
        "file_path",
        "monitor_index",
        "text_query",
        "content_markdown",
        "directory_path",
        "max_results",
        "save_dir",
        "session_id",
    }
    unknown = sorted(c for c in candidates if c not in registered and c not in ignore)
    assert unknown == [], f"System prompt advertises unregistered tools: {unknown}"


def test_duplicate_registration_is_detected(monkeypatch):
    """The detector itself must work, otherwise shadowing can silently return."""
    from backend.tools.mcp_bridge import MCPBridge

    bridge = MCPBridge()
    schema = {"type": "object", "properties": {}}
    bridge.register_manual_tool("dup_probe", "first", schema, lambda: None, server_name="a")
    assert bridge.registration_conflicts == []
    bridge.register_manual_tool("dup_probe", "second", schema, lambda: None, server_name="b")
    assert len(bridge.registration_conflicts) == 1
    assert bridge.registration_conflicts[0]["name"] == "dup_probe"


# --- 0.2: strict auth by default ---------------------------------------------------

def _loopback_request():
    req = MagicMock()
    req.client.host = "127.0.0.1"
    return req


def test_strict_auth_is_the_default(monkeypatch):
    monkeypatch.delenv("FRIDAY_STRICT_AUTH", raising=False)
    from backend.server import security

    assert security.is_strict_auth() is True
    with pytest.raises(HTTPException) as exc:
        security.verify_security_token(_loopback_request(), token=None)
    assert exc.value.status_code == 401


def test_strict_auth_accepts_valid_token(monkeypatch):
    monkeypatch.delenv("FRIDAY_STRICT_AUTH", raising=False)
    from backend.server import security

    assert security.verify_security_token(_loopback_request(), token=security.get_session_token()) is True


def test_strict_auth_rejects_wrong_token(monkeypatch):
    monkeypatch.delenv("FRIDAY_STRICT_AUTH", raising=False)
    from backend.server import security

    with pytest.raises(HTTPException) as exc:
        security.verify_security_token(_loopback_request(), token="not-the-token")
    assert exc.value.status_code == 401


def test_strict_auth_can_be_explicitly_disabled(monkeypatch):
    monkeypatch.setenv("FRIDAY_STRICT_AUTH", "0")
    from backend.server import security

    assert security.is_strict_auth() is False
    assert security.verify_security_token(_loopback_request(), token=None) is True


def test_external_requests_always_rejected(monkeypatch):
    monkeypatch.setenv("FRIDAY_STRICT_AUTH", "0")
    from backend.server import security

    req = MagicMock()
    req.client.host = "192.168.1.50"
    with pytest.raises(HTTPException) as exc:
        security.verify_security_token(req, token=security.get_session_token())
    assert exc.value.status_code == 403


# --- 0.1: WebSocket authentication -------------------------------------------------

def _ws(host="127.0.0.1", query_token=None, header_token=None):
    ws = MagicMock()
    ws.client.host = host
    ws.query_params.get = lambda key: query_token if key == "token" else None
    ws.headers.get = lambda key: header_token if key == "x-friday-token" else None
    return ws


def test_websocket_rejects_missing_token(monkeypatch):
    monkeypatch.delenv("FRIDAY_STRICT_AUTH", raising=False)
    from backend.server import security

    assert security.verify_websocket_credentials(_ws()) is False


def test_websocket_accepts_token_via_query_param(monkeypatch):
    monkeypatch.delenv("FRIDAY_STRICT_AUTH", raising=False)
    from backend.server import security

    assert security.verify_websocket_credentials(_ws(query_token=security.get_session_token())) is True


def test_websocket_accepts_token_via_header(monkeypatch):
    monkeypatch.delenv("FRIDAY_STRICT_AUTH", raising=False)
    from backend.server import security

    assert security.verify_websocket_credentials(_ws(header_token=security.get_session_token())) is True


def test_websocket_rejects_non_loopback(monkeypatch):
    monkeypatch.setenv("FRIDAY_STRICT_AUTH", "0")
    from backend.server import security

    assert security.verify_websocket_credentials(
        _ws(host="10.0.0.5", query_token=security.get_session_token())
    ) is False


def test_websocket_handshake_is_refused_without_a_token():
    """End-to-end: the real /ws route must not accept an unauthenticated connection."""
    from fastapi.testclient import TestClient

    from backend.server.app import app

    client = TestClient(app)
    # conftest gives TestClient the token by default; drop it to simulate an outside caller.
    client.headers.pop("X-Friday-Token", None)

    with pytest.raises(Exception):
        with client.websocket_connect("/ws") as ws:
            ws.send_json({"type": "ping", "data": {}})
            ws.receive_json()


def test_websocket_handshake_succeeds_with_a_token():
    """End-to-end: an authenticated client still gets a working command/event channel."""
    from fastapi.testclient import TestClient

    from backend.server.app import app
    from backend.server.security import get_session_token

    client = TestClient(app)
    with client.websocket_connect(f"/ws?token={get_session_token()}") as ws:
        ws.send_json({"type": "ping", "data": {}})
        assert ws.receive_json()["type"] == "pong"


# --- 0.3: OS-driving routes are gated ---------------------------------------------

PROTECTED_ROUTES = [
    ("POST", "/api/command"),
    ("POST", "/api/command/confirm"),
    ("POST", "/api/voice/process"),
    ("POST", "/api/voice/transcribe"),
    ("POST", "/api/tts"),
    ("POST", "/api/tts/stop"),
    ("POST", "/api/tts/voice/switch"),
    ("POST", "/api/timers"),
    ("POST", "/api/alarms"),
    ("DELETE", "/api/timers/{job_id}"),
    ("POST", "/api/timers/pause"),
    ("POST", "/api/timers/resume"),
    ("POST", "/api/timers/cancel"),
    ("POST", "/api/screen/analyze"),
    ("POST", "/api/sandbox/execute"),
    ("POST", "/api/sandbox/heal"),
    ("POST", "/api/volume"),
    ("POST", "/api/brightness"),
    ("POST", "/api/settings"),
    ("POST", "/api/history/clear"),
    ("DELETE", "/api/history"),
    ("POST", "/api/test-llm"),
    ("POST", "/api/session/clear-pending"),
]


def _walk_routes(routes):
    """
    Flatten routes.

    Newer FastAPI versions wrap `include_router` results in an `_IncludedRouter` object that
    exposes its children via `original_router.routes` rather than `.routes`, so a naive
    iteration over `app.routes` misses every router-mounted endpoint.
    """
    for route in routes:
        original = getattr(route, "original_router", None)
        if original is not None and getattr(original, "routes", None):
            yield from _walk_routes(original.routes)
            continue
        nested = getattr(route, "routes", None)
        if nested:
            yield from _walk_routes(nested)
        if getattr(route, "path", None):
            yield route


@pytest.mark.parametrize("method,path", PROTECTED_ROUTES)
def test_mutating_routes_require_session_token(method, path):
    """Every route that can drive the OS or mutate state must depend on the token check."""
    from backend.server.app import app
    from backend.server.security import verify_security_token

    for route in _walk_routes(app.routes):
        if route.path != path:
            continue
        if method not in (getattr(route, "methods", None) or set()):
            continue
        dep_calls = [d.call for d in route.dependant.dependencies]
        assert verify_security_token in dep_calls, f"{method} {path} is not token-protected"
        return
    pytest.fail(f"Route {method} {path} not found")


def test_route_handlers_only_reference_names_that_exist():
    """
    Guard against NameError-at-request-time in route handlers.

    `/api/volume` and `/api/brightness` referenced `set_system_volume` /
    `set_screen_brightness` while importing `set_volume` / `set_brightness`, so both endpoints
    returned 500 on every request and nothing caught it. Note the broken names were passed as
    arguments to `asyncio.to_thread(...)` rather than called directly, so checking only call
    targets is not enough — every loaded name must resolve.
    """
    import ast
    import builtins
    import sys
    import textwrap

    from backend.server.app import app

    problems = []
    seen = set()
    for route in _walk_routes(app.routes):
        endpoint = getattr(route, "endpoint", None)
        if endpoint is None or not hasattr(endpoint, "__module__"):
            continue
        # Only audit this project's handlers. FastAPI's own /docs, /redoc and /openapi.json
        # endpoints are bound methods whose `self` is not a module global.
        if not (endpoint.__module__ or "").startswith(("backend.", "main")):
            continue
        if endpoint in seen:
            continue
        seen.add(endpoint)
        module = sys.modules.get(endpoint.__module__)
        if module is None:
            continue
        try:
            tree = ast.parse(textwrap.dedent(inspect.getsource(endpoint)))
        except (OSError, SyntaxError):
            continue

        bound = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                bound.add(node.id)
            elif isinstance(node, ast.arg):
                bound.add(node.arg)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                bound.add(node.name)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                for alias in node.names:
                    bound.add((alias.asname or alias.name).split(".")[0])
            elif isinstance(node, ast.ExceptHandler) and node.name:
                bound.add(node.name)
            elif isinstance(node, ast.Global):
                bound.update(node.names)

        for node in ast.walk(tree):
            if not isinstance(node, ast.Name) or not isinstance(node.ctx, ast.Load):
                continue
            name = node.id
            if name in bound or hasattr(module, name) or hasattr(builtins, name):
                continue
            problems.append(
                f"{endpoint.__module__}.{endpoint.__name__} (route {route.path}): "
                f"references undefined name '{name}'"
            )

    assert problems == [], "\n".join(sorted(set(problems)))


# --- 0.4: vision model is current and configurable --------------------------------

def test_vision_model_is_not_decommissioned():
    from backend.tools import vision

    assert "llama-3.2-11b-vision-preview" not in vision.GROQ_VISION_MODEL_DEFAULT
    # Groq's only image-capable model at time of writing.
    assert vision.GROQ_VISION_MODEL_DEFAULT == "qwen/qwen3.8-27b"


def test_vision_model_unavailable_error_is_classified():
    from backend.tools import vision

    assert vision._is_model_unavailable_error(
        Exception("The model `llama-3.2-11b-vision-preview` has been decommissioned")
    ) is True
    assert vision._is_model_unavailable_error(Exception("Connection reset by peer")) is False


@pytest.mark.asyncio
async def test_analyze_screen_falls_back_to_local_when_groq_fails(monkeypatch):
    """A cloud vision failure must degrade to the local model, not fail the whole request."""
    from backend.tools import vision

    monkeypatch.setenv("GROQ_API_KEY", "gsk_test_key")
    monkeypatch.setattr(vision, "capture_screen_base64", lambda *a, **k: "Zm9v")

    async def boom(*args, **kwargs):
        raise RuntimeError("model `x` has been decommissioned")

    async def local_ok(prompt, b64):
        return {"success": True, "analysis": "a window", "model": "llava", "backend": "local"}

    monkeypatch.setattr(vision, "_analyze_with_groq", boom)
    monkeypatch.setattr(vision, "_analyze_with_local", local_ok)

    res = await vision.analyze_screen("what is on screen")
    assert res["success"] is True
    assert res["backend"] == "local"


@pytest.mark.asyncio
async def test_analyze_screen_reports_both_failures(monkeypatch):
    from backend.tools import vision

    monkeypatch.setenv("GROQ_API_KEY", "gsk_test_key")
    monkeypatch.setattr(vision, "capture_screen_base64", lambda *a, **k: "Zm9v")

    async def groq_boom(*args, **kwargs):
        raise RuntimeError("cloud down")

    async def local_boom(*args, **kwargs):
        raise RuntimeError("ollama down")

    monkeypatch.setattr(vision, "_analyze_with_groq", groq_boom)
    monkeypatch.setattr(vision, "_analyze_with_local", local_boom)

    res = await vision.analyze_screen("what is on screen")
    assert res["success"] is False
    assert "cloud down" in res["error"] and "ollama down" in res["error"]


# --- 0.6: history maintenance actually runs ---------------------------------------

def test_run_maintenance_bounds_history_growth(tmp_path, monkeypatch):
    from backend.memory.store import MemoryStore

    db = tmp_path / "maint.db"
    store = MemoryStore(db_path=str(db))
    for i in range(120):
        store.log_interaction("user", f"message {i}", session_id="s-maint")

    summary = store.run_maintenance(max_age_hours=72.0, keep_recent=40)
    assert summary["compacted_deleted"] == 80
    assert summary["sessions_compacted"] == 1

    remaining = store.get_recent_history(limit=500, session_id="s-maint")
    assert len(remaining) == 40


def test_run_maintenance_is_wired_into_startup():
    """The pruning methods existed with no production caller, so history grew forever."""
    import importlib

    server_app = importlib.import_module("backend.server.app")
    friday_main = importlib.import_module("main")

    assert "run_maintenance" in inspect.getsource(friday_main.main)
    assert "run_maintenance" in inspect.getsource(server_app._start_background_maintenance)


# --- 0.7: heal endpoint kwargs match the synthesizer ------------------------------

def test_heal_endpoint_kwargs_match_synthesizer_signature():
    """The endpoint previously passed task_goal/agent_core/test_inputs and always raised."""
    import importlib

    from backend.sandbox.self_healing import self_healing_synthesizer

    tr = importlib.import_module("backend.server.routers.tools_router")

    sig = inspect.signature(self_healing_synthesizer.synthesize_and_heal_tool)
    source = inspect.getsource(tr.synthesize_and_heal_tool)

    # The call must only use parameter names the synthesizer actually accepts.
    for kwarg in ("tool_name", "description", "task_instructions", "example_input", "max_attempts"):
        assert f"{kwarg}=" in source, f"endpoint no longer passes {kwarg}"
    assert "agent_core=" not in source, "endpoint still passes the non-existent agent_core kwarg"

    # Binding proves compatibility without invoking an LLM.
    sig.bind(
        tool_name="t",
        description="d",
        task_instructions="i",
        example_input={"a": 1},
        max_attempts=3,
    )


# --- 0.8: emergency abort restored ------------------------------------------------

def test_pyautogui_failsafe_is_enabled():
    import pyautogui

    import backend.tools.gui  # noqa: F401  (import applies the configuration)

    if os.getenv("FRIDAY_DISABLE_FAILSAFE", "").strip().lower() in ("1", "true", "yes", "on"):
        pytest.skip("Failsafe explicitly disabled via env for this environment.")
    assert pyautogui.FAILSAFE is True
    assert (0, 0) in pyautogui.FAILSAFE_POINTS


# --- 0.10: wake word is honest ----------------------------------------------------

def test_wake_word_does_not_silently_substitute_a_different_phrase(monkeypatch):
    """Requesting 'friday' previously loaded hey_jarvis/alexa, so it could never match."""
    monkeypatch.delenv("FRIDAY_WAKE_WORD_MODELS", raising=False)
    monkeypatch.delenv("FRIDAY_WAKE_WORD_MODEL_PATH", raising=False)
    from backend.voice.wake_word import FridayWakeWordDetector

    detector = FridayWakeWordDetector(wake_words=["hey_friday", "friday"])
    assert detector.is_available is False
    assert detector.unavailable_reason is not None
    assert "friday" in detector.unavailable_reason.lower()
    assert detector.loaded_models == []


def test_wake_word_loads_a_supported_phrase(monkeypatch):
    monkeypatch.setenv("FRIDAY_WAKE_WORD_MODELS", "hey_jarvis")
    monkeypatch.delenv("FRIDAY_WAKE_WORD_MODEL_PATH", raising=False)
    from backend.voice.wake_word import FridayWakeWordDetector

    detector = FridayWakeWordDetector()
    if not detector.is_available:
        pytest.skip(f"openWakeWord unavailable in this environment: {detector.unavailable_reason}")
    assert detector.loaded_models == ["hey_jarvis"]


def test_wake_word_detector_is_wired_into_voice_mode():
    """process_audio_frame previously had zero callers anywhere in the codebase."""
    import importlib

    friday_main = importlib.import_module("main")

    source = inspect.getsource(friday_main.run_voice_mode)
    assert "process_audio_frame" in source
    assert "FRIDAY_REQUIRE_WAKE_WORD" in source
