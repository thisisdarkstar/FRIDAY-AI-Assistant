"""
Unit and Integration Tests for Custom OpenAI-Compatible Provider Support.
Covers MemoryStore SQLite persistence, FridayAgentCore client routing, and FastAPI REST endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch, MagicMock

from backend.server.app import app
from backend.memory.store import memory_store
from backend.agent.core import friday_agent, FridayAgentCore


@pytest.fixture
def client():
    return TestClient(app)


def test_memory_store_custom_provider_lifecycle():
    """Verify SQLite persistence: create, get, list, and delete custom provider."""
    test_id = "test-lm-studio-unit"
    
    # Clean up before
    memory_store.delete_custom_provider(test_id)

    # 1. Save
    saved = memory_store.save_custom_provider(
        provider_id=test_id,
        name="Unit Test LM Studio",
        base_url="http://localhost:1234/v1",
        model_name="local-llama-3",
        api_key="sk-test-secret-key-12345"
    )
    assert saved["id"] == test_id
    assert saved["name"] == "Unit Test LM Studio"
    assert saved["base_url"] == "http://localhost:1234/v1"
    assert saved["model_name"] == "local-llama-3"
    assert saved["has_api_key"] is True

    # 2. Get
    loaded = memory_store.get_custom_provider(test_id)
    assert loaded is not None
    assert loaded["name"] == "Unit Test LM Studio"
    assert loaded["api_key"] == "sk-test-secret-key-12345"

    # Also retrieve with 'custom:' prefix
    prefixed = memory_store.get_custom_provider(f"custom:{test_id}")
    assert prefixed is not None
    assert prefixed["id"] == test_id

    # 3. List
    all_providers = memory_store.list_custom_providers()
    match = [p for p in all_providers if p["id"] == test_id]
    assert len(match) == 1

    # 4. Delete
    deleted = memory_store.delete_custom_provider(test_id)
    assert deleted is True
    assert memory_store.get_custom_provider(test_id) is None


def test_agent_core_configure_custom_provider():
    """Verify FridayAgentCore configures custom provider and sets up AsyncOpenAI client."""
    test_id = "test-together-ai"
    memory_store.save_custom_provider(
        provider_id=test_id,
        name="Together AI Cloud",
        base_url="https://api.together.xyz/v1",
        model_name="meta-llama/Llama-3-70b-chat-hf",
        api_key="together-secret-123"
    )

    try:
        core = FridayAgentCore()
        info = core.configure_model(
            provider=f"custom:{test_id}",
            model_name="meta-llama/Llama-3-70b-chat-hf"
        )
        assert info["provider"] == f"custom:{test_id}"
        assert info["provider_name"] == "Together AI Cloud"
        assert info["model"] == "meta-llama/Llama-3-70b-chat-hf"
        assert info["api_base"] == "https://api.together.xyz/v1"
        assert info["is_custom"] is True
        assert core.client.base_url.host == "api.together.xyz"
    finally:
        memory_store.delete_custom_provider(test_id)


def test_api_custom_provider_endpoints(client):
    """Verify REST endpoints: GET, POST, DELETE /api/custom-providers, and GET /api/models."""
    test_id = "test-vllm-endpoint"

    # Clean up before
    memory_store.delete_custom_provider(test_id)

    # 1. POST /api/custom-providers
    payload = {
        "id": test_id,
        "name": "Local vLLM Cluster",
        "base_url": "http://192.168.1.100:8000/v1",
        "model_name": "qwen-2.5-coder",
        "api_key": "secret-token-abcdef123456"
    }
    post_res = client.post("/api/custom-providers", json=payload)
    assert post_res.status_code == 200
    data = post_res.json()
    assert data["success"] is True
    assert data["provider"]["id"] == test_id

    # 2. GET /api/custom-providers (assert API key is masked)
    get_res = client.get("/api/custom-providers")
    assert get_res.status_code == 200
    providers = get_res.json()["providers"]
    vllm = next((p for p in providers if p["id"] == test_id), None)
    assert vllm is not None
    assert vllm["name"] == "Local vLLM Cluster"
    assert vllm["masked_key"] != "secret-token-abcdef123456"
    assert "..." in vllm["masked_key"]

    # 3. GET /api/models includes custom provider
    models_res = client.get("/api/models")
    assert models_res.status_code == 200
    available = models_res.json()["available_models"]
    custom_model = next((m for m in available if m.get("custom_id") == test_id), None)
    assert custom_model is not None
    assert custom_model["provider"] == f"custom:{test_id}"
    assert custom_model["id"] == "qwen-2.5-coder"

    # 4. POST /api/settings switches to custom provider
    settings_res = client.post("/api/settings", json={
        "provider": f"custom:{test_id}",
        "model": "qwen-2.5-coder"
    })
    assert settings_res.status_code == 200
    settings_data = settings_res.json()
    assert settings_data["success"] is True
    assert settings_data["active_provider"] == f"custom:{test_id}"

    # 5. DELETE /api/custom-providers/{id}
    del_res = client.delete(f"/api/custom-providers/{test_id}")
    assert del_res.status_code == 200
    assert del_res.json()["success"] is True

    # 6. Verify provider removed from list
    get_res2 = client.get("/api/custom-providers")
    assert not any(p["id"] == test_id for p in get_res2.json()["providers"])


def test_api_test_custom_provider_endpoint(client):
    """Verify POST /api/custom-providers/test validation and mock connectivity."""
    # Invalid URL
    res_bad = client.post("/api/custom-providers/test", json={"base_url": "invalid-url"})
    assert res_bad.status_code == 200
    assert res_bad.json()["success"] is False
    assert "Base URL must start with http" in res_bad.json()["error"]

    # Mocked successful probe
    mock_model = MagicMock()
    mock_model.id = "mock-gpt-4o"
    mock_list_response = MagicMock()
    mock_list_response.data = [mock_model]

    with patch("openai.resources.models.AsyncModels.list", new_callable=AsyncMock) as mock_list:
        mock_list.return_value = mock_list_response
        res_ok = client.post("/api/custom-providers/test", json={
            "base_url": "http://localhost:1234/v1",
            "api_key": "test"
        })
        assert res_ok.status_code == 200
        data = res_ok.json()
        assert data["success"] is True
        assert "mock-gpt-4o" in data["models_found"]


def test_memory_store_multi_model_and_key_preservation():
    """Verify storing multiple models and preserving API keys during endpoint edits."""
    test_id = "test-multi-model-store"
    memory_store.delete_custom_provider(test_id)

    # 1. Initial save with multiple models and secret API key
    saved = memory_store.save_custom_provider(
        provider_id=test_id,
        name="Multi Model Server",
        base_url="http://localhost:5000/v1",
        model_name="model-alpha",
        api_key="secret-key-xyz-987654321",
        models=["model-alpha", "model-beta", "model-gamma"]
    )
    assert saved["id"] == test_id
    assert saved["models"] == ["model-alpha", "model-beta", "model-gamma"]
    assert saved["has_api_key"] is True

    # 2. Retrieve and verify models array
    fetched = memory_store.get_custom_provider(test_id)
    assert fetched["models"] == ["model-alpha", "model-beta", "model-gamma"]
    assert fetched["api_key"] == "secret-key-xyz-987654321"

    # 3. Edit provider details with api_key=None or "" (must preserve existing key)
    updated = memory_store.save_custom_provider(
        provider_id=test_id,
        name="Renamed Multi Model Server",
        base_url="http://localhost:5001/v1",
        model_name="model-beta",
        api_key="",  # left blank on edit
        models=["model-beta", "model-gamma", "model-delta"]
    )
    assert updated["name"] == "Renamed Multi Model Server"
    assert updated["base_url"] == "http://localhost:5001/v1"
    assert updated["model_name"] == "model-beta"
    assert updated["models"] == ["model-beta", "model-gamma", "model-delta"]
    assert updated["has_api_key"] is True

    # Check that database still has original secret key
    fetched2 = memory_store.get_custom_provider(test_id)
    assert fetched2["api_key"] == "secret-key-xyz-987654321"

    # 4. Explicitly update API key
    updated_key = memory_store.save_custom_provider(
        provider_id=test_id,
        name="Renamed Multi Model Server",
        base_url="http://localhost:5001/v1",
        model_name="model-beta",
        api_key="brand-new-secret-key-111"
    )
    assert updated_key["has_api_key"] is True
    fetched3 = memory_store.get_custom_provider(test_id)
    assert fetched3["api_key"] == "brand-new-secret-key-111"

    memory_store.delete_custom_provider(test_id)


def test_api_multi_model_population_and_refresh(client):
    """Verify all models populate in /api/models, editing preserves keys, and refresh endpoint."""
    test_id = "test-cluster-multi"
    memory_store.delete_custom_provider(test_id)

    # 1. POST /api/custom-providers with multiple models
    payload = {
        "id": test_id,
        "name": "Cluster Endpoint",
        "base_url": "http://10.0.0.5:8000/v1",
        "model_name": "qwen2.5-coder-7b",
        "api_key": "sk-cluster-secret-key-8888",
        "models": ["qwen2.5-coder-7b", "deepseek-r1-8b", "llama-3.3-70b"]
    }
    create_res = client.post("/api/custom-providers", json=payload)
    assert create_res.status_code == 200
    assert create_res.json()["success"] is True

    # 2. GET /api/models must expose ALL models under this custom provider
    models_res = client.get("/api/models")
    assert models_res.status_code == 200
    available = models_res.json()["available_models"]
    cluster_models = [m for m in available if m.get("custom_id") == test_id]
    assert len(cluster_models) == 3
    cluster_model_ids = [m["id"] for m in cluster_models]
    assert "qwen2.5-coder-7b" in cluster_model_ids
    assert "deepseek-r1-8b" in cluster_model_ids
    assert "llama-3.3-70b" in cluster_model_ids

    # 3. Edit provider: change name, add another model, pass "__KEEP_EXISTING__" as api_key
    edit_payload = {
        "id": test_id,
        "name": "Updated Cluster Endpoint",
        "base_url": "http://10.0.0.5:8000/v1",
        "model_name": "deepseek-r1-8b",
        "api_key": "__KEEP_EXISTING__",
        "models": ["deepseek-r1-8b", "llama-3.3-70b", "mistral-large"]
    }
    edit_res = client.post("/api/custom-providers", json=edit_payload)
    assert edit_res.status_code == 200
    assert edit_res.json()["success"] is True

    # Verify secret key was preserved
    prov_in_db = memory_store.get_custom_provider(test_id)
    assert prov_in_db["api_key"] == "sk-cluster-secret-key-8888"
    assert prov_in_db["name"] == "Updated Cluster Endpoint"

    # 4. Test POST /api/custom-providers/{id}/refresh-models
    mock_m1 = MagicMock()
    mock_m1.id = "refreshed-model-1"
    mock_m2 = MagicMock()
    mock_m2.id = "refreshed-model-2"
    mock_resp = MagicMock()
    mock_resp.data = [mock_m1, mock_m2]

    with patch("openai.resources.models.AsyncModels.list", new_callable=AsyncMock) as mock_list:
        mock_list.return_value = mock_resp
        refresh_res = client.post(f"/api/custom-providers/{test_id}/refresh-models")
        assert refresh_res.status_code == 200
        ref_data = refresh_res.json()
        assert ref_data["success"] is True
        assert "refreshed-model-1" in ref_data["models_found"]
        assert "refreshed-model-2" in ref_data["models_found"]

    # Verify memory_store has the refreshed models
    ref_prov = memory_store.get_custom_provider(test_id)
    assert "refreshed-model-1" in ref_prov["models"]

    memory_store.delete_custom_provider(test_id)


def test_adaptive_chat_completion_temperature_fallback():
    """Verify FridayAgentCore handles invalid_parameter temperature errors from reasoning/Claude Fable models."""
    import asyncio

    async def _run_test():
        core = FridayAgentCore()
        core.configure_model("ollama", "claude-fable-5.1")

        # Fable model should preemptively have temperature in unsupported params
        assert "temperature" in core._unsupported_params

        # Mock chat.completions.create
        mock_choice = MagicMock()
        mock_choice.message.content = "Response from model without temperature"
        mock_choice.message.tool_calls = None
        mock_res = MagicMock()
        mock_res.choices = [mock_choice]

        mock_create = AsyncMock(return_value=mock_res)
        core.client.chat.completions.create = mock_create

        # Calling raw_completion with temperature=0.2 should strip temperature before sending
        ans = await core.raw_completion("system prompt", "user query", temperature=0.2)
        assert ans == "Response from model without temperature"
        call_kwargs = mock_create.call_args.kwargs
        assert "temperature" not in call_kwargs

        # Test dynamic retry when an unknown model first fails with temperature error
        core.configure_model("ollama", "my-custom-general-model")
        assert "temperature" not in core._unsupported_params

        fail_then_succeed = AsyncMock()
        # First call fails with invalid_parameter temperature error
        fail_then_succeed.side_effect = [
            Exception("Error code: 400 - {'error': {'message': 'temperature is not supported', 'param': 'temperature', 'code': 'invalid_parameter'}}"),
            mock_res
        ]
        core.client.chat.completions.create = fail_then_succeed

        ans2 = await core.raw_completion("system", "query", temperature=0.3)
        assert ans2 == "Response from model without temperature"
        assert fail_then_succeed.call_count == 2
        # Verify temperature was stripped on the second call
        retry_call_kwargs = fail_then_succeed.call_args.kwargs
        assert "temperature" not in retry_call_kwargs
        # And remembered for future calls
        assert "temperature" in core._unsupported_params

    asyncio.run(_run_test())


