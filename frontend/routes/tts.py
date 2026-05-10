"""TTS and voice catalog API routes."""

from __future__ import annotations

import logging

from flask import Blueprint, jsonify, request

from backend.utils.voice_phrases import voice_phrase_policy

logger = logging.getLogger(__name__)


def create_tts_blueprint() -> Blueprint:
    """Create TTS routes."""
    blueprint = Blueprint("tts_api", __name__)

    @blueprint.route("/api/tts", methods=["POST"])
    def tts_endpoint():
        """Speak text using the configured local-first TTS provider."""
        try:
            data = request.get_json() or {}
            text = data.get("text", "")
            voice = data.get("voice")
            provider = data.get("provider")

            if not text:
                return jsonify({"success": False, "error": "No text provided"}), 400

            logger.info("TTS request chars=%d provider=%s voice=%s", len(text), provider, voice)

            from backend.core.tts import speak

            request_id = speak(text, voice=voice, provider=provider)
            return jsonify({"success": True, "request_id": request_id})
        except Exception as exc:
            logger.exception("TTS error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/tts/stop", methods=["POST"])
    def tts_stop():
        """Stop TTS playback."""
        try:
            from backend.core.tts import stop_current

            stop_current()
            return jsonify({"success": True})
        except Exception as exc:
            logger.exception("TTS stop error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/tts/barge-in", methods=["POST"])
    def tts_barge_in():
        """Temporarily pause TTS playback so a stop phrase can cut through."""
        try:
            data = request.get_json(silent=True) or {}
            hold_ms = int(data.get("hold_ms", 1200))

            from backend.core.tts import request_barge_in

            status = request_barge_in(hold_ms=hold_ms)
            return jsonify({"success": True, **status})
        except Exception as exc:
            logger.exception("TTS barge-in error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/tts/status")
    def tts_status():
        """Get current TTS playback state."""
        try:
            from backend.core.tts import get_status

            return jsonify({"success": True, **get_status()})
        except Exception as exc:
            logger.exception("TTS status error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/voices")
    def list_tts_voices():
        """Return the curated voice catalog."""
        try:
            from backend.core.tts import get_voices

            return jsonify({
                "success": True,
                **get_voices(),
                "voice_phrase_policy": voice_phrase_policy(),
            })
        except Exception as exc:
            logger.exception("Voices error")
            return jsonify({"success": False, "error": str(exc)}), 500

    return blueprint

