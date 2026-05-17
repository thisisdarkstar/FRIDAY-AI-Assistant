"""Browser/client-side LLM result sync routes."""

from __future__ import annotations

import logging
from typing import Callable

from flask import Blueprint, jsonify, request

logger = logging.getLogger(__name__)

AgentProvider = Callable[[], object | None]
AgentResponsePayload = Callable[[object, str, dict], dict]


def create_client_llm_blueprint(
    get_agent: AgentProvider,
    agent_response_payload: AgentResponsePayload,
) -> Blueprint:
    """Create routes used by browser-side auxiliary LLM providers."""
    blueprint = Blueprint("client_llm_api", __name__)

    @blueprint.route("/api/client-llm/result", methods=["POST"])
    def client_llm_result():
        """Persist final browser-side LLM output into normal FRIDAY state."""
        try:
            data = request.get_json(silent=True) or {}
            query = str(data.get("query") or "").strip()
            response = str(data.get("response") or "").strip()
            provider = str(data.get("provider") or "chrome-gemini-nano").strip()
            status = str(data.get("status") or "completed").strip()
            source = str(data.get("source") or "client_llm").strip()
            request_id = str(data.get("request_id") or "").strip()

            if not query:
                return jsonify({"success": False, "error": "Missing query"}), 400
            if status == "completed" and not response:
                return jsonify({"success": False, "error": "Missing response"}), 400

            agent = get_agent()
            if agent is None or not hasattr(agent, "record_client_llm_result"):
                return jsonify({"success": False, "error": "Agent not available"}), 500

            envelope = agent.record_client_llm_result(
                query=query,
                response=response,
                provider=provider,
                status=status,
                source=source,
                request_id=request_id,
            )
            return jsonify(agent_response_payload(agent, query, envelope))
        except Exception as exc:
            logger.exception("Client LLM result sync error")
            return jsonify({"success": False, "error": str(exc)}), 500

    return blueprint
