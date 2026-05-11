"""
Prevent Windows from sleeping while FRIDAY is running.

Uses SetThreadExecutionState - the same mechanism video players and
presentation software use.  No dependencies beyond ctypes (stdlib).
The OS automatically restores normal sleep behaviour when the process
exits, but _release() is also called explicitly via atexit.
"""

from __future__ import annotations

import ctypes
import logging

logger = logging.getLogger(__name__)

_ES_CONTINUOUS        = 0x80000000
_ES_SYSTEM_REQUIRED   = 0x00000001
_ES_DISPLAY_REQUIRED  = 0x00000002  # keeps screen on → prevents auto-lock timer
_ES_AWAYMODE_REQUIRED = 0x00000040  # keeps responding even in away/lock mode

_acquired = False


def acquire() -> bool:
    """Prevent system sleep. Returns True if the lock was set successfully."""
    global _acquired
    try:
        result = ctypes.windll.kernel32.SetThreadExecutionState(
            _ES_CONTINUOUS | _ES_SYSTEM_REQUIRED | _ES_DISPLAY_REQUIRED | _ES_AWAYMODE_REQUIRED
        )
        if result:
            _acquired = True
            logger.debug("Wake lock acquired - system sleep prevented")
            return True
        logger.warning("SetThreadExecutionState returned 0 - wake lock may not be active")
        return False
    except Exception as exc:
        logger.debug("Wake lock unavailable: %s", exc)
        return False


def release() -> None:
    """Restore normal sleep behaviour."""
    global _acquired
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(_ES_CONTINUOUS)
        _acquired = False
        logger.debug("Wake lock released")
    except Exception:
        pass
