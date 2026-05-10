"""Health and diagnostics API routes."""

from __future__ import annotations

import logging
import platform
import shutil
import sys
from pathlib import Path
from typing import Callable, Iterable

from flask import Blueprint, jsonify

logger = logging.getLogger(__name__)

EnvPathProvider = Callable[[], str]
AgentsProvider = Callable[[], Iterable[object]]
VoiceSnapshotProvider = Callable[[], dict]
CanonicalStateProvider = Callable[[dict | None], str]


def _tool_diagnostics() -> dict:
    """Return registry coverage diagnostics without executing tools."""
    from backend.tools.registry import register_all_tools

    registry = register_all_tools()
    tools = registry.get_all_tools()
    missing_schemas = [tool.name for tool in tools if tool.arg_schema is None]
    confirmation_tools = [
        tool.name for tool in tools
        if tool.requires_confirmation
    ]
    categories = {
        category: len(registry.get_by_category(category))
        for category in registry.list_categories()
    }
    return {
        "total": len(tools),
        "with_schema": len(tools) - len(missing_schemas),
        "missing_schemas": missing_schemas,
        "schema_coverage": 1.0 if not tools else round((len(tools) - len(missing_schemas)) / len(tools), 4),
        "confirmation_required": confirmation_tools,
        "categories": categories,
    }


def _reminder_diagnostics() -> dict:
    """Return reminder lifecycle diagnostics without exposing message text."""
    from backend.tools.reminders import list_reminders

    pending = list_reminders()
    all_reminders = list_reminders(include_fired=True)
    fired = [reminder for reminder in all_reminders if reminder.get("fired")]
    next_due = None
    pending_times = sorted(
        str(reminder.get("fire_at") or "")
        for reminder in pending
        if reminder.get("fire_at")
    )
    if pending_times:
        next_due = pending_times[0]
    return {
        "pending_count": len(pending),
        "fired_count": len(fired),
        "total_count": len(all_reminders),
        "next_due": next_due,
    }


def _runtime_diagnostics(env_path: str) -> dict:
    """Return process/runtime metadata for local diagnostics."""
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "cwd": str(Path.cwd()),
        "env_path": env_path,
        "env_exists": Path(env_path).exists() if env_path else False,
    }


def _safe_tts_runtime_status() -> dict:
    """Return TTS status without exposing full current/echo text."""
    from backend.core.tts import get_status

    status = get_status()
    current_text = status.pop("current_text", "") or ""
    echo_text = status.pop("echo_reference_text", "") or ""
    status["current_text_length"] = len(current_text)
    status["echo_reference_length"] = len(echo_text)
    return status


def create_health_blueprint(
    settings_env_path: EnvPathProvider,
    session_agents: AgentsProvider,
    voice_state_snapshot: VoiceSnapshotProvider,
    canonical_voice_state: CanonicalStateProvider,
) -> Blueprint:
    """Create diagnostics routes with app state dependencies injected."""
    blueprint = Blueprint("health_api", __name__)

    @blueprint.route("/api/health", methods=["GET"])
    def get_health():
        """Return local diagnostics for the app-window dashboard."""
        try:
            import requests
            from dotenv import load_dotenv
            from backend.config import get_llm_config
            from backend.core.tts import get_voices
            from backend.tools.automation import resolve_tesseract_command
            from backend.utils.audio_ducking import get_windows_audio_ducking_status

            env_path = settings_env_path()
            load_dotenv(env_path, override=True)

            llm = get_llm_config()
            llm_info = {
                "provider": llm.provider,
                "model": llm.model,
                "endpoint": llm.endpoint,
                "reachable": False,
            }
            if llm.endpoint:
                try:
                    headers = {"Authorization": f"Bearer {llm.api_key}"} if llm.api_key else {}
                    response = requests.get(
                        f"{llm.endpoint.rstrip('/')}/models",
                        headers=headers,
                        timeout=1.5,
                    )
                    llm_info["reachable"] = response.status_code < 500
                    llm_info["status_code"] = response.status_code
                except Exception as exc:
                    llm_info["error"] = str(exc)

            try:
                tts_info = get_voices()
                tts_info["available"] = bool(tts_info.get("voices"))
                tts_info["runtime"] = _safe_tts_runtime_status()
            except Exception as exc:
                tts_info = {"available": False, "error": str(exc)}

            configured_tesseract = resolve_tesseract_command()
            detected_tesseract = configured_tesseract or shutil.which("tesseract")
            tesseract_info = {
                "configured_path": configured_tesseract or "",
                "detected_path": detected_tesseract or "",
                "available": (
                    bool(detected_tesseract and Path(detected_tesseract).exists())
                    if detected_tesseract
                    else False
                ),
            }

            agent = None
            for candidate in session_agents():
                if candidate is not None:
                    agent = candidate
                    if getattr(candidate, "has_pending_interaction", lambda: False)():
                        break
            pending = (
                agent.pending_interaction_snapshot()
                if agent is not None and hasattr(agent, "pending_interaction_snapshot")
                else None
            )

            return jsonify({
                "success": True,
                "voice_state": canonical_voice_state(pending),
                "voice": voice_state_snapshot(),
                "llm": llm_info,
                "tts": tts_info,
                "tesseract": tesseract_info,
                "audio_ducking": get_windows_audio_ducking_status(),
                "runtime": _runtime_diagnostics(env_path),
                "tools": _tool_diagnostics(),
                "reminders": _reminder_diagnostics(),
                "pending": pending,
            })
        except Exception as exc:
            logger.exception("Health error")
            return jsonify({"success": False, "error": str(exc)}), 500

    return blueprint
