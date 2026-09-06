"""
Windows Audio Ducking Guard for FRIDAY AI Assistant
Prevents Windows from automatically lowering/muting background media (Spotify, YouTube)
when the microphone is actively listening or speech synthesis is playing.
"""

import logging
import os
from typing import Any, Dict

logger = logging.getLogger(__name__)

_AUDIO_REGISTRY_PATH = r"Software\Microsoft\Multimedia\Audio"
_DUCKING_VALUE_NAME = "UserDuckingPreference"
_DUCKING_DO_NOTHING = 3


def ensure_windows_audio_ducking_disabled() -> Dict[str, Any]:
    """
    Set Windows communications audio ducking to "Do Nothing" (value 3)
    for the current user in the Windows Registry.
    """
    if os.name != "nt":
        return {"success": True, "skipped": True, "reason": "not_windows"}

    try:
        import winreg

        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, _AUDIO_REGISTRY_PATH) as key:
            try:
                previous, _ = winreg.QueryValueEx(key, _DUCKING_VALUE_NAME)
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
            logger.info(f"Windows audio ducking disabled (UserDuckingPreference set to {_DUCKING_DO_NOTHING}, previous={previous})")
            return {"success": True, "changed": True, "previous": previous}
    except Exception as e:
        logger.warning(f"Could not disable Windows audio ducking: {e}")
        return {"success": False, "error": str(e)}
