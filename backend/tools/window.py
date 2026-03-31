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
        except Exception as e:
            logger.error(f"Window error: {e}")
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
