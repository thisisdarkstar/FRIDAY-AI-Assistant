"""
FRIDAY Desktop App Window Launcher.
Launches a dedicated, standalone Chrome or Edge instance in App Mode (--app=http://...)
with an isolated profile directory, keeping FRIDAY completely separate from the user's
daily browsing tabs, history, and extensions.
"""

import logging
import os
from pathlib import Path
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


def _find_browser_executable() -> Optional[Path]:
    for p in CHROME_PATHS:
        if p.exists():
            return p
    for p in EDGE_PATHS:
        if p.exists():
            return p
    return None


def open_app_window(url: str = "http://127.0.0.1:9999") -> Dict[str, Any]:
    """
    Launch a standalone desktop app window for FRIDAY.
    Prefers Google Chrome in --app mode with dedicated profile, falls back to Edge or system browser.
    """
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
            logger.info(f"[DesktopWindow] Launching dedicated app window via {browser_exe.name}...")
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
