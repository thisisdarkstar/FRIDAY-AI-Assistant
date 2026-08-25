"""
FRIDAY Application & Window Management Tools
Launches desktop applications, enumerates open application windows, and manages window focus.
"""

import logging
import os
import subprocess
import time
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Common Windows App Aliases and URI Schemes
APP_ALIASES = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "cmd": "cmd.exe",
    "powershell": "powershell.exe",
    "terminal": "wt.exe",
    "explorer": "explorer.exe",
    "paint": "mspaint.exe",
    "settings": "ms-settings:",
    "taskmgr": "taskmgr.exe",
    "task manager": "taskmgr.exe",
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "msedge": "msedge.exe",
    "spotify": "spotify:",
    "code": "code.cmd",
    "vscode": "code.cmd",
    "word": "winword.exe",
    "excel": "excel.exe"
}


def launch_app(app_name_or_path: str) -> Dict[str, Any]:
    """Launch a Windows application by name, alias, or executable path."""
    try:
        clean_name = app_name_or_path.strip().lower()
        target = APP_ALIASES.get(clean_name, app_name_or_path.strip())

        logger.info(f"Launching application: {target}")
        if target.endswith(":") or target.startswith("http"):
            # URI protocol
            os.startfile(target)
        else:
            # Executable or shell launch
            subprocess.Popen(target, shell=True)

        return {"success": True, "message": f"Launched '{app_name_or_path}'", "target": target}
    except Exception as e:
        logger.error(f"Error launching application '{app_name_or_path}': {e}")
        return {"success": False, "error": str(e)}


def list_windows() -> Dict[str, Any]:
    """Enumerate all open, visible Windows with titles."""
    try:
        import pygetwindow as gw
        windows = []
        for w in gw.getAllWindows():
            if w.title and w.visible and w.width > 50 and w.height > 50:
                windows.append({
                    "title": w.title,
                    "x": w.left,
                    "y": w.top,
                    "width": w.width,
                    "height": w.height,
                    "is_active": w.isActive,
                    "is_minimized": w.isMinimized
                })

        return {"success": True, "count": len(windows), "windows": windows}
    except Exception as e:
        logger.error(f"Error listing windows: {e}")
        return {"success": False, "error": str(e), "windows": []}


def focus_window(title_keyword: str) -> Dict[str, Any]:
    """Find and bring an open window to the foreground by title keyword."""
    try:
        import pygetwindow as gw
        matching = [w for w in gw.getAllWindows() if title_keyword.lower() in w.title.lower() and w.visible]
        if not matching:
            return {"success": False, "error": f"No open window found matching '{title_keyword}'"}

        target = matching[0]
        if target.isMinimized:
            target.restore()
        target.activate()

        return {"success": True, "message": f"Focused window: '{target.title}'", "title": target.title}
    except Exception as e:
        logger.error(f"Error focusing window with title '{title_keyword}': {e}")
        return {"success": False, "error": str(e)}


def close_window(title_keyword: str) -> Dict[str, Any]:
    """Gracefully close an open window matching the title keyword."""
    try:
        import pygetwindow as gw
        matching = [w for w in gw.getAllWindows() if title_keyword.lower() in w.title.lower()]
        if not matching:
            return {"success": False, "error": f"No window found matching '{title_keyword}'"}

        target = matching[0]
        title = target.title
        target.close()
        return {"success": True, "message": f"Closed window: '{title}'"}
    except Exception as e:
        logger.error(f"Error closing window '{title_keyword}': {e}")
        return {"success": False, "error": str(e)}


def register_app_tools(bridge: Any) -> None:
    """Register application and window management tools into MCP bridge."""
    bridge.register_manual_tool(
        name="launch_app",
        description="Launch an application by name (e.g. notepad, calc, chrome, vscode, spotify) or full path",
        input_schema={
            "type": "object",
            "properties": {
                "app_name_or_path": {"type": "string", "description": "Application name or executable path"}
            },
            "required": ["app_name_or_path"]
        },
        handler=launch_app,
        server_name="apps"
    )

    bridge.register_manual_tool(
        name="list_windows",
        description="List all open and visible desktop application windows",
        input_schema={"type": "object", "properties": {}},
        handler=list_windows,
        server_name="apps"
    )

    bridge.register_manual_tool(
        name="focus_window",
        description="Bring an open window to the front by matching its title",
        input_schema={
            "type": "object",
            "properties": {
                "title_keyword": {"type": "string", "description": "Title or keyword to search for"}
            },
            "required": ["title_keyword"]
        },
        handler=focus_window,
        server_name="apps"
    )

    bridge.register_manual_tool(
        name="close_window",
        description="Close an application window matching the title keyword",
        input_schema={
            "type": "object",
            "properties": {
                "title_keyword": {"type": "string", "description": "Title or keyword of the window to close"}
            },
            "required": ["title_keyword"]
        },
        handler=close_window,
        server_name="apps"
    )
