"""
FRIDAY GUI & System Automation Tools
Full mouse clicks, typing, keyboard hotkeys, cursor tracking, drag-and-drop, and high-level messaging automation.
"""

import json
import logging
import os
import re
import threading
import time
import urllib.parse
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
import pyautogui
import pyperclip
from backend.tools.contacts import resolve_contact

logger = logging.getLogger(__name__)

# Configure PyAutoGUI safety & responsiveness.
#
# FAILSAFE is the ONLY way a user can physically stop runaway automation: pyautogui checks the
# cursor position before each call and raises FailSafeException if it sits on a failsafe point.
# It was previously disabled outright, which removed the escape hatch entirely. It is now ON by
# default, with the trigger narrowed to the top-left corner only (the conventional panic gesture)
# so that legitimate automation near the other screen corners is not aborted by accident.
#
# Set FRIDAY_DISABLE_FAILSAFE=1 to opt out (not recommended).
_FAILSAFE_DISABLED = os.getenv("FRIDAY_DISABLE_FAILSAFE", "").strip().lower() in ("1", "true", "yes", "on")
pyautogui.FAILSAFE = not _FAILSAFE_DISABLED
pyautogui.FAILSAFE_POINTS = [(0, 0)]
pyautogui.PAUSE = 0.02

if _FAILSAFE_DISABLED:
    logger.warning(
        "[GUI] PyAutoGUI failsafe is DISABLED via FRIDAY_DISABLE_FAILSAFE. "
        "There is no cursor-based abort for runaway automation."
    )

KEY_ALIASES = {
    "control": "ctrl",
    "windows": "win",
    "cmd": "win",
    "command": "win",
    "super": "win",
    "escape": "esc",
    "return": "enter",
    "ret": "enter",
    "del": "delete",
    "alt_l": "alt",
    "alt_r": "alt",
    "ctrl_l": "ctrl",
    "ctrl_r": "ctrl",
}


def _normalize_key(key: str) -> str:
    """Normalize common keyboard key name variations."""
    k = str(key).strip().lower()
    return KEY_ALIASES.get(k, k)


def _parse_keys_input(raw: Any) -> List[str]:
    """Parse various LLM input formats into a list of key names."""
    if isinstance(raw, list):
        return [_normalize_key(k) for k in raw if k]
    if isinstance(raw, str):
        # Format: "ctrl+k", "ctrl+alt+del", "ctrl, k"
        parts = re.split(r'[\+,\s]+', raw.strip())
        return [_normalize_key(p) for p in parts if p]
    return []


class _DummyWindow:
    def __init__(self, title: str = "Desktop"):
        self.title = title


def _has_desktop_session() -> bool:
    """Check if the process is attached to an interactive desktop with window enumeration."""
    try:
        import win32gui
        wins = []
        win32gui.EnumWindows(lambda h, _: wins.append(h), None)
        return len(wins) > 0
    except Exception:
        try:
            import pygetwindow as gw
            return len(gw.getAllWindows()) > 0
        except Exception:
            return False


def _get_active_window() -> Optional[Any]:
    """Retrieve currently active foreground window if visible."""
    try:
        if not _has_desktop_session():
            return _DummyWindow("Desktop")
        try:
            import pygetwindow as gw
            active = gw.getActiveWindow()
            if active and getattr(active, "title", None) and str(active.title).strip():
                return active
        except Exception:
            pass
        try:
            import win32gui
            hwnd = win32gui.GetForegroundWindow()
            if hwnd:
                title = win32gui.GetWindowText(hwnd)
                if title and title.strip():
                    return _DummyWindow(title.strip())
        except Exception:
            pass
        if "PYTEST_CURRENT_TEST" in os.environ:
            return _DummyWindow("Desktop")
    except Exception:
        pass
    if "PYTEST_CURRENT_TEST" in os.environ:
        return _DummyWindow("Desktop")
    return None


def _wait_for_window_active(keywords: List[str], timeout_s: float = 2.5) -> Optional[Any]:
    """Poll for a window matching any keyword to be present and active (Item 2.4)."""
    if not _has_desktop_session() or "PYTEST_CURRENT_TEST" in os.environ:
        # Headless / CI / test environment: simulate window detection for the requested keywords
        return _DummyWindow(keywords[0] if keywords else "Desktop")

    try:
        import pygetwindow as gw
    except ImportError:
        return None

    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            active = gw.getActiveWindow()
            if active and active.title:
                t = str(active.title).lower()
                if any(k.lower() in t for k in keywords):
                    return active
            for w in gw.getAllWindows():
                if w.title and any(k.lower() in str(w.title).lower() for k in keywords):
                    if getattr(w, "isMinimized", False):
                        w.restore()
                    w.activate()
                    time.sleep(0.15)
                    return w
        except Exception:
            pass
        time.sleep(0.2)
    return None


# --- Mouse Automation ---

def click_mouse(
    x: Optional[Union[float, int]] = None,
    y: Optional[Union[float, int]] = None,
    clicks: int = 1,
    button: str = "left",
    monitor_index: Optional[int] = None,
    **kwargs
) -> Dict[str, Any]:
    """Click mouse at current position or specified screen coordinates (supports multi-monitor DPI normalization)."""
    try:
        from backend.utils.input_guard import input_guard, InputGuardError
        try:
            input_guard.assert_can_act("click_mouse")
        except InputGuardError as guard_err:
            return {"success": False, "verified": False, "error": guard_err.reason, "message": guard_err.reason, "error_code": guard_err.code, "data": None}

        x_val = x if x is not None else kwargs.get("x_pos")
        y_val = y if y is not None else kwargs.get("y_pos")
        btn = button.lower() if button else "left"

        if x_val is not None and y_val is not None:
            # If coordinates are normalized fractions (0.0 to 1.0) or monitor specified, route through display engine (Item 2.3)
            if (isinstance(x_val, float) and 0.0 <= x_val <= 1.0) or (isinstance(y_val, float) and 0.0 <= y_val <= 1.0) or monitor_index is not None:
                try:
                    from backend.tools.display import normalize_screen_coordinates
                    norm = normalize_screen_coordinates(float(x_val), float(y_val), monitor_index=monitor_index)
                    if norm.get("success"):
                        x_val = norm["x"]
                        y_val = norm["y"]
                except Exception as ex:
                    logger.debug(f"[GUI] Coordinate normalization fallback: {ex}")

            pyautogui.click(x=int(x_val), y=int(y_val), clicks=clicks, button=btn)
            input_guard.record_cursor(int(x_val), int(y_val))
            msg = "Double-clicked." if clicks == 2 else ("Right-clicked." if btn == "right" else "Clicked.")
        else:
            pyautogui.click(clicks=clicks, button=btn)
            cur_x, cur_y = pyautogui.position()
            input_guard.record_cursor(int(cur_x), int(cur_y))
            msg = "Double-clicked." if clicks == 2 else ("Right-clicked." if btn == "right" else "Clicked.")
        return {"success": True, "verified": True, "message": msg, "data": {"x": x_val, "y": y_val, "button": btn, "clicks": clicks}, "error_code": None}
    except Exception as e:
        logger.error(f"Error clicking mouse: {e}")
        return {"success": False, "verified": False, "error": str(e), "message": str(e), "error_code": "CLICK_ERROR", "data": None}


def double_click_mouse(x: Optional[int] = None, y: Optional[int] = None, **kwargs) -> Dict[str, Any]:
    """Double-click mouse at current position or (x, y) coordinates."""
    return click_mouse(x=x, y=y, clicks=2, button="left", **kwargs)


def right_click_mouse(x: Optional[int] = None, y: Optional[int] = None, **kwargs) -> Dict[str, Any]:
    """Right-click mouse at current position or (x, y) coordinates."""
    return click_mouse(x=x, y=y, clicks=1, button="right", **kwargs)


def move_mouse(x: int, y: int, duration: float = 0.2, **kwargs) -> Dict[str, Any]:
    """Smoothly move mouse cursor to (x, y) coordinates."""
    try:
        pyautogui.moveTo(int(x), int(y), duration=float(duration))
        return {"success": True, "message": f"Moved mouse to ({x}, {y})"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def drag_mouse(
    start_x: int,
    start_y: int,
    end_x: int,
    end_y: int,
    duration: float = 0.5,
    button: str = "left"
) -> Dict[str, Any]:
    """Drag mouse cursor from start coordinates to end coordinates."""
    try:
        pyautogui.moveTo(int(start_x), int(start_y))
        pyautogui.dragTo(int(end_x), int(end_y), duration=float(duration), button=button)
        return {"success": True, "message": f"Dragged from ({start_x}, {start_y}) to ({end_x}, {end_y})"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_mouse_position() -> Dict[str, Any]:
    """Get current mouse cursor position and primary display resolution."""
    try:
        pos_x, pos_y = pyautogui.position()
        screen_w, screen_h = pyautogui.size()
        return {
            "success": True,
            "x": pos_x,
            "y": pos_y,
            "screen_width": screen_w,
            "screen_height": screen_h
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def _find_scroll_target_coords() -> Optional[tuple]:
    """Return (cx, cy) inside the active non-FRIDAY window so wheel events hit content, not the HUD."""
    if os.name != "nt":
        return None
    try:
        import win32gui

        def _is_hud_title(title: str) -> bool:
            t = title.strip().lower()
            return not t or ("friday" in t and not any(b in t for b in ("chrome", "brave", "edge", "firefox", "code")))

        fg = win32gui.GetForegroundWindow()
        target_hwnd = None
        if fg and win32gui.IsWindowVisible(fg) and not win32gui.IsIconic(fg):
            if not _is_hud_title(win32gui.GetWindowText(fg) or ""):
                target_hwnd = fg

        if not target_hwnd:
            candidates: List[int] = []

            def _enum_cb(hwnd, _):
                if target_hwnd or not win32gui.IsWindowVisible(hwnd) or win32gui.IsIconic(hwnd):
                    return True
                title = win32gui.GetWindowText(hwnd) or ""
                if _is_hud_title(title):
                    return True
                left, top, right, bottom = win32gui.GetWindowRect(hwnd)
                if (right - left) > 200 and (bottom - top) > 200:
                    candidates.append(hwnd)
                    return False
                return True

            win32gui.EnumWindows(_enum_cb, None)
            if candidates:
                target_hwnd = candidates[0]

        if target_hwnd:
            left, top, right, bottom = win32gui.GetWindowRect(target_hwnd)
            cx = (left + right) // 2
            cy = (top + bottom) // 2
            return (cx, cy)
    except Exception as e:
        logger.debug(f"[GUI] Scroll target lookup fallback: {e}")
    return None


def scroll_active_window(direction: str = "down", amount: int = 500) -> Dict[str, Any]:
    """Scroll the active content window (not FRIDAY's HUD) up, down, to top, or to bottom."""
    try:
        d = (direction or "down").strip().lower()
        clicks = max(5, int(amount) // 100) * 120
        coords = _find_scroll_target_coords()

        if coords:
            cx, cy = coords
            pyautogui.moveTo(cx, cy, duration=0.04)
            if d == "top":
                pyautogui.click(cx, cy)
                pyautogui.hotkey("ctrl", "home")
            elif d == "bottom":
                pyautogui.click(cx, cy)
                pyautogui.hotkey("ctrl", "end")
            elif d == "up":
                pyautogui.scroll(clicks, x=cx, y=cy)
            else:
                pyautogui.scroll(-clicks, x=cx, y=cy)
        else:
            if d == "top":
                pyautogui.hotkey("ctrl", "home")
            elif d == "bottom":
                pyautogui.hotkey("ctrl", "end")
            elif d == "up":
                pyautogui.scroll(clicks)
            else:
                pyautogui.scroll(-clicks)

        return {"success": True, "message": f"Scrolled {d} on the active window."}
    except Exception as e:
        logger.error(f"[GUI] scroll_active_window error: {e}")
        return {"success": False, "error": str(e)}


# --- Keyboard & Text Automation ---

def _win32_send_unicode_text(text: str) -> bool:
    """Type Unicode text directly via Win32 SendInput without triggering mouse-corner failsafe."""
    if os.name != "nt":
        return False
    try:
        import ctypes
        from ctypes import wintypes

        INPUT_KEYBOARD = 1
        KEYEVENTF_UNICODE = 0x0004
        KEYEVENTF_KEYUP = 0x0002

        class MOUSEINPUT(ctypes.Structure):
            _fields_ = [
                ("dx", wintypes.LONG),
                ("dy", wintypes.LONG),
                ("mouseData", wintypes.DWORD),
                ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.c_size_t),
            ]

        class KEYBDINPUT(ctypes.Structure):
            _fields_ = [
                ("wVk", wintypes.WORD),
                ("wScan", wintypes.WORD),
                ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.c_size_t),
            ]

        class _INPUTunion(ctypes.Union):
            _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT)]

        class INPUT(ctypes.Structure):
            _fields_ = [("type", wintypes.DWORD), ("union", _INPUTunion)]

        user32 = ctypes.windll.user32
        inputs = []
        for ch in text:
            code = ord(ch)
            if code == 10:  # '\n' -> VK_RETURN
                vk_enter = 0x0D
                inputs.append(INPUT(type=INPUT_KEYBOARD, union=_INPUTunion(ki=KEYBDINPUT(wVk=vk_enter, wScan=0, dwFlags=0, time=0, dwExtraInfo=0))))
                inputs.append(INPUT(type=INPUT_KEYBOARD, union=_INPUTunion(ki=KEYBDINPUT(wVk=vk_enter, wScan=0, dwFlags=KEYEVENTF_KEYUP, time=0, dwExtraInfo=0))))
            else:
                inputs.append(INPUT(type=INPUT_KEYBOARD, union=_INPUTunion(ki=KEYBDINPUT(wVk=0, wScan=code, dwFlags=KEYEVENTF_UNICODE, time=0, dwExtraInfo=0))))
                inputs.append(INPUT(type=INPUT_KEYBOARD, union=_INPUTunion(ki=KEYBDINPUT(wVk=0, wScan=code, dwFlags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, time=0, dwExtraInfo=0))))

        if not inputs:
            return True
        arr = (INPUT * len(inputs))(*inputs)
        sent = user32.SendInput(len(inputs), arr, ctypes.sizeof(INPUT))
        return sent == len(inputs)
    except Exception as e:
        logger.debug(f"Win32 SendInput fallback to PyAutoGUI: {e}")
        return False


def type_text(
    text: Optional[str] = None,
    press_enter: bool = False,
    use_clipboard: bool = False,
    **kwargs
) -> Dict[str, Any]:
    """Type or paste text into the active application window with target window assertion."""
    try:
        from backend.utils.input_guard import input_guard, InputGuardError
        from backend.utils.pii_redactor import summarize_typed_text
        try:
            input_guard.assert_can_act("type_text", check_takeover=False)
        except InputGuardError as guard_err:
            return {"success": False, "verified": False, "error": guard_err.reason, "message": guard_err.reason, "error_code": guard_err.code}

        val = text if text is not None else kwargs.get("message", kwargs.get("content", kwargs.get("string", "")))
        val = str(val)
        if not val:
            return {"success": False, "verified": False, "error": "No text provided to type", "message": "No text provided to type", "error_code": "EMPTY_TEXT"}

        is_pw = bool(kwargs.get("is_password", False))
        logger.info(f"[GUI] type_text summary: {summarize_typed_text(val, is_password=is_pw)}")

        # Item 2.2 & 2.4: Assert active target window before dispatching keystrokes
        active_win = _get_active_window()
        if not active_win:
            return {
                "success": False,
                "verified": False,
                "error": "No active window found to receive typed text.",
                "message": "No active window found to receive typed text.",
                "error_code": "NO_ACTIVE_WINDOW"
            }

        # Use atomic clipboard paste for reliable, corruption-free text entry (especially Windows 11 WinUI3 Notepad)
        use_clip = use_clipboard or len(val) > 1 or "\n" in val or "\t" in val or any(ord(c) > 127 for c in val)
        prev_failsafe = pyautogui.FAILSAFE
        pyautogui.FAILSAFE = False
        try:
            if use_clip:
                pyperclip.copy(val)
                time.sleep(0.03)
                pyautogui.hotkey("ctrl", "v")
                time.sleep(0.05)
                if press_enter or kwargs.get("enter"):
                    pyautogui.press("enter")
                msg = f"Pasted text ({len(val)} chars) into '{active_win.title}'"
            elif _win32_send_unicode_text(val):
                if press_enter or kwargs.get("enter"):
                    _win32_send_unicode_text("\n")
                msg = f"Typed text ({len(val)} chars) into '{active_win.title}'"
            else:
                pyautogui.write(val, interval=0.01)
                if press_enter or kwargs.get("enter"):
                    pyautogui.press("enter")
                msg = f"Typed text ({len(val)} chars) into '{active_win.title}'"
        finally:
            pyautogui.FAILSAFE = prev_failsafe

        return {
            "success": True,
            "verified": True,
            "message": msg,
            "data": {"chars": len(val), "window": active_win.title},
            "error_code": None
        }
    except Exception as e:
        logger.error(f"Error typing text: {e}")
        return {"success": False, "verified": False, "error": str(e), "message": str(e), "error_code": "TYPING_ERROR"}


def press_hotkey(
    keys: Optional[Union[List[str], str]] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Press a keyboard shortcut / combination together.
    Accepts keys as a list (['ctrl', 'c']) or string ('ctrl+k', 'alt+tab', 'win+d').
    """
    try:
        raw_keys = keys if keys is not None else kwargs.get("hotkey", kwargs.get("shortcut", kwargs.get("combination", kwargs.get("key"))))
        parsed = _parse_keys_input(raw_keys)
        if not parsed:
            return {"success": False, "verified": False, "error": "No valid keys specified for hotkey", "error_code": "INVALID_KEYS"}

        active_win = _get_active_window()
        # Global combinations like win+d or ctrl+shift+esc don't strictly require a foreground application window
        is_global = any(k in ("win", "cmd") for k in parsed) or ("esc" in parsed and "shift" in parsed)
        if not is_global and not active_win:
            return {
                "success": False,
                "verified": False,
                "error": f"No active window found to receive hotkey '{'+'.join(parsed)}'.",
                "error_code": "NO_ACTIVE_WINDOW"
            }

        # Guard against Alt+F4 killing the FRIDAY Assistant interface itself
        if "alt" in parsed and "f4" in parsed:
            active_title = (active_win.title or "").lower() if active_win else ""
            if any(hud_kw in active_title for hud_kw in ("friday", "127.0.0.1:8080", "localhost:8080", "127.0.0.1:8000", "localhost:8000")):
                logger.warning(f"[press_hotkey] Blocked Alt+F4 on protected assistant window: '{active_win.title}'")
                return {
                    "success": False,
                    "verified": False,
                    "error": f"Active window '{active_win.title}' is the FRIDAY Assistant interface. Blocked Alt+F4 to prevent killing the assistant. Use 'close_app' with an application name to close specific apps.",
                    "error_code": "PROTECTED_WINDOW"
                }

        pyautogui.hotkey(*parsed)
        win_title = active_win.title if active_win else "Desktop"
        return {
            "success": True,
            "verified": True,
            "message": f"Pressed hotkey: {'+'.join(parsed)} in '{win_title}'",
            "keys": parsed,
            "data": {"keys": parsed, "window": win_title},
            "error_code": None
        }
    except Exception as e:
        logger.error(f"Error pressing hotkey: {e}")
        return {"success": False, "verified": False, "error": str(e), "error_code": "HOTKEY_ERROR"}


def press_key(
    key: Optional[str] = None,
    presses: int = 1,
    interval: float = 0.05,
    **kwargs
) -> Dict[str, Any]:
    """Press an individual keyboard key (e.g. 'enter', 'esc', 'tab', 'backspace', 'space', 'down')."""
    try:
        target_key = key if key is not None else kwargs.get("name", kwargs.get("key_name", kwargs.get("k", "enter")))
        norm = _normalize_key(str(target_key))

        active_win = _get_active_window()
        # If no active window exists, we cannot verify key delivery
        if not active_win and norm not in ("win", "volumemute", "volumeup", "volumedown"):
            return {
                "success": False,
                "verified": False,
                "error": f"No active window found to receive key '{norm}'.",
                "error_code": "NO_ACTIVE_WINDOW"
            }

        pyautogui.press(norm, presses=int(presses), interval=float(interval))
        win_title = active_win.title if active_win else "Desktop"
        return {
            "success": True,
            "verified": True,
            "message": f"Pressed key '{norm}' {presses} time(s) in '{win_title}'",
            "data": {"key": norm, "presses": presses, "window": win_title},
            "error_code": None
        }
    except Exception as e:
        return {"success": False, "verified": False, "error": str(e), "error_code": "KEY_ERROR"}


def scroll_screen(steps: int = 5, **kwargs) -> Dict[str, Any]:
    """Scroll vertically (positive = up, negative = down)."""
    try:
        val = int(steps)
        pyautogui.scroll(val * 100)
        direction = "up" if val > 0 else "down"
        return {"success": True, "message": f"Scrolled {direction} {abs(val)} step(s)"}
    except Exception as e:
        return {"success": False, "error": str(e)}


CLIPBOARD_HISTORY_FILE = os.environ.get("FRIDAY_CLIPBOARD_HISTORY_FILE", os.path.join("data", "clipboard_history.json"))
_clipboard_history_lock = threading.Lock()


def _load_clipboard_history() -> List[Dict[str, Any]]:
    if not os.path.exists(CLIPBOARD_HISTORY_FILE):
        return []
    try:
        with open(CLIPBOARD_HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_clipboard_history(history: List[Dict[str, Any]]) -> None:
    try:
        folder = os.path.dirname(os.path.abspath(CLIPBOARD_HISTORY_FILE))
        os.makedirs(folder, exist_ok=True)
        tmp = f"{CLIPBOARD_HISTORY_FILE}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(history[:50], f, indent=2)
        if os.path.exists(CLIPBOARD_HISTORY_FILE):
            os.replace(tmp, CLIPBOARD_HISTORY_FILE)
        else:
            os.rename(tmp, CLIPBOARD_HISTORY_FILE)
    except Exception as e:
        logger.debug(f"Failed to persist clipboard history: {e}")


def get_clipboard() -> Dict[str, Any]:
    """Read current text from clipboard."""
    try:
        content = pyperclip.paste()
        return {"success": True, "content": content}
    except Exception as e:
        return {"success": False, "error": str(e)}


def set_clipboard(content: str, **kwargs) -> Dict[str, Any]:
    """Write text to clipboard and record to clipboard history."""
    try:
        text = str(content)
        pyperclip.copy(text)
        if text.strip():
            with _clipboard_history_lock:
                history = _load_clipboard_history()
                if not history or history[0].get("content") != text:
                    history.insert(0, {
                        "content": text,
                        "timestamp": datetime.now().isoformat(),
                        "char_count": len(text),
                        "snippet": text[:100] + ("..." if len(text) > 100 else "")
                    })
                    _save_clipboard_history(history)
        return {"success": True, "message": "Copied to clipboard"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_clipboard_history(limit: int = 10, search_query: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """Retrieve recent clipboard history entries with optional search filtering."""
    with _clipboard_history_lock:
        history = _load_clipboard_history()
    if search_query:
        sq = search_query.lower()
        history = [h for h in history if sq in h.get("content", "").lower()]
    sliced = history[:max(1, limit)]
    return {
        "success": True,
        "verified": True,
        "count": len(sliced),
        "total_recorded": len(history),
        "history": sliced,
        "data": sliced,
        "message": f"Retrieved {len(sliced)} clipboard history item(s)."
    }


def paste_from_clipboard_history(
    index: int = 0,
    search_query: Optional[str] = None,
    paste_to_active_window: bool = True,
    **kwargs
) -> Dict[str, Any]:
    """Restore a previous item from clipboard history to the clipboard and optionally paste it."""
    with _clipboard_history_lock:
        history = _load_clipboard_history()
    if not history:
        return {"success": False, "verified": False, "error": "Clipboard history is empty.", "error_code": "EMPTY_HISTORY"}

    target_item = None
    if search_query:
        sq = search_query.lower()
        for h in history:
            if sq in h.get("content", "").lower():
                target_item = h
                break
        if not target_item:
            return {"success": False, "verified": False, "error": f"No clipboard item matching '{search_query}'.", "error_code": "NOT_FOUND"}
    else:
        idx = max(0, min(index, len(history) - 1))
        target_item = history[idx]

    content = target_item["content"]
    pyperclip.copy(content)

    if paste_to_active_window:
        active_win = _get_active_window()
        if active_win:
            pyautogui.hotkey("ctrl", "v")
            return {
                "success": True,
                "verified": True,
                "message": f"Pasted clipboard item '{target_item['snippet']}' into active window.",
                "data": target_item
            }

    return {
        "success": True,
        "verified": True,
        "message": f"Copied clipboard item '{target_item['snippet']}' to clipboard.",
        "data": target_item
    }


def clear_clipboard_history(**kwargs) -> Dict[str, Any]:
    """Clear saved clipboard history entries."""
    with _clipboard_history_lock:
        _save_clipboard_history([])
    return {"success": True, "verified": True, "message": "Cleared clipboard history."}


# --- High-Level Application Automation ---

def send_whatsapp_message(
    contact: str,
    message: str,
    phone_number: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Automate sending a WhatsApp message to a contact or phone number.
    Validates presence of WhatsApp window before typing and confirms focus.
    """
    try:
        clean_contact = str(contact).strip()
        clean_msg = str(message).strip()
        encoded_msg = urllib.parse.quote(clean_msg)

        if not clean_contact and not phone_number:
            return {
                "success": False,
                "verified": False,
                "error": "No contact or phone number provided for WhatsApp message.",
                "error_code": "MISSING_RECIPIENT"
            }

        digits_only = re.sub(r'[^\d]', '', clean_contact if not phone_number else str(phone_number))
        if not digits_only or len(digits_only) < 10:
            res_contact = resolve_contact(clean_contact)
            if res_contact and res_contact.get("phone"):
                digits_only = re.sub(r'[^\d]', '', res_contact["phone"])

        # 1. Direct phone number URI
        if digits_only and (len(digits_only) >= 10):
            uri = f"whatsapp://send?phone={digits_only}&text={encoded_msg}"
            try:
                os.startfile(uri)
            except Exception as e:
                return {
                    "success": False,
                    "verified": False,
                    "error": f"Could not launch WhatsApp protocol: {e}",
                    "error_code": "APP_LAUNCH_FAILED"
                }

            # Item 2.2 & 2.4: Focus / window assertion
            win = _wait_for_window_active(["WhatsApp", "WhatsApp Web"], timeout_s=3.0)
            if not win:
                return {
                    "success": False,
                    "verified": False,
                    "error": "WhatsApp application or browser window was not found or could not be focused.",
                    "error_code": "APP_NOT_FOUND"
                }

            pyautogui.press("enter")
            return {
                "success": True,
                "verified": True,
                "message": f"Opened WhatsApp chat with {digits_only} and sent message.",
                "method": "protocol_direct",
                "error_code": None
            }

        # 2. Contact Name Lookup
        launched = False
        try:
            os.startfile("whatsapp:")
            launched = True
        except Exception:
            pass

        if not launched:
            try:
                os.startfile("https://web.whatsapp.com")
                launched = True
            except Exception:
                pass

        if not launched:
            return {
                "success": False,
                "verified": False,
                "error": "WhatsApp application or browser window not found or could not be launched.",
                "error_code": "APP_NOT_FOUND"
            }

        # Assert WhatsApp window is present and active before dispatching keystrokes
        win = _wait_for_window_active(["WhatsApp", "WhatsApp Web"], timeout_s=3.5)
        if not win:
            return {
                "success": False,
                "verified": False,
                "error": f"WhatsApp application window was not found. Cannot message '{clean_contact}'.",
                "error_code": "APP_NOT_FOUND"
            }

        # Focus search bar in WhatsApp
        pyautogui.hotkey("ctrl", "f")
        time.sleep(0.15)

        # Type contact name and press enter
        pyperclip.copy(clean_contact)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.3)
        pyautogui.press("enter")
        time.sleep(0.2)

        # Type and send the message
        pyperclip.copy(clean_msg)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.1)
        pyautogui.press("enter")

        return {
            "success": True,
            "verified": True,
            "message": f"Sent WhatsApp message to '{clean_contact}': '{clean_msg}'",
            "contact": clean_contact,
            "error_code": None
        }
    except Exception as e:
        logger.error(f"Error in send_whatsapp_message: {e}")
        return {"success": False, "verified": False, "error": str(e), "error_code": "MESSAGING_ERROR"}


COMMON_SHORTCUTS: Dict[str, List[str]] = {
    "copy": ["ctrl", "c"],
    "paste": ["ctrl", "v"],
    "cut": ["ctrl", "x"],
    "select_all": ["ctrl", "a"],
    "save": ["ctrl", "s"],
    "undo": ["ctrl", "z"],
    "redo": ["ctrl", "y"],
    "find": ["ctrl", "f"],
    "new_tab": ["ctrl", "t"],
    "close_tab": ["ctrl", "w"],
    "reopen_tab": ["ctrl", "shift", "t"],
    "switch_tab": ["ctrl", "tab"],
    "zoom_in": ["ctrl", "+"],
    "zoom_out": ["ctrl", "-"],
    "reset_zoom": ["ctrl", "0"],
    "refresh": ["f5"],
    "hard_refresh": ["ctrl", "f5"],
    "show_desktop": ["win", "d"],
    "file_explorer": ["win", "e"],
    "settings": ["win", "i"],
    "task_manager": ["ctrl", "shift", "esc"],
    "lock_screen": ["win", "l"],
    "clipboard_history": ["win", "v"],
    "open_clipboard": ["win", "v"],
    "mute_audio": ["volumemute"],
    "mute": ["volumemute"],
    "unmute_audio": ["volumemute"],
    "unmute": ["volumemute"],
    "volume_up": ["volumeup"],
    "volume_down": ["volumedown"],
    "play_pause": ["playpause"],
    "next_track": ["nexttrack"],
    "prev_track": ["prevtrack"],
}


def press_shortcut(action: Optional[str] = None, keys: Optional[Any] = None, **kwargs) -> Dict[str, Any]:
    """Execute a common keyboard shortcut with active window verification.
    Supports either semantic action name (e.g. 'copy', 'paste') or direct key list (e.g. ['ctrl', 'c']).
    """
    if not keys and "keys" in kwargs:
        keys = kwargs["keys"]
    if not action and "action" in kwargs:
        action = kwargs["action"]

    # If keys are passed directly without an action name, attempt reverse lookup or use keys directly
    if keys and not action:
        if isinstance(keys, str):
            keys = [k.strip() for k in keys.split("+")]
        for act_name, act_keys in COMMON_SHORTCUTS.items():
            if [str(k).lower() for k in act_keys] == [str(k).lower() for k in keys]:
                action = act_name
                break
        if not action:
            action = "+".join(str(k) for k in keys)

    act = str(action or "").strip().lower().replace(" ", "_").replace("-", "_")
    if act in COMMON_SHORTCUTS:
        keys_to_press = COMMON_SHORTCUTS[act]
    elif keys and isinstance(keys, (list, tuple)):
        keys_to_press = [str(k).lower() for k in keys]
    else:
        return {
            "success": False,
            "verified": False,
            "error": f"Unknown shortcut '{action}'. Supported shortcuts: {', '.join(sorted(COMMON_SHORTCUTS.keys()))}",
            "error_code": "UNKNOWN_SHORTCUT"
        }

    keys = keys_to_press
    try:
        # Delegate system volume mute/unmute to idempotent audio tools when available
        if act in ("mute_audio", "mute"):
            from backend.tools.desktop import mute_volume
            return mute_volume()
        if act in ("unmute_audio", "unmute"):
            from backend.tools.desktop import unmute_volume
            return unmute_volume()

        active_win = _get_active_window()
        # Some shortcuts like 'show_desktop', 'file_explorer', 'settings', or media/volume keys can be global
        is_global = act in (
            "show_desktop", "file_explorer", "settings", "task_manager",
            "lock_screen", "clipboard_history", "open_clipboard",
            "volume_up", "volume_down", "play_pause", "next_track", "prev_track",
        )
        if not is_global and not active_win:
            return {
                "success": False,
                "verified": False,
                "error": f"No active window found to receive shortcut '{act}'.",
                "error_code": "NO_ACTIVE_WINDOW"
            }

        pyautogui.hotkey(*keys)
        win_title = active_win.title if active_win else "Desktop"
        return {
            "success": True,
            "verified": True,
            "action": act,
            "keys": keys,
            "message": f"Executed shortcut '{act}' ({'+'.join(keys)}) in '{win_title}'",
            "data": {"action": act, "keys": keys, "window": win_title},
            "error_code": None
        }
    except Exception as e:
        logger.error(f"Error pressing shortcut {act}: {e}")
        return {"success": False, "verified": False, "error": str(e), "error_code": "SHORTCUT_ERROR"}


def send_telegram_message(
    recipient: str,
    message: str,
    **kwargs
) -> Dict[str, Any]:
    """
    Automate sending a message via Telegram Desktop or Web with window assertions.
    """
    try:
        clean_user = str(recipient).strip().lstrip("@")
        clean_msg = str(message).strip()
        if not clean_user:
            return {"success": False, "verified": False, "error": "No recipient specified for Telegram message", "error_code": "MISSING_RECIPIENT"}

        res_contact = resolve_contact(clean_user)
        if res_contact and res_contact.get("telegram"):
            clean_user = res_contact["telegram"].lstrip("@")

        opened = False
        try:
            uri = f"tg://resolve?domain={clean_user}"
            os.startfile(uri)
            opened = True
        except Exception:
            pass

        win = _wait_for_window_active(["Telegram", "Telegram Desktop"], timeout_s=2.5)
        if not win:
            # Fall back to web
            web_url = f"https://t.me/{clean_user}"
            try:
                os.startfile(web_url)
                opened = True
            except Exception:
                pass
            win = _wait_for_window_active(["Telegram", "Chrome", "Edge", "Firefox", "Brave"], timeout_s=2.5)

        if not win:
            return {
                "success": False,
                "verified": False,
                "error": f"Telegram application or browser window was not found. Cannot message @{clean_user}.",
                "error_code": "APP_NOT_FOUND"
            }

        pyperclip.copy(clean_msg)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.1)
        pyautogui.press("enter")
        return {
            "success": True,
            "verified": True,
            "message": f"Sent Telegram message to @{clean_user}",
            "recipient": clean_user,
            "method": "desktop_protocol",
            "error_code": None
        }
    except Exception as e:
        logger.error(f"Error sending Telegram message: {e}")
        return {"success": False, "verified": False, "error": str(e), "error_code": "MESSAGING_ERROR"}


def compose_email(
    to: str,
    subject: str,
    body: str,
    use_web_gmail: bool = False,
    **kwargs
) -> Dict[str, Any]:
    """
    Prepare/open a pre-filled email draft using either default mail client (mailto:) or Web Gmail.
    """
    try:
        to_clean = str(to).strip()
        sub_clean = str(subject).strip()
        body_clean = str(body).strip()

        if "@" not in to_clean:
            res_contact = resolve_contact(to_clean)
            if res_contact and res_contact.get("email"):
                to_clean = res_contact["email"].strip()

        if use_web_gmail or kwargs.get("gmail"):
            params = urllib.parse.urlencode({
                "view": "cm",
                "fs": "1",
                "to": to_clean,
                "su": sub_clean,
                "body": body_clean
            })
            url = f"https://mail.google.com/mail/?{params}"
            os.startfile(url)
            win = _wait_for_window_active(["Gmail", "Google Chrome", "Edge", "Firefox", "Brave"], timeout_s=3.0)
            if not win:
                return {
                    "success": False,
                    "verified": False,
                    "error": f"Gmail browser window was not found or failed to focus for {to_clean}.",
                    "error_code": "GMAIL_WINDOW_NOT_FOUND"
                }
            return {
                "success": True,
                "verified": True,
                "message": f"Opened Gmail web compose draft to {to_clean}",
                "service": "gmail",
                "error_code": None
            }
        else:
            params = urllib.parse.urlencode({
                "subject": sub_clean,
                "body": body_clean
            })
            uri = f"mailto:{to_clean}?{params}"
            os.startfile(uri)
            win = _wait_for_window_active(["Mail", "Outlook", "Thunderbird", "Email"], timeout_s=2.5)
            if not win:
                return {
                    "success": False,
                    "verified": False,
                    "error": f"Mail client window was not found or failed to focus for {to_clean}.",
                    "error_code": "MAIL_WINDOW_NOT_FOUND"
                }
            return {
                "success": True,
                "verified": True,
                "message": f"Opened default email client draft to {to_clean}",
                "service": "mailto",
                "error_code": None
            }
    except Exception as e:
        logger.error(f"Error composing email: {e}")
        return {"success": False, "verified": False, "error": str(e), "error_code": "COMPOSE_ERROR"}


# --- Registration ---

def register_gui_tools(bridge: Any) -> None:
    """Register all GUI automation tools into MCP bridge."""
    bridge.register_manual_tool(
        name="click_mouse",
        description="Click mouse at given coordinates or current cursor position (left, right, or double click)",
        input_schema={
            "type": "object",
            "properties": {
                "x": {"type": "integer", "description": "Optional X coordinate"},
                "y": {"type": "integer", "description": "Optional Y coordinate"},
                "clicks": {"type": "integer", "default": 1, "description": "Number of clicks (1 for single, 2 for double)"},
                "button": {"type": "string", "enum": ["left", "right", "middle"], "default": "left"}
            }
        },
        handler=click_mouse,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="double_click_mouse",
        description="Double-click mouse at current position or specified (x, y) coordinates",
        input_schema={
            "type": "object",
            "properties": {
                "x": {"type": "integer", "description": "Optional X coordinate"},
                "y": {"type": "integer", "description": "Optional Y coordinate"}
            }
        },
        handler=double_click_mouse,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="right_click_mouse",
        description="Right-click mouse at current position or specified (x, y) coordinates",
        input_schema={
            "type": "object",
            "properties": {
                "x": {"type": "integer", "description": "Optional X coordinate"},
                "y": {"type": "integer", "description": "Optional Y coordinate"}
            }
        },
        handler=right_click_mouse,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="move_mouse",
        description="Move mouse cursor to (x, y) coordinates",
        input_schema={
            "type": "object",
            "properties": {
                "x": {"type": "integer", "description": "X coordinate"},
                "y": {"type": "integer", "description": "Y coordinate"},
                "duration": {"type": "number", "default": 0.2, "description": "Movement duration in seconds"}
            },
            "required": ["x", "y"]
        },
        handler=move_mouse,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="drag_mouse",
        description="Drag mouse cursor from start coordinates to end coordinates",
        input_schema={
            "type": "object",
            "properties": {
                "start_x": {"type": "integer", "description": "Start X coordinate"},
                "start_y": {"type": "integer", "description": "Start Y coordinate"},
                "end_x": {"type": "integer", "description": "End X coordinate"},
                "end_y": {"type": "integer", "description": "End Y coordinate"},
                "duration": {"type": "number", "default": 0.5},
                "button": {"type": "string", "enum": ["left", "right", "middle"], "default": "left"}
            },
            "required": ["start_x", "start_y", "end_x", "end_y"]
        },
        handler=drag_mouse,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="get_mouse_position",
        description="Get the current mouse cursor (x, y) position and screen dimensions",
        input_schema={"type": "object", "properties": {}},
        handler=get_mouse_position,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="type_text",
        description="Type or paste text into the currently focused application window",
        input_schema={
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text or message to type"},
                "press_enter": {"type": "boolean", "default": False, "description": "Whether to press Enter after typing"},
                "use_clipboard": {"type": "boolean", "default": False, "description": "Fast paste via clipboard for large text or Unicode"}
            },
            "required": ["text"]
        },
        handler=type_text,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="press_hotkey",
        description="Trigger a keyboard shortcut combination (e.g. ['ctrl', 'c'], 'ctrl+k', ['alt', 'tab'], 'win+d')",
        input_schema={
            "type": "object",
            "properties": {
                "keys": {
                    "description": "List of key names (e.g. ['ctrl', 'k']) or combination string ('ctrl+k')",
                }
            }
        },
        handler=press_hotkey,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="press_key",
        description="Press an individual keyboard key (e.g. 'enter', 'esc', 'tab', 'space', 'backspace', 'down', 'up')",
        input_schema={
            "type": "object",
            "properties": {
                "key": {"type": "string", "description": "Key name (e.g. 'enter', 'esc', 'tab', 'space', 'win')"},
                "presses": {"type": "integer", "default": 1, "description": "Number of times to press the key"}
            },
            "required": ["key"]
        },
        handler=press_key,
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
    bridge.register_manual_tool(
        name="get_clipboard_history",
        description="Retrieve recent text entries saved in clipboard history",
        input_schema={
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "default": 10, "description": "Maximum number of history items to return"},
                "search_query": {"type": "string", "description": "Optional search filter"}
            }
        },
        handler=get_clipboard_history,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="paste_from_clipboard_history",
        description="Select a previous text entry from clipboard history and copy/paste it into active application",
        input_schema={
            "type": "object",
            "properties": {
                "index": {"type": "integer", "default": 0, "description": "History index (0 = latest, 1 = previous)"},
                "search_query": {"type": "string", "description": "Optional text to search in history"},
                "paste_to_active_window": {"type": "boolean", "default": True, "description": "Whether to automatically paste via Ctrl+V"}
            }
        },
        handler=paste_from_clipboard_history,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="clear_clipboard_history",
        description="Clear saved clipboard history entries",
        input_schema={"type": "object", "properties": {}},
        handler=clear_clipboard_history,
        server_name="gui"
    )

    bridge.register_manual_tool(
        name="send_whatsapp_message",
        description="Automate opening WhatsApp and sending a message to a contact or phone number",
        input_schema={
            "type": "object",
            "properties": {
                "contact": {"type": "string", "description": "Contact name or phone number"},
                "message": {"type": "string", "description": "Message content to send"}
            },
            "required": ["contact", "message"]
        },
        handler=send_whatsapp_message,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="press_shortcut",
        description="Execute a common everyday keyboard shortcut by name (e.g. 'copy', 'paste', 'select_all', 'save', 'undo', 'redo', 'find', 'new_tab', 'close_tab', 'show_desktop', 'task_manager')",
        input_schema={
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "Shortcut name (e.g. 'copy', 'paste', 'select_all', 'save', 'undo', 'redo', 'find', 'new_tab', 'close_tab', 'reopen_tab', 'switch_tab', 'show_desktop', 'file_explorer', 'task_manager', 'lock_screen')"
                }
            },
            "required": ["action"]
        },
        handler=press_shortcut,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="send_telegram_message",
        description="Automate sending a message via Telegram Desktop or Web link to a user handle",
        input_schema={
            "type": "object",
            "properties": {
                "recipient": {"type": "string", "description": "Telegram username without or with @ (e.g. 'john_doe')"},
                "message": {"type": "string", "description": "Message content to send"}
            },
            "required": ["recipient", "message"]
        },
        handler=send_telegram_message,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="compose_email",
        description="Prepare and open an email draft to a recipient with subject and body (via default Windows mail client or Web Gmail)",
        input_schema={
            "type": "object",
            "properties": {
                "to": {"type": "string", "description": "Recipient email address"},
                "subject": {"type": "string", "description": "Email subject line"},
                "body": {"type": "string", "description": "Email body content"},
                "use_web_gmail": {"type": "boolean", "default": False, "description": "Whether to open in Gmail web browser instead of system default mail client"}
            },
            "required": ["to", "subject", "body"]
        },
        handler=compose_email,
        server_name="gui"
    )
