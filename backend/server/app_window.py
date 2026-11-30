"""
FRIDAY Desktop App Window Launcher.
Launches the UI companion in one of two modes:
1. Electron Companion Shell (Hybrid Desktop Mode):
   Frameless, transparent, click-through overlay with global Alt+Space Push-to-Talk hotkey.
2. Dedicated Chrome / Edge App Mode (--app=http://...):
   Zero-dependency fallback with an isolated profile directory, keeping FRIDAY completely
   separate from daily browsing tabs, history, and extensions.
"""

import logging
import os
from pathlib import Path
import shutil
import subprocess
import threading
import time
import webbrowser
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

CHROME_PATHS = (
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")),
)

EDGE_PATHS = (
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe")),
)

BROWSER_FEATURE_FLAGS = (
    "--disable-features=WebRtcAllowInputVolumeAdjustment",
    "--no-first-run",
    "--no-default-browser-check",
)


def _get_electron_paths() -> tuple:
    base_dir = Path(__file__).resolve().parent.parent.parent
    desktop_ui_dir = base_dir / "apps" / "desktop-ui"
    main_cjs = desktop_ui_dir / "electron" / "main.cjs"
    local_electron_exe = desktop_ui_dir / "node_modules" / "electron" / "dist" / "electron.exe"
    local_electron_cmd = desktop_ui_dir / "node_modules" / ".bin" / "electron.cmd"
    return base_dir, desktop_ui_dir, main_cjs, local_electron_exe if local_electron_exe.exists() else local_electron_cmd


def _find_browser_executable() -> Optional[Path]:
    for p in CHROME_PATHS:
        if p.exists():
            return p
    for p in EDGE_PATHS:
        if p.exists():
            return p
    return None


def open_app_window(url: str = "http://127.0.0.1:9999", prefer_electron: Optional[bool] = None) -> Dict[str, Any]:
    """
    Launch the desktop client for FRIDAY.
    Prefers Electron companion shell if installed and enabled, falls back to Chrome/Edge --app mode.
    """
    base_dir, desktop_ui_dir, main_cjs, local_electron_cmd = _get_electron_paths()

    # Determine whether to attempt Electron launch (default: enabled when installed)
    env_electron = os.getenv("FRIDAY_USE_ELECTRON", "1").strip().lower()
    should_try_electron = (
        prefer_electron is True
        or (prefer_electron is not False and env_electron in ("1", "true", "yes", "electron"))
    )

    if should_try_electron and main_cjs.exists():
        # Check local node_modules electron or system electron
        electron_bin = None
        if local_electron_cmd.exists():
            electron_bin = str(local_electron_cmd)
        elif shutil.which("electron"):
            electron_bin = "electron"

        if electron_bin:
            try:
                env = os.environ.copy()
                env["FRIDAY_URL"] = url
                env["FRIDAY_BACKEND_PID"] = str(os.getpid())
                logger.info(f"[DesktopWindow] Launching Electron Companion Shell via {electron_bin}...")
                flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
                proc = subprocess.Popen(
                    [electron_bin, str(main_cjs)],
                    cwd=str(desktop_ui_dir),
                    env=env,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=flags,
                )
                return {"success": True, "method": "electron_shell", "pid": proc.pid}
            except Exception as ex:
                logger.warning(f"[DesktopWindow] Failed to launch Electron shell: {ex}; falling back to browser app mode.")

    # Fallback to Chrome / Edge in standalone --app mode
    browser_exe = _find_browser_executable()
    if browser_exe:
        cmd = [
            str(browser_exe),
            "--new-window",
            f"--app={url}",
            "--window-size=1280,840",
            "--window-position=120,80",
            *BROWSER_FEATURE_FLAGS,
        ]
        try:
            logger.info(f"[DesktopWindow] Launching standalone app window via {browser_exe.name}...")
            subprocess.Popen(cmd)
            return {"success": True, "method": "app_window", "browser": str(browser_exe)}
        except Exception as ex:
            logger.warning(f"[DesktopWindow] Failed to launch app window: {ex}")

    # Fallback to default browser
    try:
        webbrowser.open_new(url)
        return {"success": True, "method": "default_browser", "url": url}
    except Exception as ex:
        logger.error(f"[DesktopWindow] Fallback browser launch failed: {ex}")
        return {"success": False, "error": str(ex)}


def launch_app_window_delayed(url: str, delay_s: float = 1.0):
    """Launch the app window in a background thread after a brief delay for server binding."""
    def _worker():
        time.sleep(delay_s)
        open_app_window(url)

    t = threading.Thread(target=_worker, name="friday-app-launcher", daemon=True)
    t.start()
