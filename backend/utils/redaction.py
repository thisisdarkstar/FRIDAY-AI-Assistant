"""Small log redaction helpers for command and transcript text."""

from __future__ import annotations

import re
from typing import Any


_SECRET_VALUE_RE = re.compile(
    r"(?i)\b("
    r"sk-[A-Za-z0-9_\-]{8,}|"
    r"AIza[0-9A-Za-z_\-]{12,}|"
    r"xox[baprs]-[0-9A-Za-z\-]{10,}|"
    r"gh[pousr]_[A-Za-z0-9_]{10,}|"
    r"[A-Za-z0-9_\-]{24,}\.[A-Za-z0-9_\-]{6,}\.[A-Za-z0-9_\-]{20,}"
    r")\b"
)
_SENSITIVE_WORD_RE = re.compile(
    r"(?i)\b(password|passcode|api\s*key|access\s*token|auth\s*token|secret|otp|pin)\b"
)


def redact_text(value: Any, *, max_chars: int | None = None) -> str:
    text = "" if value is None else str(value)
    if _SENSITIVE_WORD_RE.search(text):
        text = "[REDACTED sensitive text]"
    else:
        text = _SECRET_VALUE_RE.sub("[REDACTED secret]", text)

    if max_chars is not None and len(text) > max_chars:
        return text[: max(0, max_chars - 3)].rstrip() + "..."
    return text


def redact_mapping(mapping: dict[str, Any], *, max_value_chars: int = 300) -> dict[str, str]:
    return {
        str(key)[:60]: redact_text(value, max_chars=max_value_chars)
        for key, value in mapping.items()
    }
