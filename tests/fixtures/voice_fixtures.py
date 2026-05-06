"""
Shared factory helpers for voice simulation tests.

Provides lightweight stubs that match the shape of real objects without
importing pyaudio, whisper, or any hardware dependency.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any


def make_stt_result(
    text: str,
    confidence: float = 1.0,
    mode: str = "command",
    should_ignore: bool = False,
    ignore_reason: str | None = None,
    wake_word_detected: bool = False,
) -> SimpleNamespace:
    """Mimic the TranscriptAnalysis dataclass returned by analyze_transcript."""
    return SimpleNamespace(
        raw_text=text,
        normalized_text=text.lower().strip(),
        should_ignore=should_ignore,
        ignore_reason=ignore_reason,
        wake_word_detected=wake_word_detected,
        confidence=confidence,
        mode=mode,
    )


def make_tts_status(
    playing: bool = False,
    barge_in_active: bool = False,
    current_text: str | None = None,
    queued: int = 0,
    active_provider: str | None = None,
    current_request_id: str | None = None,
    current_voice_id: str | None = None,
) -> dict[str, Any]:
    """Mimic the snapshot dict returned by tts.get_status()."""
    return {
        "playing": playing,
        "barge_in_active": barge_in_active,
        "current_text": current_text,
        "echo_reference_text": current_text or "",
        "queued": queued,
        "active_provider": active_provider,
        "current_request_id": current_request_id,
        "current_voice_id": current_voice_id,
    }


def make_agent_envelope(
    response_text: str = "Done.",
    intent: str = "generic",
    status: str = "completed",
    requires_reply: bool = False,
    pending: dict | None = None,
    interaction_type: str | None = None,
    choices: list | None = None,
    artifacts: list | None = None,
) -> dict[str, Any]:
    """Mimic the dict returned by FridayAgent.process_envelope()."""
    return {
        "text": response_text,
        "display": response_text,
        "speech": response_text,
        "intent": intent,
        "status": status,
        "pending": pending,
        "requires_reply": requires_reply,
        "interaction_type": interaction_type,
        "choices": choices or [],
        "artifacts": artifacts or [],
    }


def make_confirmation_envelope(
    response_text: str = "Are you sure?",
    pending_action: str = "delete",
) -> dict[str, Any]:
    """Envelope for a pending confirmation interaction."""
    return make_agent_envelope(
        response_text=response_text,
        intent="confirmation",
        status="pending",
        requires_reply=True,
        interaction_type="confirmation",
        pending={"type": "confirmation", "action": pending_action},
        choices=[{"id": "yes", "label": "Yes"}, {"id": "no", "label": "No"}],
    )
