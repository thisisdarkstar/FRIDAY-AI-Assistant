import logging

from flask import Blueprint, jsonify, request

from backend.utils.telemetry import get_telemetry

logger = logging.getLogger(__name__)

def create_telemetry_blueprint() -> Blueprint:
    blueprint = Blueprint("telemetry", __name__)

    @blueprint.route("/api/telemetry", methods=["GET"])
    def get_telemetry_data():
        tel = get_telemetry()
        return jsonify({
            "success": True,
            "points": tel.recent(limit=request.args.get("limit", 100, type=int)),
            "summary": tel.summary(),
            "by_category": tel.stats_by_category(),
        })

    @blueprint.route("/api/telemetry", methods=["POST"])
    def record_telemetry():
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"success": False, "error": "No data"}), 400
        tel = get_telemetry()
        category = data.get("category", "client")
        label = data.get("label", "unknown")
        duration_ms = data.get("duration_ms", 0)
        meta = data.get("meta", {})
        tel.record(category, label, duration_ms, meta)
        return jsonify({"success": True})

    @blueprint.route("/api/telemetry/clear", methods=["POST"])
    def clear_telemetry():
        get_telemetry().clear()
        return jsonify({"success": True})

    return blueprint
