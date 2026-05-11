"""Command execution and dashboard quick-action API routes."""

from __future__ import annotations

import logging
from typing import Callable

from flask import Blueprint, jsonify, request

logger = logging.getLogger(__name__)

AgentProvider = Callable[[], object]
AgentResponsePayload = Callable[[object, str, dict], dict]
DispatchTool = Callable[..., dict]


def create_command_blueprint(
    agent_for_command: AgentProvider,
    ensure_text_agent: AgentProvider,
    agent_response_payload: AgentResponsePayload,
    dispatch_tool_for_api: DispatchTool,
) -> Blueprint:
    """Create command and quick-action routes with dependencies injected."""
    blueprint = Blueprint("command_api", __name__)

    @blueprint.route("/api/command", methods=["POST"])
    def execute_command():
        """Execute a FRIDAY command."""
        try:
            data = request.get_json() or {}
            query = data.get("query", "")
            confirmed = data.get("confirmed", False)

            if not query:
                return jsonify({"success": False, "error": "Empty query"}), 400

            logger.info("Command request confirmed=%s query=%r", confirmed, query[:200])

            agent = agent_for_command()

            from backend.utils.voice_normalization import is_tts_interrupt

            if is_tts_interrupt(query, source="text"):
                from backend.core.tts import get_status, stop_current

                tts_status = get_status()
                if not (tts_status.get("playing") or tts_status.get("barge_in_active")):
                    envelope = agent.process_envelope(query, source="text")
                    return jsonify(agent_response_payload(agent, query, envelope))

                stop_current()
                return jsonify({
                    "success": True,
                    "query": query,
                    "response": "Stopping speech.",
                    "text": "Stopping speech.",
                    "display": "Stopping speech.",
                    "speech": "",
                    "intent": "tts_interrupt",
                    "status": "completed",
                    "pending": None,
                    "requires_reply": False,
                    "interaction_type": None,
                    "choices": [],
                    "artifacts": [],
                    "interrupted_tts": True,
                })

            # A confirmed API request may only answer an active pending prompt.
            # Without one, run the query normally so destructive commands still
            # produce a confirmation challenge instead of executing directly.
            if confirmed and getattr(agent, "has_pending_interaction", lambda: False)():
                envelope = agent.process_envelope("yes", source="text")
            else:
                if confirmed:
                    logger.warning(
                        "Ignoring confirmed=true without pending interaction for query=%r",
                        query[:200],
                    )
                envelope = agent.process_envelope(query, source="text")

            return jsonify(agent_response_payload(agent, query, envelope))
        except Exception as exc:
            logger.exception("Command error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/briefing", methods=["GET"])
    def get_briefing():
        """Return the startup briefing text. Called once on page load."""
        try:
            from backend.agent.workflows.briefing import build_startup_briefing

            agent = ensure_text_agent()
            # Mark as delivered so process() doesn't double-fire it
            if not getattr(agent, "_briefing_delivered", True):
                agent._briefing_delivered = True

            text = build_startup_briefing() or ""
            return jsonify({"success": True, "text": text, "speech": text})
        except Exception as exc:
            logger.exception("Briefing error")
            return jsonify({"success": False, "text": "", "speech": "", "error": str(exc)})

    @blueprint.route("/api/action/<action>", methods=["POST"])
    def execute_action(action: str):
        """Execute a dashboard quick action."""
        try:
            if action == "sleep":
                response = ensure_text_agent().process("go to sleep")
                return jsonify({"success": True, "response": response})

            if action == "copy":
                from backend.tools.clipboard import read_clipboard

                content = read_clipboard()
                if content:
                    preview = content[:200]
                    return jsonify({
                        "success": True,
                        "content": content,
                        "response": f"Clipboard: {preview}{'...' if len(content) > 200 else ''}",
                    })
                return jsonify({"success": True, "content": "", "response": "Clipboard is empty."})

            if action == "camera":
                result = dispatch_tool_for_api("open_app camera")
                return jsonify({
                    "success": result.get("success", False),
                    "response": "Opening camera." if result.get("success") else "Could not open camera.",
                })

            from backend.tools.system import get_brightness_level, get_volume_level

            actions = {
                "screenshot": lambda: dispatch_tool_for_api("screenshot take_screenshot"),
                "volume_up": lambda: dispatch_tool_for_api(
                    "system adjust_volume",
                    level=min(100, get_volume_level() + 10),
                ),
                "volume_down": lambda: dispatch_tool_for_api(
                    "system adjust_volume",
                    level=max(0, get_volume_level() - 10),
                ),
                "brightness_up": lambda: dispatch_tool_for_api(
                    "system adjust_brightness",
                    level=min(100, get_brightness_level() + 10),
                ),
                "brightness_down": lambda: dispatch_tool_for_api(
                    "system adjust_brightness",
                    level=max(0, get_brightness_level() - 10),
                ),
            }

            if action in actions:
                result = actions[action]()
                return jsonify({"success": result.get("success") if isinstance(result, dict) else True})

            return jsonify({"success": False, "error": "Unknown action"}), 400
        except Exception as exc:
            logger.exception("Action error")
            return jsonify({"success": False, "error": str(exc)}), 500

    return blueprint
