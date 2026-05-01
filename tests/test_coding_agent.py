"""
Smoke tests for the hybrid CodingAgent and CodingConfig.

Covers:
  - Config loads correctly from env vars
  - Mode detection (plan vs build)
  - Language detection
  - Markdown fence stripping
  - Step / dependency parsing from plan text
  - Provider config generation (openai client, smolagents)
  - Live plan call (skipped if LM Studio not reachable)
  - Live build call — simple Python snippet (skipped if LM Studio not reachable)
"""

from __future__ import annotations

import os
import socket
import pytest

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _lm_studio_reachable() -> bool:
    """Return True if LM Studio is listening on localhost:1234."""
    try:
        with socket.create_connection(("localhost", 1234), timeout=1):
            return True
    except OSError:
        return False


_LIVE = pytest.mark.skipif(
    not _lm_studio_reachable(),
    reason="LM Studio not running on localhost:1234 — skipping live LLM tests",
)


# ---------------------------------------------------------------------------
# CodingConfig tests
# ---------------------------------------------------------------------------

class TestCodingConfig:
    def test_loads_without_error(self):
        from backend.config.coding_config import CodingConfig
        cfg = CodingConfig()
        assert cfg.provider in ("local", "openai", "gemini", "openai_compatible")

    def test_model_never_empty(self):
        from backend.config.coding_config import CodingConfig
        cfg = CodingConfig()
        assert cfg.model, "model should not be empty"

    def test_plan_model_falls_back_to_model(self):
        from backend.config.coding_config import CodingConfig
        # Remove CODING_PLAN_MODEL to trigger fallback
        old = os.environ.pop("CODING_PLAN_MODEL", None)
        try:
            cfg = CodingConfig()
            assert cfg.plan_model == cfg.model
        finally:
            if old is not None:
                os.environ["CODING_PLAN_MODEL"] = old

    def test_local_endpoint_default(self):
        from backend.config.coding_config import CodingConfig
        old_p = os.environ.get("CODING_PROVIDER")
        old_e = os.environ.get("CODING_ENDPOINT")
        os.environ["CODING_PROVIDER"] = "local"
        os.environ.pop("CODING_ENDPOINT", None)
        try:
            cfg = CodingConfig()
            assert "localhost" in cfg.endpoint or "127.0.0.1" in cfg.endpoint
        finally:
            if old_p is not None:
                os.environ["CODING_PROVIDER"] = old_p
            if old_e is not None:
                os.environ["CODING_ENDPOINT"] = old_e

    def test_gemini_gets_google_endpoint(self):
        from backend.config.coding_config import CodingConfig, _GEMINI_ENDPOINT
        old_p = os.environ.get("CODING_PROVIDER")
        old_e = os.environ.get("CODING_ENDPOINT")
        os.environ["CODING_PROVIDER"] = "gemini"
        os.environ.pop("CODING_ENDPOINT", None)
        try:
            cfg = CodingConfig()
            assert cfg.endpoint == _GEMINI_ENDPOINT
        finally:
            if old_p is not None:
                os.environ["CODING_PROVIDER"] = old_p
            if old_e is not None:
                os.environ["CODING_ENDPOINT"] = old_e

    def test_openai_client_config_has_required_keys(self):
        from backend.config.coding_config import CodingConfig
        cfg = CodingConfig()
        oc = cfg.get_openai_client_config()
        assert "api_key" in oc
        assert "timeout" in oc

    def test_smolagents_config_has_model_id(self):
        from backend.config.coding_config import CodingConfig
        cfg = CodingConfig()
        sm = cfg.get_smolagents_model_config()
        assert "model_id" in sm
        assert sm["model_id"]  # not empty

    def test_smolagents_model_id_has_prefix(self):
        from backend.config.coding_config import CodingConfig
        cfg = CodingConfig()
        sm = cfg.get_smolagents_model_config()
        # LiteLLM expects provider-prefixed IDs
        assert "/" in sm["model_id"], f"expected prefix in model_id, got {sm['model_id']!r}"

    def test_temperature_is_float(self):
        from backend.config.coding_config import CodingConfig
        cfg = CodingConfig()
        assert isinstance(cfg.temperature, float)
        assert 0.0 <= cfg.temperature <= 1.0

    def test_max_tokens_is_int(self):
        from backend.config.coding_config import CodingConfig
        cfg = CodingConfig()
        assert isinstance(cfg.max_tokens, int)
        assert cfg.max_tokens >= 512


# ---------------------------------------------------------------------------
# CodingAgent unit tests (no LLM required)
# ---------------------------------------------------------------------------

class TestCodingAgentUnit:
    @pytest.fixture
    def agent(self):
        from backend.core.coding_agent import CodingAgent
        from backend.config.coding_config import CodingConfig
        return CodingAgent(CodingConfig())

    # Mode detection
    @pytest.mark.parametrize("query,expected", [
        ("plan a web scraper for amazon", "plan"),
        ("outline a REST API", "plan"),
        ("how would you design a login system", "plan"),
        ("breakdown a fibonacci program", "plan"),
        ("write a python script to sort a list", "build"),
        ("build a password generator", "build"),
        ("create a javascript calculator", "build"),
        ("make a batch file to clean temp files", "build"),
        ("implement a linked list in python", "build"),
        ("code a simple http server", "build"),
    ])
    def test_detect_mode(self, agent, query, expected):
        assert agent.detect_mode(query) == expected

    # Language detection
    @pytest.mark.parametrize("query,expected", [
        ("write a python script", "python"),
        ("create a javascript function", "javascript"),
        ("build a js module", "javascript"),
        ("make an html page", "html"),
        ("write a css stylesheet", "css"),
        ("create a powershell script", "powershell"),
        ("write a batch file", "batch"),
        ("make a program in typescript", "typescript"),
        ("build something cool", "python"),  # default
    ])
    def test_detect_language(self, agent, query, expected):
        from backend.core.coding_agent import CodingAgent
        assert CodingAgent._detect_language(query) == expected

    # Markdown fence stripping
    @pytest.mark.parametrize("raw,expected", [
        ("```python\nprint('hi')\n```", "print('hi')"),
        ("```\ncode here\n```", "code here"),
        ("no fences here", "no fences here"),
        ("```javascript\nconsole.log(1)\n```", "console.log(1)"),
        ("`python\nprint('hi')\n`", "print('hi')"),
        ("python\nprint('hi')", "print('hi')"),
    ])
    def test_strip_markdown_fences(self, agent, raw, expected):
        from backend.core.coding_agent import CodingAgent
        assert CodingAgent._strip_markdown_fences(raw) == expected

    # Step parsing
    def test_parse_steps(self, agent):
        from backend.core.coding_agent import CodingAgent
        md = "### Steps\n1. Set up project\n2. Write logic\n3. Test it"
        steps = CodingAgent._parse_steps(md)
        assert steps == ["Set up project", "Write logic", "Test it"]

    def test_parse_steps_empty(self, agent):
        from backend.core.coding_agent import CodingAgent
        assert CodingAgent._parse_steps("no numbered list here") == []

    # Dependency parsing
    @pytest.mark.parametrize("md,expected", [
        ("**Dependencies:** requests, beautifulsoup4", ["requests", "beautifulsoup4"]),
        ("**Dependencies:** none", []),
        ("**Dependencies:** N/A", []),
        ("no dependency line", []),
    ])
    def test_parse_dependencies(self, agent, md, expected):
        from backend.core.coding_agent import CodingAgent
        assert CodingAgent._parse_dependencies(md) == expected

    # Lang ext mapping
    @pytest.mark.parametrize("lang,ext", [
        ("python", "py"),
        ("javascript", "js"),
        ("html", "html"),
        ("batch", "bat"),
        ("powershell", "ps1"),
        ("unknown", "py"),  # fallback
    ])
    def test_lang_ext(self, agent, lang, ext):
        from backend.core.coding_agent import CodingAgent
        assert CodingAgent._lang_ext(lang) == ext

    def test_generate_code_does_not_execute_or_save(self, agent, monkeypatch):
        calls = []

        def fake_llm_call(*, system, user, model, temperature, max_tokens):
            calls.append(system)
            if "architect" in system:
                return "## Plan: Hello\n\n**Type:** Single script\n**Language:** python\n**Dependencies:** none\n\n### Steps\n1. Print hello"
            return "```python\nprint('hello')\n```"

        monkeypatch.setattr(agent, "_llm_call", fake_llm_call)
        monkeypatch.setattr(agent, "_execute", lambda code, language: (_ for _ in ()).throw(AssertionError("should not execute")))
        monkeypatch.setattr(agent, "_save_code", lambda code, query, language, plan_markdown="": (_ for _ in ()).throw(AssertionError("should not save")))

        result = agent.generate_code("write python code here to print hello")

        assert result.success
        assert result.code == "print('hello')"
        assert result.file_path == ""
        assert result.output == ""

    def test_save_generated_code_saves_without_execute(self, agent, monkeypatch):
        from backend.core.coding_agent import BuildResult

        saved = []

        monkeypatch.setattr(
            agent,
            "generate_code",
            lambda query: BuildResult(
                success=True,
                code="print('hello')",
                language="python",
            ),
        )
        monkeypatch.setattr(agent, "_execute", lambda code, language: (_ for _ in ()).throw(AssertionError("should not execute")))
        monkeypatch.setattr(
            agent,
            "_save_code",
            lambda code, query, language, plan_markdown="": saved.append((code, query, language)) or "hello.py",
        )

        result = agent.save_generated_code("create a python script file")

        assert result.success
        assert result.file_path == "hello.py"
        assert saved == [("print('hello')", "create a python script file", "python")]


# ---------------------------------------------------------------------------
# Intent routing — code intent reaches _handle_code (no LLM needed)
# ---------------------------------------------------------------------------

class TestCodeIntentRouting:
    @pytest.mark.parametrize("query", [
        "write a python script to sort a list",
        "create a javascript calculator",
        "code a fibonacci function",
        "build a simple web server in python",
        "plan a REST API architecture",
        "outline a web scraper project",
    ])
    def test_code_keywords_are_not_routed_deterministically(self, query):
        """Code queries should NOT be caught by route_simple_intents (they go to brain/LLM)."""
        from backend.utils.intent_router import route_simple_intents
        routes = route_simple_intents(query, source="text")
        # Should return empty (code intent is handled by brain, not deterministic router)
        for r in routes:
            assert "code" not in r.canonical_action or r.matched_rule == "capabilities", (
                f"Unexpected deterministic route for {query!r}: {r.canonical_action}"
            )

    @pytest.mark.parametrize("query,expected_mode", [
        ("plan a web scraper for amazon prices", "plan"),
        ("outline a REST API", "plan"),
        ("write a python fibonacci script", "build"),
        ("build a password generator", "build"),
        ("create a calculator in javascript", "build"),
    ])
    def test_coding_agent_mode_detection_for_intent_queries(self, query, expected_mode):
        from backend.core.coding_agent import CodingAgent
        from backend.config.coding_config import CodingConfig
        agent = CodingAgent(CodingConfig())
        assert agent.detect_mode(query) == expected_mode


# ---------------------------------------------------------------------------
# Live LLM tests (skipped when LM Studio is not running)
# ---------------------------------------------------------------------------

class TestLiveLLM:
    @pytest.fixture
    def agent(self):
        from backend.core.coding_agent import CodingAgent
        from backend.config.coding_config import CodingConfig
        return CodingAgent(CodingConfig())

    @_LIVE
    def test_plan_returns_markdown(self, agent):
        result = agent.plan("plan a simple python script to print hello world")
        assert result.success, f"plan failed: {result.error}"
        assert result.markdown, "plan markdown should not be empty"
        assert len(result.markdown) > 50, "plan is suspiciously short"

    @_LIVE
    def test_plan_detects_language(self, agent):
        result = agent.plan("plan a javascript function to reverse a string")
        assert result.success
        assert result.language == "javascript"

    @_LIVE
    def test_build_simple_python(self, agent):
        result = agent.build("write a python script that prints the numbers 1 to 5")
        assert result.success, f"build failed after {result.attempts} attempts: {result.error}"
        assert result.code, "code should not be empty"
        # Output should contain numbers 1-5
        output = result.output or ""
        assert any(str(n) in output for n in range(1, 6)), (
            f"Expected numbers in output, got: {output!r}"
        )
