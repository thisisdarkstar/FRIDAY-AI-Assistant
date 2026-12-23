"""
FRIDAY PII & Secret Redactor
Masks API keys, bearer tokens, private keys, card numbers, and explicit OTP/PINs
before prompts are forwarded to external cloud reasoning models.
"""

import re
from typing import Tuple

_REDACTION_PATTERNS = [
    # Private key blocks
    (re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----"), "[REDACTED_PRIVATE_KEY]"),
    # Common provider API keys & tokens
    (re.compile(r"\b(?:sk-[A-Za-z0-9_\-]{16,}|gsk_[A-Za-z0-9_\-]{16,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xox[baprs]-[A-Za-z0-9\-]{10,}|AIza[0-9A-Za-z\-_]{20,}|AKIA[0-9A-Z]{16})\b"), "[REDACTED_API_KEY]"),
    # Bearer / Authorization tokens
    (re.compile(r"(?i)\b(bearer\s+)[A-Za-z0-9\-._~+/]+=*"), r"\1[REDACTED_TOKEN]"),
    # Explicit OTP / PIN mentions
    (re.compile(r"(?i)\b((?:otp|verification\s+code|pin(?:\s+code)?)\s*(?:is|:|=)?\s*)\d{4,8}\b"), r"\1[REDACTED_CODE]"),
    # Credit/debit card-like 13-19 digit groups
    (re.compile(r"\b(?:\d[ -]?){13,18}\d\b"), "[REDACTED_CARD]"),
]


def redact_sensitive_data(text: str) -> Tuple[str, int]:
    """Return (redacted_text, redaction_count) for safe cloud model forwarding."""
    if not text:
        return text, 0
    total = 0
    out = text
    for pat, repl in _REDACTION_PATTERNS:
        out, n = pat.subn(repl, out)
        total += n
    return out, total


def summarize_typed_text(text: str, is_password: bool = False) -> str:
    """
    Format typed text safely for logs, task history, and refinement datasets.
    Inspired by Freefall's SECURITY.md: never log raw passwords or secret values.
    """
    raw = "" if text is None else str(text)
    if is_password:
        return f"[typed {len(raw)} chars: password]"
    redacted, count = redact_sensitive_data(raw)
    if count > 0:
        return f"[typed {len(raw)} chars: redacted ({count} match(es))]"
    if len(redacted) > 80:
        return f"{redacted[:80]}... ({len(raw)} chars)"
    return redacted
