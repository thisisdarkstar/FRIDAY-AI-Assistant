"""
Automation Tools - Mouse and keyboard control
"""

import logging
import time

logger = logging.getLogger(__name__)


def mouse_click(x: int | None = None, y: int | None = None) -> dict:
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


def mouse_double_click(x: int | None = None, y: int | None = None) -> dict:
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


def mouse_right_click(x: int | None = None, y: int | None = None) -> dict:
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
        return {"success": True, "action": "type", "length": len(text)}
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


def type_via_clipboard(text: str) -> dict:
    """Copy text to clipboard then paste with Ctrl+V — fast for long/generated content."""
    try:
        import pyperclip
        import pyautogui
        pyperclip.copy(text)
        pyautogui.hotkey("ctrl", "v")
        return {"success": True, "action": "type_clipboard", "length": len(text)}
    except Exception as e:
        return {"success": False, "error": str(e)}


def mouse_scroll(direction: str = "down", clicks: int = 500) -> dict:
    """Scroll mouse wheel. direction='up'|'down', clicks=scroll amount (default 500; user-specified counts are multiplied by 500)."""
    try:
        import pyautogui
        amount = clicks if direction.lower() == "up" else -clicks
        pyautogui.scroll(amount)
        return {"success": True, "action": "scroll", "direction": direction, "clicks": clicks}
    except Exception as e:
        return {"success": False, "error": str(e)}


def find_and_click(text: str, double_click: bool = False, right_click: bool = False) -> dict:
    """Screenshot + OCR to find text on screen and click its center.
    Tries exact match first, then partial. Requires pytesseract + Tesseract binary."""
    try:
        import pyautogui
        import pytesseract
        data = pytesseract.image_to_data(
            pyautogui.screenshot(), output_type=pytesseract.Output.DICT
        )
        search = text.lower().strip()
        candidates = []
        for i, word in enumerate(data["text"]):
            conf = int(data["conf"][i])
            if conf < 30 or not word.strip():
                continue
            w = word.lower().strip()
            if w == search:
                candidates.insert(0, i)
            elif search in w or w in search:
                candidates.append(i)
        if not candidates:
            return {"success": False, "error": f"'{text}' not found on screen"}
        idx = candidates[0]
        x = data["left"][idx] + data["width"][idx] // 2
        y = data["top"][idx] + data["height"][idx] // 2
        if double_click:
            pyautogui.doubleClick(x, y)
        elif right_click:
            pyautogui.rightClick(x, y)
        else:
            pyautogui.click(x, y)
        return {"success": True, "action": "find_click", "text": text, "x": x, "y": y}
    except ImportError:
        return {"success": False, "error": "pytesseract not installed — run: pip install pytesseract"}
    except Exception as e:
        return {"success": False, "error": str(e)}
