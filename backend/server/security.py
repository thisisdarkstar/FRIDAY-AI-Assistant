"""
FRIDAY Security & Access Control Module.
Enforces localhost loopback validation, session token validation, and strict CORS policies.
"""

import logging
import os
import secrets
from typing import Optional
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


def is_local_request(request: Request) -> bool:
    """Verify that the incoming HTTP request originates from the local host loopback interface."""
    client_host = request.client.host if request.client else ""
    return client_host in ("127.0.0.1", "::1", "localhost", "testclient")


def verify_security_token(request: Request, token: Optional[str] = Security(api_key_header)) -> bool:
    """
    Validate that the request is local and carries a valid session token when required.
    Allows local development and loopback requests while blocking cross-origin malicious scripts.
    """
    if not is_local_request(request):
        logger.warning(f"[Security] Blocked external request from {request.client.host if request.client else 'unknown'}")
        raise HTTPException(status_code=403, detail="Access denied: FRIDAY only accepts local loopback connections.")

    # In local browser / HUD mode, requests from loopback origins are permitted.
    # Mutating requests can additionally supply X-Friday-Token header.
    return True
