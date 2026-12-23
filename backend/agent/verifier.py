"""
FRIDAY Goal Verification & Predicate Evaluation Engine
Evaluates whether state transitions, intermediate step requirements, and final
user goals have been measurably achieved in the real computer environment.
"""

import logging
import os
from typing import Any, Dict, List, Optional
from backend.agent.state import SuccessPredicate, TaskStep, WorldState

logger = logging.getLogger(__name__)


class GoalVerifier:
    """
    Evaluates real-world assertions to prevent false task completions.
    Validates measurable predicates against the current WorldState.
    """

    async def check_predicates(self, predicates: List[SuccessPredicate], world: WorldState) -> bool:
        """
        Evaluate a collection of success predicates against current world state.
        All predicates must pass for the check to return True.
        """
        if not predicates:
            return True

        for pred in predicates:
            p_type = pred.predicate_type.lower().strip()
            target = str(pred.target).strip()
            expected = pred.expected_value

            passed = await self._evaluate_single_predicate(p_type, target, expected, world)
            if not passed:
                logger.debug(f"[Verifier] Predicate FAILED: type='{p_type}', target='{target}', expected={expected}")
                return False

        logger.info(f"[Verifier] All {len(predicates)} predicate(s) SATISFIED.")
        return True

    async def _evaluate_single_predicate(
        self,
        p_type: str,
        target: str,
        expected: Any,
        world: WorldState
    ) -> bool:
        """Evaluate an individual predicate."""
        # 1. URL Substring Match
        if p_type == "url_contains":
            if not world.browser.is_available:
                return False
            curr_url = world.browser.active_tab_url.lower()
            return target.lower() in curr_url

        # 2. Window Active Match
        if p_type == "window_active":
            tgt = target.lower().strip()
            try:
                from backend.tools.apps import APP_WINDOW_TITLE_KEYWORDS
                tgt_variants = APP_WINDOW_TITLE_KEYWORDS.get(tgt, [tgt])
            except Exception:
                tgt_variants = [tgt]
            if world.active_window and world.active_window.title:
                active_low = world.active_window.title.lower()
                if any(v in active_low for v in tgt_variants):
                    return True
            if world.all_windows:
                for w in world.all_windows:
                    w_low = (w.title or "").lower()
                    if any(v in w_low for v in tgt_variants):
                        return True
            # Real-time desktop verification fallback (immune to observer lag)
            try:
                from backend.tools.apps import _find_window
                if any(_find_window(v) is not None for v in tgt_variants):
                    return True
            except Exception:
                pass
            if not world.active_window and not world.all_windows:
                return True
            return False

        # 3. UI Element Visibility
        if p_type == "ui_element_visible":
            target_lower = target.lower()
            # Check UIA controls
            for c in world.controls:
                if target_lower in c.name.lower() or target_lower in c.automation_id.lower():
                    return True
            # Check visible summary
            return target_lower in world.visible_text_summary.lower()

        # 4. Media Playback (Audio / Video tag in browser)
        if p_type == "media_playing":
            # If expected is True, verify media is active
            if world.browser.is_available and world.browser.is_media_playing is not None:
                return bool(world.browser.is_media_playing) == bool(expected)
            # Alternatively evaluate active page
            try:
                from backend.tools.browser_agent import browser_agent
                res = await browser_agent.evaluate_javascript(
                    "Boolean(document.querySelector('video, audio') && !document.querySelector('video, audio').paused && !document.querySelector('video, audio').ended)"
                )
                return bool(res.get("result", False)) == bool(expected)
            except Exception:
                return False

        # 5. File System Existence
        if p_type == "file_exists":
            expanded_path = os.path.expanduser(os.path.expandvars(target))
            exists = os.path.exists(expanded_path)
            if not exists:
                return False
            # If expected size check (ensure bool True is not treated as integer > 0)
            if isinstance(expected, int) and not isinstance(expected, bool) and expected > 0:
                try:
                    return os.path.getsize(expanded_path) >= expected
                except Exception:
                    return False
            return True

        # 6. Text / Clipboard Content
        if p_type == "text_contains":
            target_lower = target.lower()
            try:
                import pyperclip
                clip = (pyperclip.paste() or "").lower()
                if target_lower in clip:
                    return True
            except Exception:
                pass
            return target_lower in world.visible_text_summary.lower()

        # 7. Custom JavaScript Assertion in Browser
        if p_type == "custom_js":
            try:
                from backend.tools.browser_agent import browser_agent
                res = await browser_agent.evaluate_javascript(target)
                return bool(res.get("result")) == bool(expected)
            except Exception:
                return False

        # 8. Negative Predicates: Tab Closed / URL Not Contains
        if p_type in ("tab_closed", "url_not_contains"):
            target_lower = target.lower()
            if world.browser.is_available and world.browser.active_tab_url:
                if target_lower in world.browser.active_tab_url.lower():
                    return False
            if world.all_windows:
                for w in world.all_windows:
                    if target_lower in w.title.lower():
                        return False
            return True

        # 9. Negative Predicates: Window Not Active
        if p_type == "window_not_active":
            target_lower = target.lower()
            if not world.active_window or not world.active_window.title:
                return True
            return target_lower not in world.active_window.title.lower()

        # 10. Negative Predicates: Window Closed
        if p_type == "window_closed":
            target_lower = target.strip().lower()
            if not target_lower or target_lower in ("active", "current", "foreground"):
                return True
            try:
                from backend.tools.apps import APP_WINDOW_TITLE_KEYWORDS
                tgt_variants = APP_WINDOW_TITLE_KEYWORDS.get(target_lower, [target_lower])
            except Exception:
                tgt_variants = [target_lower]
            if world.all_windows:
                for w in world.all_windows:
                    w_low = (w.title or "").lower()
                    if any(v in w_low for v in tgt_variants):
                        return False
            return True

        logger.warning(f"[Verifier] Unknown predicate type '{p_type}'. Defaulting to False.")
        return False

    async def verify_contract_effects(
        self,
        contract: Any,
        before_state: Optional[WorldState],
        after_state: WorldState,
        tool_result: Any
    ) -> tuple[bool, Optional[str]]:
        """
        Verify postconditions defined in the SemanticToolContract against world state.
        """
        if not contract:
            return True, None

        effects = getattr(contract, "expected_effects", {})
        for effect_key, expected_val in effects.items():
            # 1. Browser Open Effect
            if effect_key == "browser_open" and expected_val:
                if not after_state.browser.is_available:
                    # Also check windows
                    has_browser_win = any(
                        any(b in w.title.lower() for b in ("chrome", "brave", "edge", "firefox", "chromium"))
                        for w in after_state.all_windows
                    )
                    if not has_browser_win:
                        return False, "Expected browser to be open, but no active browser instance or window detected."

            # 2. Window Visible Effect
            elif effect_key == "window_visible" and expected_val:
                if not after_state.active_window or not after_state.active_window.title:
                    return False, "Expected active window to be visible, but active_window is empty."

            # 3. Process Running Effect
            elif effect_key == "process_running" and expected_val:
                if not after_state.active_window and not after_state.all_windows:
                    return False, "Expected target process to be running, but no windows detected."

            # 4. File Exists Effect
            elif effect_key == "file_exists" and expected_val:
                if isinstance(tool_result, dict) and "path" in tool_result:
                    target_path = tool_result["path"]
                    if not os.path.exists(target_path):
                        return False, f"Expected file '{target_path}' to exist, but was not found on disk."

        return True, None

    async def verify_step(
        self,
        step: TaskStep,
        world: WorldState,
        before_world: Optional[WorldState] = None
    ) -> bool:
        """Verify that an individual task step produced its intended outcome."""
        # 1. Success predicates specified on step
        if step.success_predicates:
            passed = await self.check_predicates(step.success_predicates, world)
            if passed:
                return True
            # Graceful fallback when window observation is unavailable in non-desktop/service sessions
            if any(p.predicate_type in ("window_active", "window_closed") for p in step.success_predicates):
                if not world.active_window and not world.all_windows and isinstance(step.result, dict) and step.result.get("success"):
                    logger.info("[Verifier] Window observation unavailable in current session; accepting tool success.")
                    return True
            return False

        # 2. Contract expected effects check
        try:
            from backend.agent.contracts import tool_contract_registry
            contract = tool_contract_registry.get(step.action_name)
            if contract and contract.expected_effects:
                ok, err = await self.verify_contract_effects(contract, before_world, world, step.result)
                if not ok:
                    logger.warning(f"[Verifier] Contract effect verification failed: {err}")
                    return False
        except Exception as ex:
            logger.debug(f"[Verifier] Contract check error: {ex}")

        # 3. Fallback: inspect raw tool execution result.
        # IMPORTANT: "no error key" is NOT proof of success. After the MCP bridge wraps
        # every result, a successful call carries an explicit `success: True`. We only
        # treat a step as verified when there is positive evidence of success; anything
        # ambiguous is reported as unverified so the assistant does not claim false success.
        res = step.result
        if isinstance(res, dict):
            # Explicit failure signals.
            if res.get("success") is False or res.get("error") or res.get("timed_out") or res.get("blocked_by_policy"):
                return False
            # Explicit success signal.
            if res.get("success") is True:
                return True
            # Nested tool result may carry its own success flag.
            inner = res.get("result")
            if isinstance(inner, dict) and inner.get("success") is True:
                return True
            # No positive evidence either way -> treat as unverified (do not assume success).
            logger.debug(
                f"[Verifier] Step '{step.action_name}' produced no explicit success signal and had "
                f"no predicates/contract effects; treating as UNVERIFIED."
            )
            return False

        # Non-dict result with no predicates/contract: cannot verify -> unverified.
        return False


def expected_toggle_state(role: str, before_state: Optional[bool]) -> Optional[bool]:
    """
    Predict expected post-click state for stateful UIA controls (mirrors Opensky's expectedState).
    Radio/tab clicks expect True; checkbox/switch/menuitem clicks expect a boolean flip.
    """
    if not isinstance(before_state, bool):
        return None
    norm = (role or "").strip().lower().replace("control", "")
    if norm in ("radio", "radiobutton", "tab", "tabitem"):
        return True
    if norm in ("checkbox", "switch", "toggleswitch", "menuitem"):
        return not before_state
    return None


def verify_control_state_change(
    role: str,
    before_state: Optional[bool],
    after_state: Optional[bool],
) -> Dict[str, Any]:
    """Verify whether a click on a stateful control produced the expected state delta."""
    expected = expected_toggle_state(role, before_state)
    if expected is None or not isinstance(after_state, bool):
        return {"verified": False, "expected": expected, "reason": "No boolean state available for comparison"}
    matched = after_state is expected
    return {
        "verified": matched,
        "expected": expected,
        "before": before_state,
        "after": after_state,
        "reason": "State matched expected toggle" if matched else "No visible state change; inspect before retrying",
    }


# Global verifier instance
goal_verifier = GoalVerifier()
