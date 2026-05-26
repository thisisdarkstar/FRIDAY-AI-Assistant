"""Code sandbox execution API endpoint."""

from __future__ import annotations

import logging

from flask import Blueprint, jsonify, request

logger = logging.getLogger(__name__)


def create_code_sandbox_blueprint() -> Blueprint:
    blueprint = Blueprint("code_sandbox", __name__)

    @blueprint.route("/api/code/execute", methods=["POST"])
    def execute_code_sandbox():
        data = request.get_json(silent=True) or {}
        code = (data.get("code") or "").strip()
        language = (data.get("language") or "python").strip().lower()
        timeout = int(data.get("timeout", 30))

        if not code:
            return jsonify({"success": False, "error": "No code provided"}), 400

        from backend.tools.code import SandboxConfig, run_in_sandbox

        cfg = SandboxConfig(timeout=timeout)
        result = run_in_sandbox(code, language, config=cfg)

        return jsonify({
            "success": result.get("success", False),
            "output": result.get("output", ""),
            "error": result.get("error"),
            "returncode": result.get("returncode"),
            "sandbox_dir": result.get("sandbox_dir", ""),
        })

    return blueprint
