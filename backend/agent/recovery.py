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
from backend.agent.state import TaskStep, WorldState
import pyautogui

logger = logging.getLogger(__name__)


class RecoveryManager:
    """Classifies action failures and executes diagnostic recovery reflexes."""

    async def attempt_recovery(self, step: TaskStep, world: WorldState) -> bool:
        """
        Diagnose the failure context and execute the most promising recovery reflex.
        Returns True if a recovery action was successfully executed.
        """
        logger.info(f"[RecoveryManager] Diagnosing failure for step: '{step.description}' ({step.action_name})")

        # 1. Reflex: Modal / Cookie Dialog Interference
        if await self.dismiss_modals(world):
            return True

        # 2. Reflex: Lost Window Focus
        # If the step targets a browser or specific app, verify that window is active
        target_hint = step.arguments.get("window_title") or step.arguments.get("app_name") or ""
        if not target_hint and step.action_name.startswith("browser_"):
            target_hint = step.arguments.get("browser") or "browser"

        if target_hint and world.active_window:
            act_title = world.active_window.title.lower()
            if target_hint == "browser":
                is_browser_foreground = any(b in act_title for b in ("brave", "chrome", "edge", "firefox", "opera", "vivaldi", "browser"))
                if is_browser_foreground:
                    target_hint = ""  # Already in an active browser window, no need to refocus

            if target_hint and target_hint.lower() not in act_title:
                logger.info(f"[Recovery Reflex] Target '{target_hint}' is not foreground (active: '{world.active_window.title}'). Refocusing...")
                try:
                    from backend.tools.apps import focus_window
                    res = focus_window(target_hint)
                    if res.get("success"):
                        await asyncio.sleep(0.5)
                        return True
                except Exception as ex:
                    logger.debug(f"[Recovery Reflex] focus_window error: {ex}")

        # 3. Reflex: Browser DOM Rendering Latency
        if step.action_name.startswith("browser_"):
            logger.info("[Recovery Reflex] Browser action failed to verify. Awaiting 1.2s for DOM stabilization...")
            await asyncio.sleep(1.2)
            return True

        # 4. Reflex: Target Element Off-Screen / Viewport Scroll
        if step.action_name in ("browser_click", "click_ui_element_by_name", "click_text_on_screen"):
            logger.info("[Recovery Reflex] Target may be off-screen. Scrolling down 400px...")
            pyautogui.scroll(-400)
            await asyncio.sleep(0.5)
            return True

        # 5. Default Fallback Reflex: Brief settling sleep
        logger.info("[Recovery Reflex] Applying generic 0.8s settling delay...")
        await asyncio.sleep(0.8)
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
