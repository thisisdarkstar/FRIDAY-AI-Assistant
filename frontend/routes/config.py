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
            return jsonify({"data": [], "error": str(exc)}), 502

    @blueprint.route("/api/settings", methods=["GET"])
    def get_settings():
        """Get current settings."""
        try:
            from dotenv import load_dotenv
            from backend.utils.env_file import mask_secret, read_env_values

            env_path = settings_env_path()
            load_dotenv(env_path, override=True)
            env = read_env_values(env_path)

            api_key = (
                env.get("LLM_API_KEY")
                or env.get("OPENAI_API_KEY")
                or os.getenv("LLM_API_KEY", os.getenv("OPENAI_API_KEY", ""))
            )

            def _get(key, *fallbacks, default=""):
                for k in (key, *fallbacks):
                    v = env.get(k) or os.getenv(k, "")
                    if v:
                        return v
                return default

            return jsonify({
                "success": True,
                # Optional browser/client-side chat fallback
                "client_llm_enabled": _get("CLIENT_LLM_ENABLED", default="false").strip().lower()
                in {"1", "true", "yes", "on"},
                "client_llm_provider": _get("CLIENT_LLM_PROVIDER", default="chrome-gemini-nano"),
                # LM Studio connection
                "api_endpoint": _get("LLM_ENDPOINT", "OPENAI_API_BASE",
                                     default="http://localhost:1234/v1"),
                "has_api_key": bool(api_key),
                "api_key_preview": mask_secret(api_key),
                # Models
                "model_name": _get("LLM_MODEL", "MODEL_NAME",
                                   default="qwen2.5-1.5b-instruct"),
                "coding_model": _get("CODING_MODEL", default=""),
                "vision_model": _get("VISION_MODEL", "LLM_VISION_MODEL", default=""),
                # Generation
                "temperature": float(_get("LLM_TEMPERATURE", default="0.7")),
                "max_tokens": int(_get("LLM_MAX_TOKENS", default="1500")),
                "timeout": float(_get("LLM_TIMEOUT", default="30")),
                # Language
                "language": _get("STT_LANGUAGE", default="en"),
            })
        except Exception as exc:
            logger.exception("Get settings error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/settings", methods=["POST"])
    def update_settings():
        """Update LLM settings and persist to .env."""
        try:
            from dotenv import load_dotenv
            from backend.utils.env_file import update_env_values
            from backend.config import get_llm_config

            load_dotenv(settings_env_path(), override=True)

            data = request.get_json() or {}

            def _str(key):
                return (data.get(key) or "").strip()

            def _float(key, default):
                try:
                    return float(data[key])
                except (KeyError, TypeError, ValueError):
                    return None

            def _int(key, default):
                try:
                    return int(data[key])
                except (KeyError, TypeError, ValueError):
                    return None

            client_llm_enabled = (
                bool(data.get("client_llm_enabled"))
                if "client_llm_enabled" in data
                else None
            )
            client_llm_provider = _str("client_llm_provider") or "chrome-gemini-nano"
            api_endpoint = _str("api_endpoint")
            api_key      = _str("api_key")
            model_name   = _str("model_name")
            coding_model = _str("coding_model")
            vision_model = _str("vision_model")
            temperature  = _float("temperature", 0.7)
            max_tokens   = _int("max_tokens", 1500)
            timeout      = _float("timeout", 30.0)
            clear_api_key = bool(data.get("clear_api_key"))

            env_path = settings_env_path()
            updates: dict = {}
            remove_keys: set = set()

            if "client_llm_enabled" in data:
                updates["CLIENT_LLM_ENABLED"] = "true" if client_llm_enabled else "false"
            if client_llm_provider in {"chrome-gemini-nano"}:
                updates["CLIENT_LLM_PROVIDER"] = client_llm_provider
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
            if vision_model is not None and "vision_model" in data:
                updates["VISION_MODEL"] = vision_model
            if temperature is not None:
                updates["LLM_TEMPERATURE"] = str(round(temperature, 4))
            if max_tokens is not None:
                updates["LLM_MAX_TOKENS"] = str(max_tokens)
            if timeout is not None:
                updates["LLM_TIMEOUT"] = str(round(timeout, 1))
            if language is not None:
                updates["STT_LANGUAGE"] = language

            update_env_values(env_path, updates, remove_keys=remove_keys)
            load_dotenv(env_path, override=True)
            refresh_runtime_settings(env_path)

            if "client_llm_enabled" in data or "client_llm_provider" in data:
                current_llm = get_llm_config()
                current_llm.switch_client_llm(
                    enabled=current_llm.client_llm_enabled if client_llm_enabled is None else client_llm_enabled,
                    provider=client_llm_provider,
                )

            return jsonify({"success": True, "runtime_reloaded": True})
        except Exception as exc:
            logger.exception("Update settings error")
            return jsonify({"success": False, "error": str(exc)}), 500

    return blueprint
