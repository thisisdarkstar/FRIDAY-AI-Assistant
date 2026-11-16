"""
FRIDAY Display & Multi-Monitor High-DPI Calibration Engine
Handles per-monitor DPI scaling awareness, display enumeration, monitor bounds/work areas,
coordinate normalization, and multi-monitor screen capture.
"""

import ctypes
from ctypes import wintypes
import io
import logging
import os
import time
from typing import Any, Dict, List, Optional, Tuple
from PIL import Image, ImageGrab

logger = logging.getLogger(__name__)


def init_dpi_awareness() -> bool:
    """
    Initialize Windows per-monitor DPI awareness (PerMonitorV2 or PerMonitor).
    Prevents coordinate drift and blurring on scaled displays (125%, 150%, 200%).
    """
    try:
        # Try Per-Monitor V2 awareness (Windows 10 Creators Update+)
        # DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 = -4
        res = ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
        if res:
            logger.info("Initialized Per-Monitor DPI Awareness V2")
            return True
    except Exception:
        pass

    try:
        # Fallback: Shcore.dll SetProcessDpiAwareness (Windows 8.1+)
        # PROCESS_PER_MONITOR_DPI_AWARE = 2
        res = ctypes.windll.shcore.SetProcessDpiAwareness(2)
        if res == 0:
            logger.info("Initialized Per-Monitor DPI Awareness via shcore")
            return True
    except Exception:
        pass

    try:
        # Fallback: User32.dll SetProcessDPIAware
        res = ctypes.windll.user32.SetProcessDPIAware()
        if res:
            logger.info("Initialized System DPI Awareness via user32")
            return True
    except Exception as e:
        logger.debug(f"Could not set DPI awareness: {e}")

    return False


# Auto-initialize DPI awareness when module is imported
init_dpi_awareness()


class RECT(ctypes.Structure):
    _fields_ = [
        ("left", wintypes.LONG),
        ("top", wintypes.LONG),
        ("right", wintypes.LONG),
        ("bottom", wintypes.LONG),
    ]


class MONITORINFOEXW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("rcMonitor", RECT),
        ("rcWork", RECT),
        ("dwFlags", wintypes.DWORD),
        ("szDevice", wintypes.WCHAR * 32),
    ]


def get_monitors_info() -> Dict[str, Any]:
    """
    Enumerate all connected physical and virtual display monitors on Windows.
    Returns per-monitor ID, name, primary flag, screen bounds, work area (excluding taskbars),
    and scale factor.
    """
    monitors: List[Dict[str, Any]] = []

    try:
        user32 = ctypes.windll.user32
        shcore = getattr(ctypes.windll, "shcore", None)

        def monitor_enum_proc(hMonitor, hdcMonitor, lprcMonitor, dwData):
            mi = MONITORINFOEXW()
            mi.cbSize = ctypes.sizeof(MONITORINFOEXW)
            if user32.GetMonitorInfoW(hMonitor, ctypes.byref(mi)):
                r_mon = mi.rcMonitor
                r_work = mi.rcWork
                is_primary = bool(mi.dwFlags & 1)  # MONITORINFOF_PRIMARY = 1
                device_name = str(mi.szDevice)

                # Query DPI for monitor if shcore is available
                dpi_x = ctypes.c_uint()
                dpi_y = ctypes.c_uint()
                scale_factor = 1.0
                if shcore and hasattr(shcore, "GetDpiForMonitor"):
                    try:
                        # MDT_EFFECTIVE_DPI = 0
                        if shcore.GetDpiForMonitor(hMonitor, 0, ctypes.byref(dpi_x), ctypes.byref(dpi_y)) == 0:
                            scale_factor = round(dpi_x.value / 96.0, 2)
                    except Exception:
                        scale_factor = 1.0

                mon_id = len(monitors)
                monitors.append({
                    "id": mon_id,
                    "name": device_name or f"Display_{mon_id + 1}",
                    "is_primary": is_primary,
                    "bounds": {
                        "left": int(r_mon.left),
                        "top": int(r_mon.top),
                        "right": int(r_mon.right),
                        "bottom": int(r_mon.bottom),
                        "width": int(r_mon.right - r_mon.left),
                        "height": int(r_mon.bottom - r_mon.top),
                    },
                    "work_area": {
                        "left": int(r_work.left),
                        "top": int(r_work.top),
                        "right": int(r_work.right),
                        "bottom": int(r_work.bottom),
                        "width": int(r_work.right - r_work.left),
                        "height": int(r_work.bottom - r_work.top),
                    },
                    "scale_factor": scale_factor,
                    "dpi": int(dpi_x.value) if dpi_x.value else 96,
                })
            return 1

        MonitorEnumProc = ctypes.WINFUNCTYPE(
            wintypes.BOOL,
            wintypes.HMONITOR,
            wintypes.HDC,
            ctypes.POINTER(RECT),
            wintypes.LPARAM
        )

        user32.EnumDisplayMonitors(None, None, MonitorEnumProc(monitor_enum_proc), 0)

    except Exception as e:
        logger.warning(f"Win32 EnumDisplayMonitors failed ({e}), falling back to PIL/pyautogui")

    # Fallback if Win32 enumeration produced no results
    if not monitors:
        try:
            import pyautogui
            sw, sh = pyautogui.size()
            monitors.append({
                "id": 0,
                "name": "\\\\.\\DISPLAY1",
                "is_primary": True,
                "bounds": {"left": 0, "top": 0, "right": sw, "bottom": sh, "width": sw, "height": sh},
                "work_area": {"left": 0, "top": 0, "right": sw, "bottom": sh, "width": sw, "height": sh},
                "scale_factor": 1.0,
                "dpi": 96,
            })
        except Exception:
            monitors.append({
                "id": 0,
                "name": "Default_Display",
                "is_primary": True,
                "bounds": {"left": 0, "top": 0, "right": 1920, "bottom": 1080, "width": 1920, "height": 1080},
                "work_area": {"left": 0, "top": 0, "right": 1920, "bottom": 1040, "width": 1920, "height": 1040},
                "scale_factor": 1.0,
                "dpi": 96,
            })

    # Sort primary monitor first
    monitors.sort(key=lambda m: (not m["is_primary"], m["id"]))
    for i, m in enumerate(monitors):
        m["index"] = i

    return {
        "success": True,
        "count": len(monitors),
        "primary_monitor": next((m for m in monitors if m["is_primary"]), monitors[0]),
        "monitors": monitors,
    }


def normalize_screen_coordinates(
    x: float,
    y: float,
    monitor_index: Optional[int] = None,
    use_work_area: bool = True
) -> Dict[str, Any]:
    """
    Convert normalized coordinates (0.0 to 1.0 or 0 to 100%) to absolute screen pixel coordinates
    on a target monitor.
    """
    mons = get_monitors_info()
    mon_list = mons.get("monitors", [])
    if not mon_list:
        return {"success": False, "error": "No displays found"}

    target_mon = mon_list[0]
    if monitor_index is not None and 0 <= monitor_index < len(mon_list):
        target_mon = mon_list[monitor_index]
    elif any(m["is_primary"] for m in mon_list):
        target_mon = next(m for m in mon_list if m["is_primary"])

    area = target_mon["work_area"] if use_work_area else target_mon["bounds"]

    # If x or y > 1.0 and <= 100.0, assume percentage (e.g. 50% = 0.5)
    norm_x = x / 100.0 if x > 1.0 and x <= 100.0 else x
    norm_y = y / 100.0 if y > 1.0 and y <= 100.0 else y

    abs_x = int(area["left"] + norm_x * area["width"])
    abs_y = int(area["top"] + norm_y * area["height"])

    return {
        "success": True,
        "x": abs_x,
        "y": abs_y,
        "monitor_id": target_mon["id"],
        "monitor_name": target_mon["name"],
        "scale_factor": target_mon["scale_factor"],
    }


def capture_monitor_screenshot(
    monitor_index: Optional[int] = None,
    save_path: Optional[str] = None,
    all_monitors: bool = False
) -> Dict[str, Any]:
    """
    Capture a screenshot of a specific monitor, the primary monitor, or the entire virtual desktop.
    """
    try:
        try:
            from backend.tools.vision import _attach_interactive_desktop
            _attach_interactive_desktop()
        except Exception:
            pass

        mons = get_monitors_info()
        mon_list = mons.get("monitors", [])

        bbox = None
        target_name = "Virtual Desktop"

        if not all_monitors and mon_list:
            target_mon = mon_list[0]
            if monitor_index is not None and 0 <= monitor_index < len(mon_list):
                target_mon = mon_list[monitor_index]
            elif any(m.get("is_primary") for m in mon_list):
                target_mon = next(m for m in mon_list if m.get("is_primary"))

            b = target_mon["bounds"]
            bbox = (b["left"], b["top"], b["right"], b["bottom"])
            target_name = target_mon.get("name", f"Monitor {monitor_index or 0}")

        # On Windows multi-monitor setups, all_screens=True is required for bbox to span secondary displays
        img = None
        try:
            img = ImageGrab.grab(bbox=bbox, all_screens=True)
        except Exception:
            try:
                img = ImageGrab.grab(bbox=bbox, all_screens=all_monitors)
            except Exception:
                img = ImageGrab.grab(all_screens=True)

        if not save_path:
            os.makedirs("data/screenshots", exist_ok=True)
            mon_label = "all" if all_monitors else f"mon_{monitor_index or 0}"
            save_path = f"data/screenshots/screen_{mon_label}_{int(time.time())}.png"

        img.save(save_path)
        return {
            "success": True,
            "message": f"Captured screenshot of {target_name} ({img.width}x{img.height})",
            "path": save_path,
            "width": img.width,
            "height": img.height,
            "monitor": target_name,
        }
    except Exception as e:
        logger.error(f"Error capturing monitor screenshot: {e}")
        return {"success": False, "error": str(e)}


def register_display_tools(bridge: Any = None):
    """Register display and multi-monitor tools into MCP Bridge."""
    if bridge is None:
        from backend.tools.mcp_bridge import mcp_bridge as bridge

    bridge.register_manual_tool(
        name="get_monitors_info",
        description="Enumerate all connected monitors, their resolutions, work areas, DPI scales, and primary display status",
        input_schema={"type": "object", "properties": {}},
        handler=get_monitors_info,
        server_name="system"
    )

    bridge.register_manual_tool(
        name="normalize_screen_coordinates",
        description="Convert fractional/percentage coordinates to absolute screen pixel coordinates on a target monitor",
        input_schema={
            "type": "object",
            "properties": {
                "x": {"type": "number", "description": "Horizontal coordinate (0.0-1.0 or 0-100%)"},
                "y": {"type": "number", "description": "Vertical coordinate (0.0-1.0 or 0-100%)"},
                "monitor_index": {"type": "integer", "description": "Optional index of target monitor (0 for primary)"},
                "use_work_area": {"type": "boolean", "default": True, "description": "Exclude taskbar/dock"}
            },
            "required": ["x", "y"]
        },
        handler=normalize_screen_coordinates,
        server_name="system"
    )

    bridge.register_manual_tool(
        name="capture_monitor_screenshot",
        description="Capture screenshot of a specific display monitor or the entire multi-monitor desktop",
        input_schema={
            "type": "object",
            "properties": {
                "monitor_index": {"type": "integer", "description": "Index of monitor to capture (0, 1, ...)"},
                "all_monitors": {"type": "boolean", "default": False, "description": "Capture all screens combined"},
                "save_path": {"type": "string", "description": "Optional output filepath"}
            }
        },
        handler=capture_monitor_screenshot,
        server_name="system"
    )
