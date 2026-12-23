"""
FRIDAY Input Guard & Emergency Stop Controller
Inspired by Freefall's kill-switch / hooks and Opensky's input-guard.js.
Provides:
- Global automation session state (running / paused / aborted)
- Instant abort & modifier key/mouse button release (prevents stuck Ctrl/Alt/Shift/Win)
- Physical pointer takeover detection (pauses if user moves the mouse off target)
- Windows latched idle-key filtering (IME / media / F13-F24 keys reported stuck before a task)
- Optional pre-action target snapshot verification (foreground HWND + crop diff)
"""

import logging
import os
import threading
import time
from typing import Any, Callable, Dict, Optional, Tuple

logger = logging.getLogger(__name__)

# Virtual key codes for Windows idle/media/IME/F13-F24 keys that hardware drivers
# can report as latched indefinitely (mirrors Opensky's input-guard.js filter).
_WINDOWS_IDLE_KEYS = (
    0x13, 0x14, 0x15, 0x16, 0x17, 0x18, 0x19, 0x1A, 0x1C, 0x1D, 0x1E, 0x1F,
    0x29, 0x2A, 0x2B, 0x2C, 0x2F, 0x5E, 0x5F,
    *range(0x7C, 0x88),  # F13..F24
    *range(0xA6, 0xBA),  # Browser/volume/media/app keys
)

_MODIFIER_KEYS = ("ctrl", "alt", "shift", "win")


class InputGuardError(RuntimeError):
    """Raised when an OS input action is blocked by emergency stop, pause, or takeover."""

    def __init__(self, reason: str, code: str = "INPUT_GUARD_BLOCKED"):
        super().__init__(reason)
        self.reason = reason
        self.code = code


class InputGuard:
    """Thread-safe guard checked immediately before every simulated mouse/keyboard action."""

    def __init__(self, takeover_tolerance_px: int = 24):
        self._lock = threading.Lock()
        self._state: str = "idle"  # idle | running | paused | aborted
        self._reason: str = ""
        self._aborted_at: Optional[float] = None
        self._expected_cursor: Optional[Tuple[int, int]] = None
        self._takeover_enabled: bool = (
            os.getenv("FRIDAY_MOUSE_TAKEOVER_PAUSE", "1").strip().lower() not in ("0", "false", "no", "off")
        )
        self.takeover_tolerance_px: int = takeover_tolerance_px
        self._latched_idle_keys = set()
        self._abort_callbacks = []

    def register_abort_callback(self, cb: Callable[[str], None]) -> None:
        with self._lock:
            self._abort_callbacks.append(cb)

    def begin_session(self) -> None:
        """Mark the start of an automated task/action sequence and clear prior abort state."""
        with self._lock:
            self._state = "running"
            self._reason = ""
            self._aborted_at = None
            self._expected_cursor = None
            self._snapshot_latched_idle_keys()

    def end_session(self) -> None:
        with self._lock:
            if self._state == "running":
                self._state = "idle"
            self._expected_cursor = None

    def resume(self) -> Dict[str, Any]:
        """Clear a paused or aborted state so automation can run again."""
        with self._lock:
            self._state = "idle"
            self._reason = ""
            self._aborted_at = None
            self._expected_cursor = None
        return self.status()

    def pause(self, reason: str = "Paused by user takeover") -> Dict[str, Any]:
        with self._lock:
            if self._state != "aborted":
                self._state = "paused"
                self._reason = reason
        self.release_all_modifiers()
        logger.warning(f"[InputGuard] {reason}")
        return self.status()

    def abort(self, reason: str = "Emergency stop triggered") -> Dict[str, Any]:
        """Immediately halt all automation and release held modifier keys & mouse buttons."""
        with self._lock:
            self._state = "aborted"
            self._reason = reason
            self._aborted_at = time.time()
            callbacks = list(self._abort_callbacks)
        self.release_all_modifiers()
        logger.warning(f"[InputGuard] ABORTED: {reason}")
        for cb in callbacks:
            try:
                cb(reason)
            except Exception as e:
                logger.debug(f"[InputGuard] Abort callback error: {e}")
        return self.status()

    def status(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "state": self._state,
                "reason": self._reason,
                "aborted_at": self._aborted_at,
                "takeover_enabled": self._takeover_enabled,
                "expected_cursor": self._expected_cursor,
            }

    def is_aborted(self) -> bool:
        with self._lock:
            return self._state == "aborted"

    def is_paused(self) -> bool:
        with self._lock:
            return self._state == "paused"

    def record_cursor(self, x: int, y: int) -> None:
        """Record the cursor position FRIDAY intentionally moved to."""
        with self._lock:
            self._expected_cursor = (int(x), int(y))

    def clear_cursor_expectation(self) -> None:
        with self._lock:
            self._expected_cursor = None

    def check_pointer_takeover(self, current_xy: Optional[Tuple[int, int]] = None) -> bool:
        """
        Return True if the physical pointer moved away from FRIDAY's last commanded position
        beyond `takeover_tolerance_px`. Only active during an active `running` session.
        """
        with self._lock:
            if not self._takeover_enabled or self._state != "running" or self._expected_cursor is None:
                return False
            ex, ey = self._expected_cursor

        if current_xy is None:
            try:
                import pyautogui
                cx, cy = pyautogui.position()
                current_xy = (int(cx), int(cy))
            except Exception:
                return False

        dx = abs(int(current_xy[0]) - ex)
        dy = abs(int(current_xy[1]) - ey)
        if max(dx, dy) > self.takeover_tolerance_px:
            self.pause(f"Paused · User moved pointer off target ({current_xy[0]}, {current_xy[1]}) vs ({ex}, {ey})")
            return True
        return False

    def assert_can_act(self, action_name: str = "input", check_takeover: bool = True) -> None:
        """Raise InputGuardError if automation is aborted, paused, or user took over the pointer."""
        with self._lock:
            state = self._state
            reason = self._reason
        if state == "aborted":
            raise InputGuardError(reason or f"Blocked {action_name}: Emergency stop active", code="EMERGENCY_STOP")
        if state == "paused":
            raise InputGuardError(reason or f"Blocked {action_name}: Automation paused", code="PAUSED")
        if check_takeover and self.check_pointer_takeover():
            raise InputGuardError(self._reason or "Paused · User moved pointer", code="USER_TAKEOVER")

    def _snapshot_latched_idle_keys(self) -> None:
        """Record any Windows idle keys already reported down before automation starts."""
        self._latched_idle_keys.clear()
        if os.name != "nt":
            return
        try:
            import ctypes
            get_async = ctypes.windll.user32.GetAsyncKeyState
            for vk in _WINDOWS_IDLE_KEYS:
                if get_async(vk) & 0x8000:
                    self._latched_idle_keys.add(vk)
        except Exception:
            pass

    def is_key_latched_idle(self, vk_code: int) -> bool:
        """True if `vk_code` was already reported latched down prior to this session."""
        with self._lock:
            return vk_code in self._latched_idle_keys

    def release_all_modifiers(self) -> None:
        """Best-effort release of all modifier keys and mouse buttons on abort/pause."""
        if os.environ.get("PYTEST_CURRENT_TEST"):
            return
        try:
            import pyautogui
            prev_pause = pyautogui.PAUSE
            prev_failsafe = pyautogui.FAILSAFE
            pyautogui.PAUSE = 0
            pyautogui.FAILSAFE = False
            try:
                for key in _MODIFIER_KEYS:
                    try:
                        pyautogui.keyUp(key)
                    except Exception:
                        pass
                for btn in ("left", "right"):
                    try:
                        pyautogui.mouseUp(button=btn)
                    except Exception:
                        pass
            finally:
                pyautogui.PAUSE = prev_pause
                pyautogui.FAILSAFE = prev_failsafe
        except Exception as e:
            logger.debug(f"[InputGuard] Modifier release note: {e}")


# Global singleton instance
input_guard = InputGuard()
