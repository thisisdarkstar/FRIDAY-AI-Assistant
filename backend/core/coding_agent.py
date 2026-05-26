"""
Hybrid Coding Agent for FRIDAY.

Two modes:
  plan  - Single LLM call → structured markdown plan, no code execution.
  build - Plan → generate code → execute → auto-fix (xN) → save to file.

LLM backend is controlled by CodingConfig (CODING_* env vars), completely
independent from the main FRIDAY chat LLM so you can run a small model for
intent/chat and a code-capable model here simultaneously.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Literal

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Keywords that select plan vs build mode
# ---------------------------------------------------------------------------

_PLAN_KEYWORDS = frozenset([
    "plan", "outline", "how would you", "structure for", "breakdown",
    "what's the approach", "what is the approach", "design", "architect",
    "steps to", "steps for", "how to build", "how to create",
])

# Regex helpers for clean filename generation
_FILLER_PREFIX = re.compile(
    r"^(?:please\s+)?(?:write|build|create|make|code|implement|generate|develop|plan|outline|design|"
    r"give me|write me|show me)\s+(?:me\s+)?(?:a|an|the)?\s*",
    re.IGNORECASE,
)
_LANG_SCRIPT_NOISE = re.compile(
    r"^(?:python|javascript|js|typescript|ts|html|css|batch|powershell|bash|shell|"
    r"java|c\+\+|cpp|c#|csharp|go(?:lang)?|rust|ruby|rb|php|perl|assembly|asm|"
    r"swift|kotlin|r(?=\s|$)|c(?=\s|$))"
    r"(?:\s+(?:script|program|function|module|file|app|application|tool|utility|code|class))?"
    r"\s*",
    re.IGNORECASE,
)
_CONNECTOR_NOISE = re.compile(r"^(?:that|to|for|which|in|using|with)\s+", re.IGNORECASE)

# Import language definitions from the single source of truth in code.py
from backend.tools.code import SUPPORTED_LANGUAGES as _SUPPORTED_LANGUAGES
from backend.tools.code import LANGUAGE_NORMALISE as _LANGUAGE_NORMALISE
from backend.tools.code import GENERATE_ONLY_LANGUAGES as _GENERATE_ONLY_LANGUAGES

_OUTPUT_TRUNCATE_LIMIT = 3000


# ---------------------------------------------------------------------------
# Result dataclasses
# ---------------------------------------------------------------------------

@dataclass
class PlanResult:
    markdown: str
    language: str = "python"
    steps: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    success: bool = True
    error: str = ""
    plan_file_path: str = ""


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

_PLAN_SYSTEM = """You are a senior software architect. Given a coding task, return a clear
implementation plan in markdown.

Decide first: is this a SINGLE-FILE SCRIPT or a MULTI-FILE PROJECT?

For a SINGLE-FILE SCRIPT, use this structure exactly:

## Plan: <descriptive title>

**Type:** Single script
**File:** <filename.ext>
**Language:** <language>
**Dependencies:** <comma-separated list or "none">

### Steps
1. <step>
2. <step>
...

**Estimated complexity:** Low | Medium | High

---

For a MULTI-FILE PROJECT, use this structure exactly:

## Plan: <descriptive title>

**Type:** Project
**Language:** <language>
**Dependencies:** <comma-separated list or "none">

### Project Structure
```
<project_root>/
├── <file or folder>
│   ├── <file>
│   └── <file>
└── <file>
```

### Steps
1. <step referencing specific files>
2. <step>
...

**Estimated complexity:** Low | Medium | High

---

Be specific and actionable. Do NOT write actual code - only the plan."""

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
- Follow the plan step by step - implement every step listed.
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
- Read the error message carefully - fix the exact root cause, not just the symptom.
- Common issues to check: missing imports, wrong variable names, off-by-one errors,
  incorrect indentation, type mismatches, undefined variables, syntax errors.
- Do NOT rewrite the whole program unless the structure itself is wrong.
- Preserve all working logic from the original - only change what caused the failure.
- After fixing, mentally trace through the code to confirm it would run correctly."""


def _plan_prompt(query: str) -> str:
    return f"Task: {query}"


def _generate_prompt(query: str, plan: str, language: str) -> str:
    return (
        f"Task: {query}\n\n"
        f"Language: {language}\n\n"
        f"Implementation plan:\n{plan}\n\n"
        f"Write the complete, fully working {language} implementation now. "
        f"Raw code only - no markdown, no explanation."
    )


def _fix_prompt(
    code: str,
    error: str,
    attempt: int,
    language: str,
    history: list[tuple[str, str]] | None = None,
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
    """Hybrid coding agent with plan and build modes."""

    def __init__(self, config=None) -> None:
        if config is None:
            from backend.config.coding_config import get_coding_config
            config = get_coding_config()
        self._cfg = config
        self._client = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def detect_mode(self, query: str) -> Literal["plan", "build"]:
        """Detect whether query is asking for a plan or a build."""
        q = query.lower()
        if any(kw in q for kw in _PLAN_KEYWORDS):
            return "plan"
        return "build"

    def plan(self, query: str) -> PlanResult:
        """Return a structured implementation plan - no code, no execution."""
        logger.info("CodingAgent.plan: %r", query)
        try:
            response = self._llm_call(
                system=_PLAN_SYSTEM,
                user=_plan_prompt(query),
                model=self._cfg.plan_model,
                temperature=0.3,
                max_tokens=1024,
            )
            language = self._detect_language(query)
            steps = self._parse_steps(response)
            deps = self._parse_dependencies(response)
            plan_file = self._save_plan(response, query)
            return PlanResult(
                markdown=response,
                language=language,
                steps=steps,
                dependencies=deps,
                plan_file_path=plan_file,
            )
        except Exception as exc:
            logger.error("CodingAgent.plan failed: %s", exc)
            return PlanResult(
                markdown=f"Could not generate plan: {exc}",
                success=False,
                error=str(exc),
            )

    def build(self, query: str) -> BuildResult:
        """Generate code, execute it, auto-fix on errors, save to file."""
        logger.info("CodingAgent.build: %r", query)
        language = self._detect_language(query)

        # Step 1: quick plan for context
        try:
            plan_resp = self._llm_call(
                system=_PLAN_SYSTEM,
                user=_plan_prompt(query),
                model=self._cfg.plan_model,
                temperature=0.3,
                max_tokens=512,
            )
        except Exception:
            plan_resp = query

        # Step 2: generate code
        try:
            code = self._llm_call(
                system=_GENERATE_SYSTEM,
                user=_generate_prompt(query, plan_resp, language),
                model=self._cfg.model,
                temperature=self._cfg.temperature,
                max_tokens=self._cfg.max_tokens,
            )
            code = self._strip_markdown_fences(code)
        except Exception as exc:
            logger.error("Code generation failed: %s", exc)
            return BuildResult(success=False, error=str(exc), language=language)

        # For generate-only languages skip execution entirely - just save.
        if language in _GENERATE_ONLY_LANGUAGES:
            file_path = self._save_code(code, query, language, plan_resp)
            return BuildResult(
                success=True,
                code=code,
                output=f"(generate-only - {language} code saved to {file_path})",
                file_path=file_path,
                attempts=1,
                language=language,
            )

        # Step 3: execute + auto-fix loop
        exec_result: dict = {"success": False, "error": "not run", "output": ""}
        attempts = 0
        fix_history: list[tuple[str, str]] = []  # (code, error) per failed attempt

        for attempt in range(1, self._cfg.max_fix_attempts + 1):
            attempts = attempt

            # Fast syntax pre-check (Python only) - avoids subprocess for obvious errors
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

        # Step 4: save to file (use plan title for a clean filename)
        file_path = self._save_code(code, query, language, plan_resp)

        return BuildResult(
            success=True,
            code=code,
            output=exec_result.get("output", ""),
            file_path=file_path,
            attempts=attempts,
            language=language,
        )

    def generate_code(self, query: str) -> BuildResult:
        """Generate code for pasting only; do not execute or save anything."""
        logger.info("CodingAgent.generate_code: %r", query)
        language = self._detect_language(query)

        try:
            plan_resp = self._llm_call(
                system=_PLAN_SYSTEM,
                user=_plan_prompt(query),
                model=self._cfg.plan_model,
                temperature=0.3,
                max_tokens=512,
            )
        except Exception:
            plan_resp = query

        try:
            code = self._llm_call(
                system=_GENERATE_SYSTEM,
                user=_generate_prompt(query, plan_resp, language),
                model=self._cfg.model,
                temperature=self._cfg.temperature,
                max_tokens=self._cfg.max_tokens,
            )
            code = self._strip_markdown_fences(code)
        except Exception as exc:
            logger.error("Code paste generation failed: %s", exc)
            return BuildResult(success=False, error=str(exc), language=language)

        # Pasting code should never execute it, but a quick Python syntax repair
        # catches common malformed generations before they reach the editor.
        syntax_err = self._syntax_check(code, language)
        if syntax_err:
            try:
                fixed = self._llm_call(
                    system=_FIX_SYSTEM,
                    user=_fix_prompt(code, syntax_err, 1, language),
                    model=self._cfg.model,
                    temperature=0.1,
                    max_tokens=self._cfg.max_tokens,
                )
                fixed = self._strip_markdown_fences(fixed)
                if not self._syntax_check(fixed, language):
                    code = fixed
                    syntax_err = None
            except Exception as exc:
                logger.warning("Code paste syntax repair failed: %s", exc)

        return BuildResult(
            success=syntax_err is None,
            code=code,
            error=syntax_err or "",
            attempts=1,
            language=language,
        )

    def save_generated_code(self, query: str) -> BuildResult:
        """Generate code and save it without executing it."""
        logger.info("CodingAgent.save_generated_code: %r", query)
        result = self.generate_code(query)
        if not result.success:
            return result

        file_path = self._save_code(result.code, query, result.language)
        result.file_path = file_path
        return result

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
        """Single LLM call using the coding config's provider."""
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

    def llm_stream(
        self,
        system: str,
        user: str,
        model: str,
        temperature: float,
        max_tokens: int,
    ):
        """Streaming variant of _llm_call. Yields content tokens."""
        client = self._get_client()
        stream = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta if chunk.choices else None
            if delta and delta.content:
                yield delta.content

    def _get_client(self):
        if self._client is None:
            from openai import OpenAI
            self._client = OpenAI(**self._cfg.get_openai_client_config())
        return self._client

    def _execute(self, code: str, language: str) -> dict:
        """Run code using the existing execute_code tool."""
        try:
            from backend.tools.code import execute_code
            return execute_code(code, language, timeout=int(self._cfg.timeout))
        except Exception as exc:
            return {"success": False, "error": str(exc), "output": ""}

    @staticmethod
    def _syntax_check(code: str, language: str) -> str | None:
        """Return an error string if Python syntax is invalid, else None."""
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

    def _save_code(self, code: str, query: str, language: str, plan_markdown: str = "") -> str:
        """Save generated code to ~/Desktop/Friday_Code/."""
        try:
            from backend.tools.code import create_code_file
            filename = self._make_filename(query, language, plan_markdown)
            result = create_code_file(filename, content=code)
            return result.get("path", filename)
        except Exception as exc:
            logger.warning("Could not save code file: %s", exc)
            return ""

    def _save_plan(self, markdown: str, query: str) -> str:
        """Save plan markdown to ~/Desktop/Friday_Code/plans/."""
        try:
            from pathlib import Path
            import os
            plans_dir = Path(os.path.expanduser("~/Desktop/Friday_Code/plans"))
            plans_dir.mkdir(parents=True, exist_ok=True)
            stem = self._make_slug(query, markdown)
            filepath = plans_dir / f"{stem}.md"
            filepath.write_text(markdown, encoding="utf-8")
            return str(filepath)
        except Exception as exc:
            logger.warning("Could not save plan file: %s", exc)
            return ""

    @staticmethod
    def _extract_plan_title(plan_markdown: str) -> str:
        """Pull the title out of '## Plan: <title>'."""
        m = re.search(r"^##\s+Plan:\s+(.+)$", plan_markdown, re.MULTILINE)
        return m.group(1).strip() if m else ""

    @staticmethod
    def _extract_plan_file(plan_markdown: str) -> str:
        """Pull the explicit filename from '**File:** <name.ext>' (single-script plans)."""
        m = re.search(r"^\*\*File:\*\*\s*(.+)$", plan_markdown, re.MULTILINE)
        if not m:
            return ""
        return m.group(1).strip().strip("`").strip()

    @staticmethod
    def _make_slug(query: str, plan_markdown: str = "") -> str:
        """Return a clean slug - from plan title if available, else from query."""
        title = CodingAgent._extract_plan_title(plan_markdown) if plan_markdown else ""
        name = title if title else query.strip()
        if not title:
            name = _FILLER_PREFIX.sub("", name)
            name = _LANG_SCRIPT_NOISE.sub("", name)
            name = _CONNECTOR_NOISE.sub("", name)
        return re.sub(r"[^a-z0-9]+", "_", name.lower())[:35].strip("_") or "generated"

    @staticmethod
    def _make_filename(query: str, language: str, plan_markdown: str = "") -> str:
        """Derive filename - uses explicit **File:** from plan if present, else plan title slug."""
        if plan_markdown:
            explicit = CodingAgent._extract_plan_file(plan_markdown)
            if explicit:
                return explicit
        slug = CodingAgent._make_slug(query, plan_markdown)
        return f"{slug}.{CodingAgent._lang_ext(language)}"

    @staticmethod
    def _strip_markdown_fences(text: str) -> str:
        """Remove ```python / ``` wrapping that LLMs often add."""
        text = text.strip()
        text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text.strip())
        if text.startswith("`") and text.endswith("`"):
            text = text.strip("`").strip()
        first_line, _, rest = text.partition("\n")
        if first_line.strip().lower() in _SUPPORTED_LANGUAGES and rest:
            text = rest
        return text.strip()

    @staticmethod
    def _detect_language(query: str) -> str:
        q = query.lower()
        # Sort longest first so "c++" and "golang" match before the shorter "c"/"go"
        # Use re.escape so special chars in language names (+ #) don't break the pattern.
        # (?<!\w)..(?!\w) acts as a word boundary that works for non-word-char endings.
        for lang in sorted(_SUPPORTED_LANGUAGES, key=len, reverse=True):
            pattern = rf"(?<!\w){re.escape(lang)}(?!\w)"
            if re.search(pattern, q):
                return _LANGUAGE_NORMALISE.get(lang, lang)
        return "python"

    @staticmethod
    def _lang_ext(language: str) -> str:
        return {
            "python": "py", "javascript": "js", "typescript": "ts",
            "html": "html", "css": "css", "batch": "bat", "powershell": "ps1",
            "java": "java", "c": "c", "cpp": "cpp", "csharp": "cs",
            "go": "go", "rust": "rs", "ruby": "rb", "php": "php",
            "perl": "pl", "r": "r", "swift": "swift", "kotlin": "kt",
            "assembly": "asm",
        }.get(language, "txt")

    @staticmethod
    def _parse_steps(markdown: str) -> list[str]:
        return re.findall(r"^\d+\.\s+(.+)$", markdown, re.MULTILINE)

    @staticmethod
    def _parse_dependencies(markdown: str) -> list[str]:
        m = re.search(r"\*\*Dependencies:\*\*\s*(.+)", markdown)
        if not m:
            return []
        raw = m.group(1).strip()
        if raw.lower() in ("none", "n/a", ""):
            return []
        return [d.strip() for d in raw.split(",") if d.strip()]


# ---------------------------------------------------------------------------
# Module-level singleton factory
# ---------------------------------------------------------------------------

_agent: CodingAgent | None = None


def get_coding_agent() -> CodingAgent:
    global _agent
    if _agent is None:
        from backend.config.coding_config import get_coding_config
        _agent = CodingAgent(get_coding_config())
    return _agent


def reset_coding_agent() -> None:
    """Discard the cached coding agent so it picks up refreshed settings."""
    global _agent
    _agent = None
