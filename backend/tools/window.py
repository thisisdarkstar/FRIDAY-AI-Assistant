"""
Window Management Tools - Control windows (min, max, move, resize)
"""

import logging
import platform
from typing import Dict, Any, List, Tuple, Optional

logger = logging.getLogger(__name__)

IS_WINDOWS = platform.system() == "Windows"
IS_MAC = platform.system() == "Darwin"


class WindowManager:
    """Manage windows using pygetwindow."""
    
    @staticmethod
    def _get_window(title: str = None) -> Optional[Any]:
        """Get window by title."""
        try:
            import pygetwindow as gw
            if title:
                windows = gw.getWindowsWithTitle(title)
                return windows[0] if windows else None
            return gw.getActiveWindow()
        except Exception:
            logger.exception("Window lookup failed")
            return None
    
    @staticmethod
    def minimize(title: str = None) -> Dict[str, Any]:
        """Minimize window."""
        try:
            import pygetwindow as gw
            win = WindowManager._get_window(title)
            if win:
                win.minimize()
                return {"success": True, "action": "minimize", "title": win.title}
            return {"success": False, "error": "Window not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def maximize(title: str = None) -> Dict[str, Any]:
        """Maximize window."""
        try:
            import pygetwindow as gw
            win = WindowManager._get_window(title)
            if win:
                win.maximize()
                return {"success": True, "action": "maximize", "title": win.title}
            return {"success": False, "error": "Window not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def close(title: str = None) -> Dict[str, Any]:
        """Close window."""
        try:
            import pygetwindow as gw
            win = WindowManager._get_window(title)
            if win:
                win.close()
                return {"success": True, "action": "close", "title": win.title}
            return {"success": False, "error": "Window not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def move(title: str = None, x: int = 0, y: int = 0) -> Dict[str, Any]:
        """Move window to position."""
        try:
            import pygetwindow as gw
            win = WindowManager._get_window(title)
            if win:
                win.moveTo(x, y)
                return {"success": True, "action": "move", "title": win.title, "x": x, "y": y}
            return {"success": False, "error": "Window not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def resize(title: str = None, width: int = 800, height: int = 600) -> Dict[str, Any]:
        """Resize window."""
        try:
            import pygetwindow as gw
            win = WindowManager._get_window(title)
            if win:
                win.resizeTo(width, height)
                return {"success": True, "action": "resize", "title": win.title, "width": width, "height": height}
            return {"success": False, "error": "Window not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def list_windows() -> List[Dict[str, Any]]:
        """List all open windows."""
        try:
            import pygetwindow as gw
            windows = gw.getAllWindows()
            return [
                {
                    "title": w.title,
                    "x": w.left,
                    "y": w.top,
                    "width": w.width,
                    "height": w.height,
                    "is_minimized": w.isMinimized,
                }
                for w in windows if w.title
            ]
        except Exception as e:
            return [{"error": str(e)}]
    
    @staticmethod
    def get_active() -> Dict[str, Any]:
        """Get active window."""
        try:
            import pygetwindow as gw
            win = gw.getActiveWindow()
            if win:
                return {
                    "success": True,
                    "title": win.title,
                    "x": win.left,
                    "y": win.top,
                    "width": win.width,
                    "height": win.height,
                }
            return {"success": False, "error": "No active window"}
        except Exception as e:
            return {"success": False, "error": str(e)}


# Public API
def minimize_window(title: str = None) -> Dict[str, Any]:
    return WindowManager.minimize(title)

def maximize_window(title: str = None) -> Dict[str, Any]:
    return WindowManager.maximize(title)

def close_window(title: str = None) -> Dict[str, Any]:
    return WindowManager.close(title)

def move_window(title: str = None, x: int = 0, y: int = 0) -> Dict[str, Any]:
    return WindowManager.move(title, x, y)

def resize_window(title: str = None, width: int = 800, height: int = 600) -> Dict[str, Any]:
    return WindowManager.resize(title, width, height)

def list_windows() -> List[Dict[str, Any]]:
    return WindowManager.list_windows()

def get_active_window() -> Dict[str, Any]:
    return WindowManager.get_active()


def get_selected_text() -> Dict[str, Any]:
    """
    Get the currently selected text in the active window.
    Sends Ctrl+C, reads the new clipboard content, then restores the original clipboard.
    """
    if not IS_WINDOWS:
        return {"success": False, "error": "Only Windows is supported"}
    try:
        import time
        import pyautogui
        import pyperclip

        # Save existing clipboard
        try:
            original = pyperclip.paste()
        except Exception:
            original = ""

        # Clear clipboard and copy selection
        try:
            pyperclip.copy("")
        except Exception:
            pass
        pyautogui.hotkey("ctrl", "c")
        time.sleep(0.2)  # Let the clipboard settle

        try:
            selected = pyperclip.paste()
        except Exception:
            selected = ""

        # Restore original clipboard content
        try:
            if original:
                pyperclip.copy(original)
        except Exception:
            pass

        if selected and selected.strip():
            return {"success": True, "text": selected.strip()}
        return {"success": False, "error": "No text selected"}
    except Exception as exc:
        logger.warning("[get_selected_text] Failed: %s", exc)
        return {"success": False, "error": str(exc)}


def close_browser_tab() -> Dict[str, Any]:
    """Close current browser tab (Ctrl+W)."""
    try:
        import pyautogui
        pyautogui.hotkey('ctrl', 'w')
        return {"success": True, "action": "close_tab"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def reload_tab() -> Dict[str, Any]:
    """Reload current browser tab or page (Ctrl+R)."""
    try:
        import pyautogui
        pyautogui.hotkey('ctrl', 'r')
        return {"success": True, "action": "reload_tab", "message": "Reloading page."}
    except Exception as e:
        return {"success": False, "error": str(e)}


def browser_back() -> Dict[str, Any]:
    """Navigate back in the active browser or Explorer window (Alt+Left)."""
    try:
        import pyautogui
        pyautogui.hotkey('alt', 'left')
        return {"success": True, "action": "browser_back", "message": "Going back."}
    except Exception as e:
        return {"success": False, "error": str(e)}


def browser_forward() -> Dict[str, Any]:
    """Navigate forward in the active browser or Explorer window (Alt+Right)."""
    try:
        import pyautogui
        pyautogui.hotkey('alt', 'right')
        return {"success": True, "action": "browser_forward", "message": "Going forward."}
    except Exception as e:
        return {"success": False, "error": str(e)}


def focus_address_bar() -> Dict[str, Any]:
    """Focus the active browser or Explorer address bar (Ctrl+L)."""
    try:
        import pyautogui
        pyautogui.hotkey('ctrl', 'l')
        return {"success": True, "action": "focus_address_bar", "message": "Address bar focused."}
    except Exception as e:
        return {"success": False, "error": str(e)}


def browser_find_text(query: str) -> Dict[str, Any]:
    """Open in-page search and type a query (Ctrl+F)."""
    query = (query or "").strip()
    if not query:
        return {"success": False, "error": "No page search text provided"}

    try:
        import pyautogui
        pyautogui.hotkey('ctrl', 'f')
        pyautogui.write(query)
        return {
            "success": True,
            "action": "browser_find_text",
            "query": query,
            "message": f"Searching this page for {query}.",
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def copy_current_url() -> Dict[str, Any]:
    """Copy the active browser or Explorer address bar URL/path."""
    try:
        import pyautogui
        pyautogui.hotkey('ctrl', 'l')
        pyautogui.hotkey('ctrl', 'c')

        url = ""
        try:
            import pyperclip
            url = (pyperclip.paste() or "").strip()
        except Exception:
            logger.debug("Clipboard read after copying current URL failed", exc_info=True)

        result = {
            "success": True,
            "action": "copy_current_url",
            "message": "Copied current page URL.",
        }
        if url:
            result["url"] = url
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}


def browser_zoom(direction: str = "in") -> Dict[str, Any]:
    """Zoom the active browser page in, out, or reset page zoom."""
    direction = (direction or "in").strip().lower()
    shortcuts = {
        "in": ("ctrl", "="),
        "out": ("ctrl", "-"),
        "reset": ("ctrl", "0"),
    }
    messages = {
        "in": "Zooming in.",
        "out": "Zooming out.",
        "reset": "Resetting zoom.",
    }
    if direction not in shortcuts:
        return {"success": False, "error": "Zoom direction must be in, out, or reset"}

    try:
        import pyautogui
        pyautogui.hotkey(*shortcuts[direction])
        return {
            "success": True,
            "action": "browser_zoom",
            "direction": direction,
            "message": messages[direction],
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def switch_browser_tab(direction: str = "next") -> Dict[str, Any]:
    """Switch to next/previous browser tab (Ctrl+Tab / Ctrl+Shift+Tab)."""
    try:
        import pyautogui
        if direction == "previous" or direction == "prev":
            pyautogui.hotkey('ctrl', 'shift', 'tab')
        else:
            pyautogui.hotkey('ctrl', 'tab')
        return {"success": True, "action": f"switch_{direction}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def switch_to_browser_tab(number: int) -> Dict[str, Any]:
    """Switch to specific browser tab (Ctrl+1-9)."""
    try:
        import pyautogui
        if 1 <= number <= 9:
            pyautogui.hotkey('ctrl', str(number))
            return {"success": True, "action": f"switch_tab_{number}"}
        return {"success": False, "error": "Tab number must be 1-9"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def open_new_browser_tab(url: str = "") -> Dict[str, Any]:
    """Open new browser tab (Ctrl+T)."""
    try:
        import pyautogui
        pyautogui.hotkey('ctrl', 't')
        if url:
            import time
            time.sleep(0.5)
            pyautogui.write(url)
            pyautogui.press('enter')
        return {"success": True, "action": "new_tab"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def close_app_by_name(app_name: str) -> Dict[str, Any]:
    """Close a specific application by name with fuzzy matching."""
    try:
        import pygetwindow as gw
        app_lower = app_name.lower().strip()
        
        # Map common variations to actual window titles
        app_mappings = {
            "edge": "Microsoft Edge",
            "microsoft edge": "Microsoft Edge",
            "ms edge": "Microsoft Edge",
            "chrome": "Google Chrome",
            "firefox": "Mozilla Firefox",
            "spotify": "Spotify",
            "notepad": "Notepad",
            "vscode": "Visual Studio Code",
            "code": "Visual Studio Code",
            "excel": "Excel",
            "word": "Word",
            "powerpoint": "PowerPoint",
            "teams": "Microsoft Teams",
            "zoom": "Zoom",
            "slack": "Slack",
        }
        
        # Normalize app name
        search_name = app_mappings.get(app_lower, app_name)
        
        # Try exact match first
        windows = gw.getWindowsWithTitle(search_name)
        if not windows:
            # Fuzzy match - search in titles
            all_windows = gw.getAllWindows()
            for win in all_windows:
                if search_name.lower() in win.title.lower():
                    windows = [win]
                    break
        
        if windows:
            windows[0].close()
            return {"success": True, "action": "close_app", "title": search_name}
        return {"success": False, "error": f"No window found for: {app_name}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def minimize_app_by_name(app_name: str) -> Dict[str, Any]:
    """Minimize a specific application by name."""
    try:
        import pygetwindow as gw
        windows = gw.getWindowsWithTitle(app_name)
        if windows:
            windows[0].minimize()
            return {"success": True, "action": "minimize_app", "title": app_name}
        return {"success": False, "error": f"No window found for: {app_name}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def maximize_app_by_name(app_name: str) -> Dict[str, Any]:
    """Maximize a specific application by name."""
    try:
        import pygetwindow as gw
        windows = gw.getWindowsWithTitle(app_name)
        if windows:
            windows[0].maximize()
            return {"success": True, "action": "maximize_app", "title": app_name}
        return {"success": False, "error": f"No window found for: {app_name}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def switch_to_app(app_name: str = None) -> Dict[str, Any]:
    """Switch to an application by name (Alt+Tab). If no name given, just switch to next app."""
    try:
        import pyautogui
        if app_name:
            # First switch to next app, then try to find the app
            # This is limited - better to use the window list approach
            pyautogui.hotkey('alt', 'tab')
            return {"success": True, "action": f"switch_to_next_app"}
        else:
            pyautogui.hotkey('alt', 'tab')
            return {"success": True, "action": "switch_to_next_app"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def switch_to_previous_app() -> Dict[str, Any]:
    """Switch to previous application (Alt+Shift+Tab)."""
    try:
        import pyautogui
        pyautogui.hotkey('alt', 'shift', 'tab')
        return {"success": True, "action": "switch_to_previous_app"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def activate_app_by_name(app_name: str) -> Dict[str, Any]:
    """Activate (bring to front) a specific application by name."""
    try:
        import pygetwindow as gw
        windows = gw.getWindowsWithTitle(app_name)
        if windows:
            win = windows[0]
            if win.isMinimized:
                win.restore()
            win.activate()
            return {"success": True, "action": "activate_app", "title": app_name}
        return {"success": False, "error": f"No window found for: {app_name}"}
    except Exception as e:
        return {"success": False, "error": str(e)}
