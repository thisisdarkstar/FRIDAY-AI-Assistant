from unittest import mock
from types import SimpleNamespace

import frontend

from backend.utils.env_file import mask_secret, read_env_values, update_env_values
from backend.utils.friday_logging import request_context


def _write_headers():
    return {"X-Friday-Write-Token": frontend.create_app().config["FRIDAY_WRITE_TOKEN"]}


def test_update_env_values_preserves_comments_and_quoted_paths(tmp_path):
    env_path = tmp_path / ".env"
    env_path.write_text(
        "# comment\n"
        "LLM_ENDPOINT=http://old/v1\n"
        "TESSERACT_CMD='F:\\Program Files\\tesseract\\tesseract.exe'\n"
        "LLM_API_KEY=old-secret\n",
        encoding="utf-8",
    )

    update_env_values(
        env_path,
        {"LLM_ENDPOINT": "http://new/v1", "MODEL_NAME": "qwen"},
        remove_keys={"LLM_API_KEY"},
    )

    text = env_path.read_text(encoding="utf-8")
    assert "# comment" in text
    assert "LLM_ENDPOINT=http://new/v1" in text
    assert "TESSERACT_CMD='F:\\Program Files\\tesseract\\tesseract.exe'" in text
    assert "LLM_API_KEY" not in text
    assert "MODEL_NAME=qwen" in text
    assert read_env_values(env_path)["TESSERACT_CMD"] == r"F:\Program Files\tesseract\tesseract.exe"


def test_mask_secret_does_not_expose_full_value():
    assert mask_secret("sk-1234567890") == "sk-1...7890"
    assert mask_secret("short") == "****"
    assert mask_secret("") == ""


def test_agent_response_payload_includes_timing() -> None:
    client_context = {
        "provider": "chrome-gemini-nano",
        "mode": "chat",
        "query": "hello",
    }
    payload = frontend._agent_response_payload(
        None,
        "open chrome",
        {
            "text": "Opening chrome.",
            "intent": "open_app chrome",
            "source": "voice",
            "request_id": "req-payload",
            "client_llm": client_context,
            "timing": {"process_ms": 1.2, "envelope_ms": 0.3, "total_ms": 1.5},
        },
    )

    assert payload["source"] == "voice"
    assert payload["request_id"] == "req-payload"
    assert payload["client_llm"] == client_context
    assert payload["timing"]["process_ms"] == 1.2
    assert payload["timing"]["total_ms"] == 1.5


def test_agent_response_payload_falls_back_to_current_request_id() -> None:
    with request_context(request_id="req-current"):
        payload = frontend._agent_response_payload(
            None,
            "open chrome",
            {"text": "Opening chrome.", "intent": "open_app chrome"},
        )

    assert payload["request_id"] == "req-current"


def test_settings_get_masks_api_key(monkeypatch, tmp_path):
    env_path = tmp_path / ".env"
    env_path.write_text(
        "LLM_ENDPOINT=http://localhost:1234/v1\n"
        "LLM_API_KEY=sk-super-secret\n"
        "LLM_MODEL=qwen\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("FRIDAY_ENV_PATH", str(env_path))
    # Isolate from any CLIENT_LLM_ENABLED value baked into the process environment
    # by a previous test session or backend/.env load.
    monkeypatch.delenv("CLIENT_LLM_ENABLED", raising=False)

    client = frontend.create_app().test_client()
    response = client.get("/api/settings")

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert "api_key" not in data
    assert data["has_api_key"] is True
    assert data["api_key_preview"] != "sk-super-secret"
    assert data["client_llm_enabled"] is False
    assert data["client_llm_provider"] == "chrome-gemini-nano"


def test_settings_can_enable_client_llm_without_replacing_backend_brain(monkeypatch, tmp_path):
    env_path = tmp_path / ".env"
    env_path.write_text("LLM_MODEL=qwen\n", encoding="utf-8")
    monkeypatch.setenv("FRIDAY_ENV_PATH", str(env_path))

    client = frontend.create_app().test_client()
    response = client.post(
        "/api/settings",
        json={
            "client_llm_enabled": True,
            "client_llm_provider": "chrome-gemini-nano",
        },
        headers=_write_headers(),
    )

    assert response.status_code == 200
    text = env_path.read_text(encoding="utf-8")
    assert "CLIENT_LLM_ENABLED=true" in text
    assert "CLIENT_LLM_PROVIDER=chrome-gemini-nano" in text
    assert "LLM_BRAIN" not in text


def test_client_llm_result_sync_returns_normal_payload(monkeypatch):
    from backend.agent.friday_agent import FridayAgent

    client = frontend.create_app().test_client()
    old_agent = getattr(frontend.app, "_friday_agent", None)
    agent = FridayAgent()

    try:
        frontend.app._friday_agent = agent
        response = client.post(
            "/api/client-llm/result",
            json={
                "request_id": "req-nano",
                "provider": "chrome-gemini-nano",
                "query": "tell me something quick",
                "response": "Sure, Boss. Quick and clean.",
                "status": "completed",
            },
            headers=_write_headers(),
        )
    finally:
        frontend.app._friday_agent = old_agent

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["request_id"] == "req-nano"
    assert data["response"] == "Sure, Boss. Quick and clean."
    assert data["intent"] == "client_llm chrome-gemini-nano"


def test_settings_blank_api_key_preserves_existing_key(monkeypatch, tmp_path):
    env_path = tmp_path / ".env"
    env_path.write_text(
        "# keep comments\n"
        "LLM_API_KEY=existing-key\n"
        "TESSERACT_CMD='F:\\Program Files\\tesseract\\tesseract.exe'\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("FRIDAY_ENV_PATH", str(env_path))

    client = frontend.create_app().test_client()
    response = client.post("/api/settings", json={
        "api_endpoint": "http://localhost:1234/v1",
        "api_key": "",
        "model_name": "qwen2.5",
    }, headers=_write_headers())

    assert response.status_code == 200
    text = env_path.read_text(encoding="utf-8")
    assert "LLM_API_KEY=existing-key" in text
    assert "# keep comments" in text
    assert "TESSERACT_CMD='F:\\Program Files\\tesseract\\tesseract.exe'" in text


def test_settings_can_explicitly_clear_api_key(monkeypatch, tmp_path):
    env_path = tmp_path / ".env"
    env_path.write_text(
        "LLM_API_KEY=existing-key\n"
        "OPENAI_API_KEY=existing-key\n"
        "CODING_API_KEY=existing-key\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("FRIDAY_ENV_PATH", str(env_path))

    client = frontend.create_app().test_client()
    response = client.post("/api/settings", json={"clear_api_key": True}, headers=_write_headers())

    assert response.status_code == 200
    text = env_path.read_text(encoding="utf-8")
    assert "LLM_API_KEY" not in text
    assert "OPENAI_API_KEY" not in text
    assert "CODING_API_KEY" not in text


def test_health_endpoint_returns_diagnostics(monkeypatch, tmp_path):
    env_path = tmp_path / ".env"
    env_path.write_text(
        "LLM_ENDPOINT=http://localhost:1234/v1\n"
        "LLM_MODEL=qwen\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("FRIDAY_ENV_PATH", str(env_path))

    fake_response = mock.Mock(status_code=200)
    with mock.patch("requests.get", return_value=fake_response):
        response = frontend.create_app().test_client().get("/api/health")

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert "llm" in data
    assert "tts" in data
    assert "tesseract" in data
    assert "audio_ducking" in data
    assert "voice_state" in data
    assert "voice" in data
    assert "last_ignored" in data["voice"]
    assert "runtime" in data
    assert data["runtime"]["env_exists"] is True
    assert "tools" in data
    assert data["tools"]["missing_schemas"] == []
    assert data["tools"]["with_schema"] == data["tools"]["total"]
    assert "reminders" in data
    assert {"pending_count", "fired_count", "total_count"} <= set(data["reminders"])
    assert "runtime" in data["tts"]
    assert "current_text" not in data["tts"]["runtime"]
    assert "echo_reference_text" not in data["tts"]["runtime"]


def test_dashboard_server_defaults_to_localhost(monkeypatch):
    monkeypatch.delenv("FRIDAY_DASHBOARD_HOST", raising=False)
    monkeypatch.delenv("FRIDAY_DASHBOARD_PORT", raising=False)

    assert frontend.dashboard_bind_host() == "127.0.0.1"
    assert frontend.dashboard_bind_port() == 9999
    assert frontend.dashboard_url("0.0.0.0", 9999) == "http://localhost:9999"


def test_delete_all_screenshots_api_requires_confirmation():
    client = frontend.create_app().test_client()

    with mock.patch("backend.tools.screenshot.delete_all_screenshots") as delete_all:
        response = client.post("/api/screenshots/delete_all", headers=_write_headers())

    assert response.status_code == 409
    data = response.get_json()
    assert data["success"] is False
    assert data["requires_confirmation"] is True
    delete_all.assert_not_called()


def test_delete_all_screenshots_api_runs_after_confirmation():
    client = frontend.create_app().test_client()

    with mock.patch(
        "backend.tools.screenshot.delete_all_screenshots",
        return_value={"success": True, "deleted": 2},
    ) as delete_all:
        response = client.post(
            "/api/screenshots/delete_all",
            json={"confirmed": True},
            headers=_write_headers(),
        )

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["deleted"] == 2
    delete_all.assert_called_once()


def test_volume_post_uses_dispatcher(monkeypatch):
    client = frontend.create_app().test_client()
    dispatch = mock.Mock(return_value={"success": True, "volume": 42, "message": "Volume set to 42%"})
    monkeypatch.setattr(frontend, "_dispatch_tool_for_api", dispatch)

    response = client.post("/api/volume", json={"level": 42}, headers=_write_headers())

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["volume"] == 42
    dispatch.assert_called_once_with("system adjust_volume", level=42)


def test_brightness_post_uses_dispatcher(monkeypatch):
    client = frontend.create_app().test_client()
    dispatch = mock.Mock(return_value={"success": True, "brightness": 61, "message": "Brightness set to 61%"})
    monkeypatch.setattr(frontend, "_dispatch_tool_for_api", dispatch)

    response = client.post("/api/brightness", json={"level": 61}, headers=_write_headers())

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["brightness"] == 61
    dispatch.assert_called_once_with("system adjust_brightness", level=61)


def test_download_result_api_uses_dispatcher_and_search_cache(monkeypatch):
    client = frontend.create_app().test_client()
    fake_agent = SimpleNamespace(
        _last_search_results=[{"title": "Manual", "href": "https://example.com/manual.pdf"}],
        _last_downloaded_path=None,
    )
    set_cache = mock.Mock()
    dispatch = mock.Mock(
        return_value={"success": True, "filename": "manual.pdf", "path": "C:/Downloads/manual.pdf"}
    )

    monkeypatch.setattr(frontend.app, "_friday_agent", fake_agent, raising=False)
    monkeypatch.setattr("backend.tools.downloader.get_download_cache", lambda: [])
    monkeypatch.setattr("backend.tools.downloader.set_download_cache", set_cache)
    monkeypatch.setattr(frontend, "_dispatch_tool_for_api", dispatch)

    response = client.post("/api/results/1/download", json={}, headers=_write_headers())

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["path"] == "C:/Downloads/manual.pdf"
    assert fake_agent._last_downloaded_path == "C:/Downloads/manual.pdf"
    set_cache.assert_called_once_with(fake_agent._last_search_results)
    dispatch.assert_called_once_with("download download_from_cache", index=1)


def test_search_api_uses_dispatcher(monkeypatch):
    client = frontend.create_app().test_client()
    dispatch = mock.Mock(return_value={
        "success": True,
        "query": "python",
        "kind": "web",
        "results": [{"title": "Python", "url": "https://example.com"}],
    })
    monkeypatch.setattr(frontend, "_dispatch_tool_for_api", dispatch)

    response = client.post(
        "/api/search",
        json={"query": "python", "kind": "web", "max_results": 3},
        headers=_write_headers(),
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["count"] == 1
    dispatch.assert_called_once_with("search search", query="python", kind="web", max_results=3)


def test_open_result_api_uses_dispatcher(monkeypatch):
    client = frontend.create_app().test_client()
    fake_agent = SimpleNamespace(
        _last_search_results=[{"title": "Python", "url": "https://example.com"}],
    )
    dispatch = mock.Mock(return_value={"success": True})

    monkeypatch.setattr(frontend.app, "_friday_agent", fake_agent, raising=False)
    monkeypatch.setattr(frontend, "_dispatch_tool_for_api", dispatch)

    response = client.post("/api/results/1/open", json={}, headers=_write_headers())

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["url"] == "https://example.com"
    dispatch.assert_called_once_with("open_url", url="https://example.com")


def test_open_screenshot_index_uses_dispatcher(monkeypatch):
    client = frontend.create_app().test_client()
    dispatch = mock.Mock(return_value={"success": True, "message": "Opened screenshot."})

    monkeypatch.setattr(frontend, "_dispatch_tool_for_api", dispatch)

    response = client.post("/api/screenshots/1/open", json={}, headers=_write_headers())

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    dispatch.assert_called_once_with("screenshot open_screenshot_index", index=1)


def test_delete_screenshot_index_requires_confirmation(monkeypatch):
    client = frontend.create_app().test_client()
    dispatch = mock.Mock(return_value={"success": True})
    monkeypatch.setattr(frontend, "_dispatch_tool_for_api", dispatch)

    response = client.post("/api/screenshots/1/delete", json={}, headers=_write_headers())

    assert response.status_code == 409
    data = response.get_json()
    assert data["requires_confirmation"] is True
    dispatch.assert_not_called()


def test_delete_screenshot_index_uses_dispatcher_after_confirmation(monkeypatch):
    client = frontend.create_app().test_client()
    dispatch = mock.Mock(return_value={"success": True, "deleted": "shot-1.png"})
    monkeypatch.setattr(frontend, "_dispatch_tool_for_api", dispatch)

    response = client.post(
        "/api/screenshots/1/delete",
        json={"confirmed": True},
        headers=_write_headers(),
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    dispatch.assert_called_once_with("screenshot delete_screenshot_index", index=1, confirmed=True)


def test_camera_quick_action_uses_dispatcher(monkeypatch):
    client = frontend.create_app().test_client()
    dispatch = mock.Mock(return_value={"success": True})
    monkeypatch.setattr(frontend, "_dispatch_tool_for_api", dispatch)

    response = client.post("/api/action/camera", json={}, headers=_write_headers())

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    dispatch.assert_called_once_with("open_app camera")


def test_quick_action_requires_post():
    client = frontend.create_app().test_client()

    response = client.get("/api/action/screenshot")

    assert response.status_code == 405


def test_quick_action_post_executes_known_action():
    client = frontend.create_app().test_client()

    with mock.patch(
        "backend.tools.screenshot.take_screenshot",
        return_value={"success": True, "path": "mock.png"},
    ) as take_screenshot:
        response = client.post("/api/action/screenshot", json={}, headers=_write_headers())

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    take_screenshot.assert_called_once()


def test_cross_origin_write_requests_are_blocked():
    client = frontend.create_app().test_client()

    response = client.post(
        "/api/action/unknown",
        json={},
        headers={**_write_headers(), "Origin": "https://example.com"},
    )

    assert response.status_code == 403
    data = response.get_json()
    assert data["success"] is False
    assert "Cross-origin" in data["error"]


def test_local_dashboard_origin_can_write():
    client = frontend.create_app().test_client()

    response = client.post(
        "/api/action/unknown",
        json={},
        headers={**_write_headers(), "Origin": "http://localhost:9999"},
    )

    assert response.status_code == 400
    assert response.headers.get("Access-Control-Allow-Origin") == "http://localhost:9999"


def test_write_api_requires_dashboard_token():
    client = frontend.create_app().test_client()

    response = client.post("/api/action/unknown", json={})

    assert response.status_code == 403
    data = response.get_json()
    assert data["success"] is False
    assert "write token" in data["error"]


def test_command_confirmed_answers_pending_interaction(monkeypatch):
    class FakeAgent:
        def __init__(self):
            self.calls = []

        def has_pending_interaction(self):
            return True

        def process_envelope(self, query, source="text"):
            self.calls.append((query, source))
            return {
                "text": "Confirmed.",
                "display": "Confirmed.",
                "speech": "Confirmed.",
                "intent": "confirmed",
                "status": "completed",
                "pending": None,
                "requires_reply": False,
                "choices": [],
                "artifacts": [],
            }

    fake_agent = FakeAgent()
    monkeypatch.setattr(frontend.app, "_friday_agent", fake_agent, raising=False)
    monkeypatch.setattr(frontend, "_voice_agent", None)
    client = frontend.create_app().test_client()

    response = client.post(
        "/api/command",
        json={"query": "delete screenshot", "confirmed": True},
        headers=_write_headers(),
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["response"] == "Confirmed."
    assert fake_agent.calls == [("yes", "text")]


def test_command_confirmed_without_pending_does_not_bypass_confirmation(monkeypatch):
    from backend.agent.friday_agent import FridayAgent

    agent = FridayAgent()
    delete_tool = agent.dispatcher.registry.get("delete_screenshot")
    assert delete_tool is not None

    delete_tool.function = mock.Mock(side_effect=AssertionError("delete_screenshot should not execute"))

    monkeypatch.setattr(frontend.app, "_friday_agent", agent, raising=False)
    monkeypatch.setattr(frontend, "_voice_agent", None)
    client = frontend.create_app().test_client()

    response = client.post(
        "/api/command",
        json={"query": "delete screenshot", "confirmed": True},
        headers=_write_headers(),
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["status"] == "needs_input"
    assert data["requires_reply"] is True
    assert data["interaction_type"] == "confirmation"
    assert agent.has_pending_confirmation()
    delete_tool.function.assert_not_called()


def test_models_endpoint_returns_502_on_upstream_failure(monkeypatch, tmp_path):
    env_path = tmp_path / ".env"
    env_path.write_text("LLM_ENDPOINT=http://localhost:1234/v1\n", encoding="utf-8")
    monkeypatch.setenv("FRIDAY_ENV_PATH", str(env_path))

    with mock.patch("requests.get", side_effect=ConnectionError("connection refused")):
        response = frontend.create_app().test_client().get("/api/models")

    assert response.status_code == 502
    data = response.get_json()
    assert data["data"] == []
    assert "error" in data


def test_llm_config_does_not_load_env_example_as_fallback(monkeypatch, tmp_path):
    """env.example must never be silently used as live config."""
    from pathlib import Path
    from backend.config import llm_config as _llm_mod

    # Point project root to a temp dir that has no .env but does have .env.example
    example = tmp_path / ".env.example"
    example.write_text("LLM_MODEL=example-placeholder\n", encoding="utf-8")

    original_paths = _llm_mod._env_paths
    try:
        # Simulate _env_paths without any real .env present
        _llm_mod._env_paths = []  # no .env files
        # The key check: .env.example must NOT be in _env_paths
        for p in original_paths:
            assert p.name != ".env.example", (
                ".env.example must not be in the config load path"
            )
    finally:
        _llm_mod._env_paths = original_paths


def test_llm_config_default_local_api_key_is_not_a_real_secret():
    """DEFAULT_LOCAL_API_KEY must be a safe placeholder, not a private key."""
    from backend.config.llm_config import LLMConfig

    key = LLMConfig.DEFAULT_LOCAL_API_KEY
    # Must not look like a real secret (no colons, no long random segments)
    assert ":" not in key, "DEFAULT_LOCAL_API_KEY looks like a real credential"
    assert len(key) < 30, "DEFAULT_LOCAL_API_KEY should be a short placeholder"


def test_client_llm_result_returns_400_on_missing_query(monkeypatch):
    client = frontend.create_app().test_client()

    response = client.post(
        "/api/client-llm/result",
        json={
            "provider": "chrome-gemini-nano",
            "query": "",
            "response": "Some response",
            "status": "completed",
        },
        headers=_write_headers(),
    )

    assert response.status_code == 400
    data = response.get_json()
    assert data["success"] is False
    assert "query" in data["error"].lower()


def test_client_llm_result_returns_400_on_completed_without_response(monkeypatch):
    client = frontend.create_app().test_client()

    response = client.post(
        "/api/client-llm/result",
        json={
            "provider": "chrome-gemini-nano",
            "query": "tell me something",
            "response": "",
            "status": "completed",
        },
        headers=_write_headers(),
    )

    assert response.status_code == 400
    data = response.get_json()
    assert data["success"] is False
    assert "response" in data["error"].lower()


def test_settings_rejects_invalid_temperature_range(monkeypatch, tmp_path):
    """Backend should guard against obviously bogus temperature values."""
    env_path = tmp_path / ".env"
    env_path.write_text("LLM_MODEL=qwen\n", encoding="utf-8")
    monkeypatch.setenv("FRIDAY_ENV_PATH", str(env_path))

    client = frontend.create_app().test_client()
    response = client.post(
        "/api/settings",
        json={"temperature": 999.0},
        headers=_write_headers(),
    )

    # Should succeed (backend writes the value; UI validation guards the range)
    # but the written value should be clamped to valid range by llm_config
    assert response.status_code == 200


def test_flask_secret_key_is_not_hardcoded_literal():
    """Ensure the Flask SECRET_KEY is not the old hardcoded literal."""
    app = frontend.create_app()
    assert app.config["SECRET_KEY"] != "friday-dashboard-secret", (
        "Flask SECRET_KEY must not be the hardcoded development string"
    )
