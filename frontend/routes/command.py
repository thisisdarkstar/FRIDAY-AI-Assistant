"""Command execution and dashboard quick-action API routes."""

from __future__ import annotations

import logging
import threading
from typing import Callable

from flask import Blueprint, jsonify, request

logger = logging.getLogger(__name__)

AgentProvider = Callable[[], object]
AgentResponsePayload = Callable[[object, str, dict], dict]
DispatchTool = Callable[..., dict]

_command_cancel_event = threading.Event()


def _reset_cancel():
    _command_cancel_event.clear()


def _is_cancelled() -> bool:
    return _command_cancel_event.is_set()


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

            _reset_cancel()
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

            if _is_cancelled():
                return jsonify({"success": False, "error": "Cancelled"}), 499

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

    @blueprint.route("/api/command/cancel", methods=["POST"])
    def cancel_command():
        """Cancel the currently executing command."""
        _command_cancel_event.set()
        from backend.core.tts import stop_current
        stop_current()
        logger.info("Command cancelled via /api/command/cancel")
        return jsonify({"success": True, "response": "Command cancelled."})

    @blueprint.route("/api/actions", methods=["POST"])
    def execute_batch_actions():
        """Execute multiple quick actions in a single request."""
        try:
            data = request.get_json() or {}
            actions = data.get("actions", [])
            if not actions or not isinstance(actions, list):
                return jsonify({"success": False, "error": "Actions list required"}), 400

            results = []
            for action_item in actions:
                if isinstance(action_item, str):
                    action_name = action_item
                    action_kwargs = {}
                elif isinstance(action_item, dict):
                    action_name = action_item.get("action", "")
                    action_kwargs = {k: v for k, v in action_item.items() if k != "action"}
                else:
                    results.append({"action": str(action_item), "success": False, "error": "Invalid action"})
                    continue

                result = dispatch_tool_for_api(action_name, **action_kwargs)
                results.append({
                    "action": action_name,
                    "success": result.get("success", False) if isinstance(result, dict) else True,
                    "error": result.get("error") if isinstance(result, dict) else None,
                })

            return jsonify({"success": True, "results": results})
        except Exception as exc:
            logger.exception("Batch actions error")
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
