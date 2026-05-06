"""Screenshot API routes for the FRIDAY dashboard."""

from __future__ import annotations

import base64
import logging
import os
from typing import Callable

from flask import Blueprint, jsonify, request

logger = logging.getLogger(__name__)

DispatchTool = Callable[..., dict]


def create_screenshots_blueprint(dispatch_tool_for_api: DispatchTool) -> Blueprint:
    """Create screenshot routes with dispatcher dependency injected."""
    blueprint = Blueprint("screenshots_api", __name__)

    @blueprint.route("/api/screenshots", methods=["GET"])
    def get_screenshots():
        """Get list of all screenshots."""
        try:
            from backend.tools.screenshot import list_screenshots

            result = list_screenshots()
            return jsonify(result)
        except Exception as exc:
            logger.exception("List screenshots error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/screenshots/<int:screenshot_index>/thumbnail")
    def get_screenshot_thumbnail(screenshot_index: int):
        """Get screenshot thumbnail as base64."""
        try:
            from backend.tools.screenshot import list_screenshots

            result = list_screenshots()
            if not result.get("success") or not result.get("files"):
                return jsonify({"error": "No screenshots"}), 404

            files = result["files"]
            if 0 < screenshot_index <= len(files):
                filepath = files[screenshot_index - 1].get("path")
                with open(filepath, "rb") as handle:
                    img_data = base64.b64encode(handle.read()).decode("utf-8")
                ext = os.path.splitext(filepath)[1].lower()
                mime = "image/png" if ext == ".png" else "image/jpeg"
                return jsonify({"success": True, "data": f"data:{mime};base64,{img_data}"})
            return jsonify({"error": "Screenshot not found"}), 404
        except Exception as exc:
            logger.exception("Thumbnail error")
            return jsonify({"error": str(exc)}), 500

    @blueprint.route("/api/screenshots/<int:screenshot_index>/open", methods=["POST"])
    def open_screenshot_index(screenshot_index: int):
        """Open a specific screenshot by index."""
        try:
            open_result = dispatch_tool_for_api(
                "screenshot open_screenshot_index",
                index=screenshot_index,
            )
            status = 200 if open_result.get("success") else 404
            return jsonify(open_result), status
        except Exception as exc:
            logger.exception("Open screenshot error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/screenshots/<int:screenshot_index>/delete", methods=["POST"])
    def delete_screenshot_index(screenshot_index: int):
        """Delete a specific screenshot by index."""
        try:
            data = request.get_json(silent=True) or {}
            if not data.get("confirmed"):
                return jsonify({
                    "success": False,
                    "requires_confirmation": True,
                    "error": "Confirmation required to delete this screenshot",
                }), 409

            delete_result = dispatch_tool_for_api(
                "screenshot delete_screenshot_index",
                index=screenshot_index,
                confirmed=True,
            )
            status = 200 if delete_result.get("success") else 404
            return jsonify(delete_result), status
        except Exception as exc:
            logger.exception("Delete screenshot error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/screenshots/delete_all", methods=["POST"])
    def delete_all_screenshots_api():
        """Delete all screenshots."""
        try:
            data = request.get_json(silent=True) or {}
            if not data.get("confirmed"):
                return jsonify({
                    "success": False,
                    "requires_confirmation": True,
                    "error": "Confirmation required to delete all screenshots",
                }), 409

            result = dispatch_tool_for_api("screenshot delete_all_screenshots", confirmed=True)
            return jsonify(result)
        except Exception as exc:
            logger.exception("Delete all screenshots error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/screenshots/latest", methods=["GET"])
    def get_latest_screenshot():
        """Get latest screenshot info."""
        try:
            from backend.tools.screenshot import list_screenshots

            result = list_screenshots()
            if result.get("success") and result.get("files") and len(result["files"]) > 0:
                return jsonify({"success": True, "latest": result["files"][0]})
            return jsonify({"success": False, "error": "No screenshots found"})
        except Exception as exc:
            logger.exception("Latest screenshot error")
            return jsonify({"success": False, "error": str(exc)}), 500

    return blueprint
