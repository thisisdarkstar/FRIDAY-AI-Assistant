"""
FRIDAY Self-Critique & Correction Gate
Detects natural user corrections at 0ms cost, records them to v11_refinement_log.jsonl,
and distills a behavioral lesson into Learned Rules in the background.
"""

import json
import logging
import re
from typing import Optional

from backend.memory.learned_rules import add_rule
from backend.memory.refinement_log import record_refinement_case

logger = logging.getLogger(__name__)

CORRECTION_PATTERNS = re.compile(
    r"\b("
    r"you(?:'re| are) wrong"
    r"|that(?:'s| is) (?:not right|wrong|incorrect|not what i)"
    r"|not what i (?:said|meant|asked|told you)"
    r"|you (?:got it|used the) wrong"
    r"|wrong (?:date|time|format|syntax|tool|approach|app|window)"
    r"|that(?:'s| is) not (?:how|what|the right)"
    r"|no[,\s]+(?:i (?:said|meant|asked)|that(?:'s| is) not)"
    r"|you(?:'re| are) (?:using|doing) it wrong"
    r"|you did (?:it|that) wrong"
    r"|that was (?:wrong|incorrect|not right)"
    r")\b",
    re.IGNORECASE,
)


def _is_valid_behavioral_rule(rule: str) -> bool:
    """Reject internal Python/API implementation notes and anti-UX confirmation rules."""
    low = (rule or "").strip().lower()
    if len(low) < 8:
        return False
    if not (low.startswith("when ") or low.startswith("always ")):
        return False
    code_markers = (
        "win32", "iszoomed", "getwindowplacement", "pygetwindow", "pyautogui",
        "playwright", "asyncio", "sqlite", ".py", "api ", "hwnd",
    )
    if any(m in low for m in code_markers):
        return False
    if "scroll" in low and "confirm" in low:
        return False
    return True


def is_user_correction(text: str) -> bool:
    """Zero-cost regex gate returning True when the user is correcting FRIDAY's previous turn."""
    return bool(CORRECTION_PATTERNS.search((text or "").strip()))


async def process_user_correction_bg(
    correction_text: str,
    prior_query: str = "",
    prior_response: str = "",
    prior_tool: Optional[str] = None,
) -> None:
    """Record correction to v11_refinement_log and distill a concise Learned Rule in background."""
    try:
        if prior_query:
            record_refinement_case(
                query=prior_query,
                event_type="user_correction",
                predicted_tool=prior_tool,
                details=f"User correction: {correction_text[:180]}",
            )

        from backend.agent.core import friday_agent
        prompt = (
            "The user just corrected FRIDAY's previous action.\n"
            f"Previous user query: {prior_query}\n"
            f"Previous tool used: {prior_tool or 'none'}\n"
            f"Previous response: {prior_response[:250]}\n"
            f"User correction: {correction_text}\n\n"
            "Extract ONE specific, actionable end-user assistant behavioral rule under 15 words starting with "
            "'When ' or 'Always ' so FRIDAY avoids this mistake next time. "
            "Never mention internal code/APIs (e.g. win32gui) and never require extra confirmation for simple actions like scrolling. "
            "Return ONLY valid JSON: {\"rule\": \"...\"}. If nothing specific can be extracted, return {\"rule\": \"\"}."
        )
        raw = await friday_agent._execute_reasoning_model(prompt)
        match = re.search(r"\{.*\}", raw or "", re.DOTALL)
        if not match:
            return
        data = json.loads(match.group(0))
        rule = str(data.get("rule") or "").strip()
        if _is_valid_behavioral_rule(rule):
            add_rule(rule_text=rule, category="reflection", origin="self_critique")
            logger.info(f"[Reflection] Distilled behavioral rule from correction: '{rule}'")
    except Exception as e:
        logger.debug(f"[Reflection] Background correction critique note: {e}")
