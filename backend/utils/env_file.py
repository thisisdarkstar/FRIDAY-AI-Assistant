"""Small .env reader/updater that preserves comments and unrelated values."""

from __future__ import annotations

from pathlib import Path
import re
from typing import Mapping

_ENV_LINE_RE = re.compile(r"^(?P<prefix>\s*(?:export\s+)?(?P<key>[A-Za-z_][A-Za-z0-9_]*)\s*=\s*)(?P<value>.*?)(?P<newline>\r?\n)?$")


def _strip_inline_comment(value: str) -> str:
    quote: str | None = None
    for i, char in enumerate(value):
        if char in {"'", '"'} and (i == 0 or value[i - 1] != "\\"):
            quote = None if quote == char else char
        if char == "#" and quote is None:
            return value[:i].rstrip()
    return value.strip()


def parse_env_value(raw: str) -> str:
    value = _strip_inline_comment(raw or "")
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def read_env_values(path: str | Path) -> dict[str, str]:
    env_path = Path(path)
    if not env_path.exists():
        return {}

    values: dict[str, str] = {}
    for line in env_path.read_text(encoding="utf-8").splitlines():
        match = _ENV_LINE_RE.match(line)
        if match:
            values[match.group("key")] = parse_env_value(match.group("value"))
    return values


def format_env_value(value: object) -> str:
    text = str(value if value is not None else "")
    if not text:
        return ""
    if any(char.isspace() for char in text) or "#" in text or text[0] in {"'", '"'}:
        return "'" + text.replace("'", "\\'") + "'"
    return text


def update_env_values(
    path: str | Path,
    updates: Mapping[str, object],
    *,
    remove_keys: set[str] | None = None,
) -> None:
    """Update known .env keys while preserving comments, order, and unknown keys."""
    env_path = Path(path)
    remove_keys = set(remove_keys or set())
    remaining = dict(updates)
    lines = env_path.read_text(encoding="utf-8").splitlines(keepends=True) if env_path.exists() else []
    output: list[str] = []

    for line in lines:
        match = _ENV_LINE_RE.match(line)
        if not match:
            output.append(line)
            continue

        key = match.group("key")
        newline = match.group("newline") or ("\n" if line.endswith("\n") else "")
        if key in remove_keys:
            remaining.pop(key, None)
            continue
        if key in remaining:
            output.append(f"{match.group('prefix')}{format_env_value(remaining.pop(key))}{newline}")
        else:
            output.append(line)

    if remaining:
        if output and not output[-1].endswith(("\n", "\r\n")):
            output[-1] = output[-1] + "\n"
        for key, value in remaining.items():
            if key not in remove_keys:
                output.append(f"{key}={format_env_value(value)}\n")

    env_path.parent.mkdir(parents=True, exist_ok=True)
    env_path.write_text("".join(output), encoding="utf-8")


def mask_secret(value: str) -> str:
    secret = str(value or "")
    if not secret:
        return ""
    if len(secret) <= 8:
        return "****"
    return f"{secret[:4]}...{secret[-4:]}"
