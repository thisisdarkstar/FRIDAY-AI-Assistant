"""Code-generation workflow helpers for FRIDAY."""

from __future__ import annotations

import logging
import re
from typing import Any

logger = logging.getLogger(__name__)


def code_request_prefers_paste(query: str) -> bool:
    """Return whether a code request explicitly targets the active cursor."""
    q = (query or "").lower()
    return bool(
        re.search(
            r"\b(?:here|at\s+(?:the\s+)?cursor|where\s+(?:the\s+)?cursor\s+is)\b|"
            r"\b(?:type|paste|insert|put|write)\s+"
            r"(?:(?:it|that|this|the\s+(?:code|script|function|program))\s+)?"
            r"(?:here|at\s+(?:the\s+)?cursor|in\s+(?:this|the|current)\s+editor|"
            r"into\s+(?:this|the|current)\s+editor)\b|"
            r"\b(?:in|into|on)\s+(?:this|the|current)\s+"
            r"(?:window|field|box|document|page|app|application|editor|notepad|word|gmail|email)\b",
            q,
        )
    )


def code_request_prefers_file(query: str) -> bool:
    """Return whether a code request explicitly asks for a saved file."""
    q = (query or "").lower()
    extension = r"\.(?:py|js|ts|jsx|tsx|java|cpp|c|cs|html|css|ps1|bat|cmd|sh|sql)\b"
    return bool(
        re.search(
            r"\b(?:save|saved|saving)\b|"
            r"\b(?:write|create|make|generate|build|put|store)\s+"
            r"(?:it\s+|the\s+code\s+)?(?:to|into|in|as)\s+"
            r"(?:a\s+|an\s+|the\s+)?(?:new\s+)?(?:script\s+|code\s+)?file\b|"
            r"\b(?:create|make|write|generate|build)\s+"
            r"(?:a\s+|an\s+|the\s+)?(?:new\s+)?"
            r"(?:(?:python|javascript|js|typescript|ts|java|c\+\+|c#|html|css|powershell|batch|bash|shell|sql)\s+)?"
            r"(?:script\s+|code\s+)?file\b|"
            r"\b(?:script|code|program|module|class|function)\s+file\b|"
            r"\b(?:to|into|in|as|called|named)\s+[\w.-]+"
            + extension,
            q,
        )
    )


def clean_code_paste_prompt(query: str) -> str:
    """Remove trailing paste/type destination phrases from a code prompt."""
    return re.sub(
        r"\s+(?:(?:and|then)\s+)*(?:type|paste|insert|put|write)\s+"
        r"(?:(?:it|that|this|the\s+(?:code|script|function|program))\s+)?"
        r"(?:here|in\s+(?:this|the)\s+\w+|into\s+(?:this|the)\s+\w+|on\s+(?:this|the)\s+\w+)\s*$",
        "",
        query,
        flags=re.IGNORECASE,
    ).strip()


def code_preview(code: str, language: str) -> str:
    """Return a short Markdown code preview."""
    lines = (code or "").splitlines()
    preview = "\n".join(lines[:12])
    if len(lines) > 12:
        preview += f"\n... ({len(lines) - 12} more lines)"
    return f"```{language}\n{preview}\n```" if preview else ""


def handle_code(agent: Any, query: str) -> str:
    """Handle code generation using the hybrid CodingAgent."""
    try:
        from backend.core.coding_agent import get_coding_agent

        coding_agent = get_coding_agent()

        if query.lower().startswith("paste "):
            return agent._handle_code_paste(query[len("paste "):].strip(), coding_agent)

        mode = coding_agent.detect_mode(query)

        if mode == "plan":
            result = coding_agent.plan(query)
            if result.success:
                footer = (
                    f"\n\n---\n*Plan saved to `{result.plan_file_path}`*"
                    if result.plan_file_path
                    else ""
                )
                return result.markdown + footer
            return f"Could not generate plan: {result.error}"

        if code_request_prefers_file(query):
            return agent._handle_code_file(query, coding_agent)

        if code_request_prefers_paste(query):
            return agent._handle_code_paste(query, coding_agent)

        return agent._code_destination_prompt(query)
    except Exception:
        logger.exception("_handle_code error")
        return agent._handle_chat(query)


def handle_code_file(agent: Any, query: str, coding_agent: Any = None) -> str:
    """Generate code and save it to a file without executing it."""
    try:
        if coding_agent is None:
            from backend.core.coding_agent import get_coding_agent

            coding_agent = get_coding_agent()

        if hasattr(coding_agent, "save_generated_code"):
            result = coding_agent.save_generated_code(query)
        else:
            result = coding_agent.generate_code(query)
            if result.success:
                result.file_path = coding_agent._save_code(result.code, query, result.language)

        if not result.success:
            return f"Could not create the code file: {result.error or 'unknown error'}"
        if not result.file_path:
            return "Generated the code, but could not save it to a file."

        preview = code_preview(result.code, result.language)
        response = f"Done - saved to `{result.file_path}`."
        agent.assistant_state.record_artifact(
            "code",
            {"path": result.file_path, "language": result.language, "query": query},
            label=result.file_path,
        )
        return f"{response}\n\n{preview}" if preview else response
    except Exception:
        logger.exception("_handle_code_file error")
        return "Could not create the code file."


def handle_code_paste(agent: Any, query: str, coding_agent: Any = None) -> str:
    """Generate code and paste it at the cursor without executing or saving."""
    try:
        from backend.tools.automation import type_via_clipboard

        if coding_agent is None:
            from backend.core.coding_agent import get_coding_agent

            coding_agent = get_coding_agent()

        prompt = clean_code_paste_prompt(query)
        if not prompt:
            return "What code would you like me to write here?"

        result = coding_agent.generate_code(prompt)
        if not result.success:
            return f"Could not generate paste-ready code: {result.error or 'unknown error'}"
        code = (result.code or "").strip()
        if not code:
            return "Could not generate paste-ready code \u2014 the coding model returned an empty response."

        paste_result = type_via_clipboard(code)
        if paste_result.get("success"):
            restored = " Clipboard restored." if paste_result.get("clipboard_restored") else ""
            return f"Generated and pasted {result.language} code ({len(code)} chars).{restored}"
        return f"Generated code but paste failed: {paste_result.get('error')}"
    except Exception:
        logger.exception("_handle_code_paste error")
        return "Could not generate and paste code."

