"""
Clipboard Tools - Read, write, and history
"""

import logging
from typing import List, Any
from collections import deque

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
        except:
            return ""


def write_clipboard(text: str) -> bool:
    """Write text to clipboard."""
    global _last_clipboard
    try:
        import pyperclip
        pyperclip.copy(text)
        _last_clipboard = text
        if len(_clipboard_history) == 0 or _clipboard_history[-1] != text:
            _clipboard_history.append(text)
        return True
    except ImportError:
        try:
            import tkinter as tk
            root = tk.Tk()
            root.withdraw()
            root.clipboard_clear()
            root.clipboard_append(text)
            root.destroy()
            _last_clipboard = text
            return True
        except:
            return False


def get_clipboard_history() -> List[str]:
    """Get clipboard history."""
    return list(_clipboard_history)
