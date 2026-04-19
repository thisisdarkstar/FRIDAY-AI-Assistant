"""
Tool Registry - Central registration for all tools
"""

import logging
from typing import Dict, Any, Callable, List, Optional
from dataclasses import dataclass, field
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class Tool:
    """Represents a single tool."""
    name: str
    description: str
    function: Callable
    parameters: Dict[str, Any] = field(default_factory=dict)
    category: str = "general"
    requires_confirmation: bool = False
    
    def execute(self, **kwargs) -> Any:
        try:
            return self.function(**kwargs)
        except Exception as e:
            logger.error(f"Tool '{self.name}' error: {e}")
            return {"error": str(e)}


class ToolRegistry:
    """Central registry for all FRIDAY tools."""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._tools = {}
            cls._instance._categories = {}
        return cls._instance
    
    def register(
        self,
        name: str,
        function: Callable,
        description: str,
        category: str = "general",
        parameters: Optional[Dict[str, Any]] = None,
        requires_confirmation: bool = False
    ) -> None:
        tool = Tool(
            name=name,
            description=description,
            function=function,
            category=category,
            parameters=parameters or {},
            requires_confirmation=requires_confirmation
        )
        self._tools[name] = tool
        
        if category not in self._categories:
            self._categories[category] = []
        self._categories[category].append(name)
        
        logger.info(f"Registered tool: {name} ({category})")
    
    def get(self, name: str) -> Optional[Tool]:
        return self._tools.get(name)
    
    def get_all_tools(self) -> List[Tool]:
        return list(self._tools.values())
    
    def get_by_category(self, category: str) -> List[Tool]:
        tool_names = self._categories.get(category, [])
        return [self._tools[name] for name in tool_names if name in self._tools]
    
    def list_tool_names(self) -> List[str]:
        return list(self._tools.keys())
    
    def list_categories(self) -> List[str]:
        return list(self._categories.keys())


def get_registry() -> ToolRegistry:
    return ToolRegistry()


def register_all_tools():
    """Register all available tools."""
    registry = get_registry()
    
    # System tools
    from backend.tools import system
    registry.register("adjust_volume", system.adjust_volume, "Set system volume (0-100)", "system")
    registry.register("adjust_brightness", system.adjust_brightness, "Set screen brightness (0-100)", "system")
    registry.register("mute_audio", system.mute_audio, "Mute or unmute audio", "system")
    registry.register("shutdown_pc", system.shutdown_pc, "Shutdown the computer", "system", requires_confirmation=True)
    registry.register("restart_pc", system.restart_pc, "Restart the computer", "system", requires_confirmation=True)
    registry.register("lock_pc", system.lock_pc, "Lock the screen", "system")
    registry.register("sleep_pc", system.sleep_pc, "Put computer to sleep", "system")
    registry.register("system_info", system.system_info, "Get system information", "system")
    
    # App tools
    from backend.tools import apps
    registry.register("open_app", apps.open_app, "Open an application", "apps")
    registry.register("close_app", apps.close_app, "Close an application", "apps")
    registry.register("open_url", apps.open_url, "Open URL in browser", "apps")
    registry.register("list_installed_apps", apps.list_installed_apps, "List all installed apps", "apps")
    
    # Window tools
    from backend.tools import window
    registry.register("minimize_window", window.minimize_window, "Minimize window", "window")
    registry.register("maximize_window", window.maximize_window, "Maximize window", "window")
    registry.register("close_window", window.close_window, "Close window", "window")
    registry.register("move_window", window.move_window, "Move window", "window")
    registry.register("resize_window", window.resize_window, "Resize window", "window")
    registry.register("list_windows", window.list_windows, "List all windows", "window")
    registry.register("get_active_window", window.get_active_window, "Get active window", "window")
    registry.register("close_browser_tab", window.close_browser_tab, "Close current browser tab", "window")
    registry.register("switch_browser_tab", window.switch_browser_tab, "Switch to next/previous browser tab", "window")
    registry.register("switch_to_browser_tab", window.switch_to_browser_tab, "Switch to specific browser tab (1-9)", "window")
    registry.register("open_new_browser_tab", window.open_new_browser_tab, "Open new browser tab", "window")
    registry.register("close_app_by_name", window.close_app_by_name, "Close app by name", "window")
    registry.register("minimize_app_by_name", window.minimize_app_by_name, "Minimize app by name", "window")
    registry.register("maximize_app_by_name", window.maximize_app_by_name, "Maximize app by name", "window")
    registry.register("switch_to_app", window.switch_to_app, "Switch to next application", "window")
    registry.register("switch_to_previous_app", window.switch_to_previous_app, "Switch to previous application", "window")
    registry.register("activate_app_by_name", window.activate_app_by_name, "Activate (bring to front) app by name", "window")
    
    # Clipboard
    from backend.tools import clipboard
    registry.register("read_clipboard", clipboard.read_clipboard, "Read clipboard content", "clipboard")
    registry.register("write_clipboard", clipboard.write_clipboard, "Write to clipboard", "clipboard")
    registry.register("clipboard_history", clipboard.get_clipboard_history, "Get clipboard history", "clipboard")
    
    # Screenshot
    from backend.tools import screenshot
    registry.register("take_screenshot", screenshot.take_screenshot, "Take screenshot", "screenshot")
    registry.register("take_region_screenshot", screenshot.take_region_screenshot, "Take region screenshot", "screenshot")
    
    # Automation
    from backend.tools import automation
    registry.register("mouse_click", automation.mouse_click, "Click mouse", "automation")
    registry.register("mouse_double_click", automation.mouse_double_click, "Double click", "automation")
    registry.register("mouse_right_click", automation.mouse_right_click, "Right click", "automation")
    registry.register("mouse_move", automation.mouse_move, "Move mouse", "automation")
    registry.register("type_text", automation.type_text, "Type text", "automation")
    registry.register("press_key", automation.press_key, "Press key", "automation")
    registry.register("press_hotkey", automation.press_hotkey, "Press hotkey", "automation")
    
    # Files
    from backend.tools import files
    registry.register("read_file", files.read_file, "Read file", "files")
    registry.register("write_file", files.write_file, "Write file", "files")
    registry.register("delete_file", files.delete_file, "Delete file", "files", requires_confirmation=True)
    registry.register("list_directory", files.list_directory, "List directory", "files")
    registry.register("create_directory", files.create_directory, "Create directory", "files")
    registry.register("file_exists", files.file_exists, "Check if file exists", "files")
    
    # Download
    from backend.tools import downloader
    registry.register("download_file", downloader.download_file, "Download file from URL", "download")
    registry.register("find_download_candidates", downloader.find_download_candidates, "Find downloadable files or images from a query", "download")
    registry.register("download_candidate", downloader.download_candidate, "Download a previously resolved candidate", "download")
    registry.register("download_from_query", downloader.download_from_query, "Search for a downloadable asset and optionally download it", "download")
    registry.register("download_youtube", downloader.download_youtube, "Download YouTube video", "download")
    registry.register("get_download_path", downloader.get_download_path, "Get download path", "download")
    
    # Search
    from backend.tools import search
    registry.register("search", search.search, "Unified free-provider search", "search")
    registry.register("web_search", search.web_search, "Search the web", "search")
    registry.register("bing_search", search.bing_search, "Search Bing", "search")
    registry.register("image_search", search.image_search, "Search images", "search")
    registry.register("file_search", search.file_search, "Search downloadable files", "search")
    registry.register("youtube_search", search.youtube_search, "Search YouTube", "search")
    registry.register("wikipedia_search", search.wikipedia_search, "Search Wikipedia", "search")
    registry.register("news_search", search.news_search, "Search news", "search")
    
    logger.info(f"Registered {len(registry.list_tool_names())} tools")
    return registry
