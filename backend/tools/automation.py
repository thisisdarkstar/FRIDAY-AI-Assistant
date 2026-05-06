"""
Automation Tools - Mouse and keyboard control
"""

import logging
import os
import time
from pathlib import Path

logger = logging.getLogger(__name__)


def resolve_tesseract_command() -> str | None:
    """Return the configured Tesseract executable path, if any."""
    configured = (
        os.getenv("TESSERACT_CMD", "").strip()
        or os.getenv("PYTESSERACT_TESSERACT_CMD", "").strip()
    )
    if not configured:
        tesseract_path = os.getenv("TESSERACT_PATH", "").strip()
        if tesseract_path:
            path = Path(tesseract_path)
            configured = str(path / "tesseract.exe") if path.is_dir() else str(path)
    return configured or None


def _configure_tesseract_binary(pytesseract_module) -> str | None:
    """Point pytesseract at a configured binary without requiring PATH edits."""
    configured = resolve_tesseract_command()
    if configured:
        pytesseract_module.pytesseract.tesseract_cmd = configured
        return configured
    return None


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


def type_via_clipboard(text: str, restore_clipboard: bool = True) -> dict:
    """Paste text through the clipboard, preserving the previous clipboard when possible."""
    try:
        import pyperclip
        import pyautogui
        previous = None
        if restore_clipboard:
            try:
                previous = pyperclip.paste()
            except Exception:
                previous = None
        pyperclip.copy(text)
        pyautogui.hotkey("ctrl", "v")
        if restore_clipboard and previous is not None:
            time.sleep(0.05)
            pyperclip.copy(previous)
        return {
            "success": True,
            "action": "type_clipboard",
            "length": len(text),
            "clipboard_restored": restore_clipboard and previous is not None,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


MAX_SCROLL_CLICKS = 1500
DEFAULT_SCROLL_CLICKS = 500

def mouse_scroll(direction: str = "down", clicks: int = DEFAULT_SCROLL_CLICKS) -> dict:
    """Scroll mouse wheel. direction='up'|'down', clicks=number of scroll steps."""
    try:
        import pyautogui
        normalized_direction = (direction or "down").strip().lower()
        if normalized_direction not in {"up", "down"}:
            return {"success": False, "error": "Scroll direction must be 'up' or 'down'"}

        try:
            requested_clicks = int(clicks)
        except (TypeError, ValueError):
            return {"success": False, "error": "Scroll clicks must be a number"}

        bounded_clicks = max(1, min(MAX_SCROLL_CLICKS, requested_clicks))
        amount = bounded_clicks if normalized_direction == "up" else -bounded_clicks
        pyautogui.scroll(amount)
        return {
            "success": True,
            "action": "scroll",
            "direction": normalized_direction,
            "clicks": bounded_clicks,
            "requested_clicks": requested_clicks,
            "clamped": bounded_clicks != requested_clicks,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def find_and_click(
    text: str,
    double_click: bool = False,
    right_click: bool = False,
    preview: bool = False,
) -> dict:
    """Screenshot + OCR to find text on screen and click its center.
    Tries exact match first, then partial. Requires pytesseract + Tesseract binary."""
    search = (text or "").lower().strip()
    if not search:
        return {"success": False, "error": "No screen text target provided"}

    try:
        import pyautogui
        import pytesseract
        _configure_tesseract_binary(pytesseract)
        data = pytesseract.image_to_data(
            pyautogui.screenshot(), output_type=pytesseract.Output.DICT
        )
        candidates = []
        for i, word in enumerate(data["text"]):
            try:
                conf = float(data["conf"][i])
            except (TypeError, ValueError):
                continue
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
        left = int(data["left"][idx])
        top = int(data["top"][idx])
        width = int(data["width"][idx])
        height = int(data["height"][idx])
        confidence = float(data["conf"][idx])
        x = left + width // 2
        y = top + height // 2

        if hasattr(pyautogui, "size"):
            screen_width, screen_height = pyautogui.size()
            if not (0 <= x < screen_width and 0 <= y < screen_height):
                return {
                    "success": False,
                    "error": f"Target '{text}' is outside the visible screen bounds",
                    "text": text,
                    "x": x,
                    "y": y,
                    "screen_width": screen_width,
                    "screen_height": screen_height,
                }

        candidate = {
            "text": text,
            "matched_text": data["text"][idx],
            "confidence": confidence,
            "x": x,
            "y": y,
            "box": {"left": left, "top": top, "width": width, "height": height},
        }
        if preview:
            return {
                "success": True,
                "action": "find_click_preview",
                "preview": True,
                **candidate,
            }

        if double_click:
            pyautogui.doubleClick(x, y)
        elif right_click:
            pyautogui.rightClick(x, y)
        else:
            pyautogui.click(x, y)
        return {"success": True, "action": "find_click", **candidate}
    except ImportError:
        return {"success": False, "error": "pytesseract not installed — run: pip install pytesseract"}
    except Exception as e:
        return {"success": False, "error": str(e)}
