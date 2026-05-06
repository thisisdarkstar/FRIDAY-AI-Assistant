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

import logging
from pathlib import Path
import re
import shlex
import time
from typing import Any, Dict, Optional, TYPE_CHECKING

from pydantic import ValidationError

from backend.tools.registry import get_registry, Tool, register_all_tools, ToolResult
from backend.utils.response_formatting import clean_action_label, friendly_error_response, is_network_error

if TYPE_CHECKING:
    from backend.agent.friday_agent import FridayAgent

logger = logging.getLogger(__name__)

MAX_RETRY_ATTEMPTS = 3
RETRY_DELAY_BASE = 0.5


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
        result = self.dispatch_result(action_line, **kwargs)
        if result is None:
            return None
        return self._format_dispatch_result(result)

    def dispatch_result(self, action_line: str, **kwargs) -> Optional[ToolResult]:
        """Execute a command string and return the structured tool result."""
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
                    return self._execute_tool_result(tool, remaining_args, **kwargs)

        # 3. Direct tool lookup (e.g. "take_screenshot")
        tool = self.registry.get(cmd)
        if tool:
            return self._execute_tool_result(tool, args_str, **kwargs)

        # 4. Fallback: try to find a tool that starts with the command or is close
        # (This is for legacy compatibility with the LLM's preferred formats)
        for name in self.registry.list_tool_names():
            if action_line.startswith(name):
                tool = self.registry.get(name)
                if tool:
                    remaining = action_line[len(name):].strip()
                    return self._execute_tool_result(tool, remaining, **kwargs)

        logger.warning("[ToolDispatcher] No tool found for: %s", action_line)
        return None

    def _execute_tool(self, tool: Tool, args_str: str, **kwargs) -> str:
        result = self._execute_tool_result(tool, args_str, **kwargs)
        return self._format_dispatch_result(result)

    def _execute_tool_result(self, tool: Tool, args_str: str, **kwargs) -> ToolResult:
        """
        Parse arguments and run the tool through the standard pipeline.
        Includes retry logic for transient failures.
        """
        started_at = time.perf_counter()

        # Argument parsing
        # For now, we support simple positional extraction or keyword parsing
        parsed_args = self._parse_args(tool, args_str)
        
        # Merge with explicit kwargs
        final_args = {**parsed_args, **kwargs}
        # Remove confirmation flag from tool inputs
        final_args.pop("confirmed", None)

        try:
            final_args = tool.validate_args(final_args)
        except ValidationError as exc:
            logger.warning(
                "[ToolDispatcher] Argument validation failed name=%s category=%s errors=%s",
                tool.name,
                tool.category,
                exc.errors(),
            )
            message = self._format_validation_error(tool, final_args, exc)
            return ToolResult(success=False, output=message, error=message, data={"tool": tool.name})
        except Exception as exc:
            logger.warning(
                "[ToolDispatcher] Argument validation failed name=%s category=%s error=%s",
                tool.name,
                tool.category,
                exc,
            )
            message = self._format_validation_error(tool, final_args, exc)
            return ToolResult(success=False, output=message, error=message, data={"tool": tool.name})

        if tool.requires_confirmation and not kwargs.get("confirmed"):
            logger.info(
                "[ToolDispatcher] Confirmation required name=%s category=%s",
                tool.name,
                tool.category,
            )
            return self._confirmation_result(tool, args_str, final_args)

        if self._requires_runtime_confirmation(tool, final_args) and not kwargs.get("confirmed"):
            logger.info(
                "[ToolDispatcher] Runtime confirmation required name=%s category=%s args=%s",
                tool.name,
                tool.category,
                args_str,
            )
            return self._confirmation_result(tool, args_str, final_args)

        attempts = MAX_RETRY_ATTEMPTS if getattr(tool, "retryable", False) else 1
        result: ToolResult | None = None
        for attempt in range(1, attempts + 1):
            result = tool.execute(**final_args)
            if result.success or attempt >= attempts:
                break
            time.sleep(RETRY_DELAY_BASE * (2 ** (attempt - 1)))
        if result is None:
            result = ToolResult(success=False, error="Tool did not return a result")
        duration_ms = (time.perf_counter() - started_at) * 1000
        output_preview = (result.output or "")[:200].replace("\n", "\\n")
        error_preview = (result.error or "")[:200].replace("\n", "\\n") if result.error else None
        log_level = logging.INFO if result.success else logging.WARNING
        logger.log(
            log_level,
            "[ToolDispatcher] Tool completed name=%s category=%s success=%s duration_ms=%.1f output=%r error=%r",
            tool.name,
            tool.category,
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
            return self._confirmation_result(tool, args_str, final_args)

        self._remember_artifacts(tool, final_args, result)
        message = self._format_result(tool, final_args, result)
        return ToolResult(
            success=result.success,
            output=message,
            data=result.data,
            error=result.error,
            needs_confirmation=result.needs_confirmation,
        )

    def _confirmation_result(
        self,
        tool: Tool,
        args_str: str,
        final_args: Dict[str, Any] | None = None,
    ) -> ToolResult:
        token = f"CONFIRMATION_REQUIRED:{tool.name}:{args_str}"
        data = {"tool": tool.name, "args": args_str}
        preview = self._confirmation_preview(tool, final_args or {})
        if preview:
            data["preview"] = preview
        return ToolResult(
            success=False,
            output=token,
            error="Confirmation required",
            needs_confirmation=True,
            data=data,
        )

    def _confirmation_preview(self, tool: Tool, final_args: Dict[str, Any]) -> Dict[str, Any] | None:
        if tool.name == "delete_file":
            file_path = str(final_args.get("file_path") or "").strip()
            if not file_path:
                return None
            try:
                from backend.tools.files import preview_delete_file

                return preview_delete_file(file_path)
            except Exception:
                logger.debug("[ToolDispatcher] Could not build delete preview", exc_info=True)
                return None
        return None

    def _format_dispatch_result(self, result: ToolResult | None) -> Optional[str]:
        if result is None:
            return None
        if result.needs_confirmation and result.output:
            return result.output
        if result.output:
            return result.output
        if result.success:
            return "Done."
        return result.error or "Action failed."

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
                param_names = set(params)
                for part in shlex.split(args_str):
                    if "=" not in part:
                        continue
                    key, value = part.split("=", 1)
                    if key not in param_names:
                        parsed_keywords = {}
                        break
                    parsed_keywords[key] = self._coerce_scalar(value)
                if parsed_keywords:
                    return parsed_keywords
            except Exception:
                logger.debug("[ToolDispatcher] Could not parse keyword args for %s", tool.name, exc_info=True)

        # Heuristic 2: tools that primarily consume natural-language payloads should
        # keep the full trailing string as the first argument, even when optional
        # parameters exist after it.
        if len(params) == 1 or first_param in {
            "query",
            "app_name",
            "text",
            "result_ref",
            "url",
            "filename",
            "index",
            "file_path",
            "description",
        }:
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
        if value.strip().lower() in {"true", "false"}:
            return value.strip().lower() == "true"
        return value

    def _split_hotkey(self, raw_value: str) -> list[str]:
        return [part for part in re.split(r"\s*\+\s*", raw_value.lower()) if part]

    def _format_validation_error(self, tool: Tool, final_args: Dict[str, Any], exc: Exception) -> str:
        action_label = self._failure_action_label(tool, final_args)
        if isinstance(exc, ValidationError):
            errors = exc.errors()
            if errors:
                first_error = errors[0]
                location = ".".join(str(part) for part in first_error.get("loc", ()) if part)
                message = first_error.get("msg", "invalid value")
                detail = f"{location}: {message}" if location else message
                return f"Could not {action_label}: invalid arguments ({detail})"
        return f"Could not {action_label}: invalid arguments ({exc})"

    def _requires_runtime_confirmation(self, tool: Tool, final_args: Dict[str, Any]) -> bool:
        """Require confirmation for high-risk tool invocations based on parsed args."""
        if tool.category != "automation":
            if tool.category == "files" and tool.name == "write_file":
                return self._would_overwrite_file(final_args)
            return False

        if tool.name == "press_key":
            key = str(final_args.get("key") or "").strip().lower()
            return key in {"delete", "del"}

        if tool.name == "press_hotkey":
            keys = final_args.get("keys") or ()
            if not isinstance(keys, (list, tuple)):
                keys = [keys]
            combo = "+".join(str(key).strip().lower() for key in keys if str(key).strip())
            return combo in {"ctrl+x"}

        return False

    def _would_overwrite_file(self, final_args: Dict[str, Any]) -> bool:
        raw_path = str(final_args.get("file_path") or "").strip()
        if not raw_path:
            return False
        try:
            return Path(raw_path).expanduser().exists()
        except Exception:
            return False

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

    def _format_result(self, tool: Tool, final_args: Dict[str, Any], result: ToolResult) -> str:
        """Format a ToolResult for FRIDAY's user-facing response path."""
        if result.success:
            if tool.name == "get_active_window":
                payload = result.data if isinstance(result.data, dict) else {}
                title = clean_action_label(payload.get("title") or "")
                if title:
                    width = payload.get("width")
                    height = payload.get("height")
                    if width and height:
                        return f"Active window: {title} ({width} by {height})."
                    return f"Active window: {title}."
            return result.output or "Done."

        error = result.error or result.output or "Unknown error"
        context = self._failure_context(tool)
        if is_network_error(error):
            return friendly_error_response(error, context=context)

        action_label = self._failure_action_label(tool, final_args)
        return f"Could not {action_label}: {error}"

    def _failure_context(self, tool: Tool) -> str:
        if tool.category == "search":
            return "search"
        if tool.category == "download":
            return "download"
        return "action"

    def _failure_action_label(self, tool: Tool, final_args: Dict[str, Any]) -> str:
        if tool.name == "open_app":
            target = clean_action_label(final_args.get("app_name") or final_args.get("app"))
            return f"open {target}" if target else "open that app"
        if tool.name == "close_app":
            target = clean_action_label(final_args.get("app_name") or final_args.get("app"))
            return f"close {target}" if target else "close that app"
        if tool.name == "open_url":
            return "open that website"
        if tool.name == "delete_file":
            return "delete that file"
        if tool.name == "find_and_click":
            target = clean_action_label(final_args.get("text"))
            return f"click on {target}" if target else "click that item"
        if tool.name in {"mouse_click", "mouse_double_click", "mouse_right_click"}:
            return "click"
        if tool.name == "mouse_move":
            return "move the mouse"
        if tool.name == "type_text":
            return "type the text"
        if tool.name == "download_file":
            return "download that file"
        if tool.category == "download":
            return "download that"
        if tool.category == "search":
            return "search right now"
        description = clean_action_label(tool.description).lower()
        return description or tool.name.replace("_", " ")
