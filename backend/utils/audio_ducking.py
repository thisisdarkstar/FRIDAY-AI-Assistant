"""Windows audio ducking controls for FRIDAY."""

from __future__ import annotations

import ctypes
import logging
import os


DUCKING_PREFERENCE_DO_NOTHING = 3
_DUCKING_KEY_PATH = r"SOFTWARE\Microsoft\Multimedia\Audio"
_DUCKING_VALUE_NAME = "UserDuckingPreference"


def _env_flag(name: str, default: bool = True) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _broadcast_audio_policy_change(logger: logging.Logger) -> None:
    """Nudge Windows components that cache the Communications-tab setting."""
    try:
        hwnd_broadcast = 0xFFFF
        wm_settingchange = 0x001A
        smto_abortifhung = 0x0002
        timeout_ms = 1000
        result = ctypes.c_ulong()
        ctypes.windll.user32.SendMessageTimeoutW(
            hwnd_broadcast,
            wm_settingchange,
            0,
            _DUCKING_KEY_PATH,
            smto_abortifhung,
            timeout_ms,
            ctypes.byref(result),
        )
    except Exception as exc:
        logger.debug("Could not broadcast Windows audio policy change: %s", exc)


def disable_windows_audio_ducking(logger: logging.Logger | None = None) -> bool:
    """
    Set Windows Communications audio handling to "Do nothing".

    This is the Control Panel > Sound > Communications setting. It prevents
    Windows from lowering media volume when a speech/microphone session starts.

    Returns True when the preference is already correct or was updated. Returns
    False on non-Windows systems, opt-out, or failure.
    """
    log = logger or logging.getLogger(__name__)
    if os.name != "nt":
        return False
    if not _env_flag("FRIDAY_SET_WINDOWS_DUCKING_PREFERENCE", True):
        log.info("Windows audio ducking preference update disabled by environment")
        return False

    try:
        import winreg

        access = winreg.KEY_READ | winreg.KEY_SET_VALUE
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, _DUCKING_KEY_PATH, 0, access) as key:
            try:
                current, _ = winreg.QueryValueEx(key, _DUCKING_VALUE_NAME)
            except FileNotFoundError:
                current = None

            if current != DUCKING_PREFERENCE_DO_NOTHING:
                winreg.SetValueEx(
                    key,
                    _DUCKING_VALUE_NAME,
                    0,
                    winreg.REG_DWORD,
                    DUCKING_PREFERENCE_DO_NOTHING,
                )
                log.info(
                    "Windows audio ducking preference set to Do nothing (was %s)",
                    current,
                )
            else:
                log.debug("Windows audio ducking preference already set to Do nothing")

        _broadcast_audio_policy_change(log)
        return True
    except Exception as exc:
        log.debug("Could not set Windows audio ducking preference: %s", exc)
        return False
