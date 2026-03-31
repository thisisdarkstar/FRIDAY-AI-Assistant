"""
Automation Tools - Mouse and keyboard control
"""

import logging
import time

logger = logging.getLogger(__name__)


def mouse_click(x: int = None, y: int = None) -> dict:
    """Click at position or current position."""
    try:
        import pyautogui
        if x is not None and y is not None:
            pyautogui.click(x, y)
        else:
            pyautogui.click()
        return {"success": True, "action": "click", "x": x, "y": y}
    except Exception as e:
        return {"success": False, "error": str(e)}


def mouse_double_click(x: int = None, y: int = None) -> dict:
    """Double click at position."""
    try:
        import pyautogui
        if x is not None and y is not None:
            pyautogui.doubleClick(x, y)
        else:
            pyautogui.doubleClick()
        return {"success": True, "action": "double_click", "x": x, "y": y}
    except Exception as e:
        return {"success": False, "error": str(e)}


def mouse_right_click(x: int = None, y: int = None) -> dict:
    """Right click at position."""
    try:
        import pyautogui
        if x is not None and y is not None:
            pyautogui.rightClick(x, y)
        else:
            pyautogui.rightClick()
        return {"success": True, "action": "right_click", "x": x, "y": y}
    except Exception as e:
        return {"success": False, "error": str(e)}


def mouse_move(x: int, y: int, duration: float = 0) -> dict:
    """Move mouse to position."""
    try:
        import pyautogui
        pyautogui.moveTo(x, y, duration=duration)
        return {"success": True, "action": "move", "x": x, "y": y}
    except Exception as e:
        return {"success": False, "error": str(e)}


def type_text(text: str, interval: float = 0) -> dict:
    """Type text."""
    try:
        import pyautogui
        pyautogui.write(text, interval=interval)
        return {"success": True, "action": "type", "text": text}
    except Exception as e:
        return {"success": False, "error": str(e)}


def press_key(key: str) -> dict:
    """Press a single key."""
    try:
        import pyautogui
        pyautogui.press(key)
        return {"success": True, "action": "press", "key": key}
    except Exception as e:
        return {"success": False, "error": str(e)}


def press_hotkey(*keys) -> dict:
    """Press hotkey combination (e.g., 'ctrl', 'c')."""
    try:
        import pyautogui
        pyautogui.hotkey(*keys)
        return {"success": True, "action": "hotkey", "keys": list(keys)}
    except Exception as e:
        return {"success": False, "error": str(e)}
