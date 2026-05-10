"""
Smoke tests for the hybrid CodingAgent and CodingConfig.

Covers:
  - Config loads correctly from env vars
  - Mode detection (plan vs build)
  - Language detection
  - Markdown fence stripping
  - Step / dependency parsing from plan text
  - Provider config generation (openai client, smolagents)
  - Live plan/build calls (opt-in via FRIDAY_RUN_LIVE_LLM_TESTS=1)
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


_RUN_LIVE_LLM_TESTS = os.getenv("FRIDAY_RUN_LIVE_LLM_TESTS", "").strip().lower() in {
    "1",
    "true",
    "yes",
    "on",
}

_LIVE = pytest.mark.skipif(
    not _RUN_LIVE_LLM_TESTS or not _lm_studio_reachable(),
    reason="Live LLM tests are opt-in; set FRIDAY_RUN_LIVE_LLM_TESTS=1 with LM Studio running",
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

    # Language detection - original languages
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

    # Language detection - extended languages
    @pytest.mark.parametrize("query,expected", [
        ("write a java class to sort a list",         "java"),
        ("build a java program to parse xml",         "java"),
        ("write a c program to reverse a string",     "c"),
        ("implement bubble sort in c",                "c"),
        ("write a c++ program to use templates",      "cpp"),
        ("implement a stack in c++",                  "cpp"),
        ("write a c# class for a calculator",         "csharp"),
        ("build a c# winforms app",                   "csharp"),
        ("write a go http server",                    "go"),
        ("implement a goroutine in golang",           "go"),
        ("write a rust function to parse json",       "rust"),
        ("build a rust cli tool",                     "rust"),
        ("write a ruby script to scrape a website",   "ruby"),
        ("create a php script to handle a form",      "php"),
        ("write a perl script to process csv",        "perl"),
        ("write an r script to plot a histogram",     "r"),
        ("write assembly to add two registers",       "assembly"),
        ("write asm code for a hello world program",  "assembly"),
        ("create a swift struct for a model",         "swift"),
        ("write a kotlin data class for products",    "kotlin"),
    ])
    def test_detect_language_extended(self, agent, query, expected):
        from backend.core.coding_agent import CodingAgent
        assert CodingAgent._detect_language(query) == expected

    # c/c++/c# disambiguation - "c" must not shadow longer names
    @pytest.mark.parametrize("query,expected", [
        ("write a c++ sorting algorithm",   "cpp"),
        ("build a c# web api project",      "csharp"),
        ("write a c program to add numbers","c"),
        ("write a c calculator",            "c"),
    ])
    def test_detect_language_c_disambiguation(self, agent, query, expected):
        from backend.core.coding_agent import CodingAgent
        assert CodingAgent._detect_language(query) == expected

    # "c" keyword must NOT match unrelated words like "create", "calculate", "css"
    @pytest.mark.parametrize("query,expected", [
        ("create a python script",     "python"),
        ("calculate fibonacci in go",  "go"),
    ])
    def test_detect_language_c_no_false_positive(self, agent, query, expected):
        from backend.core.coding_agent import CodingAgent
        assert CodingAgent._detect_language(query) == expected

    # _extract_plan_file strips markdown backticks the LLM sometimes adds
    @pytest.mark.parametrize("plan,expected", [
        ("**File:** hello.py",              "hello.py"),
        ("**File:** `hello.py`",            "hello.py"),
        ("**File:** `add_numbers.asm`",     "add_numbers.asm"),
        ("**File:** Main.java",             "Main.java"),
        ("no file line here",               ""),
    ])
    def test_extract_plan_file_strips_backticks(self, agent, plan, expected):
        from backend.core.coding_agent import CodingAgent
        assert CodingAgent._extract_plan_file(plan) == expected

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

    # Lang ext mapping - original languages
    @pytest.mark.parametrize("lang,ext", [
        ("python", "py"),
        ("javascript", "js"),
        ("html", "html"),
        ("batch", "bat"),
        ("powershell", "ps1"),
        ("unknown", "txt"),  # fallback changed to .txt (not .py) so unknown != python
    ])
    def test_lang_ext(self, agent, lang, ext):
        from backend.core.coding_agent import CodingAgent
        assert CodingAgent._lang_ext(lang) == ext

    # Lang ext mapping - extended languages
    @pytest.mark.parametrize("lang,ext", [
        ("java",       "java"),
        ("c",          "c"),
        ("cpp",        "cpp"),
        ("csharp",     "cs"),
        ("go",         "go"),
        ("rust",       "rs"),
        ("ruby",       "rb"),
        ("php",        "php"),
        ("perl",       "pl"),
        ("r",          "r"),
        ("typescript", "ts"),
        ("swift",      "swift"),
        ("kotlin",     "kt"),
        ("assembly",   "asm"),
    ])
    def test_lang_ext_extended(self, agent, lang, ext):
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
# Intent routing - code intent reaches _handle_code (no LLM needed)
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
# execute_code dispatch tests
# ---------------------------------------------------------------------------

class TestExecuteCode:
    """Tests for execute_code() routing, generate-only short-circuit, and alias
    normalisation. No LLM required - exercises the execution layer directly."""

    # --- Python (always available) ---
    def test_python_hello_world(self):
        from backend.tools.code import execute_code
        r = execute_code('print("hello")', "python")
        assert r["success"]
        assert "hello" in r["output"]

    def test_python_arithmetic(self):
        from backend.tools.code import execute_code
        r = execute_code("print(2 ** 10)", "python")
        assert r["success"]
        assert "1024" in r["output"]

    def test_python_syntax_error_fails(self):
        from backend.tools.code import execute_code
        r = execute_code("def f(\n  pass", "python")
        assert not r["success"]

    # --- JavaScript (Node) ---
    def test_javascript_hello_world(self):
        from backend.tools.code import execute_code
        r = execute_code('console.log("hello js")', "javascript")
        assert r["success"]
        assert "hello js" in r["output"]

    def test_js_alias_normalises(self):
        from backend.tools.code import execute_code
        r = execute_code('console.log("alias")', "js")
        assert r["success"]
        assert "alias" in r["output"]

    # --- Java (JDK present on this machine) ---
    def test_java_hello_world(self):
        from backend.tools.code import execute_code
        import shutil
        if not shutil.which("javac"):
            pytest.skip("javac not on PATH")
        code = (
            "public class Main {\n"
            "    public static void main(String[] args) {\n"
            "        System.out.println(\"hello java\");\n"
            "    }\n"
            "}"
        )
        r = execute_code(code, "java")
        assert r["success"], r.get("error")
        assert "hello java" in r["output"]

    def test_java_compile_error_reported(self):
        from backend.tools.code import execute_code
        import shutil
        if not shutil.which("javac"):
            pytest.skip("javac not on PATH")
        r = execute_code("public class Main { broken }", "java")
        assert not r["success"]
        assert r.get("error")

    # --- Generate-only languages ---
    @pytest.mark.parametrize("lang", ["assembly", "html", "css", "swift", "kotlin"])
    def test_generate_only_returns_success_without_running(self, lang):
        from backend.tools.code import execute_code
        r = execute_code("; some code that would never parse", lang)
        assert r["success"], f"{lang} should be generate-only, got: {r}"
        assert "generate-only" in (r.get("output") or "").lower()

    @pytest.mark.parametrize("alias", ["asm"])
    def test_generate_only_alias(self, alias):
        from backend.tools.code import execute_code
        r = execute_code("; code", alias)
        assert r["success"]
        assert "generate-only" in (r.get("output") or "").lower()

    # --- Missing runtime - graceful failure ---
    @pytest.mark.parametrize("lang", ["go", "ruby", "php", "c", "cpp", "rust", "csharp"])
    def test_missing_runtime_fails_gracefully(self, lang):
        from backend.tools.code import execute_code
        import shutil
        # Only run this assertion when the runtime really is absent
        compiler_map = {
            "c": "gcc", "cpp": "g++", "csharp": "mcs",
            "rust": "rustc", "go": "go", "ruby": "ruby", "php": "php",
        }
        binary = compiler_map.get(lang, lang)
        if shutil.which(binary):
            pytest.skip(f"{binary} is installed - skipping missing-runtime test")
        r = execute_code("// test", lang)
        assert not r["success"]
        assert r.get("error")  # must provide a human-readable reason

    # --- Alias normalisation never crashes ---
    @pytest.mark.parametrize("alias", ["bat", "c++", "c#", "golang", "ts", "rb", "pl"])
    def test_alias_no_crash(self, alias):
        from backend.tools.code import execute_code
        r = execute_code("// test", alias)
        assert isinstance(r, dict)
        assert "success" in r

    # --- SUPPORTED_LANGUAGES and GENERATE_ONLY_LANGUAGES are consistent ---
    def test_generate_only_is_subset_of_supported(self):
        from backend.tools.code import SUPPORTED_LANGUAGES, GENERATE_ONLY_LANGUAGES, LANGUAGE_NORMALISE
        for lang in GENERATE_ONLY_LANGUAGES:
            normalised = LANGUAGE_NORMALISE.get(lang, lang)
            assert (
                lang in SUPPORTED_LANGUAGES or normalised in SUPPORTED_LANGUAGES
            ), f"{lang} in GENERATE_ONLY_LANGUAGES but not in SUPPORTED_LANGUAGES"


# ---------------------------------------------------------------------------
# Live LLM tests (opt-in because local models can be CPU/GPU intensive)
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
