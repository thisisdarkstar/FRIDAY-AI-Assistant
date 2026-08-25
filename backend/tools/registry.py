"""
FRIDAY Tool Registry
Initializes and aggregates all desktop, GUI, browser, search, scheduler, files, coding, apps, vision, and coding workflows with the MCP bridge.
"""

import logging
from backend.tools.mcp_bridge import mcp_bridge, MCPBridge
from backend.tools.desktop import register_desktop_tools
from backend.tools.gui import register_gui_tools
from backend.tools.scheduler import register_scheduler_tools
from backend.tools.search import register_search_tools
from backend.tools.browser_agent import register_browser_tools
from backend.tools.files import register_file_tools
from backend.tools.coding import register_coding_tools
from backend.tools.apps import register_app_tools
from backend.tools.vision import register_vision_tools
from backend.agent.coder import register_coding_workflow_tools
from backend.tools.health import register_health_tools
from backend.agent.hermes_agent import register_hermes_agent_tools
from backend.tools.crawler import register_crawler_tools

logger = logging.getLogger(__name__)


def init_tool_registry(bridge: MCPBridge = mcp_bridge) -> MCPBridge:
    """Register all builtin modular tools into the provided MCP bridge."""
    register_desktop_tools(bridge)
    register_gui_tools(bridge)
    register_scheduler_tools(bridge)
    register_search_tools(bridge)
    register_browser_tools(bridge)
    register_file_tools(bridge)
    register_coding_tools(bridge)
    register_app_tools(bridge)
    register_vision_tools(bridge)
    register_coding_workflow_tools(bridge)
    register_health_tools(bridge)
    register_hermes_agent_tools(bridge)
    register_crawler_tools(bridge)
    logger.info(f"Tool registry initialized with {len(bridge.tools)} tools.")
    return bridge


# Auto-initialize global registry
default_registry = init_tool_registry(mcp_bridge)
