"""Voice STT processing and normalization API routes."""

from __future__ import annotations

import logging
import time
from typing import Callable

from flask import Blueprint, jsonify, request

from backend.utils.voice_phrases import MEDIA_TOGGLE_COMMANDS

logger = logging.getLogger(__name__)

AgentProvider = Callable[[], object | None]
AgentInitializer = Callable[[], None]
AgentResponsePayload = Callable[[object, str, dict], dict]
IgnoredVoiceRecorder = Callable[[str, str, str | None], None]
VoiceStateUpdater = Callable[[str, str], None]
VoiceStateSnapshot = Callable[[], dict]


def create_voice_blueprint(
    init_voice_agent: AgentInitializer,
    get_voice_agent: AgentProvider,
    record_ignored_voice: IgnoredVoiceRecorder,
    update_voice_state: VoiceStateUpdater,
    voice_state_snapshot: VoiceStateSnapshot,
    agent_response_payload: AgentResponsePayload,
) -> Blueprint:
    """Create browser voice/STT routes with state dependencies injected."""
    blueprint = Blueprint("voice_api", __name__)

    @blueprint.route("/api/voice/process", methods=["POST"])
    def process_voice_command():
        """Process voice command triggered from frontend continuous listening."""
        _start = time.perf_counter()
        try:
            data = request.get_json() or {}
            query = data.get("transcription", "").strip()
            sensitivity = int(data.get("sensitivity", 5))
            voice = (data.get("voice") or "").strip() or None

            if not query:
                return jsonify({"success": False, "error": "No transcription"}), 400

            from backend.utils.voice_normalization import analyze_transcript, is_tts_interrupt

            analysis = analyze_transcript(query, mode="command", sensitivity=sensitivity)
            normalized_query = analysis.normalized_text or query

            # Initialize before any shortcut filtering so short replies ("yes",
            # "no", "file", "paste here", "stop") can reach pending
            # interactions instead of being treated as idle STT noise.
            init_voice_agent()
            agent = get_voice_agent()

            has_pending_confirmation = bool(
                agent is not None
                and getattr(agent, "has_pending_confirmation", lambda: False)()
            )
            has_pending_interaction = bool(
                agent is not None
                and getattr(
                    agent,
                    "has_pending_interaction",
                    getattr(agent, "has_pending_confirmation", lambda: False),
                )()
            )
            confirmation_reply = None
            if has_pending_confirmation and agent is not None:
                confirmation_reply = agent.parse_confirmation_response(
                    analysis.normalized_text or query
                )

            if is_tts_interrupt(normalized_query, source="voice"):
                from backend.core.tts import get_status, stop_current

                tts_status = get_status()
                if not (tts_status.get("playing") or tts_status.get("barge_in_active")):
                    pending_agent_reply = has_pending_interaction or confirmation_reply is not None
                    if normalized_query in MEDIA_TOGGLE_COMMANDS:
                        pass
                    elif pending_agent_reply:
                        pass
                    else:
                        record_ignored_voice(query, normalized_query, "tts_not_active")
                        return jsonify({
                            "success": True,
                            "ignored": True,
                            "reason": "tts_not_active",
                            "normalized": normalized_query,
                            "pending": (
                                agent.pending_interaction_snapshot()
                                if agent is not None and hasattr(agent, "pending_interaction_snapshot")
                                else None
                            ),
                            "choices": [],
                            "timing_ms": round((time.perf_counter() - _start) * 1000, 1),
                        })
                else:
                    stop_current()
                    update_voice_state(normalized_query, "Stopping speech.")
                    return jsonify({
                        "success": True,
                        "query": normalized_query,
                        "response": "Stopping speech.",
                        "text": "Stopping speech.",
                        "display": "Stopping speech.",
                        "speech": "",
                        "intent": "tts_interrupt",
                        "status": "completed",
                        "pending": None,
                        "requires_reply": False,
                        "interaction_type": None,
                        "choices": [],
                        "artifacts": [],
                        "interrupted_tts": True,
                        "timing_ms": round((time.perf_counter() - _start) * 1000, 1),
                    })

            if analysis.should_ignore and confirmation_reply is None and not has_pending_interaction:
                record_ignored_voice(query, analysis.normalized_text, analysis.ignore_reason)
                return jsonify({
                    "success": True,
                    "ignored": True,
                    "reason": analysis.ignore_reason,
                    "normalized": analysis.normalized_text,
                    "pending": (
                        agent.pending_interaction_snapshot()
                        if agent is not None and hasattr(agent, "pending_interaction_snapshot")
                        else None
                    ),
                    "choices": [],
                    "timing_ms": round((time.perf_counter() - _start) * 1000, 1),
                })

            if agent is None:
                return jsonify({"success": False, "error": "Agent not available"}), 500

            logger.info("Processing voice command: %r", (analysis.normalized_text or "")[:200])

            from backend.core.tts import voice_context

            with voice_context(voice):
                envelope = agent.process_envelope(analysis.normalized_text, source="voice")
                response = envelope.get("text", "")
                speech_text = envelope.get("speech") or response

                duration_ms = round((time.perf_counter() - _start) * 1000, 1)
                from backend.utils.telemetry import get_telemetry
                get_telemetry().record("voice_process", "envelope", duration_ms)

                update_voice_state(analysis.normalized_text, response)

                no_speak_responses = {
                    "Reading the full response.",
                    "There is no previous response to read.",
                }
                if speech_text and response not in no_speak_responses:
                    try:
                        from backend.core.tts import speak
                        speak(speech_text, voice=voice, summarize=False)
                    except Exception as exc:
                        logger.warning("TTS failed: %s", exc, exc_info=True)

            payload = agent_response_payload(agent, analysis.normalized_text, envelope)
            payload["timing_ms"] = round((time.perf_counter() - _start) * 1000, 1)
            return jsonify(payload)
        except Exception as exc:
            logger.exception("Voice process error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/voice/normalize", methods=["POST"])
    def normalize_voice_text():
        """Normalize browser STT text using the shared backend rules."""
        try:
            data = request.get_json() or {}
            text = data.get("text", "")
            mode = data.get("mode", "command")
            sensitivity = int(data.get("sensitivity", 5))
            tts_reference_text = data.get("tts_reference_text", "")

            from backend.utils.voice_normalization import (
                analyze_transcript,
                is_probable_tts_echo,
                is_tts_interrupt,
            )

            analysis = analyze_transcript(text, mode=mode, sensitivity=sensitivity)
            confirmation_response = None
            confirmation_pending = False
            pending_interaction = False
            pending_snapshot = None
            if mode == "command":
                init_voice_agent()
                agent = get_voice_agent()
                confirmation_pending = bool(
                    agent is not None
                    and getattr(agent, "has_pending_confirmation", lambda: False)()
                )
                pending_interaction = bool(
                    agent is not None
                    and getattr(
                        agent,
                        "has_pending_interaction",
                        getattr(agent, "has_pending_confirmation", lambda: False),
                    )()
                )
                if confirmation_pending and agent is not None:
                    parsed_confirmation = agent.parse_confirmation_response(
                        analysis.normalized_text or text
                    )
                    if parsed_confirmation is True:
                        confirmation_response = "affirmative"
                    elif parsed_confirmation is False:
                        confirmation_response = "negative"
                if agent is not None and hasattr(agent, "pending_interaction_snapshot"):
                    pending_snapshot = agent.pending_interaction_snapshot()

            should_ignore = analysis.should_ignore
            ignore_reason = analysis.ignore_reason
            if confirmation_response is not None or pending_interaction:
                should_ignore = False
                ignore_reason = None

            return jsonify({
                "success": True,
                "raw_text": analysis.raw_text,
                "normalized_text": analysis.normalized_text,
                "should_ignore": should_ignore,
                "ignore_reason": ignore_reason,
                "wake_word_detected": analysis.wake_word_detected,
                "interrupt_detected": is_tts_interrupt(analysis.normalized_text or text, source="voice"),
                "probable_tts_echo": is_probable_tts_echo(text, tts_reference_text, source="voice"),
                "confirmation_pending": confirmation_pending or pending_interaction,
                "pending_interaction": pending_interaction,
                "pending": pending_snapshot,
                "choices": (pending_snapshot or {}).get("choices", []),
                "confirmation_response": confirmation_response,
            })
        except Exception as exc:
            logger.exception("Voice normalize error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/voice/status")
    def get_voice_status():
        """Get voice status."""
        return jsonify(voice_state_snapshot())

    return blueprint
