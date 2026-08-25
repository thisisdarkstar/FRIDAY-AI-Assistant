"""
FRIDAY Desktop & OS Control Tools
Manages Windows audio volume, display brightness, window state, system power, and screenshots.
Automatically registers with MCP bridge.
"""

import logging
import os
import subprocess
import time
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


def set_volume(level: int) -> Dict[str, Any]:
    """Set Windows master volume level (0-100)."""
    try:
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
        from ctypes import cast, POINTER
        from comtypes import CLSCTX_ALL

        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        
        target = max(0, min(100, level)) / 100.0
        volume.SetMasterVolumeLevelScalar(target, None)
        return {"success": True, "message": f"Volume set to {level}%", "level": level}
    except Exception as e:
        logger.error(f"Error setting volume: {e}")
        return {"success": False, "error": str(e)}


def change_volume(delta: int) -> Dict[str, Any]:
    """Increase or decrease volume by delta (e.g., +10 or -10)."""
    try:
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
        from ctypes import cast, POINTER
        from comtypes import CLSCTX_ALL

        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        
        current = int(round(volume.GetMasterVolumeLevelScalar() * 100))
        target = max(0, min(100, current + delta))
        volume.SetMasterVolumeLevelScalar(target / 100.0, None)
        return {"success": True, "message": f"Volume changed to {target}%", "level": target}
    except Exception as e:
        logger.error(f"Error changing volume: {e}")
        return {"success": False, "error": str(e)}


def set_brightness(level: int) -> Dict[str, Any]:
    """Set display brightness level (0-100)."""
    try:
        import screen_brightness_control as sbc
        target = max(0, min(100, level))
        sbc.set_brightness(target)
        return {"success": True, "message": f"Brightness set to {target}%", "level": target}
    except Exception as e:
        logger.error(f"Error setting brightness: {e}")
        return {"success": False, "error": str(e)}


def take_screenshot(save_path: Optional[str] = None) -> Dict[str, Any]:
    """Capture a screenshot of the entire screen."""
    try:
        import pyautogui
        if not save_path:
            os.makedirs("data/screenshots", exist_ok=True)
            save_path = f"data/screenshots/screen_{int(time.time())}.png"
            
        img = pyautogui.screenshot()
        img.save(save_path)
        return {"success": True, "message": f"Screenshot saved to {save_path}", "path": save_path}
    except Exception as e:
        logger.error(f"Error taking screenshot: {e}")
        return {"success": False, "error": str(e)}


def launch_application(app_name: str) -> Dict[str, Any]:
    """Open or launch a desktop application or URL."""
    try:
        os.startfile(app_name)
        return {"success": True, "message": f"Launched {app_name}"}
    except Exception as e:
        # Try powershell start-process fallback
        try:
            subprocess.Popen(["powershell", "-Command", f"Start-Process '{app_name}'"])
            return {"success": True, "message": f"Launched {app_name} via PowerShell"}
        except Exception as e2:
            return {"success": False, "error": f"Failed to launch: {e2}"}


def register_desktop_tools(bridge: Any) -> None:
    """Register all desktop control tools into the MCP bridge."""
    bridge.register_manual_tool(
        name="set_volume",
        description="Set the master system volume level (0-100)",
        input_schema={
            "type": "object",
            "properties": {"level": {"type": "integer", "description": "Volume percentage (0-100)"}},
            "required": ["level"]
        },
        handler=set_volume,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="change_volume",
        description="Adjust system volume up or down by delta (e.g. +10, -10)",
        input_schema={
            "type": "object",
            "properties": {"delta": {"type": "integer", "description": "Amount to change volume by"}},
            "required": ["delta"]
        },
        handler=change_volume,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="set_brightness",
        description="Set display brightness (0-100)",
        input_schema={
            "type": "object",
            "properties": {"level": {"type": "integer", "description": "Brightness percentage (0-100)"}},
            "required": ["level"]
        },
        handler=set_brightness,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="take_screenshot",
        description="Capture a desktop screenshot and save to disk",
        input_schema={
            "type": "object",
            "properties": {"save_path": {"type": "string", "description": "Optional file path to save screenshot"}},
        },
        handler=take_screenshot,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="launch_application",
        description="Launch an application, file, or URL on Windows",
        input_schema={
            "type": "object",
            "properties": {"app_name": {"type": "string", "description": "Application executable or URL"}},
            "required": ["app_name"]
        },
        handler=launch_application,
        server_name="system"
    )
