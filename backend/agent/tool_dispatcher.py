"""
ToolDispatcher — standardized orchestration layer for FRIDAY tool execution.

Problem it solves:
    Previously, FridayAgent manualy handled tool execution via massive if/elif
    chains, bypassing the ToolRegistry and hardcoding tool-specific parsing.
    Adding a new tool required modifying the core agent logic.

Solution:
    ToolDispatcher acts as a middleware that:
    1.  Maps "canonical action strings" (from LLM/Router) to ToolRegistry tools.
    2.  Handles parameter extraction and type normalization.
    3.  Enforces global execution policies (confirmation, logging, sandboxing).
    4.  Provides a unified interface for FridayAgent to execute any tool.
"""

from __future__ import annotations

import inspect
import logging
import re
import shlex
import time
import functools
from typing import Any, Dict, Optional, TYPE_CHECKING

from backend.tools.registry import get_registry, Tool, register_all_tools, ToolResult

if TYPE_CHECKING:
    from backend.agent.friday_agent import FridayAgent

logger = logging.getLogger(__name__)

MAX_RETRY_ATTEMPTS = 3
RETRY_DELAY_BASE = 0.5

# Friendly clarification questions for tools that require a target argument.
_CLARIFICATION_MESSAGES: dict[str, str] = {
    "close_app":            "Which app would you like me to close?",
    "close_app_by_name":    "Which app would you like me to close?",
    "open_app":             "Which app would you like me to open?",
    "open_url":             "Which website would you like me to open?",
    "activate_app_by_name": "Which app would you like me to switch to?",
    "minimize_app_by_name": "Which app would you like me to minimise?",
    "maximize_app_by_name": "Which app would you like me to maximise?",
    "search":               "What would you like me to search for?",
    "type_text":            "What text would you like me to type?",
    "find_and_click":       "What text on screen should I click?",
    "press_key":            "Which key would you like me to press?",
    "download_file":        "What would you like me to download?",
    "open_file":            "Which file would you like me to open?",
    "read_file_content":    "Which file would you like me to read?",
}


def _clarification_for_tool(tool_name: str) -> str:
    return _CLARIFICATION_MESSAGES.get(
        tool_name,
        "Could you be more specific? I'm not sure what you'd like me to act on.",
    )


def with_retry(max_attempts: int = MAX_RETRY_ATTEMPTS, delay: float = RETRY_DELAY_BASE):
    """Retry decorator for tool execution with exponential backoff."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_error = None
            tool = args[1] if len(args) > 1 and isinstance(args[1], Tool) else None
            risk_level = getattr(tool, "risk_level", "safe") if tool else "safe"
            attempts = 1 if risk_level in {"destructive", "power"} else max_attempts
            for attempt in range(attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_error = e
                    if attempt < attempts - 1:
                        wait_time = delay * (2 ** attempt)
                        logger.warning(
                            "[ToolDispatcher] Retry %d/%d for %s after %.1fs: %s",
                            attempt + 1, attempts, func.__name__, wait_time, e
                        )
                        time.sleep(wait_time)
                    else:
                        logger.error(
                            "[ToolDispatcher] All %d attempts failed for %s: %s",
                            attempts, func.__name__, last_error,
                            exc_info=True,
                        )
            raise last_error
        return wrapper
    return decorator

class ToolDispatcher:
    """
    Standardized tool execution engine.
    """

    def __init__(self, agent: FridayAgent):
        self.agent = agent
        self.registry = get_registry()
        # Refresh registrations so tests and runtime patches do not leave stale callables.
        register_all_tools()
        
        # Mapping of legacy "action prefixes" to tool categories or specific tools.
        # This helps bridge the gap while we migrate the intent router.
        self._category_map = {
            "system": "system",
            "apps": "apps",
            "window": "window",
            "files": "files",
            "search": "search",
            "download": "download",
            "screenshot": "screenshot",
            "clipboard": "clipboard",
            "automation": "automation",
        }

    def dispatch(self, action_line: str, **kwargs) -> Optional[str]:
        """
        Execute a tool based on a command string.
        
        Examples:
            "open_app chrome"
            "system adjust_volume 50"
            "search query='python tutorial'"
        """
        action_line = action_line.strip()
        if not action_line:
            return None

        logger.info("[ToolDispatcher] Dispatching: %s", action_line)

        # 1. Parse the action line into (command, args_string)
        parts = action_line.split(" ", 1)
        cmd = parts[0].lower()
        args_str = parts[1] if len(parts) > 1 else ""

        # 2. Check for category prefix (e.g. "system adjust_volume")
        if cmd in self._category_map:
            # If the next word is also a command, shift it.
            # Example: "system adjust_volume 50" -> tool="adjust_volume", args="50"
            sub_parts = args_str.split(" ", 1)
            if sub_parts:
                tool_name = sub_parts[0].lower()
                remaining_args = sub_parts[1] if len(sub_parts) > 1 else ""
                
                tool = self.registry.get(tool_name)
                if tool:
                    return self._execute_tool(tool, remaining_args, **kwargs)

        # 3. Direct tool lookup (e.g. "take_screenshot")
        tool = self.registry.get(cmd)
        if tool:
            return self._execute_tool(tool, args_str, **kwargs)

        # 4. Fallback: try to find a tool that starts with the command or is close
        # (This is for legacy compatibility with the LLM's preferred formats)
        for name in self.registry.list_tool_names():
            if action_line.startswith(name):
                tool = self.registry.get(name)
                if tool:
                    remaining = action_line[len(name):].strip()
                    return self._execute_tool(tool, remaining, **kwargs)

        logger.warning("[ToolDispatcher] No tool found for: %s", action_line)
        return None

    @with_retry(max_attempts=MAX_RETRY_ATTEMPTS, delay=RETRY_DELAY_BASE)
    def _execute_tool(self, tool: Tool, args_str: str, **kwargs) -> str:
        """
        Parse arguments and run the tool through the standard pipeline.
        Includes retry logic for transient failures.
        """
        started_at = time.perf_counter()

        # Enforcement: confirmation
        if tool.requires_confirmation and not kwargs.get("confirmed"):
            logger.info(
                "[ToolDispatcher] Confirmation required name=%s category=%s",
                tool.name,
                tool.category,
            )
            return f"CONFIRMATION_REQUIRED:{tool.name}:{args_str}"

        # Argument parsing
        # For now, we support simple positional extraction or keyword parsing
        parsed_args = self._parse_args(tool, args_str)
        
        # Merge with explicit kwargs
        final_args = {**parsed_args, **kwargs}
        # Remove confirmation flag from tool inputs
        final_args.pop("confirmed", None)

        # Detect missing required args before calling — prevents raw TypeErrors
        # from reaching TTS. Return a polite clarification question instead.
        try:
            sig = inspect.signature(tool.function)
            missing = [
                name for name, param in sig.parameters.items()
                if (
                    param.default is inspect.Parameter.empty
                    and param.kind in (
                        inspect.Parameter.POSITIONAL_OR_KEYWORD,
                        inspect.Parameter.POSITIONAL_ONLY,
                        inspect.Parameter.KEYWORD_ONLY,
                    )
                    and name not in final_args
                )
            ]
            if missing:
                logger.warning(
                    "[ToolDispatcher] Missing required args for %s: %s", tool.name, missing
                )
                return _clarification_for_tool(tool.name)
        except (ValueError, TypeError):
            pass

        result = tool.execute(**final_args)
        duration_ms = (time.perf_counter() - started_at) * 1000
        output_preview = (result.output or "")[:200].replace("\n", "\\n")
        error_preview = (result.error or "")[:200].replace("\n", "\\n") if result.error else None
        log_level = logging.INFO if result.success else logging.WARNING
        logger.log(
            log_level,
            "[ToolDispatcher] Tool completed name=%s category=%s risk=%s success=%s duration_ms=%.1f output=%r error=%r",
            tool.name,
            tool.category,
            tool.risk_level,
            result.success,
            duration_ms,
            output_preview,
            error_preview,
        )
        
        # If the tool explicitly requested confirmation (legacy or new)
        if result.needs_confirmation:
            logger.info(
                "[ToolDispatcher] Tool requested confirmation name=%s category=%s",
                tool.name,
                tool.category,
            )
            return f"CONFIRMATION_REQUIRED:{tool.name}:{args_str}"

        self._remember_artifacts(tool, final_args, result)
        return str(result)

    def _parse_args(self, tool: Tool, args_str: str) -> Dict[str, Any]:
        """
        Heuristic argument parser.
        In the future, this will use Pydantic schemas.
        """
        if not args_str:
            return {}

        params = tool.parameters or {}
        if not params:
            return {}

        first_param = next(iter(params))
        raw_value = args_str.strip().strip("'").strip('"')

        # Heuristic 1: explicit key=value syntax, preserving quoted strings.
        if "=" in args_str:
            try:
                parsed_keywords: Dict[str, Any] = {}
                for part in shlex.split(args_str):
                    if "=" not in part:
                        continue
                    key, value = part.split("=", 1)
                    parsed_keywords[key] = self._coerce_scalar(value)
                if parsed_keywords:
                    return parsed_keywords
            except Exception:
                logger.debug("[ToolDispatcher] Could not parse keyword args for %s", tool.name, exc_info=True)

        # Heuristic 2: tools that primarily consume natural-language payloads should
        # keep the full trailing string as the first argument, even when optional
        # parameters exist after it.
        if len(params) == 1 or first_param in {"query", "app_name", "text", "result_ref", "url", "filename", "index"}:
            if tool.name == "press_hotkey":
                return {first_param: self._split_hotkey(raw_value)}
            return {first_param: raw_value}

        # Heuristic 3: positional mapping for truly structured tools.
        try:
            parts = shlex.split(args_str)
            if parts:
                parsed = {}
                param_names = list(params.keys())
                for i, part in enumerate(parts):
                    if i < len(param_names):
                        parsed[param_names[i]] = self._coerce_scalar(part)
                return parsed
        except Exception:
            pass

        return {first_param: raw_value}

    def _coerce_scalar(self, value: Any) -> Any:
        if not isinstance(value, str):
            return value
        if value.isdigit():
            return int(value)
        if value.replace(".", "", 1).isdigit():
            return float(value)
        return value

    def _split_hotkey(self, raw_value: str) -> list[str]:
        return [part for part in re.split(r"\s*\+\s*", raw_value.lower()) if part]

    def _remember_artifacts(self, tool: Tool, final_args: Dict[str, Any], result: ToolResult) -> None:
        if not result.success:
            return

        mem = getattr(self.agent, "_mem", None)
        if mem is None:
            return

        payload = result.data if isinstance(result.data, dict) else {}
        if not isinstance(payload, dict):
            return

        if tool.category == "search":
            results = payload.get("results")
            query = str(payload.get("query") or final_args.get("query") or "").strip()
            if query and isinstance(results, list):
                mem.remember_search_results(query, results)

        if tool.name in {"find_download_candidates", "download_from_query"}:
            query = str(payload.get("query") or final_args.get("query") or "").strip()
            candidates = payload.get("candidates")
            candidate = payload.get("candidate")
            if query and isinstance(candidates, list):
                mem.remember_download_candidates(query, candidates)
            elif query and isinstance(candidate, dict):
                mem.remember_download_candidates(query, [candidate])

        if tool.category == "screenshot":
            screenshot_path = payload.get("path")
            if screenshot_path:
                mem.last_screenshot_path = screenshot_path

        if tool.category == "download":
            download_path = payload.get("path")
            if not download_path and isinstance(payload.get("download"), dict):
                download_path = payload["download"].get("path")
            if download_path:
                mem.last_downloaded_path = download_path

    # Removed _format_result as it's now handled by ToolResult.__str__
