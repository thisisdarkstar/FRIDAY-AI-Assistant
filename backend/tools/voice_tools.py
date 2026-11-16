"""
FRIDAY Voice & Speech Management Tools
Allows switching and querying active TTS voices through voice commands, chat, and MCP tool bridge.
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional
from backend.voice.kokoro_tts import kokoro_tts, AVAILABLE_VOICES
from backend.tools.mcp_bridge import MCPBridge, mcp_bridge

logger = logging.getLogger(__name__)


def switch_tts_voice(voice_name_or_id: str, **kwargs) -> Dict[str, Any]:
    """
    Switch the active Text-to-Speech (TTS) voice dynamically by name, locale, or ID.
    Examples: 'Prabhat', 'Neerja', 'Aria', 'Sonia', 'Guy', 'Jenny', 'Ryan', 'Natasha',
    'Indian male', 'British female', 'en-IN-PrabhatNeural'.
    """
    if not voice_name_or_id or not str(voice_name_or_id).strip():
        return {
            "success": False,
            "error": "Please provide a voice name, accent, or voice ID (e.g. 'Prabhat', 'Neerja', 'Aria', 'Sonia')."
        }

    matched = kokoro_tts.resolve_voice_by_name(str(voice_name_or_id).strip())
    if not matched:
        available_names = [v["name"] for v in AVAILABLE_VOICES[:6]]
        return {
            "success": False,
            "error": f"Could not find voice matching '{voice_name_or_id}'. Popular voices: {', '.join(available_names)}."
        }

    voice_id = matched["id"]
    voice_name = matched["name"]
    locale = matched.get("locale", "en")
    gender = matched.get("gender", "")

    kokoro_tts.set_voice(voice_id)

    # Broadcast WebSocket event to HUD so UI dropdown instantly reflects the new voice
    try:
        from backend.server.websocket_manager import ws_manager
        loop = asyncio.get_running_loop()
        loop.create_task(ws_manager.broadcast("voice_switched", {
            "voice_id": voice_id,
            "voice_name": voice_name,
            "locale": locale,
            "gender": gender
        }))
    except RuntimeError:
        pass
    except Exception:
        pass

    return {
        "success": True,
        "verified": True,
        "voice_id": voice_id,
        "voice_name": voice_name,
        "locale": locale,
        "gender": gender,
        "message": f"Voice switched to {voice_name} ({locale}). How do I sound?",
        "data": {"voice_id": voice_id, "voice_name": voice_name, "locale": locale, "gender": gender},
        "error_code": None
    }


def list_tts_voices(**kwargs) -> Dict[str, Any]:
    """List all available TTS voices with their names, accents/locales, and descriptions."""
    return {
        "success": True,
        "verified": True,
        "current_voice": kokoro_tts.current_voice,
        "voices": AVAILABLE_VOICES,
        "message": f"Found {len(AVAILABLE_VOICES)} available TTS voices.",
        "data": {"current_voice": kokoro_tts.current_voice, "voices": AVAILABLE_VOICES},
        "error_code": None
    }


def get_current_tts_voice(**kwargs) -> Dict[str, Any]:
    """Get the currently active TTS voice profile."""
    matched = next((v for v in AVAILABLE_VOICES if v["id"] == kokoro_tts.current_voice), None)
    profile = matched or {"id": kokoro_tts.current_voice, "name": "Custom"}
    return {
        "success": True,
        "verified": True,
        "voice_id": kokoro_tts.current_voice,
        "current_voice_id": kokoro_tts.current_voice,
        "profile": profile,
        "message": f"Active voice is {profile.get('name', 'Custom')} ({kokoro_tts.current_voice}).",
        "data": {"voice_id": kokoro_tts.current_voice, "profile": profile},
        "error_code": None
    }


def register_voice_tools(bridge: MCPBridge = mcp_bridge) -> None:
    """Register voice management tools into the MCP bridge."""
    bridge.register_manual_tool(
        name="switch_tts_voice",
        description="Switch the active AI assistant speech/TTS voice by name, accent, or ID (e.g. 'Prabhat', 'Neerja', 'Aria', 'Sonia', 'Guy', 'Indian male', 'British female').",
        input_schema={
            "type": "object",
            "properties": {
                "voice_name_or_id": {
                    "type": "string",
                    "description": "Name of the voice, accent description, or ID (e.g. 'Prabhat', 'Neerja', 'Sonia', 'Aria', 'Indian male', 'en-IN-PrabhatNeural')."
                }
            },
            "required": ["voice_name_or_id"]
        },
        handler=switch_tts_voice
    )

    bridge.register_manual_tool(
        name="list_tts_voices",
        description="List all available speech synthesis voices with details on accents and gender.",
        input_schema={
            "type": "object",
            "properties": {}
        },
        handler=list_tts_voices
    )

    bridge.register_manual_tool(
        name="get_current_tts_voice",
        description="Get information about the currently active speech synthesis voice.",
        input_schema={
            "type": "object",
            "properties": {}
        },
        handler=get_current_tts_voice
    )
