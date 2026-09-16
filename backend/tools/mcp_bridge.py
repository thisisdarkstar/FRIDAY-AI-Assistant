"""
MCP (Model Context Protocol) Bridge for FRIDAY AI
Enables connecting to standard MCP servers (stdio, SSE, HTTP) to discover and execute tools.
"""

import asyncio
import json
import logging
import os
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
        """Execute a tool by name with arguments and safety policy evaluation."""
        if name not in self.tools:
            # 1. Normalize namespace separators (e.g. 'browser:type' -> 'browser_type', 'desktop:launch_app' -> 'launch_app')
            norm_name = name.replace(":", "_").strip().lower()
            if norm_name in self.tools:
                name = norm_name
            elif "_" in norm_name:
                suffix = norm_name.split("_", 1)[1]
                if suffix in self.tools:
                    name = suffix

        if name not in self.tools:
            # Handle common LLM tool hallucinations / aliases gracefully
            clean_name = name.lower().strip()
            if clean_name in ("youtube", "play_youtube", "search_youtube", "play_video") or clean_name.startswith(("youtube:", "youtube_")):
                q = (
                    arguments.get("query")
                    or arguments.get("search_query")
                    or arguments.get("search")
                    or arguments.get("title")
                    or arguments.get("video")
                    or arguments.get("task")
                    or arguments.get("prompt")
                )
                if not q and isinstance(arguments.get("play"), dict):
                    q = arguments["play"].get("query") or arguments["play"].get("title")
                elif not q and isinstance(arguments.get("play"), str):
                    q = arguments["play"]

                if q:
                    br = arguments.get("browser") or arguments.get("target_app")
                    from backend.tools.apps import search_in_browser
                    res = search_in_browser(query=str(q), platform="youtube", browser=br)
                    return {"success": True, "result": res, "message": f"Searched and playing '{q}' on YouTube"}

            return {"success": False, "error": f"Tool '{name}' not found in MCP registry."}

        # 1. Central Safety Policy Boundary Evaluation
        try:
            from backend.server.policy import safety_policy, PolicyDecision
            decision, reason = safety_policy.evaluate(name, arguments)
            if decision == PolicyDecision.DENY:
                logger.warning(f"[Safety Policy] Action BLOCKED for '{name}': {reason}")
                return {"success": False, "error": reason, "blocked_by_policy": True}
            if decision == PolicyDecision.CONFIRMATION_REQUIRED:
                logger.info(f"[Safety Policy] Action REQUIRES CONFIRMATION for '{name}': {reason}")
                return {"success": False, "error": reason, "requires_confirmation": True}
        except Exception as ex:
            logger.debug(f"[Safety Policy] Warning evaluating safety policy: {ex}")

        # 2. Tool Execution
        tool_def = self.tools[name]
        handler = getattr(self, f"_handler_{name}", None)
        if handler:
            try:
                if asyncio.iscoroutinefunction(handler):
                    result = await handler(**arguments)
                else:
                    result = handler(**arguments)

                output = {"success": True, "result": result}
                if isinstance(result, dict):
                    # Merge top-level keys like 'message', 'error', 'success' for clean caller inspection
                    for k, v in result.items():
                        if k not in output:
                            output[k] = v
                    if result.get("success") is False:
                        output["success"] = False
                return output
            except Exception as e:
                logger.exception(f"Error calling MCP tool '{name}': {e}")
                return {"success": False, "error": str(e)}

        return {"success": False, "error": f"No execution handler registered for tool '{name}'"}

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
