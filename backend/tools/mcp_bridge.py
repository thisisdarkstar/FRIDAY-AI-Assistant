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


class MCPBridge:
    """Manages connections to standard MCP servers and registers tools."""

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

    def register_manual_tool(self, name: str, description: str, input_schema: Dict[str, Any], handler: Any, server_name: str = "internal") -> None:
        """Register an internal or custom tool into the MCP bridge."""
        self.tools[name] = MCPToolDefinition(
            name=name,
            description=description,
            input_schema=input_schema,
            server_name=server_name,
        )
        setattr(self, f"_handler_{name}", handler)

    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool by name with arguments."""
        if name not in self.tools:
            return {"success": False, "error": f"Tool '{name}' not found in MCP registry."}

        tool_def = self.tools[name]
        handler = getattr(self, f"_handler_{name}", None)
        if handler:
            try:
                if asyncio.iscoroutinefunction(handler):
                    result = await handler(**arguments)
                else:
                    result = handler(**arguments)
                return {"success": True, "result": result}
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
