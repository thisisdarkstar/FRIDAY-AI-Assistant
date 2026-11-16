"""
Comprehensive tests for CodingAgent, CodingConfig, and Code execution tools.
"""

from __future__ import annotations

import os
import tempfile
from unittest.mock import MagicMock, patch
import pytest

from backend.config.coding_config import CodingConfig, get_coding_config, _GEMINI_ENDPOINT
from backend.core.coding_agent import CodingAgent, get_coding_agent, BuildResult
from backend.tools.code import execute_code, create_code_file, run_coding_task, SUPPORTED_LANGUAGES, LANGUAGE_NORMALISE


# ---------------------------------------------------------------------------
# CodingConfig tests
# ---------------------------------------------------------------------------

class TestCodingConfig:
    def test_loads_without_error(self):
        cfg = CodingConfig()
        assert cfg.provider in ("local", "openai", "gemini", "openai_compatible", "ollama", "groq", "openrouter")

    def test_model_never_empty(self):
        cfg = CodingConfig()
        assert cfg.model, "model should not be empty"

    def test_local_endpoint_default(self):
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
            else:
                os.environ.pop("CODING_PROVIDER", None)
            if old_e is not None:
                os.environ["CODING_ENDPOINT"] = old_e

    def test_gemini_gets_google_endpoint(self):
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
            else:
                os.environ.pop("CODING_PROVIDER", None)
            if old_e is not None:
                os.environ["CODING_ENDPOINT"] = old_e

    def test_openai_client_config_has_required_keys(self):
        cfg = CodingConfig()
        oc = cfg.get_openai_client_config()
        assert "api_key" in oc
        assert "timeout" in oc

    def test_smolagents_config_has_model_id(self):
        cfg = CodingConfig()
        sm = cfg.get_smolagents_model_config()
        assert "model_id" in sm
        assert sm["model_id"]

    def test_smolagents_model_id_has_prefix(self):
        cfg = CodingConfig()
        sm = cfg.get_smolagents_model_config()
        assert "/" in sm["model_id"], f"expected prefix in model_id, got {sm['model_id']!r}"

    def test_temperature_is_float(self):
        cfg = CodingConfig()
        assert isinstance(cfg.temperature, float)
        assert 0.0 <= cfg.temperature <= 1.0

    def test_max_tokens_is_int(self):
        cfg = CodingConfig()
        assert isinstance(cfg.max_tokens, int)
        assert cfg.max_tokens >= 512


# ---------------------------------------------------------------------------
# CodingAgent unit tests
# ---------------------------------------------------------------------------

class TestCodingAgentUnit:
    @pytest.fixture
    def agent(self):
        return CodingAgent(CodingConfig())

    @pytest.mark.parametrize("query,expected", [
        ("write a python script", "python"),
        ("create a javascript function", "javascript"),
        ("build a js module", "javascript"),
        ("make an html page", "html"),
        ("write a css stylesheet", "css"),
        ("create a powershell script", "powershell"),
        ("write a batch file", "batch"),
        ("make a program in typescript", "typescript"),
        ("write a bash script to backup logs", "bash"),
        ("build something cool", "python"),  # default fallback
    ])
    def test_detect_language(self, agent, query, expected):
        assert CodingAgent._detect_language(query) == expected

    @pytest.mark.parametrize("raw,expected", [
        ("```python\nprint('hi')\n```", "print('hi')"),
        ("```\ncode here\n```", "code here"),
        ("no fences here", "no fences here"),
        ("```javascript\nconsole.log(1)\n```", "console.log(1)"),
    ])
    def test_strip_markdown_fences(self, agent, raw, expected):
        assert CodingAgent._strip_markdown_fences(raw) == expected

    @pytest.mark.parametrize("lang,ext", [
        ("python", "py"),
        ("javascript", "js"),
        ("typescript", "ts"),
        ("html", "html"),
        ("css", "css"),
        ("batch", "bat"),
        ("powershell", "ps1"),
        ("bash", "sh"),
        ("unknown", "py"),
    ])
    def test_lang_ext(self, agent, lang, ext):
        assert CodingAgent._lang_ext(lang) == ext

    def test_syntax_check_valid_and_invalid(self, agent):
        assert CodingAgent._syntax_check("x = 1 + 2\nprint(x)", "python") is None
        syntax_err = CodingAgent._syntax_check("def bad(:", "python")
        assert syntax_err is not None
        assert "SyntaxError" in syntax_err

    def test_make_slug_and_filename(self, agent):
        slug = CodingAgent._make_slug("Please write a python script to sort an array")
        assert "sort_an_array" in slug or "sort" in slug
        filename = CodingAgent._make_filename("write a javascript calculator", "javascript")
        assert filename.endswith(".js")


# ---------------------------------------------------------------------------
# CodingAgent Build Loop & Self-Healing Tests
# ---------------------------------------------------------------------------

class TestCodingAgentBuildMocked:
    def test_build_success_first_attempt(self, tmp_path):
        cfg = CodingConfig()
        agent = CodingAgent(cfg)

        valid_code = "print('Hello from autonomous coding!')"

        with patch.object(agent, "_llm_call", return_value=f"```python\n{valid_code}\n```"):
            with patch("backend.tools.code.create_code_file", return_value={"success": True, "path": str(tmp_path / "hello.py")}):
                result = agent.build("write a python script to say hello")

                assert result.success is True
                assert result.attempts == 1
                assert "Hello from autonomous coding!" in result.output
                assert result.file_path == str(tmp_path / "hello.py")

    def test_build_self_heals_syntax_error(self, tmp_path):
        cfg = CodingConfig()
        agent = CodingAgent(cfg)

        bad_syntax = "def broken(\n  print('bad')"
        fixed_syntax = "def fixed():\n    print('Recovered!')\nfixed()"

        call_count = 0
        def mock_llm(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return bad_syntax
            return fixed_syntax

        with patch.object(agent, "_llm_call", side_effect=mock_llm):
            with patch("backend.tools.code.create_code_file", return_value={"success": True, "path": str(tmp_path / "fixed.py")}):
                result = agent.build("write a python function")

                assert result.success is True
                assert result.attempts == 2
                assert "Recovered!" in result.output

    def test_build_self_heals_runtime_error(self, tmp_path):
        cfg = CodingConfig()
        agent = CodingAgent(cfg)

        runtime_error_code = "raise ValueError('Simulated crash')"
        fixed_code = "print('Crash resolved successfully')"

        call_count = 0
        def mock_llm(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return runtime_error_code
            return fixed_code

        with patch.object(agent, "_llm_call", side_effect=mock_llm):
            with patch("backend.tools.code.create_code_file", return_value={"success": True, "path": str(tmp_path / "resolved.py")}):
                result = agent.build("write a crash-free script")

                assert result.success is True
                assert result.attempts == 2
                assert "Crash resolved successfully" in result.output

    def test_build_fails_after_max_attempts(self):
        cfg = CodingConfig()
        agent = CodingAgent(cfg)

        with patch.object(agent, "_llm_call", return_value="raise RuntimeError('Unfixable')"):
            result = agent.build("impossible task")

            assert result.success is False
            assert result.attempts == cfg.max_fix_attempts
            assert "Unfixable" in result.error or "Execution failed" in result.error


# ---------------------------------------------------------------------------
# Code Tools Tests
# ---------------------------------------------------------------------------

class TestCodeTools:
    def test_execute_code_python(self):
        code = "import sys\nprint('Python OK', 2 + 2)"
        res = execute_code(code, language="python")
        assert res["success"] is True
        assert "Python OK 4" in res["output"]

    def test_create_code_file_collision_protection(self, tmp_path):
        f1 = create_code_file("demo.py", content="# version 1", save_dir=str(tmp_path))
        assert f1["success"] is True
        assert os.path.exists(f1["path"])

        f2 = create_code_file("demo.py", content="# version 2", save_dir=str(tmp_path))
        assert f2["success"] is True
        assert os.path.exists(f2["path"])
        assert "demo_2.py" in f2["path"]

    def test_run_coding_task_tool(self):
        mock_result = BuildResult(
            success=True,
            code="print(123)",
            output="123",
            file_path="/tmp/test.py",
            attempts=1,
            language="python"
        )
        with patch("backend.core.coding_agent.CodingAgent.build", return_value=mock_result):
            res = run_coding_task("write a script")
            assert res["success"] is True
            assert res["language"] == "python"
            assert res["file_path"] == "/tmp/test.py"
