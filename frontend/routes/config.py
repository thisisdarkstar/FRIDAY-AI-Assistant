"""Model and settings API routes."""

from __future__ import annotations

import logging
import os
from typing import Callable

from flask import Blueprint, jsonify, request

logger = logging.getLogger(__name__)

EnvPathProvider = Callable[[], str]
RuntimeRefresh = Callable[[str], None]


def create_config_blueprint(
    settings_env_path: EnvPathProvider,
    refresh_runtime_settings: RuntimeRefresh,
) -> Blueprint:
    """Create model/settings routes with config dependencies injected."""
    blueprint = Blueprint("config_api", __name__)

    @blueprint.route("/api/models", methods=["GET"])
    def get_models():
        """Proxy /models from the configured or supplied LLM endpoint."""
        try:
            import requests as _req
            from dotenv import load_dotenv

            load_dotenv(settings_env_path(), override=True)

            base_url = request.args.get("url", "").rstrip("/")
            if not base_url:
                base_url = os.getenv(
                    "LLM_ENDPOINT",
                    os.getenv("OPENAI_API_BASE", "http://localhost:1234/v1"),
                ).rstrip("/")

            api_key = (
                request.headers.get("X-LLM-API-Key")
                or os.getenv("LLM_API_KEY", os.getenv("OPENAI_API_KEY", ""))
            )
            headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}

            response = _req.get(f"{base_url}/models", headers=headers, timeout=10)
            response.raise_for_status()
            return jsonify(response.json())
        except Exception as exc:
            logger.warning("Models fetch failed: %s", exc)
            return jsonify({"data": [], "error": str(exc)}), 200

    @blueprint.route("/api/settings", methods=["GET"])
    def get_settings():
        """Get current settings."""
        try:
            from dotenv import load_dotenv
            from backend.utils.env_file import mask_secret, read_env_values

            env_path = settings_env_path()
            load_dotenv(env_path, override=True)
            env_values = read_env_values(env_path)
            api_key = (
                env_values.get("LLM_API_KEY")
                or env_values.get("OPENAI_API_KEY")
                or os.getenv("LLM_API_KEY", os.getenv("OPENAI_API_KEY", ""))
            )

            return jsonify({
                "success": True,
                "api_endpoint": env_values.get("LLM_ENDPOINT") or os.getenv(
                    "LLM_ENDPOINT",
                    os.getenv("OPENAI_API_BASE", "http://localhost:1234/v1"),
                ),
                "has_api_key": bool(api_key),
                "api_key_preview": mask_secret(api_key),
                "model_name": env_values.get("LLM_MODEL") or os.getenv(
                    "LLM_MODEL",
                    os.getenv("MODEL_NAME", "qwen2.5-1.5b-instruct"),
                ),
                "coding_model": env_values.get("CODING_MODEL") or os.getenv("CODING_MODEL", ""),
            })
        except Exception as exc:
            logger.exception("Get settings error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/settings", methods=["POST"])
    def update_settings():
        """Update LLM settings."""
        try:
            from dotenv import load_dotenv
            from backend.utils.env_file import update_env_values

            load_dotenv(settings_env_path(), override=True)

            data = request.get_json() or {}
            api_endpoint = (data.get("api_endpoint") or "").strip()
            api_key = data.get("api_key")
            api_key = api_key.strip() if isinstance(api_key, str) else ""
            model_name = (data.get("model_name") or "").strip()
            coding_model = (data.get("coding_model") or "").strip()
            clear_api_key = bool(data.get("clear_api_key"))

            env_path = settings_env_path()
            updates = {}
            remove_keys: set[str] = set()
            if api_endpoint:
                updates["LLM_ENDPOINT"] = api_endpoint
                updates["OPENAI_API_BASE"] = api_endpoint
                updates["CODING_ENDPOINT"] = api_endpoint
            if clear_api_key:
                remove_keys.update({"LLM_API_KEY", "OPENAI_API_KEY", "CODING_API_KEY"})
            elif api_key:
                updates["LLM_API_KEY"] = api_key
                updates["OPENAI_API_KEY"] = api_key
                updates["CODING_API_KEY"] = api_key
            if model_name:
                updates["LLM_MODEL"] = model_name
                updates["MODEL_NAME"] = model_name
            if coding_model:
                updates["CODING_MODEL"] = coding_model

            update_env_values(env_path, updates, remove_keys=remove_keys)

            load_dotenv(env_path, override=True)
            refresh_runtime_settings(env_path)

            return jsonify({"success": True, "runtime_reloaded": True})
        except Exception as exc:
            logger.exception("Update settings error")
            return jsonify({"success": False, "error": str(exc)}), 500

    return blueprint

