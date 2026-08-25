"""
FRIDAY GUI Automation Tools
Mouse clicks, text typing, keyboard hotkeys, and clipboard interactions via PyAutoGUI.
"""

import logging
import time
from typing import Any, Dict, List, Optional
import pyautogui
import pyperclip

logger = logging.getLogger(__name__)

# Configure PyAutoGUI safety
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.05


def click_mouse(x: Optional[int] = None, y: Optional[int] = None, clicks: int = 1, button: str = "left") -> Dict[str, Any]:
    """Click mouse at current position or specified (x, y) screen coordinates."""
    try:
        if x is not None and y is not None:
            pyautogui.click(x=x, y=y, clicks=clicks, button=button)
            msg = f"Clicked {button} button at ({x}, {y}) {clicks} time(s)"
        else:
            pyautogui.click(clicks=clicks, button=button)
            msg = f"Clicked {button} button at current cursor {clicks} time(s)"
        return {"success": True, "message": msg}
    except Exception as e:
        logger.error(f"Error clicking mouse: {e}")
        return {"success": False, "error": str(e)}


def type_text(text: str, press_enter: bool = False, use_clipboard: bool = False) -> Dict[str, Any]:
    """Type text into focused application (supports fast clipboard paste for Unicode/large texts)."""
    try:
        if use_clipboard or any(ord(c) > 127 for c in text):
            # Use clipboard paste for instant Unicode typing
            old_clip = pyperclip.paste()
            pyperclip.copy(text)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.05)
            if press_enter:
                pyautogui.press("enter")
            return {"success": True, "message": f"Pasted text via clipboard ({len(text)} chars)"}
        else:
            pyautogui.write(text, interval=0.01)
            if press_enter:
                pyautogui.press("enter")
            return {"success": True, "message": f"Typed text ({len(text)} chars)"}
    except Exception as e:
        logger.error(f"Error typing text: {e}")
        return {"success": False, "error": str(e)}


def press_hotkey(keys: List[str]) -> Dict[str, Any]:
    """Press a sequence of keyboard keys together (e.g. ['ctrl', 'c'] or ['win', 'd'])."""
    try:
        pyautogui.hotkey(*keys)
        return {"success": True, "message": f"Pressed hotkey: {'+'.join(keys)}"}
    except Exception as e:
        logger.error(f"Error pressing hotkey: {e}")
        return {"success": False, "error": str(e)}


def scroll_screen(steps: int) -> Dict[str, Any]:
    """Scroll vertically (positive = up, negative = down)."""
    try:
        pyautogui.scroll(steps * 100)
        direction = "up" if steps > 0 else "down"
        return {"success": True, "message": f"Scrolled {direction} {abs(steps)} step(s)"}
    except Exception as e:
        logger.error(f"Error scrolling screen: {e}")
        return {"success": False, "error": str(e)}


def get_clipboard() -> Dict[str, Any]:
    """Read current text from clipboard."""
    try:
        content = pyperclip.paste()
        return {"success": True, "content": content}
    except Exception as e:
        return {"success": False, "error": str(e)}


def set_clipboard(content: str) -> Dict[str, Any]:
    """Write text to clipboard."""
    try:
        pyperclip.copy(content)
        return {"success": True, "message": "Copied to clipboard"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def register_gui_tools(bridge: Any) -> None:
    """Register GUI automation tools into MCP bridge."""
    bridge.register_manual_tool(
        name="click_mouse",
        description="Click mouse at given coordinates or current cursor position",
        input_schema={
            "type": "object",
            "properties": {
                "x": {"type": "integer", "description": "Optional X coordinate"},
                "y": {"type": "integer", "description": "Optional Y coordinate"},
                "clicks": {"type": "integer", "default": 1},
                "button": {"type": "string", "enum": ["left", "right", "middle"], "default": "left"}
            }
        },
        handler=click_mouse,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="type_text",
        description="Type or paste text into the currently active window",
        input_schema={
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text to type or paste"},
                "press_enter": {"type": "boolean", "default": False},
                "use_clipboard": {"type": "boolean", "default": False}
            },
            "required": ["text"]
        },
        handler=type_text,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="press_hotkey",
        description="Trigger a keyboard shortcut (e.g. ['ctrl', 'c'], ['alt', 'tab'], ['win', 'd'])",
        input_schema={
            "type": "object",
            "properties": {
                "keys": {"type": "array", "items": {"type": "string"}, "description": "List of key names"}
            },
            "required": ["keys"]
        },
        handler=press_hotkey,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="scroll_screen",
        description="Scroll page up or down (positive = up, negative = down)",
        input_schema={
            "type": "object",
            "properties": {"steps": {"type": "integer", "description": "Number of scroll ticks"}},
            "required": ["steps"]
        },
        handler=scroll_screen,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="get_clipboard",
        description="Read the current text from system clipboard",
        input_schema={"type": "object", "properties": {}},
        handler=get_clipboard,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="set_clipboard",
        description="Copy text to system clipboard",
        input_schema={
            "type": "object",
            "properties": {"content": {"type": "string"}},
            "required": ["content"]
        },
        handler=set_clipboard,
        server_name="gui"
    )
