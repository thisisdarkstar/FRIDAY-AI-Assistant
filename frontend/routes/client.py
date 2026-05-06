"""Browser client diagnostic routes."""

from __future__ import annotations

import logging

from flask import Blueprint, jsonify, request

logger = logging.getLogger(__name__)


def create_client_blueprint() -> Blueprint:
    """Create routes for frontend-side diagnostics."""
    blueprint = Blueprint("client_api", __name__)

    @blueprint.route("/api/client-log", methods=["POST"])
    def client_log():
        """Receive browser-side diagnostic events that are otherwise stuck in DevTools."""
        try:
            data = request.get_json(silent=True) or {}
            level_name = str(data.get("level") or "info").lower()
            event = str(data.get("event") or "client_event")[:80]
            details = data.get("details") or {}
            if not isinstance(details, dict):
                details = {"value": str(details)}

            safe_details = {
                str(key)[:60]: str(value)[:300]
                for key, value in details.items()
            }
            level = {
                "debug": logging.DEBUG,
                "info": logging.INFO,
                "warning": logging.WARNING,
                "error": logging.ERROR,
            }.get(level_name, logging.INFO)

            logger.log(level, "Client event=%s details=%s", event, safe_details)
            return jsonify({"success": True})
        except Exception as exc:
            logger.exception("Client log error")
            return jsonify({"success": False, "error": str(exc)}), 500

    return blueprint
