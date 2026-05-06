"""System status, volume, and brightness API routes."""

from __future__ import annotations

import logging
from typing import Callable

from flask import Blueprint, jsonify, request

logger = logging.getLogger(__name__)

DispatchTool = Callable[..., dict]


def create_system_blueprint(dispatch_tool_for_api: DispatchTool) -> Blueprint:
    """Create system routes with dispatcher dependency injected."""
    blueprint = Blueprint("system_api", __name__)

    @blueprint.route("/api/system")
    def get_system_stats():
        """Get current system stats."""
        try:
            from backend.tools.system import get_volume_level, get_brightness_level
            import psutil

            battery = psutil.sensors_battery()
            battery_percent = int(battery.percent) if battery else 0
            battery_plugged = battery.power_plugged if battery else False

            return jsonify({
                "success": True,
                "volume": get_volume_level(),
                "brightness": get_brightness_level(),
                "cpu": psutil.cpu_percent(),
                "ram": psutil.virtual_memory().percent,
                "battery": battery_percent,
                "battery_plugging": battery_plugged,
            })
        except Exception as exc:
            logger.exception("System stats error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/volume", methods=["GET", "POST"])
    def handle_volume():
        """Get or set volume."""
        try:
            from backend.tools.system import get_volume_level

            if request.method == "POST":
                data = request.get_json() or {}
                level = data.get("level", 50)
                result = dispatch_tool_for_api("system adjust_volume", level=level)
                return jsonify({
                    "success": result.get("success", False),
                    "volume": result.get("volume", level),
                    "message": result.get("message") or result.get("response"),
                    "error": result.get("error"),
                })
            return jsonify({"volume": get_volume_level()})
        except Exception as exc:
            logger.exception("Volume error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/brightness", methods=["GET", "POST"])
    def handle_brightness():
        """Get or set brightness."""
        try:
            from backend.tools.system import get_brightness_level

            if request.method == "POST":
                data = request.get_json() or {}
                level = data.get("level", 50)
                result = dispatch_tool_for_api("system adjust_brightness", level=level)
                return jsonify({
                    "success": result.get("success", False),
                    "brightness": result.get("brightness", level),
                    "message": result.get("message") or result.get("response"),
                    "error": result.get("error"),
                })
            return jsonify({"brightness": get_brightness_level()})
        except Exception as exc:
            logger.exception("Brightness error")
            return jsonify({"success": False, "error": str(exc)}), 500

    return blueprint

