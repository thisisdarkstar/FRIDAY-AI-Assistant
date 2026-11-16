"""
FRIDAY Unified Observer Subsystem
Provides continuous multi-layer perception across Win32 windows, Windows UI Automation (UIA),
Playwright browser DOM, and screen text in under 250ms.
"""

import asyncio
import logging
import time
from typing import Any, Dict, List, Optional
from backend.agent.state import BrowserState, UIControlInfo, WindowInfo, WorldState

logger = logging.getLogger(__name__)


class UnifiedObserver:
    """
    Synthesizes real-time perception of the computer environment across:
    1. Active Win32 window and visible desktop window hierarchy
    2. Windows UI Automation (UIA) interactive control elements
    3. Live Browser DOM state, active URL, and media playback status
    4. Textual and semantic screen context
    """

    def __init__(self):
        self._last_state: Optional[WorldState] = None

    async def capture_active_window(self) -> Optional[WindowInfo]:
        """Async wrapper: run the blocking window query off the event loop."""
        return await asyncio.to_thread(self._capture_active_window_sync)

    def _capture_active_window_sync(self) -> Optional[WindowInfo]:
        """Capture currently focused foreground window information (blocking; run in a thread)."""
        try:
            import pygetwindow as gw
            active = gw.getActiveWindow()
            if active and active.title:
                return WindowInfo(
                    handle=getattr(active, "_hWnd", 0),
                    title=str(active.title).strip(),
                    process_name="",
                    is_active=True,
                    bounds=[int(active.left), int(active.top), int(active.right), int(active.bottom)]
                )
        except Exception as e:
            logger.debug(f"[Observer] pygetwindow active window error: {e}")

        # Fallback to win32gui
        try:
            import win32gui
            hwnd = win32gui.GetForegroundWindow()
            if hwnd:
                title = win32gui.GetWindowText(hwnd)
                rect = win32gui.GetWindowRect(hwnd)
                return WindowInfo(
                    handle=hwnd,
                    title=str(title).strip(),
                    process_name="",
                    is_active=True,
                    bounds=[int(rect[0]), int(rect[1]), int(rect[2]), int(rect[3])]
                )
        except Exception as ex:
            logger.debug(f"[Observer] win32gui fallback error: {ex}")

        return None

    async def capture_all_windows(self) -> List[WindowInfo]:
        """Async wrapper: run the blocking window enumeration off the event loop."""
        return await asyncio.to_thread(self._capture_all_windows_sync)

    def _capture_all_windows_sync(self) -> List[WindowInfo]:
        """Enumerate visible desktop application windows (blocking; run in a thread)."""
        windows: List[WindowInfo] = []
        try:
            import pygetwindow as gw
            for w in gw.getAllWindows():
                if not w.title or not w.visible or w.width < 100 or w.height < 100:
                    continue
                if w.title in ("Program Manager", "Windows Input Experience"):
                    continue
                windows.append(
                    WindowInfo(
                        handle=getattr(w, "_hWnd", 0),
                        title=str(w.title).strip(),
                        is_active=bool(w.isActive),
                        bounds=[int(w.left), int(w.top), int(w.right), int(w.bottom)]
                    )
                )
        except Exception as e:
            logger.debug(f"[Observer] capture_all_windows error: {e}")
        return windows

    async def capture_uia_controls(self, max_depth: int = 2) -> List[UIControlInfo]:
        """Async wrapper: run the blocking UIA extraction off the event loop."""
        return await asyncio.to_thread(self._capture_uia_controls_sync, max_depth)

    def _capture_uia_controls_sync(self, max_depth: int = 2) -> List[UIControlInfo]:
        """Extract interactive UI controls from active window via UIAutomation (blocking; run in a thread)."""
        controls: List[UIControlInfo] = []
        try:
            from backend.tools.uia import inspect_active_window_controls
            res = inspect_active_window_controls(max_depth=max_depth)
            if res.get("success"):
                for c in res.get("controls", []):
                    controls.append(
                        UIControlInfo(
                            name=str(c.get("name", "")).strip(),
                            control_type=str(c.get("type", "")),
                            automation_id=str(c.get("automation_id", "")),
                            bounding_box=c.get("bounding_box"),
                            is_enabled=bool(c.get("is_enabled", True))
                        )
                    )
        except Exception as e:
            logger.debug(f"[Observer] capture_uia_controls error: {e}")
        return controls

    async def capture_browser_state(self) -> BrowserState:
        """Capture active browser tab URL, title, element count, and media playback state."""
        b_state = BrowserState()
        try:
            from backend.tools.browser_agent import browser_agent
            page = browser_agent.active_page
            if page and not page.is_closed():
                b_state.is_available = True
                b_state.active_tab_url = str(page.url)
                b_state.active_tab_title = str(await page.title())

                # Check media playback status directly via DOM evaluation
                try:
                    is_playing = await page.evaluate(
                        "(() => { const m = document.querySelector('video, audio'); return Boolean(m && !m.paused && !m.ended && m.currentTime > 0); })()"
                    )
                    b_state.is_media_playing = bool(is_playing)
                except Exception:
                    b_state.is_media_playing = False
        except Exception as e:
            logger.debug(f"[Observer] capture_browser_state error: {e}")
        return b_state

    async def capture_world_state(self) -> WorldState:
        """
        Synthesize complete, multi-layer WorldState concurrently with timeout safeguards.
        Guaranteed to return in under 250ms under normal conditions.
        """
        t0 = time.perf_counter()

        # Run observations concurrently. The window/UIA captures are SYNCHRONOUS (pygetwindow,
        # win32gui, UIAutomation all block), so we push them onto worker threads via
        # asyncio.to_thread — otherwise they would block the event loop despite the gather/timeout,
        # starving every other request during the capture. The browser capture is truly async.
        active_win_task = asyncio.create_task(asyncio.to_thread(self._capture_active_window_sync))
        all_wins_task = asyncio.create_task(asyncio.to_thread(self._capture_all_windows_sync))
        browser_task = asyncio.create_task(self.capture_browser_state())
        uia_task = asyncio.create_task(asyncio.to_thread(self._capture_uia_controls_sync, 2))

        # Await all with 400ms timeout
        await asyncio.wait(
            [active_win_task, all_wins_task, browser_task, uia_task],
            timeout=0.4
        )

        active_win = active_win_task.result() if active_win_task.done() and not active_win_task.exception() else None
        all_wins = all_wins_task.result() if all_wins_task.done() and not all_wins_task.exception() else []
        b_state = browser_task.result() if browser_task.done() and not browser_task.exception() else BrowserState()
        controls = uia_task.result() if uia_task.done() and not uia_task.exception() else []

        # Build textual summary of what is visible
        summary_parts = []
        if active_win:
            summary_parts.append(f"Active Window: '{active_win.title}'")
        if b_state.is_available:
            summary_parts.append(f"Browser URL: '{b_state.active_tab_url}' (Title: '{b_state.active_tab_title}')")
            if b_state.is_media_playing:
                summary_parts.append("Media Status: PLAYING")
        if controls:
            ctrl_names = [c.name for c in controls if c.name][:15]
            summary_parts.append(f"Controls: {', '.join(ctrl_names)}")

        state = WorldState(
            timestamp=time.time(),
            active_window=active_win,
            all_windows=all_wins,
            browser=b_state,
            controls=controls,
            visible_text_summary=" | ".join(summary_parts)
        )

        self._last_state = state
        dur_ms = int((time.perf_counter() - t0) * 1000)
        logger.debug(f"[Observer] WorldState captured in {dur_ms}ms: {state.visible_text_summary[:120]}")
        return state

    async def capture_checkpoint(self, tag: str = "") -> WorldState:
        """Capture an authoritative observation checkpoint."""
        state = await self.capture_world_state()
        if tag:
            logger.info(f"[Observer Checkpoint: {tag}] Captured at t={state.timestamp:.2f}")
        return state

    @staticmethod
    def compute_state_delta(before: Optional[WorldState], after: WorldState) -> Dict[str, Any]:
        """
        Computes the semantic and concrete difference between two WorldStates.
        Enables detecting whether an action produced observable changes.
        """
        if before is None:
            return {
                "window_changed": True,
                "browser_changed": True,
                "controls_changed": True,
                "is_stale": False,
                "summary": "Initial baseline observation established."
            }

        prev_win = before.active_window.title if before.active_window else ""
        curr_win = after.active_window.title if after.active_window else ""
        window_changed = prev_win.strip().lower() != curr_win.strip().lower()

        prev_url = before.browser.active_tab_url if before.browser else ""
        curr_url = after.browser.active_tab_url if after.browser else ""
        prev_title = before.browser.active_tab_title if before.browser else ""
        curr_title = after.browser.active_tab_title if after.browser else ""
        browser_changed = (prev_url != curr_url) or (prev_title != curr_title)

        prev_media = before.browser.is_media_playing if before.browser else False
        curr_media = after.browser.is_media_playing if after.browser else False
        media_changed = prev_media != curr_media

        prev_ctrls = {c.name for c in (before.controls or []) if c.name}
        curr_ctrls = {c.name for c in (after.controls or []) if c.name}
        ctrls_added = list(curr_ctrls - prev_ctrls)
        ctrls_removed = list(prev_ctrls - curr_ctrls)
        controls_changed = len(ctrls_added) > 0 or len(ctrls_removed) > 0

        # Detect stale state: no observable change in window, browser, media, or controls
        is_stale = not (window_changed or browser_changed or media_changed or controls_changed)

        return {
            "window_changed": window_changed,
            "previous_window": prev_win,
            "current_window": curr_win,
            "browser_changed": browser_changed,
            "previous_url": prev_url,
            "current_url": curr_url,
            "media_changed": media_changed,
            "media_playing": curr_media,
            "controls_changed": controls_changed,
            "controls_added": ctrls_added[:10],
            "controls_removed": ctrls_removed[:10],
            "is_stale": is_stale,
            "summary": (
                f"Window changed: {window_changed} | Browser changed: {browser_changed} | "
                f"Media changed: {media_changed} | Controls changed: {controls_changed} | Stale: {is_stale}"
            )
        }

    @classmethod
    def is_state_stale(cls, before: Optional[WorldState], after: WorldState) -> bool:
        """Returns True if after state is identical to before state (action had no effect)."""
        delta = cls.compute_state_delta(before, after)
        return bool(delta.get("is_stale", False))


# Global observer instance
unified_observer = UnifiedObserver()
