"""
Tool Registry - Central registration for all tools
"""

import logging
import inspect
from typing import Dict, Any, Callable, List, Optional
from dataclasses import dataclass, field
from datetime import datetime

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

class ToolResult(BaseModel):
    """Standardized result for any tool execution."""
    success: bool = True
    output: str = ""
    data: Optional[Any] = None
    error: Optional[str] = None
    needs_confirmation: bool = False
    
    def __str__(self) -> str:
        if not self.success:
            err = self.error or "Unknown error"
            # Hide raw Python internals — show a clean message instead.
            if "missing" in err and "required positional argument" in err:
                return "I need more information to do that. Could you be more specific?"
            if "object is not callable" in err or "has no attribute" in err:
                return "Something went wrong internally. Please try again."
            return f"Sorry, that didn't work: {err}"
        return self.output or "Action completed."


@dataclass
class Tool:
    """Represents a single tool."""
    name: str
    description: str
    function: Callable
    parameters: Dict[str, Any] = field(default_factory=dict)
    category: str = "general"
    requires_confirmation: bool = False
    risk_level: str = "safe"
    
    def execute(self, **kwargs) -> ToolResult:
        """Execute the tool function and wrap the result in ToolResult."""
        try:
            signature = inspect.signature(self.function)
            var_positional_name = next(
                (
                    name
                    for name, param in signature.parameters.items()
                    if param.kind == inspect.Parameter.VAR_POSITIONAL
                ),
                None,
            )

            if var_positional_name:
                positional_args = kwargs.pop(var_positional_name, ())
                if positional_args is None:
                    positional_args = ()
                elif not isinstance(positional_args, (list, tuple)):
                    positional_args = (positional_args,)
                result = self.function(*positional_args, **kwargs)
            else:
                result = self.function(**kwargs)
            
            # Handle already-wrapped results
            if isinstance(result, ToolResult):
                tr = result
            
            # Convert dictionary results
            elif isinstance(result, dict):
                tr = ToolResult(
                    success=result.get("success", True),
                    output=result.get("message") or result.get("output") or "",
                    data=result,
                    error=result.get("error")
                )
            
            # Convert string results
            elif isinstance(result, str):
                tr = ToolResult(success=True, output=result)
                
            # General fallback
            else:
                tr = ToolResult(success=True, output=str(result), data=result)
            
            # If successful but output is empty, generate an affirmative phrase
            if tr.success and not tr.output:
                tr.output = self._generate_default_success_message(**kwargs)
                
            return tr
            
        except Exception as e:
            logger.exception("Tool %r execution failed", self.name)
            return ToolResult(success=False, error=str(e))

    def _generate_default_success_message(self, **kwargs) -> str:
        """Generate a natural language success message based on tool name and arguments."""
        name = self.name

        # Application / URL tools
        if name in ("open_app", "launch_app"):
            app = kwargs.get("app_name") or kwargs.get("app") or "the application"
            return f"Opening {app}."
        if name == "close_app":
            app = kwargs.get("app_name") or kwargs.get("app") or "the application"
            return f"Closing {app}."
        if name == "open_url":
            url = kwargs.get("url", "")
            return f"Opening {url}." if url else "Opening the website."

        # Window management
        if name == "minimize_window": return "Window minimised."
        if name == "maximize_window": return "Window maximised."
        if name == "restore_window": return "Window restored."
        if name == "close_window": return "Window closed."
        if name == "activate_app_by_name":
            app = kwargs.get("app_name") or "the application"
            return f"Switched to {app}."
        if name in ("close_app_by_name", "close_app"):
            app = kwargs.get("app_name") or "the application"
            return f"Closed {app}."
        if name == "minimize_app_by_name":
            app = kwargs.get("app_name") or "the application"
            return f"Minimised {app}."
        if name == "maximize_app_by_name":
            app = kwargs.get("app_name") or "the application"
            return f"Maximised {app}."
        if name == "switch_to_app":
            app = kwargs.get("app_name") or "the application"
            return f"Switched to {app}."
        if name == "switch_to_previous_app":
            return "Switched to the previous app."

        # Browser tab management
        if name == "close_browser_tab": return "Tab closed."
        if name == "open_new_browser_tab": return "New tab opened."
        if name == "switch_browser_tab":
            direction = kwargs.get("direction", "next")
            return f"Switched to the {direction} tab."
        if name == "switch_to_browser_tab":
            number = kwargs.get("number", "")
            return f"Switched to tab {number}." if number else "Switched tab."

        # System tools
        if name == "mute_audio":
            return "Audio unmuted." if kwargs.get("mute") is False else "Audio muted."
        if name == "lock_pc": return "Screen locked."
        if name == "sleep_pc": return "Putting the PC to sleep."
        if name == "shutdown_pc": return "Shutting down."
        if name == "restart_pc": return "Restarting."
        if name == "hibernate_pc": return "Hibernating."
        if name == "adjust_volume":
            level = kwargs.get("level", "")
            return f"Volume set to {level}%." if level != "" else "Volume adjusted."
        if name == "adjust_brightness":
            level = kwargs.get("level", "")
            return f"Brightness set to {level}%." if level != "" else "Brightness adjusted."

        # Screenshot tools
        if name == "take_screenshot": return "Screenshot taken."
        if name == "open_screenshot": return "Screenshot opened."
        if name == "delete_screenshot": return "Screenshot deleted."
        if name == "delete_all_screenshots": return "All screenshots deleted."

        # Clipboard tools
        if name == "write_clipboard": return "Copied to clipboard."
        if name == "read_clipboard": return "Clipboard contents retrieved."
        if name == "copy_file": return "File copied."
        if name == "paste_file": return "File pasted."
        if name == "select_all_files": return "All files selected."
        if name == "delete_selected": return "Deleted selected items."

        # Automation / GUI tools
        if name == "mouse_click": return "Clicked."
        if name == "mouse_double_click": return "Double clicked."
        if name == "mouse_right_click": return "Right clicked."
        if name == "mouse_move": return "Mouse moved."
        if name == "mouse_scroll":
            direction = kwargs.get("direction", "down")
            return f"Scrolled {direction}."
        if name == "find_and_click":
            text = kwargs.get("text", "")
            return f"Clicked on {text}." if text else "Clicked."
        if name == "type_text": return "Done."
        if name == "press_key":
            key = kwargs.get("key", "")
            return f"Pressed {key}." if key else "Key pressed."
        if name == "press_hotkey":
            keys = kwargs.get("keys", ())
            combo = "+".join(str(k) for k in keys) if keys else ""
            return f"Pressed {combo.upper()}." if combo else "Hotkey pressed."

        # Search / download
        if name == "search":
            query = kwargs.get("query", "")
            return f"Search results for '{query}' are ready." if query else "Search complete."
        if name == "download_file":
            return "Download started."

        # File tools
        if name == "open_file":
            filename = kwargs.get("filename") or kwargs.get("path", "the file")
            return f"Opened {filename}."
        if name == "read_file_content":
            return "File contents retrieved."
        if name == "list_dir_contents":
            return "Directory listing retrieved."

        # Fallback — use the tool name to construct something readable
        readable = name.replace("_", " ").capitalize()
        return f"{readable} complete."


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
        requires_confirmation: bool = False,
        risk_level: str = "safe",
    ) -> None:
        # Auto-extract parameters if not provided
        if parameters is None:
            import inspect
            sig = inspect.signature(function)
            parameters = {}
            for param_name, param in sig.parameters.items():
                if param_name == "self":
                    continue
                parameters[param_name] = {
                    "type": str(param.annotation) if param.annotation != inspect.Parameter.empty else "string",
                    "required": param.default == inspect.Parameter.empty
                }

        tool = Tool(
            name=name,
            description=description,
            function=function,
            category=category,
            parameters=parameters or {},
            requires_confirmation=requires_confirmation,
            risk_level="destructive" if requires_confirmation and risk_level == "safe" else risk_level,
        )
        old_tool = self._tools.get(name)
        if old_tool and old_tool.category in self._categories:
            self._categories[old_tool.category] = [
                tool_name for tool_name in self._categories[old_tool.category]
                if tool_name != name
            ]
        self._tools[name] = tool
        
        if category not in self._categories:
            self._categories[category] = []
        if name not in self._categories[category]:
            self._categories[category].append(name)
        
        logger.info("Registered tool: %s (%s, risk=%s)", name, category, tool.risk_level)
    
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
    registry.register("increase_volume", system.increase_volume, "Increase volume", "system")
    registry.register("decrease_volume", system.decrease_volume, "Decrease volume", "system")
    registry.register("adjust_brightness", system.adjust_brightness, "Set screen brightness (0-100)", "system")
    registry.register("increase_brightness", system.increase_brightness, "Increase brightness", "system")
    registry.register("decrease_brightness", system.decrease_brightness, "Decrease brightness", "system")
    registry.register("mute_audio", system.mute_audio, "Mute audio", "system")
    registry.register("unmute_audio", system.unmute_audio, "Unmute audio", "system")
    registry.register("shutdown_pc", system.shutdown_pc, "Shutdown the computer", "system", requires_confirmation=True, risk_level="power")
    registry.register("restart_pc", system.restart_pc, "Restart the computer", "system", requires_confirmation=True, risk_level="power")
    registry.register("lock_pc", system.lock_pc, "Lock the screen", "system")
    registry.register("sleep_pc", system.sleep_pc, "Put computer to sleep", "system")
    registry.register("hibernate_pc", system.hibernate_pc, "Hibernate the computer", "system")
    registry.register("system_info", system.system_info, "Get system information", "system")
    registry.register("get_time", system.get_time, "Get current time and date", "system")
    registry.register("get_weather", system.get_weather, "Get weather for a location", "system")
    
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
    registry.register("copy_files", clipboard.copy_files, "Copy files to clipboard", "clipboard")
    registry.register("paste_files", clipboard.paste_files, "Paste files from clipboard", "clipboard")
    
    # Screenshot
    from backend.tools import screenshot
    registry.register("take_screenshot", screenshot.take_screenshot, "Take screenshot", "screenshot")
    registry.register("take_region_screenshot", screenshot.take_region_screenshot, "Take region screenshot", "screenshot")
    registry.register("take_and_open_screenshot", screenshot.take_and_open_screenshot, "Take screenshot and open it", "screenshot")
    registry.register("open_latest_screenshot", screenshot.open_screenshot, "Open the latest screenshot", "screenshot")
    registry.register("delete_screenshot", screenshot.delete_screenshot, "Delete the latest screenshot", "screenshot", requires_confirmation=True)
    registry.register("delete_all_screenshots", screenshot.delete_all_screenshots, "Delete all screenshots", "screenshot", requires_confirmation=True)
    registry.register("list_screenshots", screenshot.list_screenshots, "List all screenshots", "screenshot")
    registry.register("take_picture", screenshot.take_picture, "Open camera", "screenshot")
    
    # Automation
    from backend.tools import automation
    registry.register("mouse_click", automation.mouse_click, "Click mouse", "automation")
    registry.register("mouse_double_click", automation.mouse_double_click, "Double click", "automation")
    registry.register("mouse_right_click", automation.mouse_right_click, "Right click", "automation")
    registry.register("mouse_move", automation.mouse_move, "Move mouse", "automation")
    registry.register("type_text", automation.type_text, "Type text", "automation", risk_level="sensitive_input")
    registry.register("press_key", automation.press_key, "Press key", "automation", risk_level="state_changing")
    registry.register("press_hotkey", automation.press_hotkey, "Press hotkey", "automation", risk_level="state_changing")
    registry.register("mouse_scroll", automation.mouse_scroll, "Scroll mouse wheel", "automation")
    registry.register("find_and_click", automation.find_and_click, "OCR find text and click it", "automation")
    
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
    registry.register("download_from_cache", downloader.download_from_cache, "Download specific result from cache (index 1-10)", "download")
    
    # Search
    from backend.tools import (
        search as search_func,
        web_search,
        bing_search,
        image_search,
        file_search,
        youtube_search,
        wikipedia_search,
        news_search,
        open_search_result
    )
    registry.register("search", search_func, "Unified free-provider search", "search")
    registry.register("web_search", web_search, "Search the web", "search")
    registry.register("bing_search", bing_search, "Search Bing", "search")
    registry.register("image_search", image_search, "Search images", "search")
    registry.register("file_search", file_search, "Search downloadable files", "search")
    registry.register("youtube_search", youtube_search, "Search YouTube", "search")
    registry.register("wikipedia_search", wikipedia_search, "Search Wikipedia", "search")
    registry.register("news_search", news_search, "Search news", "search")
    registry.register("open_search_result", open_search_result, "Open a search result from last search (index or 'first')", "search")
    
    logger.info("Registered %d tools", len(registry.list_tool_names()))
    return registry
