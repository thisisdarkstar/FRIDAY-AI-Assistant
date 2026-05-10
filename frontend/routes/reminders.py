"""Reminders API routes."""

from __future__ import annotations

import logging
from datetime import datetime

from flask import Blueprint, jsonify, request

logger = logging.getLogger(__name__)


def create_reminders_blueprint() -> Blueprint:
    blueprint = Blueprint("reminders_api", __name__)

    @blueprint.route("/api/reminders", methods=["GET"])
    def get_reminders():
        try:
            from backend.tools.reminders import list_reminders
            reminders = list_reminders(include_fired=False)
            now = datetime.now()
            result = []
            for r in reminders:
                seconds_left = None
                try:
                    fire_at = datetime.fromisoformat(r["fire_at"])
                    seconds_left = max(0, int((fire_at - now).total_seconds()))
                except Exception:
                    pass
                result.append({
                    "id": r.get("id"),
                    "message": r.get("message", ""),
                    "fire_at": r.get("fire_at"),
                    "seconds_left": seconds_left,
                    "created_at": r.get("created_at"),
                })
            return jsonify({"success": True, "reminders": result, "count": len(result)})
        except Exception as exc:
            logger.exception("Reminders fetch error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/reminders/<reminder_id>/cancel", methods=["POST"])
    def cancel_reminder(reminder_id: str):
        try:
            from backend.tools.reminders import cancel_reminder as _cancel
            ok = _cancel(reminder_id)
            return jsonify({"success": ok})
        except Exception as exc:
            logger.exception("Reminder cancel error")
            return jsonify({"success": False, "error": str(exc)}), 500

    return blueprint
