"""
MCP (Model Context Protocol) Bridge for FRIDAY AI
Enables connecting to standard MCP servers (stdio, SSE, HTTP) to discover and execute tools.
"""

import asyncio
import json
import logging
import os
import time
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class MCPToolDefinition(BaseModel):
    name: str
    description: str
    input_schema: Dict[str, Any] = Field(default_factory=dict)
    server_name: str = "default"
    environment: str = "desktop_ui"
    risk_level: str = "safe"
    verification_strategy: str = "generic"


class MCPBridge:
    """Manages connections to standard MCP servers, registers tools, and enforces safety boundaries."""

    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or os.getenv("MCP_CONFIG_PATH", "data/mcp_config.json")
        self.servers: Dict[str, Any] = {}
        self.tools: Dict[str, MCPToolDefinition] = {}
        # Names that were registered more than once (the later registration wins and the
        # earlier handler becomes unreachable). Asserted empty by the registry invariant test.
        self.registration_conflicts: List[Dict[str, str]] = []

    def load_config(self) -> Dict[str, Any]:
        """Load MCP server definitions from json file."""
        if not os.path.exists(self.config_path):
            logger.debug(f"MCP config not found at {self.config_path}, skipping.")
            return {}
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load MCP config from {self.config_path}: {e}")
            return {}

    async def initialize(self) -> None:
        """Discover and initialize configured MCP servers."""
        config = self.load_config()
        mcp_servers = config.get("mcpServers", {})
        for name, srv_config in mcp_servers.items():
            try:
                logger.info(f"Connecting to MCP server '{name}'...")
                self.servers[name] = srv_config
            except Exception as e:
                logger.error(f"Error initializing MCP server '{name}': {e}", exc_info=True)

    def register_manual_tool(
        self,
        name: str,
        description: str,
        input_schema: Dict[str, Any],
        handler: Any,
        server_name: str = "internal",
        environment: str = "desktop_ui",
        risk_level: str = "safe",
        verification_strategy: str = "generic"
    ) -> None:
        """Register an internal or custom tool into the MCP bridge with semantic metadata."""
        from backend.tools.contracts import TOOL_CONTRACTS
        contract = TOOL_CONTRACTS.get(name)
        if contract:
            env_val = contract.environment.value
            risk_val = contract.risk_level.value
            ver_val = contract.verification_strategy
        else:
            env_val = environment
            risk_val = risk_level
            ver_val = verification_strategy

        # Registration is a plain dict write, so a duplicate name silently REPLACES the earlier
        # tool and its handler. That shipped once already (`search_wikipedia` was registered by
        # both search.py and research.py, and search.py's implementation was dead). Record and
        # surface conflicts instead of losing tools quietly.
        existing = self.tools.get(name)
        if existing is not None:
            # Re-registering the same dynamic tool within 'sandboxed_skills' is an update/manifest reload,
            # not an accidental shadowing conflict between modules or servers.
            if existing.server_name != server_name or server_name != "sandboxed_skills":
                conflict = {
                    "name": name,
                    "previous_server": existing.server_name,
                    "new_server": server_name,
                }
                self.registration_conflicts.append(conflict)
                logger.warning(
                    f"[MCPBridge] Duplicate tool registration for '{name}': "
                    f"'{existing.server_name}' is being overwritten by '{server_name}'. "
                    f"The earlier handler is now unreachable."
                )

        self.tools[name] = MCPToolDefinition(
            name=name,
            description=description,
            input_schema=input_schema,
            server_name=server_name,
            environment=env_val,
            risk_level=risk_val,
            verification_strategy=ver_val
        )
        setattr(self, f"_handler_{name}", handler)

    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a tool by name with arguments, fail-closed safety policy evaluation,
        non-blocking execution (sync handlers run in a worker thread so they never block
        the asyncio event loop), and a per-tool timeout.
        """
        if name not in self.tools:
            return {"success": False, "verified": False, "error": f"Tool '{name}' not found in MCP registry."}

        arguments = arguments or {}

        # 1. Central Safety Policy Boundary Evaluation (FAIL-CLOSED).
        # If evaluation itself errors, we DENY rather than silently allowing a
        # potentially destructive OS action to proceed.
        try:
            from backend.server.policy import safety_policy, PolicyDecision
            decision, reason = safety_policy.evaluate(name, arguments)
            if decision == PolicyDecision.DENY:
                logger.warning(f"[Safety Policy] Action BLOCKED for '{name}': {reason}")
                return {"success": False, "verified": False, "error": reason, "blocked_by_policy": True}
            if decision == PolicyDecision.CONFIRMATION_REQUIRED:
                logger.info(f"[Safety Policy] Action REQUIRES CONFIRMATION for '{name}': {reason}")
                return {"success": False, "verified": False, "error": reason, "requires_confirmation": True}
        except Exception as ex:
            logger.error(f"[Safety Policy] Evaluation error for '{name}' — denying (fail-closed): {ex}")
            return {
                "success": False,
                "verified": False,
                "error": f"Safety policy evaluation failed; action denied for safety: {ex}",
                "blocked_by_policy": True,
            }

        # 2. Pre-execution Tool Critic check (FAIL-CLOSED).
        try:
            from backend.agent.critic import tool_critic
            verdict = tool_critic.validate_tool_call(name, arguments, bridge=self)
            if not verdict.approved:
                logger.warning(f"[ToolCritic] Action BLOCKED for '{name}': {verdict.reason}")
                return {
                    "success": False,
                    "verified": False,
                    "error": verdict.reason,
                    "failure_type": verdict.failure_type.value if verdict.failure_type else "CRITIC_REJECTED",
                    "blocked_by_critic": True,
                }
            arguments = verdict.sanitized_arguments
        except Exception as ex:
            logger.error(f"[ToolCritic] Validation error for '{name}' — denying (fail-closed): {ex}")
            return {
                "success": False,
                "verified": False,
                "error": f"ToolCritic validation error; action denied for safety: {ex}",
                "blocked_by_critic": True,
            }

        # 3. Tool Execution
        tool_def = self.tools[name]
        handler = getattr(self, f"_handler_{name}", None)
        if not handler:
            return {"success": False, "verified": False, "error": f"No execution handler registered for tool '{name}'"}

        # Normalize arguments to tolerate common LLM mistakes: alias mismatches (e.g. 'path'
        # vs 'directory') and unexpected extra kwargs that would otherwise raise TypeError.
        arguments = self._normalize_arguments(handler, arguments)

        timeout_s = self._resolve_tool_timeout(name)
        t0 = time.perf_counter()
        try:
            from backend.observability import async_span, record_tool_call
            async with async_span(f"tool:{name}", {"tool": name}):
                if asyncio.iscoroutinefunction(handler):
                    coro = handler(**arguments)
                else:
                    # Run blocking synchronous handlers off the event loop so a slow OS/browser
                    # call (pyautogui, subprocess, win32, playwright) cannot freeze the server.
                    coro = asyncio.to_thread(lambda: handler(**arguments))

                result = await asyncio.wait_for(coro, timeout=timeout_s)

                output = {"success": True, "result": result}
                if isinstance(result, dict):
                    # Merge top-level keys like 'message', 'error', 'success' for clean caller inspection
                    for k, v in result.items():
                        if k not in output:
                            output[k] = v
                    if result.get("success") is False:
                        output["success"] = False

                # 4. Post-Action Verification (Phase 2 Item 2.1)
                is_verified = await self._verify_tool_effect(name, arguments, output)
                output["verified"] = is_verified
                if not is_verified and output.get("success") is True:
                    output["success"] = False
                    output["error"] = output.get("error") or f"Tool '{name}' executed but post-action effect could not be verified."

                duration_ms = (time.perf_counter() - t0) * 1000
                is_ok = bool(output.get("success")) and bool(output.get("verified"))
                record_tool_call(
                    tool_name=name,
                    duration_ms=duration_ms,
                    success=is_ok,
                    failure_type=output.get("failure_type") or (None if is_ok else "VERIFICATION_FAILED")
                )
                return output
        except asyncio.TimeoutError:
            duration_ms = (time.perf_counter() - t0) * 1000
            logger.error(f"[MCP] Tool '{name}' timed out after {timeout_s}s")
            try:
                from backend.observability import record_tool_call
                record_tool_call(tool_name=name, duration_ms=duration_ms, success=False, failure_type="TIMEOUT")
            except Exception:
                pass
            return {
                "success": False,
                "verified": False,
                "error": f"Tool '{name}' timed out after {timeout_s} seconds",
                "timed_out": True,
            }
        except asyncio.CancelledError:
            # Propagate cancellation so the TaskController can honour barge-in / stop requests.
            raise
        except Exception as e:
            duration_ms = (time.perf_counter() - t0) * 1000
            logger.exception(f"Error calling MCP tool '{name}': {e}")
            try:
                from backend.observability import record_tool_call
                record_tool_call(tool_name=name, duration_ms=duration_ms, success=False, failure_type="EXECUTION_ERROR")
            except Exception:
                pass
            return {"success": False, "verified": False, "error": str(e)}

    async def _verify_tool_effect(
        self,
        name: str,
        arguments: Dict[str, Any],
        output: Dict[str, Any]
    ) -> bool:
        """
        Verify post-action environmental effects against real-world state.
        Consumes verification_strategy and validates predicates (window_active,
        url_contains, file_exists, media_playing, ui_element_visible).
        """
        # If the action has already failed, it cannot be verified.
        if output.get("success") is False:
            return False

        # If the tool handler itself explicitly returned a verified status, honor it.
        # However, if verified is explicitly False, the tool itself declared failure.
        if "verified" in output:
            return bool(output.get("verified"))

        # Look up tool definition and semantic contract
        try:
            from backend.tools.contracts import TOOL_CONTRACTS
            tool_def = self.tools.get(name)
            contract = TOOL_CONTRACTS.get(name)

            strategy = "generic"
            if tool_def and getattr(tool_def, "verification_strategy", None):
                strategy = tool_def.verification_strategy
            elif contract and getattr(contract, "verification_strategy", None):
                strategy = contract.verification_strategy

            # Fallback heuristic mapping if strategy is still generic:
            if strategy == "generic":
                if name in ("write_file", "append_to_file", "create_directory", "copy_file", "move_file", "download_file"):
                    strategy = "filesystem"
                elif name in ("delete_file", "delete_directory", "remove_file"):
                    strategy = "filesystem_deleted"
                elif name in ("launch_app", "focus_window", "launch_via_windows_search"):
                    strategy = "uia"
                elif name in ("browser_navigate", "browse_page", "browser_open"):
                    strategy = "dom"
                elif name in ("run_terminal_command", "execute_sandboxed_python"):
                    strategy = "exit_code"

            from backend.agent.state import SuccessPredicate, WorldState
            from backend.agent.verifier import goal_verifier

            # 1. Filesystem Strategy
            if strategy in ("filesystem", "file_exists", "filesystem_deleted"):
                target_path = (
                    arguments.get("path")
                    or arguments.get("file_path")
                    or arguments.get("destination")
                    or arguments.get("dest")
                    or arguments.get("directory")
                    or output.get("path")
                )
                if target_path:
                    norm_path = os.path.abspath(os.path.expanduser(str(target_path)))
                    is_deletion = (
                        strategy == "filesystem_deleted"
                        or name in ("delete_file", "delete_directory", "remove_file")
                        or arguments.get("action") == "delete"
                    )
                    if is_deletion:
                        if os.path.exists(norm_path):
                            output["error"] = output.get("error") or f"Expected '{target_path}' to be deleted, but it still exists."
                            return False
                        return True
                    else:
                        pred = SuccessPredicate(predicate_type="file_exists", target=norm_path)
                        dummy_world = WorldState()
                        passed = await goal_verifier.check_predicates([pred], dummy_world)
                        if not passed:
                            output["error"] = output.get("error") or f"Expected file '{target_path}' to exist, but was not found on disk."
                            return False
                        return True
                return True

            # 2. Browser DOM / URL Contains Strategy
            if strategy in ("dom", "url_contains"):
                target_url = arguments.get("url") or arguments.get("link")
                if target_url:
                    from backend.agent.observer import unified_observer
                    world = await unified_observer.capture_world_state()
                    if world.browser.is_available:
                        pred = SuccessPredicate(predicate_type="url_contains", target=str(target_url))
                        passed = await goal_verifier.check_predicates([pred], world)
                        if not passed:
                            import urllib.parse
                            domain = urllib.parse.urlparse(str(target_url)).netloc or str(target_url)
                            pred_domain = SuccessPredicate(predicate_type="url_contains", target=domain)
                            passed = await goal_verifier.check_predicates([pred_domain], world)
                            if not passed:
                                output["error"] = output.get("error") or f"Browser URL does not contain '{domain}'."
                                return False
                return True

            # 3. Media Playing Strategy
            if strategy in ("media", "media_playing"):
                from backend.agent.observer import unified_observer
                world = await unified_observer.capture_world_state()
                if world.browser.is_available:
                    pred = SuccessPredicate(predicate_type="media_playing", expected_value=True)
                    passed = await goal_verifier.check_predicates([pred], world)
                    if not passed:
                        output["error"] = output.get("error") or "Media is not playing in the active browser session."
                        return False
                return True

            # 4. UIA / Active Window Strategy
            if strategy in ("uia", "window_active", "ui_element_visible"):
                target_app = (
                    arguments.get("app_name")
                    or arguments.get("title")
                    or arguments.get("window_name")
                    or arguments.get("app_name_or_path")
                    or arguments.get("element_name")
                    or arguments.get("name")
                )
                if target_app:
                    from backend.agent.observer import unified_observer
                    target_str = str(target_app).strip().lower().replace(".exe", "").replace(".cmd", "")

                    for attempt in range(3):
                        world = await unified_observer.capture_world_state()
                        # If GUI windowing isn't available in environment (e.g. headless CI), don't false-fail
                        if not world.all_windows and not world.active_window:
                            return True

                        # Check if target is a web URL or domain
                        if any(target_str.startswith(p) for p in ("http://", "https://", "www.")) or any(target_str.endswith(ext) for ext in (".com", ".org", ".net", ".io")):
                            if any(any(b in (w.title.lower() if w.title else "") for b in ("chrome", "edge", "brave", "firefox", "browser")) for w in world.all_windows):
                                return True

                        pred = SuccessPredicate(predicate_type="window_active", target=target_str)
                        if await goal_verifier.check_predicates([pred], world):
                            return True
                        if any(target_str in (w.title.lower() if w.title else "") for w in world.all_windows):
                            return True
                        pred_ui = SuccessPredicate(predicate_type="ui_element_visible", target=target_str)
                        if await goal_verifier.check_predicates([pred_ui], world):
                            return True
                        if attempt < 2:
                            await asyncio.sleep(0.3)

                    output["error"] = output.get("error") or f"Target window or UI element '{target_app}' was not found active or visible."
                    return False
                return True

            # 5. Exit Code Strategy
            if strategy in ("exit_code",):
                exit_code = output.get("exit_code")
                if exit_code is not None and exit_code != 0:
                    output["error"] = output.get("error") or f"Process exited with non-zero status code: {exit_code}"
                    return False
                return True

            # Generic fallback: if tool succeeded without error, consider it verified
            return True

        except Exception as e:
            logger.warning(f"[MCPBridge] Verification check for '{name}' encountered error: {e}")
            return True

    # Per-tool timeout resolution.
    # Long-running tools (research, media download, deep browser automation) get a larger
    # budget; everything else uses a conservative default that still prevents indefinite hangs.
    DEFAULT_TOOL_TIMEOUT_S = 60.0
    LONG_RUNNING_TOOL_TIMEOUTS = {
        "conduct_deep_research": 300.0,
        "download_media_video": 600.0,
        "convert_media_ffmpeg": 600.0,
        "create_and_heal_tool": 300.0,
        "execute_sandboxed_python": 120.0,
        "browse_interactive_task": 300.0,
        "record_screen": 300.0,
        "start_screen_recording": 300.0,
        "crawl_webpage": 180.0,
        "create_pdf_document": 180.0,
        "create_word_document": 120.0,
    }

    def _resolve_tool_timeout(self, name: str) -> float:
        """Return the execution timeout (seconds) for a given tool."""
        # A tool definition may override via input_schema metadata: {"x_timeout_seconds": N}
        try:
            tool_def = self.tools.get(name)
            if tool_def and isinstance(tool_def.input_schema, dict):
                override = tool_def.input_schema.get("x_timeout_seconds")
                if isinstance(override, (int, float)) and override > 0:
                    return float(override)
        except Exception:
            pass
        return self.LONG_RUNNING_TOOL_TIMEOUTS.get(name, self.DEFAULT_TOOL_TIMEOUT_S)

    # Common argument aliases LLMs frequently substitute. Maps alias -> canonical candidates.
    ARG_ALIASES = {
        "path": ["directory", "file_path", "dir", "folder"],
        "directory": ["path", "dir", "folder"],
        "file_path": ["path", "filepath", "file"],
        "dir": ["directory", "path", "folder"],
        "folder": ["directory", "path", "dir"],
        "topic": ["query", "q", "search_query", "subject", "research_topic", "prompt", "text"],
        "query": ["q", "search_query", "text", "prompt", "topic", "subject"],
        "text": ["content", "message", "body"],
        "url": ["link", "href", "address"],
        "app_name": ["app_name_or_path", "application_name", "app", "application", "name", "program", "target", "path"],
        "app_name_or_path": ["app_name", "application_name", "app", "application", "name", "program", "path"],
        "application_name": ["app_name", "app_name_or_path", "app", "application", "name", "program"],
        "app": ["app_name_or_path", "app_name", "application_name", "application", "name"],
        "application": ["app_name_or_path", "app_name", "application_name", "app", "name"],
        "name": ["app_name_or_path", "app_name", "application_name", "app", "application"],
        "title_keyword": ["app_name", "application_name", "window_title", "title", "name", "target"],
        "window_title": ["title_keyword", "app_name", "application_name", "title", "name", "target"],
        "message": ["text", "msg", "content", "body"],
        "command": ["cmd", "shell_command"],
        "level": ["value", "volume", "amount", "percent"],
        "position": ["direction", "pos", "side", "alignment"],
        "direction": ["position", "pos", "side", "alignment"],
        "seconds": ["duration_seconds", "duration", "time", "secs"],
        "duration_seconds": ["seconds", "duration", "time", "secs"],
        "text_query": ["target_text", "text", "query", "target"],
        "target_text": ["text_query", "text", "query", "target"],
    }

    def _normalize_arguments(self, handler: Any, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Reconcile LLM-provided argument names with the handler's real signature.

        - Remaps common aliases (e.g. the model passes 'path' but the tool expects 'directory').
        - Drops unexpected kwargs the handler cannot accept (unless it accepts **kwargs),
          converting a hard TypeError into a best-effort call.
        This makes tool execution robust to weaker models that guess parameter names.
        """
        import inspect
        try:
            sig = inspect.signature(handler)
        except (TypeError, ValueError):
            return arguments  # builtin / unintrospectable; pass through

        params = sig.parameters
        accepts_kwargs = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
        valid_names = {n for n, p in params.items()
                       if p.kind in (inspect.Parameter.POSITIONAL_OR_KEYWORD, inspect.Parameter.KEYWORD_ONLY)}

        if accepts_kwargs:
            return arguments  # handler tolerates anything

        normalized: Dict[str, Any] = {}
        unknown: Dict[str, Any] = {}
        for key, value in arguments.items():
            if key in valid_names:
                normalized[key] = value
            else:
                unknown[key] = value

        # 1. Try to place unknown args via explicit aliases into an as-yet-unfilled valid parameter.
        for key, value in list(unknown.items()):
            for candidate in self.ARG_ALIASES.get(key, []):
                if candidate in valid_names and candidate not in normalized:
                    normalized[candidate] = value
                    logger.info(f"[MCP] Remapped argument '{key}' -> '{candidate}' for handler.")
                    del unknown[key]
                    break

        # 2. Substring / fuzzy stem matching (e.g. app_name matches app_name_or_path, file matches file_path)
        for key, value in list(unknown.items()):
            for vname in valid_names:
                if vname not in normalized and (key in vname or vname in key):
                    normalized[vname] = value
                    logger.info(f"[MCP] Fuzzy remapped argument '{key}' -> '{vname}' for handler.")
                    del unknown[key]
                    break

        # 3. Fallback: If there is exactly one missing required parameter and one unknown argument, map it!
        required_missing = [
            n for n, p in params.items()
            if p.default == inspect.Parameter.empty
            and p.kind in (inspect.Parameter.POSITIONAL_OR_KEYWORD, inspect.Parameter.KEYWORD_ONLY)
            and n not in normalized
        ]
        if len(required_missing) == 1 and len(unknown) == 1:
            missing_name = required_missing[0]
            unk_key, unk_val = list(unknown.items())[0]
            normalized[missing_name] = unk_val
            logger.info(f"[MCP] Mapped orphan argument '{unk_key}' to missing required parameter '{missing_name}'.")
            del unknown[unk_key]

        if unknown:
            logger.warning(f"[MCP] Dropping unsupported argument(s) {list(unknown.keys())} not accepted by handler.")

        return normalized

    def get_openai_tools(self) -> List[Dict[str, Any]]:
        """Export all registered tools in OpenAI-compatible function calling format."""
        openai_tools = []
        for tool in self.tools.values():
            openai_tools.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema or {"type": "object", "properties": {}},
                }
            })
        return openai_tools


# Global instance
mcp_bridge = MCPBridge()
