"""
FRIDAY Two-Phase Confirmation Guardrails
Manages human-in-the-loop permission requests for critical system and destructive actions
(system shutdown, reboot, file/directory deletions, etc.).
"""

import asyncio
from dataclasses import dataclass, field
import logging
import time
from typing import Any, Dict, List, Optional, Tuple
import uuid

logger = logging.getLogger(__name__)


@dataclass
class ConfirmationRequest:
    token: str
    action: str
    description: str
    tool_name: str
    arguments: Dict[str, Any]
    created_at: float = field(default_factory=time.time)
    ttl_seconds: int = 60
    status: str = "pending"  # "pending", "approved", "rejected", "expired"
    event: asyncio.Event = field(default_factory=asyncio.Event)

    @property
    def is_expired(self) -> bool:
        return (time.time() - self.created_at) > self.ttl_seconds

    def to_dict(self) -> Dict[str, Any]:
        return {
            "token": self.token,
            "action": self.action,
            "description": self.description,
            "tool_name": self.tool_name,
            "status": self.status,
            "created_at": self.created_at,
            "ttl_seconds": self.ttl_seconds,
            "time_remaining": max(0, int(self.ttl_seconds - (time.time() - self.created_at))),
        }


class ConfirmationManager:
    """
    Central coordinator for two-phase confirmation guardrails.
    Holds pending requests, verifies user approval tokens or natural language confirmations,
    and returns sanitized executable tool calls.
    """

    def __init__(self):
        self._requests: Dict[str, ConfirmationRequest] = {}
        self._active_token: Optional[str] = None

    def create_request(
        self,
        action: str,
        description: str,
        tool_name: str,
        arguments: Dict[str, Any],
        ttl_seconds: int = 60
    ) -> ConfirmationRequest:
        """Register a pending confirmation request requiring human approval."""
        self.clean_expired()
        token = str(uuid.uuid4())[:8]
        req = ConfirmationRequest(
            token=token,
            action=action,
            description=description,
            tool_name=tool_name,
            arguments=dict(arguments),
            ttl_seconds=ttl_seconds
        )
        self._requests[token] = req
        self._active_token = token
        logger.info(f"[ConfirmationManager] Created confirmation request '{token}' for '{action}': {description}")
        return req

    def get_request(self, token: str) -> Optional[ConfirmationRequest]:
        """Fetch request by token."""
        self.clean_expired()
        return self._requests.get(token)

    def get_active_request(self) -> Optional[ConfirmationRequest]:
        """Fetch the current unexpired active pending request if any."""
        self.clean_expired()
        if self._active_token:
            req = self._requests.get(self._active_token)
            if req and req.status == "pending" and not req.is_expired:
                return req
        for req in reversed(list(self._requests.values())):
            if req.status == "pending" and not req.is_expired:
                self._active_token = req.token
                return req
        return None

    def confirm(self, token: Optional[str] = None) -> Tuple[bool, str, Optional[str], Dict[str, Any]]:
        """
        Approve the confirmation request.
        Returns (success, message, tool_name, arguments_with_confirmed_true).
        """
        self.clean_expired()
        target_token = token or self._active_token
        if not target_token or target_token not in self._requests:
            return False, "No active confirmation request found.", None, {}

        req = self._requests[target_token]
        if req.is_expired:
            req.status = "expired"
            return False, f"Confirmation request '{target_token}' has expired.", None, {}

        if req.status != "pending":
            return False, f"Confirmation request '{target_token}' is already {req.status}.", None, {}

        req.status = "approved"
        req.arguments["confirmed"] = True
        req.event.set()
        logger.info(f"[ConfirmationManager] Request '{target_token}' APPROVED for {req.action}.")

        return True, f"Action '{req.action}' confirmed by user.", req.tool_name, req.arguments

    def reject(self, token: Optional[str] = None, reason: str = "User denied permission") -> Tuple[bool, str]:
        """Reject/cancel the confirmation request."""
        self.clean_expired()
        target_token = token or self._active_token
        if not target_token or target_token not in self._requests:
            return False, "No active confirmation request found."

        req = self._requests[target_token]
        req.status = "rejected"
        req.event.set()
        logger.info(f"[ConfirmationManager] Request '{target_token}' REJECTED. Reason: {reason}")
        return True, f"Action '{req.action}' rejected: {reason}"

    def check_natural_language_response(self, text: str) -> Optional[Tuple[bool, str, Optional[str], Dict[str, Any]]]:
        """
        Check if user input is an explicit confirmation ('yes', 'confirm', 'proceed')
        or rejection ('no', 'cancel', 'stop', 'abort') for the active confirmation.
        """
        req = self.get_active_request()
        if not req:
            return None

        import re
        # Strip punctuation (e.g. "yes, please proceed" -> "yes please proceed")
        clean = re.sub(r'[^\w\s]', '', text.strip().lower())
        tokens = clean.split()
        if not tokens:
            return None

        first_word = tokens[0]
        full_phrase = " ".join(tokens)

        positive_words = {"yes", "y", "confirm", "proceed", "sure", "ok", "okay", "approve"}
        positive_phrases = {"do it", "go ahead", "please do", "proceed with it"}

        negative_words = {"no", "n", "cancel", "abort", "dont", "stop", "nevermind", "deny"}
        negative_phrases = {"dont do it", "stop that", "cancel that"}

        if first_word in positive_words or full_phrase in positive_phrases or any(full_phrase.startswith(p) for p in positive_phrases):
            return self.confirm(req.token)
        elif first_word in negative_words or full_phrase in negative_phrases or any(full_phrase.startswith(n) for n in negative_phrases):
            _, msg = self.reject(req.token, reason="User cancelled via response")
            return False, msg, None, {}

        return None

    def clean_expired(self) -> None:
        """Mark expired requests and cleanup stale entries."""
        now = time.time()
        for token, req in list(self._requests.items()):
            if req.status == "pending" and (now - req.created_at) > req.ttl_seconds:
                req.status = "expired"
                req.event.set()


# Global singleton confirmation manager
confirmation_manager = ConfirmationManager()
