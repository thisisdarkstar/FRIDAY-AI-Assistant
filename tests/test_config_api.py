from unittest import mock

import frontend

from backend.utils.env_file import mask_secret, read_env_values, update_env_values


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
    })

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
    response = client.post("/api/settings", json={"clear_api_key": True})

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
