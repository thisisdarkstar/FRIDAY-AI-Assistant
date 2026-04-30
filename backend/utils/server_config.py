"""Shared server settings for FRIDAY local web surfaces."""

from __future__ import annotations

import os
import secrets


DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 5173


def _env_flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def get_server_host(default: str = DEFAULT_HOST) -> str:
    return (os.getenv("FRIDAY_HOST") or os.getenv("FRIDAY_BIND_HOST") or default).strip()


def get_server_port(default: int = DEFAULT_PORT) -> int:
    raw = (os.getenv("FRIDAY_PORT") or "").strip()
    if not raw:
        return default
    try:
        port = int(raw)
    except ValueError:
        return default
    return port if 1 <= port <= 65535 else default


def get_public_host(host: str | None = None) -> str:
    selected = (host or get_server_host()).strip()
    if selected in {"0.0.0.0", "::", ""}:
        return "127.0.0.1"
    return selected


def get_public_base_url(host: str | None = None, port: int | None = None) -> str:
    selected_port = port if port is not None else get_server_port()
    return f"http://{get_public_host(host)}:{selected_port}"


def get_cors_origins(port: int | None = None) -> list[str] | str:
    raw = (os.getenv("FRIDAY_CORS_ORIGINS") or "").strip()
    if raw:
        if raw == "*":
            return "*"
        return [origin.strip() for origin in raw.split(",") if origin.strip()]

    selected_port = port if port is not None else get_server_port()
    return [
        f"http://127.0.0.1:{selected_port}",
        f"http://localhost:{selected_port}",
    ]


def get_flask_secret_key() -> str:
    return os.getenv("FRIDAY_SECRET_KEY") or secrets.token_urlsafe(32)


def get_flask_debug() -> bool:
    return _env_flag("FRIDAY_DEBUG", default=False)
