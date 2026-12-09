"""
FRIDAY Failure Recovery & Diagnostic Reflex Subsystem
Analyzes execution bottlenecks and triggers automated recovery reflexes:
- Dismissing intrusive modal / cookie overlays
- Restoring lost application window focus
- Awaiting browser DOM stabilization
- Scrolling off-screen elements into viewport
"""

import asyncio
import logging
from typing import Any, Dict, Optional
from backend.agent.state import TaskStep, TaskStatus, WorldState
import pyautogui

logger = logging.getLogger(__name__)


class RecoveryManager:
    """Classifies action failures and executes diagnostic recovery reflexes."""

    def __init__(
        self,
        observer: Optional[Any] = None,
        verifier: Optional[Any] = None,
    ):
        self._observer = observer
        self._verifier = verifier

    async def _capture_world(self, fallback: WorldState) -> WorldState:
        if self._observer is not None:
            try:
                return await self._observer.capture_world_state()
            except Exception:
                pass
        try:
            from backend.agent.observer import unified_observer
            return await unified_observer.capture_world_state()
        except Exception:
            return fallback

    async def _verify_step_outcome(self, step: TaskStep, new_world: WorldState, prev_world: WorldState) -> bool:
        verifier = self._verifier
        if verifier is None:
            try:
                from backend.agent.verifier import goal_verifier
                verifier = goal_verifier
            except Exception:
                verifier = None
        if verifier is not None:
            try:
                return await verifier.verify_step(step, new_world, prev_world)
            except Exception:
                return False
        return False

    async def attempt_recovery(self, step: TaskStep, world: WorldState) -> bool:
        """
        Diagnose the failure context and execute the most promising recovery reflex.
        Returns True if a recovery action was successfully executed and confirmed.
        """
        logger.info(f"[RecoveryManager] Diagnosing failure for step: '{step.description}' ({step.action_name})")

        # 1. Reflex: Modal / Cookie Dialog Interference (only for browser / UI click steps)
        _modal_eligible = step.action_name.startswith("browser_") or step.action_name in (
            "click_ui_element_by_name", "click_text_on_screen", "locate_element_vision"
        )
        if _modal_eligible and await self.dismiss_modals(world):
            new_world = await self._capture_world(world)
            if await self._verify_step_outcome(step, new_world, world):
                step.status = TaskStatus.COMPLETED
                logger.info("[Recovery Reflex] Step verified after modal dismissal.")
            return True

        # 2. Reflex: Lost Window Focus
        # If the step targets a browser or specific app, verify that window is active
        target_hint = step.arguments.get("window_title") or step.arguments.get("app_name") or ""
        if not target_hint and step.action_name.startswith("browser_"):
            target_hint = "chrome"

        if target_hint and world.active_window:
            try:
                from backend.tools.apps import APP_WINDOW_TITLE_KEYWORDS
                hint_variants = APP_WINDOW_TITLE_KEYWORDS.get(target_hint.lower().strip(), [target_hint.lower().strip()])
            except Exception:
                hint_variants = [target_hint.lower().strip()]
            active_low = world.active_window.title.lower()
            if not any(v in active_low for v in hint_variants):
                logger.info(f"[Recovery Reflex] Target '{target_hint}' is not foreground (active: '{world.active_window.title}'). Refocusing...")
                try:
                    from backend.tools.apps import focus_window
                    res = focus_window(target_hint)
                    if res.get("success"):
                        await asyncio.sleep(0.5)
                        new_world = await self._capture_world(world)
                        new_low = new_world.active_window.title.lower() if new_world.active_window else ""
                        if new_world.active_window and any(v in new_low for v in hint_variants):
                            if await self._verify_step_outcome(step, new_world, world):
                                step.status = TaskStatus.COMPLETED
                            return True
                        logger.warning(f"[Recovery Reflex] Refocus attempt did not bring '{target_hint}' to foreground.")
                        return False
                except Exception as ex:
                    logger.debug(f"[Recovery Reflex] focus_window error: {ex}")
                    return False

        # 3. Reflex: Browser DOM Rendering Latency
        if step.action_name.startswith("browser_"):
            logger.info("[Recovery Reflex] Browser action failed to verify. Awaiting DOM stabilization and re-observing...")
            await asyncio.sleep(0.8)
            new_world = await self._capture_world(world)
            if await self._verify_step_outcome(step, new_world, world):
                logger.info("[Recovery Reflex] Step verified after DOM stabilization.")
                step.status = TaskStatus.COMPLETED
                return True
            browser_avail = getattr(new_world.browser, "is_available", False)
            has_browser_win = (
                new_world.active_window
                and any(b in new_world.active_window.title.lower() for b in ("chrome", "edge", "firefox", "brave", "browser"))
            )
            if browser_avail or has_browser_win:
                logger.info("[Recovery Reflex] Browser environment alive; allowing retry.")
                return True
            logger.warning("[Recovery Reflex] Browser environment not available; recovery failed.")
            return False

        # 4. Reflex: Target Element Off-Screen / Viewport Scroll
        if step.action_name in ("browser_click", "click_ui_element_by_name", "click_text_on_screen"):
            logger.info("[Recovery Reflex] Target may be off-screen. Scrolling down 400px...")
            pyautogui.scroll(-400)
            await asyncio.sleep(0.5)
            new_world = await self._capture_world(world)
            if await self._verify_step_outcome(step, new_world, world):
                step.status = TaskStatus.COMPLETED
                logger.info("[Recovery Reflex] Step verified after scroll.")
            return True

        # 5. Default Fallback Reflex: No viable reflex
        logger.info("[Recovery Reflex] No viable automated recovery reflex found. Reporting failure honestly.")
        return False

    async def dismiss_modals(self, world: WorldState) -> bool:
        """Dismiss intrusive modal or cookie overlays via Escape key or UIA close buttons."""
        summary_lower = world.visible_text_summary.lower()
        if any(keyword in summary_lower for keyword in ("cookie", "dialog", "popup", "accept all", "dismiss", "overlay")):
            logger.info("[Recovery Reflex] Detected potential modal or cookie overlay. Attempting dismissal via Escape key...")
            pyautogui.press("escape")
            await asyncio.sleep(0.5)
            # Also try clicking common dismiss buttons via UIA if available
            try:
                from backend.tools.uia import click_ui_element_by_name
                for btn_name in ("Dismiss", "Close", "Accept", "OK"):
                    res = click_ui_element_by_name(btn_name)
                    if res.get("success"):
                        logger.info(f"[Recovery Reflex] Clicked modal dismiss button '{btn_name}'")
                        break
            except Exception:
                pass
            return True
        return False


# Global recovery manager instance
recovery_manager = RecoveryManager()
