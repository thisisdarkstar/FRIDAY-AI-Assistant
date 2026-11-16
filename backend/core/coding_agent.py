"""
Coding Agent for FRIDAY.

Single mode: build — generate code → execute → auto-fix (xN) → save to file.

LLM backend is controlled by CodingConfig (CODING_* env vars), completely
independent from the main FRIDAY chat LLM so you can run a small model for
intent/chat and a code-capable model here simultaneously.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Regex helpers for clean filename generation
_FILLER_PREFIX = re.compile(
    r"^(?:please\s+)?(?:write|build|create|make|code|implement|generate|develop|"
    r"give me|write me|show me)\s+(?:me\s+)?(?:a|an|the)?\s*",
    re.IGNORECASE,
)
_LANG_SCRIPT_NOISE = re.compile(
    r"^(?:python|javascript|js|typescript|ts|html|css|batch|powershell|bash|shell)"
    r"(?:\s+(?:script|program|function|module|file|app|application|tool|utility|code|class))?"
    r"\s*",
    re.IGNORECASE,
)
_CONNECTOR_NOISE = re.compile(r"^(?:that|to|for|which|in|using|with)\s+", re.IGNORECASE)

# Import language definitions from the single source of truth in code.py
from backend.tools.code import SUPPORTED_LANGUAGES as _SUPPORTED_LANGUAGES
from backend.tools.code import LANGUAGE_NORMALISE as _LANGUAGE_NORMALISE

_OUTPUT_TRUNCATE_LIMIT = 3000


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------

@dataclass
class BuildResult:
    success: bool
    code: str = ""
    output: str = ""
    file_path: str = ""
    attempts: int = 0
    error: str = ""
    language: str = "python"


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------

_GENERATE_SYSTEM = """You are an expert software engineer writing production-quality code.

OUTPUT FORMAT
- Output the raw source code and nothing else.
- No markdown fences (no ```), no explanations, no preamble, no sign-off.
- First line of output must be valid code (an import, shebang, or statement).

CODE QUALITY
- Every function and class must be fully implemented with real working logic.
- NEVER leave a stub: no `pass`, no `raise NotImplementedError`, no `# TODO`, no `...`.
- No placeholder comments like "# add logic here" or "# implement this".
- Include all necessary imports at the top.
- Use clear, descriptive variable and function names.
- Keep the code self-contained and runnable as-is.

CORRECTNESS
- Handle common edge cases (empty input, zero, None, file not found, etc.).
- For Python: use f-strings, list comprehensions, and the standard library where appropriate.
- For scripts that produce output: print meaningful results, not just return values.
- If the task involves a loop or sequence, make sure it terminates correctly."""

_FIX_SYSTEM = """You are an expert debugger. Your only job is to return corrected, working code.

OUTPUT FORMAT
- Output the corrected source code and nothing else.
- No markdown fences, no explanation, no preamble.
- First line must be valid code.

DEBUGGING APPROACH
- Read the error message carefully — fix the exact root cause, not just the symptom.
- Common issues to check: missing imports, wrong variable names, off-by-one errors,
  incorrect indentation, type mismatches, undefined variables, syntax errors.
- Do NOT rewrite the whole program unless the structure itself is wrong.
- Preserve all working logic from the original — only change what caused the failure.
- After fixing, mentally trace through the code to confirm it would run correctly."""


def _generate_prompt(query: str, language: str) -> str:
    return (
        f"Task: {query}\n\n"
        f"Language: {language}\n\n"
        f"Write the complete, fully working {language} implementation. "
        f"Raw code only — no markdown, no explanation."
    )


def _fix_prompt(
    code: str,
    error: str,
    attempt: int,
    language: str,
    history: Optional[List[Tuple[str, str]]] = None,
) -> str:
    parts = [f"Fix attempt {attempt}.\n\nLanguage: {language}\n"]
    if history:
        parts.append("--- PREVIOUS FAILED ATTEMPTS ---")
        for i, (_, prev_err) in enumerate(history, 1):
            parts.append(f"Attempt {i} error: {prev_err}")
        parts.append("")
    parts += [
        f"--- CURRENT CODE ---\n{code}\n",
        f"--- ERROR ---\n{error}\n",
        f"Return the corrected {language} code only. Raw code, no markdown.",
    ]
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# CodingAgent
# ---------------------------------------------------------------------------

class CodingAgent:
    """Coding agent — generates, executes, auto-fixes, and saves code."""

    def __init__(self, config=None) -> None:
        if config is None:
            from backend.config.coding_config import get_coding_config
            config = get_coding_config()
        self._cfg = config
        self._client = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def build(self, query: str) -> BuildResult:
        """Generate code, execute it, auto-fix on errors, save to file."""
        logger.info("CodingAgent.build: %r", query)
        language = self._detect_language(query)

        # Step 1: generate code
        try:
            code = self._llm_call(
                system=_GENERATE_SYSTEM,
                user=_generate_prompt(query, language),
                model=self._cfg.model,
                temperature=self._cfg.temperature,
                max_tokens=self._cfg.max_tokens,
            )
            code = self._strip_markdown_fences(code)
        except Exception as exc:
            logger.error("Code generation failed: %s", exc)
            return BuildResult(success=False, error=str(exc), language=language)

        if not code.strip():
            return BuildResult(success=False, error="LLM returned empty code.", language=language)

        # Step 2: execute + auto-fix loop
        exec_result: Dict[str, Any] = {"success": False, "error": "not run", "output": ""}
        attempts = 0
        fix_history: List[Tuple[str, str]] = []

        for attempt in range(1, self._cfg.max_fix_attempts + 1):
            attempts = attempt

            syntax_err = self._syntax_check(code, language)
            if syntax_err:
                exec_result = {"success": False, "error": syntax_err, "output": ""}
            else:
                exec_result = self._execute(code, language)
                exec_result["output"] = self._truncate(exec_result.get("output") or "")
                exec_result["error"] = self._truncate(exec_result.get("error") or "")

            if exec_result.get("success"):
                break

            error_msg = exec_result.get("error") or exec_result.get("output") or "unknown error"
            logger.info("Attempt %d/%d failed: %s", attempt, self._cfg.max_fix_attempts, error_msg[:120])

            if attempt < self._cfg.max_fix_attempts:
                try:
                    fixed = self._llm_call(
                        system=_FIX_SYSTEM,
                        user=_fix_prompt(code, error_msg, attempt, language, fix_history),
                        model=self._cfg.model,
                        temperature=0.1,
                        max_tokens=self._cfg.max_tokens,
                    )
                    fix_history.append((code, error_msg))
                    code = self._strip_markdown_fences(fixed)
                except Exception as exc:
                    logger.error("Fix LLM call failed: %s", exc)
                    break

        if not exec_result.get("success"):
            return BuildResult(
                success=False,
                code=code,
                error=exec_result.get("error") or "Execution failed",
                attempts=attempts,
                language=language,
            )

        # Step 3: save to file
        file_path = self._save_code(code, query, language)

        return BuildResult(
            success=True,
            code=code,
            output=exec_result.get("output", ""),
            file_path=file_path,
            attempts=attempts,
            language=language,
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _llm_call(
        self,
        system: str,
        user: str,
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        client = self._get_client()
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return (response.choices[0].message.content or "").strip()

    def _get_client(self):
        if self._client is None:
            from openai import OpenAI
            self._client = OpenAI(**self._cfg.get_openai_client_config())
        return self._client

    def _execute(self, code: str, language: str) -> Dict[str, Any]:
        try:
            from backend.tools.code import execute_code
            return execute_code(code, language, timeout=int(self._cfg.timeout))
        except Exception as exc:
            return {"success": False, "error": str(exc), "output": ""}

    @staticmethod
    def _syntax_check(code: str, language: str) -> Optional[str]:
        if language == "python":
            import ast
            try:
                ast.parse(code)
            except SyntaxError as e:
                return f"SyntaxError on line {e.lineno}: {e.msg}"
        return None

    @staticmethod
    def _truncate(text: str, limit: int = _OUTPUT_TRUNCATE_LIMIT) -> str:
        if len(text) > limit:
            return text[:limit] + "\n... (truncated)"
        return text

    def _save_code(self, code: str, query: str, language: str) -> str:
        try:
            from backend.tools.code import create_code_file
            filename = self._make_filename(query, language)
            result = create_code_file(filename, content=code)
            return result.get("path", filename)
        except Exception as exc:
            logger.warning("Could not save code file: %s", exc)
            return ""

    @staticmethod
    def _make_slug(query: str) -> str:
        name = query.strip()
        name = _FILLER_PREFIX.sub("", name)
        name = _LANG_SCRIPT_NOISE.sub("", name)
        name = _CONNECTOR_NOISE.sub("", name)
        return re.sub(r"[^a-z0-9]+", "_", name.lower())[:35].strip("_") or "generated"

    @staticmethod
    def _make_filename(query: str, language: str) -> str:
        slug = CodingAgent._make_slug(query)
        return f"{slug}.{CodingAgent._lang_ext(language)}"

    @staticmethod
    def _strip_markdown_fences(text: str) -> str:
        text = re.sub(r"^```[a-zA-Z]*\n?", "", text.strip())
        text = re.sub(r"\n?```$", "", text.strip())
        return text.strip()

    @staticmethod
    def _detect_language(query: str) -> str:
        q = query.lower()
        for lang in _SUPPORTED_LANGUAGES:
            if re.search(rf"\b{lang}\b", q):
                return _LANGUAGE_NORMALISE.get(lang, lang)
        return "python"

    @staticmethod
    def _lang_ext(language: str) -> str:
        return {
            "python": "py", "javascript": "js", "typescript": "ts",
            "html": "html", "css": "css", "batch": "bat",
            "powershell": "ps1", "bash": "sh",
        }.get(language, "py")


# ---------------------------------------------------------------------------
# Module-level singleton factory
# ---------------------------------------------------------------------------

_agent: Optional[CodingAgent] = None


def get_coding_agent() -> CodingAgent:
    global _agent
    if _agent is None:
        from backend.config.coding_config import get_coding_config
        _agent = CodingAgent(get_coding_config())
    return _agent
