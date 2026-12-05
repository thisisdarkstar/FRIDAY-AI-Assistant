"""
FRIDAY Active Foreground Window Context
Uses Win32 APIs (<1 ms) to inspect the user's currently focused application and window title.
"""

import ctypes
import sys
from ctypes import wintypes
from typing import Any, Dict

user32 = ctypes.windll.user32 if sys.platform == "win32" else None


class _RECT(ctypes.Structure):
    _fields_ = [
        ("left", wintypes.LONG),
        ("top", wintypes.LONG),
        ("right", wintypes.LONG),
        ("bottom", wintypes.LONG),
    ]


def get_foreground_window_info() -> Dict[str, Any]:
    """Return title, class_name, pid, process_name, and rect for the active foreground window."""
    if not user32:
        return {"title": "", "class_name": "", "process_name": "", "pid": 0, "rect": (0, 0, 0, 0)}

    try:
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return {"title": "", "class_name": "", "process_name": "", "pid": 0, "rect": (0, 0, 0, 0)}

        length = user32.GetWindowTextLengthW(hwnd)
        title = ""
        if length > 0:
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            title = buf.value.strip()

        cls_buf = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(hwnd, cls_buf, 256)
        class_name = cls_buf.value.strip()

        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))

        proc_name = ""
        if pid.value:
            try:
                import psutil
                proc_name = psutil.Process(pid.value).name()
            except Exception:
                pass

        rect = _RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        w = max(0, rect.right - rect.left)
        h = max(0, rect.bottom - rect.top)

        return {
            "title": title,
            "class_name": class_name,
            "pid": int(pid.value),
            "process_name": proc_name,
            "rect": (rect.left, rect.top, w, h),
        }
    except Exception:
        return {"title": "", "class_name": "", "process_name": "", "pid": 0, "rect": (0, 0, 0, 0)}


def format_window_context_tag() -> str:
    """Return a concise single-line context tag for prompt injection, or '' if unavailable."""
    info = get_foreground_window_info()
    title = (info.get("title") or "").strip()
    proc = (info.get("process_name") or "").strip()
    if not title and not proc:
        return ""
    if "friday" in title.lower() or proc.lower() == "electron.exe":
        return ""
    if proc and title:
        return f'[Active Window: "{title[:100]}" ({proc})]'
    return f'[Active Window: "{(title or proc)[:100]}"]'
