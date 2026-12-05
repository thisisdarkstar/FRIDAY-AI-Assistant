"""
FRIDAY Tool Registry
Initializes and aggregates all desktop, GUI, UIA, browser, documents, media, telemetry,
notifications, research, search, scheduler, files, coding, apps, vision, and coding workflows with the MCP bridge.
"""

import logging
from backend.tools.mcp_bridge import mcp_bridge, MCPBridge
from backend.tools.desktop import register_desktop_tools
from backend.tools.display import register_display_tools
from backend.tools.gui import register_gui_tools
from backend.tools.scheduler import register_scheduler_tools
from backend.tools.search import register_search_tools
from backend.tools.browser_agent import register_browser_tools
from backend.tools.files import register_file_tools
from backend.tools.coding import register_coding_tools
from backend.tools.apps import register_app_tools
from backend.tools.vision import register_vision_tools
from backend.tools.media import register_media_tools
from backend.agent.coder import register_coding_workflow_tools
from backend.tools.health import register_health_tools
from backend.agent.hermes_agent import register_hermes_agent_tools
from backend.tools.crawler import register_crawler_tools
from backend.tools.uia import register_uia_tools
from backend.tools.documents import register_document_tools
from backend.tools.media_processor import register_media_processor_tools
from backend.tools.telemetry import register_telemetry_tools
from backend.tools.notifications import register_notification_tools
from backend.tools.research import register_research_tools
from backend.tools.voice_tools import register_voice_tools
from backend.sandbox.tools import register_sandbox_tools
from backend.tools.calendar_tools import register_calendar_tools
from backend.tools.email_reader import register_email_tools
from backend.tools.contacts import register_contacts_tools
from backend.tools.system_toggles import register_system_toggle_tools
from backend.tools.downloader import register_downloader_tools
from backend.tools.code import register_code_tools
from backend.tools.productivity import register_productivity_tools
from backend.tools.workspace import register_workspace_tools
from backend.tools.dev_media import register_dev_media_tools
from backend.tools.overlay import register_overlay_tools
from backend.tools.second_brain_tools import register_second_brain_tools
from backend.tools.core_tools import register_core_tools

logger = logging.getLogger(__name__)


def init_tool_registry(bridge: MCPBridge = mcp_bridge) -> MCPBridge:
    """Register all builtin modular tools into the provided MCP bridge."""
    register_desktop_tools(bridge)
    register_display_tools(bridge)
    register_gui_tools(bridge)
    register_uia_tools(bridge)
    register_scheduler_tools(bridge)
    register_search_tools(bridge)
    register_research_tools(bridge)
    register_browser_tools(bridge)
    register_crawler_tools(bridge)
    register_document_tools(bridge)
    register_file_tools(bridge)
    register_coding_tools(bridge)
    register_coding_workflow_tools(bridge)
    register_app_tools(bridge)
    register_vision_tools(bridge)
    register_media_tools(bridge)
    register_media_processor_tools(bridge)
    register_telemetry_tools(bridge)
    register_notification_tools(bridge)
    register_voice_tools(bridge)
    register_sandbox_tools(bridge)
    register_health_tools(bridge)
    register_hermes_agent_tools(bridge)
    register_calendar_tools(bridge)
    register_email_tools(bridge)
    register_contacts_tools(bridge)
    register_system_toggle_tools(bridge)
    register_downloader_tools(bridge)
    register_code_tools(bridge)
    register_productivity_tools(bridge)
    register_workspace_tools(bridge)
    register_dev_media_tools(bridge)
    register_overlay_tools(bridge)
    register_second_brain_tools(bridge)
    register_core_tools(bridge)
    logger.info(f"Tool registry initialized with {len(bridge.tools)} tools.")
    return bridge


# Auto-initialize global registry
default_registry = init_tool_registry(mcp_bridge)
