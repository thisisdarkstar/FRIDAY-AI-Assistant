"""
Windows toast notification helper.

Uses win10toast when available; falls back to a PowerShell fallback so
notifications work even if the package is not installed.
"""

from __future__ import annotations

import logging
import subprocess

logger = logging.getLogger(__name__)

_toaster = None


def _get_toaster():
    global _toaster
    if _toaster is None:
        try:
            from win10toast import ToastNotifier
            _toaster = ToastNotifier()
        except ImportError:
            _toaster = False
    return _toaster


def send(title: str, message: str, duration: int = 8) -> None:
    """Show a Windows toast notification. Non-blocking, best-effort."""
    toaster = _get_toaster()
    if toaster:
        try:
            toaster.show_toast(title, message, duration=duration, threaded=True)
            return
        except Exception as exc:
            logger.debug("win10toast failed: %s", exc)

    # PowerShell fallback (works on Windows 10/11 without extra packages)
    try:
        safe_title = title.replace("'", "\\'")
        safe_message = message.replace("'", "\\'")
        script = (
            f"[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, "
            f"ContentType = WindowsRuntime] | Out-Null; "
            f"$template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent("
            f"[Windows.UI.Notifications.ToastTemplateType]::ToastText02); "
            f"$template.SelectSingleNode('//text[@id=1]').InnerText = '{safe_title}'; "
            f"$template.SelectSingleNode('//text[@id=2]').InnerText = '{safe_message}'; "
            f"$toast = [Windows.UI.Notifications.ToastNotification]::new($template); "
            f"[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('FRIDAY').Show($toast)"
        )
        subprocess.Popen(
            ["powershell", "-WindowStyle", "Hidden", "-Command", script],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=0x08000000,  # CREATE_NO_WINDOW
        )
    except Exception as exc:
        logger.debug("PowerShell toast fallback failed: %s", exc)
