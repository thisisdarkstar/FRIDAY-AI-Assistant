"""Shared app-window startup helpers for FRIDAY."""

from __future__ import annotations

from pathlib import Path
import os
import subprocess
import webbrowser
from typing import Any

from backend.utils.audio_ducking import ensure_windows_audio_ducking_disabled

DEFAULT_APP_URL = "http://localhost:5173"
CHROME_PATH = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
EDGE_PATHS = (
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
)
BROWSER_FEATURE_FLAGS = ("--disable-features=WebRtcAllowInputVolumeAdjustment",)


def prepare_app_window_environment() -> dict[str, Any]:
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    return ensure_windows_audio_ducking_disabled()


def browser_command(url: str = DEFAULT_APP_URL, *, new_window: bool = True) -> list[str] | None:
    flags = [f"--app={url}", *BROWSER_FEATURE_FLAGS]
    if new_window:
        flags.insert(1, "--new-window")

    if CHROME_PATH.exists():
        return [str(CHROME_PATH), *flags]
    for edge_path in EDGE_PATHS:
        if edge_path.exists():
            return [str(edge_path), *flags]
    return None


def open_app_window(url: str = DEFAULT_APP_URL, *, new_window: bool = True) -> dict[str, Any]:
    command = browser_command(url, new_window=new_window)
    if command:
        subprocess.Popen(command)
        return {"success": True, "method": "browser_app", "command": command}

    webbrowser.open_new(url)
    return {"success": True, "method": "default_browser", "url": url}
