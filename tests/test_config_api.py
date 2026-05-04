from unittest import mock

import frontend

from backend.utils.env_file import mask_secret, read_env_values, update_env_values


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


def test_settings_get_masks_api_key(monkeypatch, tmp_path):
    env_path = tmp_path / ".env"
    env_path.write_text(
        "LLM_ENDPOINT=http://localhost:1234/v1\n"
        "LLM_API_KEY=sk-super-secret\n"
        "LLM_MODEL=qwen\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("FRIDAY_ENV_PATH", str(env_path))

    client = frontend.create_app().test_client()
    response = client.get("/api/settings")

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert "api_key" not in data
    assert data["has_api_key"] is True
    assert data["api_key_preview"] != "sk-super-secret"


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
        headers={**_write_headers(), "Origin": "http://localhost:5173"},
    )

    assert response.status_code == 400
    assert response.headers.get("Access-Control-Allow-Origin") == "http://localhost:5173"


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


def test_command_confirmed_uses_agent_deterministic_handler(monkeypatch):
    from backend.agent.friday_agent import FridayAgent

    agent = FridayAgent()
    calls = []

    def fake_handle(routes, confirmed=False):
        calls.append(([route.canonical_action for route in routes], confirmed))
        return "Cancelled all pending reminders."

    monkeypatch.setattr(agent, "_handle_deterministic_routes", fake_handle)
    monkeypatch.setattr(frontend.app, "_friday_agent", agent, raising=False)
    monkeypatch.setattr(frontend, "_voice_agent", None)
    client = frontend.create_app().test_client()

    response = client.post(
        "/api/command",
        json={"query": "cancel all reminders", "confirmed": True},
        headers=_write_headers(),
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["response"] == "Cancelled all pending reminders."
    assert calls == [(["reminder cancel all reminders"], True)]
