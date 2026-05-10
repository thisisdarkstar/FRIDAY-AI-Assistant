"""Windows audio ducking guard for FRIDAY voice/app-window mode."""

from __future__ import annotations

import logging
import os
from typing import Any

logger = logging.getLogger(__name__)

_AUDIO_REGISTRY_PATH = r"Software\Microsoft\Multimedia\Audio"
_DUCKING_VALUE_NAME = "UserDuckingPreference"
_DUCKING_DO_NOTHING = 3


def _env_flag(name: str, default: bool = True) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def ensure_windows_audio_ducking_disabled() -> dict[str, Any]:
    """Set Windows communications ducking to "do nothing" for the current user.

    Browser Web Speech and WebRTC-style mic capture can make Windows treat FRIDAY
    as a communications app. When the user setting is still at the Windows
    default, other media apps get lowered while the mic is open. This writes the
    same per-user setting exposed in Control Panel > Sound > Communications.

    Set ``FRIDAY_DISABLE_WINDOWS_AUDIO_DUCKING=0`` to opt out.
    """

    if not _env_flag("FRIDAY_DISABLE_WINDOWS_AUDIO_DUCKING", default=True):
        return {"success": True, "skipped": True, "reason": "disabled_by_env"}

    if os.name != "nt":
        return {"success": True, "skipped": True, "reason": "not_windows"}

    try:
        import winreg  # type: ignore

        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, _AUDIO_REGISTRY_PATH) as key:
            try:
                previous, _value_type = winreg.QueryValueEx(key, _DUCKING_VALUE_NAME)
            except FileNotFoundError:
                previous = None

            if previous == _DUCKING_DO_NOTHING:
                return {"success": True, "changed": False, "previous": previous}

            winreg.SetValueEx(
                key,
                _DUCKING_VALUE_NAME,
                0,
                winreg.REG_DWORD,
                _DUCKING_DO_NOTHING,
            )
            logger.info(
                "Windows audio ducking disabled for current user (previous=%r)",
                previous,
            )
            return {"success": True, "changed": True, "previous": previous}
    except Exception as exc:
        logger.warning("Could not disable Windows audio ducking: %s", exc, exc_info=True)
        return {"success": False, "error": str(exc)}


def get_windows_audio_ducking_status() -> dict[str, Any]:
    """Read the current Windows communications ducking setting without writing."""
    if not _env_flag("FRIDAY_DISABLE_WINDOWS_AUDIO_DUCKING", default=True):
        return {"success": True, "skipped": True, "reason": "disabled_by_env", "configured": False}

    if os.name != "nt":
        return {"success": True, "skipped": True, "reason": "not_windows", "configured": True}

    try:
        import winreg  # type: ignore

        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, _AUDIO_REGISTRY_PATH) as key:
            try:
                current, _value_type = winreg.QueryValueEx(key, _DUCKING_VALUE_NAME)
            except FileNotFoundError:
                current = None
        return {
            "success": True,
            "current": current,
            "desired": _DUCKING_DO_NOTHING,
            "configured": current == _DUCKING_DO_NOTHING,
        }
    except Exception as exc:
        logger.warning("Could not read Windows audio ducking status: %s", exc, exc_info=True)
        return {"success": False, "error": str(exc), "configured": False}
