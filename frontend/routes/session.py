"""Session, history, and artifact API routes."""

from __future__ import annotations

import logging
from typing import Callable, Iterable

from flask import Blueprint, jsonify, request

logger = logging.getLogger(__name__)

AgentProvider = Callable[[], object]
VoiceSnapshotProvider = Callable[[], dict]
CanonicalStateProvider = Callable[[dict | None], str]
AgentsProvider = Callable[[], Iterable[object]]


def create_session_blueprint(
    current_session_agent: AgentProvider,
    voice_state_snapshot: VoiceSnapshotProvider,
    canonical_voice_state: CanonicalStateProvider,
    session_agents: AgentsProvider,
) -> Blueprint:
    """Create session routes with app state dependencies injected."""
    blueprint = Blueprint("session_api", __name__)

    @blueprint.route("/api/session/state", methods=["GET"])
    def get_session_state():
        """Return current voice/listening, pending dialog, and local assistant state."""
        try:
            from backend.core.assistant_state import get_assistant_state

            agent = current_session_agent()
            pending = (
                agent.pending_interaction_snapshot()
                if agent is not None and hasattr(agent, "pending_interaction_snapshot")
                else None
            )
            assistant_snapshot = get_assistant_state().snapshot()
            return jsonify({
                "success": True,
                "voice": voice_state_snapshot(),
                "voice_state": canonical_voice_state(pending),
                "pending": pending,
                "requires_reply": bool(pending),
                "choices": (pending or {}).get("choices", []),
                "last_action": assistant_snapshot.get("last_action") or {},
                "assistant_state": assistant_snapshot,
            })
        except Exception as exc:
            logger.exception("Session state error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/session/clear-pending", methods=["POST"])
    def clear_pending_session():
        """Clear pending confirmations or choices for text and voice agents."""
        try:
            cleared = False
            for agent in session_agents():
                if agent is not None and hasattr(agent, "clear_pending_interaction"):
                    agent.clear_pending_interaction()
                    cleared = True
            return jsonify({"success": True, "cleared": cleared})
        except Exception as exc:
            logger.exception("Clear pending session error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/history", methods=["GET"])
    def get_command_history():
        """Return backend-backed command history."""
        try:
            from backend.core.session_memory import get_session_memory

            limit = int(request.args.get("limit", 50))
            history = get_session_memory().recent_interactions(limit=limit)
            return jsonify({"success": True, "history": history})
        except Exception as exc:
            logger.exception("History API error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/artifacts", methods=["GET"])
    def get_artifacts():
        """Return recent searches, downloads, screenshots, and generated files."""
        try:
            from backend.core.assistant_state import get_assistant_state

            artifacts = get_assistant_state().snapshot().get("artifacts", [])
            return jsonify({"success": True, "artifacts": artifacts})
        except Exception as exc:
            logger.exception("Artifacts API error")
            return jsonify({"success": False, "error": str(exc)}), 500

    return blueprint

