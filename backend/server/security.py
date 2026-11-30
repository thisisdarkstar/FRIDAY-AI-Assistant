"""
FRIDAY Security & Access Control Module.
Enforces localhost loopback validation, session token validation, and strict CORS policies.
"""

import logging
import os
import secrets
from typing import Any, Optional
from fastapi import HTTPException, Request, Security
from fastapi.security import APIKeyHeader

logger = logging.getLogger(__name__)

# Session token generated per runtime instance or loaded from environment
FRIDAY_SESSION_TOKEN = os.getenv("FRIDAY_SESSION_TOKEN") or secrets.token_hex(24)

# Allowed Origins strictly limited to localhost and Tauri desktop shell
ALLOWED_ORIGINS = [
    "http://127.0.0.1:9999",
    "http://localhost:9999",
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    "tauri://localhost",
    "https://tauri.localhost"
]

api_key_header = APIKeyHeader(name="X-Friday-Token", auto_error=False)


def get_session_token() -> str:
    """Return the per-runtime session token (for injection into the local HUD)."""
    return FRIDAY_SESSION_TOKEN


def is_strict_auth() -> bool:
    """
    Whether a valid session token is REQUIRED on protected endpoints.

    Strict is the DEFAULT. Previously this was opt-in (`FRIDAY_STRICT_AUTH=1`), which meant a
    token-less loopback request was accepted with only a warning — so any local process or
    malicious page could drive the OS via the loopback API. Opt out with FRIDAY_STRICT_AUTH=0
    only for debugging.
    """
    raw = os.getenv("FRIDAY_STRICT_AUTH", "").strip().lower()
    if raw in ("0", "false", "no", "off"):
        return False
    return True


def token_is_valid(token: Optional[str]) -> bool:
    """Constant-time comparison of a presented token against the runtime session token."""
    return bool(token) and secrets.compare_digest(str(token), FRIDAY_SESSION_TOKEN)


def is_local_request(request: Request) -> bool:
    """Verify that the incoming HTTP request originates from the local host loopback interface."""
    client_host = request.client.host if request.client else ""
    return client_host in ("127.0.0.1", "::1", "localhost", "testclient")


def verify_security_token(request: Request, token: Optional[str] = Security(api_key_header)) -> bool:
    """
    Validate that the request is local and carries a valid session token.

    Threat model: the backend can drive the OS/browser/filesystem. A malicious page in the
    user's browser could otherwise POST to these loopback endpoints (CSRF-style) and trigger
    actions. Requiring a per-runtime session token that only the served HUD knows blocks that.

    Modes:
      - Default (strict): loopback requests MUST carry the valid X-Friday-Token header,
        otherwise they are rejected with 401.
      - FRIDAY_STRICT_AUTH=0 (debug only): loopback requests are allowed without a token,
        and the gap is logged as a warning.

    External (non-loopback) requests are always rejected.
    """
    if not is_local_request(request):
        logger.warning(f"[Security] Blocked external request from {request.client.host if request.client else 'unknown'}")
        raise HTTPException(status_code=403, detail="Access denied: FRIDAY only accepts local loopback connections.")

    if not token:
        token = request.headers.get("X-Friday-Token") or request.query_params.get("token")

    token_ok = token_is_valid(token)

    if is_strict_auth():
        if not token_ok:
            logger.warning("[Security] Rejected request: missing/invalid session token.")
            raise HTTPException(status_code=401, detail="Missing or invalid X-Friday-Token session header.")
        return True

    if not token_ok:
        logger.warning(
            "[Security] Loopback request without valid session token accepted because "
            "FRIDAY_STRICT_AUTH=0. This allows any local process to drive the OS."
        )
    return True


def verify_websocket_credentials(websocket: Any) -> bool:
    """
    Validate a WebSocket connection attempt.

    Browsers cannot set custom headers on a WebSocket handshake, so the token is accepted from
    the `token` query parameter (and, for non-browser clients, the X-Friday-Token header).

    The /ws channel executes agent commands, i.e. it is a remote-control interface for the
    machine. It previously had no authentication at all.
    """
    client_host = websocket.client.host if getattr(websocket, "client", None) else ""
    if client_host not in ("127.0.0.1", "::1", "localhost", "testclient"):
        logger.warning(f"[Security] Blocked non-loopback WebSocket connection from {client_host or 'unknown'}")
        return False

    token = None
    try:
        token = websocket.query_params.get("token")
    except Exception:
        token = None
    if not token:
        try:
            token = websocket.headers.get("x-friday-token")
        except Exception:
            token = None

    if token_is_valid(token):
        return True

    if is_strict_auth():
        logger.warning("[Security] Rejected WebSocket connection: missing/invalid session token.")
        return False

    logger.warning(
        "[Security] WebSocket connection without a valid session token accepted because "
        "FRIDAY_STRICT_AUTH=0."
    )
    return True
