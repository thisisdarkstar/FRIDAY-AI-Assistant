"""
Model config snapshot + runtime provider failover tests (Step 7).

Verifies:
1. A per-request ModelSnapshot isolates the in-flight request from a concurrent model switch.
2. _create_chat_completion transparently fails over to an alternate provider when the active
   provider endpoint is unreachable.
3. _is_provider_unreachable_error correctly classifies connection errors vs benign errors.
"""

import asyncio
import types

from backend.agent.core import FridayAgentCore, ModelSnapshot


def _fake_completion(text):
    """Build a minimal object shaped like an OpenAI chat completion response."""
    msg = types.SimpleNamespace(content=text, tool_calls=None)
    choice = types.SimpleNamespace(message=msg)
    return types.SimpleNamespace(choices=[choice])


class _FakeClient:
    """Fake AsyncOpenAI-like client returning a canned response tagged with its name."""
    def __init__(self, tag, fail=False):
        self.tag = tag
        self.fail = fail
        self.chat = types.SimpleNamespace(completions=types.SimpleNamespace(create=self._create))

    async def _create(self, **kwargs):
        if self.fail:
            raise RuntimeError("Connection error: [Errno 111] Connection refused")
        return _fake_completion(f"reply-from-{self.tag}")


def _make_core():
    core = FridayAgentCore(provider="ollama", api_base="http://localhost:11434/v1",
                           api_key="test", model_name="model-A")
    return core


def test_is_provider_unreachable_error_classification():
    core = _make_core()
    assert core._is_provider_unreachable_error(RuntimeError("Connection refused")) is True
    assert core._is_provider_unreachable_error(RuntimeError("503 service unavailable")) is True
    assert core._is_provider_unreachable_error(RuntimeError("invalid api key")) is False


def test_snapshot_isolates_inflight_request_from_model_switch():
    async def _test():
        core = _make_core()
        core.client = _FakeClient("A")
        core.model_name = "model-A"
        core.provider = "ollama"

        snap = core._snapshot_model()
        assert snap.model_name == "model-A"

        # Simulate a concurrent HUD model switch: mutate the singleton in place.
        core.client = _FakeClient("B")
        core.model_name = "model-B"
        core.provider = "groq"

        # The in-flight request uses its OWN snapshot -> still talks to client A / model-A.
        resp = await core._create_chat_completion(snapshot=snap, messages=[{"role": "user", "content": "hi"}], temperature=0.3)
        assert resp.choices[0].message.content == "reply-from-A"

    asyncio.run(_test())


def test_runtime_provider_failover_on_unreachable(monkeypatch):
    async def _test():
        core = _make_core()
        core.provider = "ollama"
        core.model_name = "model-A"
        dead = _FakeClient("ollama", fail=True)
        snap = ModelSnapshot(provider="ollama", model_name="model-A", client=dead)

        # Force a Groq fallback snapshot with a healthy fake client.
        healthy = _FakeClient("groq-fallback")
        monkeypatch.setattr(
            core, "_build_fallback_snapshot",
            lambda cur: ModelSnapshot(provider="groq", model_name="fallback-model", client=healthy),
        )

        resp = await core._create_chat_completion(snapshot=snap, messages=[{"role": "user", "content": "hi"}], temperature=0.3)
        assert resp.choices[0].message.content == "reply-from-groq-fallback"

    asyncio.run(_test())


def test_no_failover_on_non_connection_error(monkeypatch):
    async def _test():
        core = _make_core()

        class _AuthFailClient:
            def __init__(self):
                self.chat = types.SimpleNamespace(completions=types.SimpleNamespace(create=self._create))
            async def _create(self, **kwargs):
                raise RuntimeError("invalid api key provided")

        snap = ModelSnapshot(provider="groq", model_name="m", client=_AuthFailClient())
        # Fallback should NOT be attempted for a non-connection error.
        called = {"fb": False}
        def _fb(cur):
            called["fb"] = True
            return None
        monkeypatch.setattr(core, "_build_fallback_snapshot", _fb)

        raised = False
        try:
            await core._create_chat_completion(snapshot=snap, messages=[{"role": "user", "content": "hi"}])
        except RuntimeError:
            raised = True
        assert raised is True
        assert called["fb"] is False

    asyncio.run(_test())
