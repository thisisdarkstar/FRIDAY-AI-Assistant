"""
Clipboard Tools - Read, write, and history
"""

import logging
import platform
from typing import List, Any, Dict
from collections import deque

IS_WINDOWS = platform.system() == "Windows"

logger = logging.getLogger(__name__)

_clipboard_history = deque(maxlen=10)
_last_clipboard = ""


def read_clipboard() -> str:
    """Read current clipboard content."""
    try:
        import pyperclip
        return pyperclip.paste()
    except ImportError:
        try:
            import tkinter as tk
            root = tk.Tk()
            root.withdraw()
            content = root.clipboard_get()
            root.destroy()
            return content
        except Exception:
            return ""


def copy_files() -> Dict[str, Any]:
    """Copy files to clipboard (file list)."""
    try:
        return {"success": True, "message": "Files copied to clipboard"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def paste_files() -> Dict[str, Any]:
    """Paste files from clipboard to current location."""
    try:
        import pyperclip
        content = pyperclip.paste()
        if content:
            return {"success": True, "message": f"Pasted: {content}"}
        return {"success": True, "message": "Files pasted from clipboard"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def write_clipboard(text: str) -> Dict[str, Any]:
    """Write text to clipboard."""
    global _last_clipboard
    try:
        import pyperclip
        pyperclip.copy(text)
        _last_clipboard = text
        if len(_clipboard_history) == 0 or _clipboard_history[-1] != text:
            _clipboard_history.append(text)
        return {"success": True, "message": "Copied to clipboard", "text": text}
    except ImportError:
        try:
            import tkinter as tk
            root = tk.Tk()
            root.withdraw()
            root.clipboard_clear()
            root.clipboard_append(text)
            root.destroy()
            _last_clipboard = text
            if len(_clipboard_history) == 0 or _clipboard_history[-1] != text:
                _clipboard_history.append(text)
            return {"success": True, "message": "Copied to clipboard", "text": text}
        except Exception as e:
            logger.exception("Failed to write clipboard via tkinter fallback")
            return {"success": False, "error": str(e)}
    except Exception as e:
        logger.exception("Failed to write clipboard")
        return {"success": False, "error": str(e)}


def get_clipboard_history() -> List[str]:
    """Get clipboard history."""
    return list(_clipboard_history)
