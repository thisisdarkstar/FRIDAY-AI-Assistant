"""
Tool Registry - Central registration for all tools
"""

import logging
import inspect
from typing import Dict, Any, Callable, List, Optional, Type, Literal
from dataclasses import dataclass, field
from datetime import datetime

from pydantic import BaseModel, Field

from backend.utils.response_formatting import clean_action_label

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
            return f"Error: {self.error}"
        return self.output or "Action completed."


class EmptyArgs(BaseModel):
    """Explicit schema for tools that take no user-supplied arguments."""


class DelayArgs(BaseModel):
    delay: int = Field(0, ge=0, description="Delay in seconds before running the action")


class LevelArgs(BaseModel):
    level: int = Field(..., ge=0, le=100, description="Target level from 0 to 100")


class AmountArgs(BaseModel):
    amount: int = Field(10, ge=1, le=100, description="Relative adjustment amount")


class MuteArgs(BaseModel):
    mute: bool = Field(True, description="Whether audio should be muted")


class AppNameArgs(BaseModel):
    app_name: str = Field(..., min_length=1, description="Application name")


class UrlArgs(BaseModel):
    url: str = Field(..., min_length=1, description="URL to open")


class WeatherArgs(BaseModel):
    location: str = Field("", description="Weather location")


class FilePathArgs(BaseModel):
    file_path: str = Field(..., min_length=1, description="Target file path")


class EncodingFilePathArgs(FilePathArgs):
    encoding: str = Field("utf-8", min_length=1, description="Text encoding")


class WriteFileArgs(FilePathArgs):
    content: str = Field(..., description="Text content to write")
    encoding: str = Field("utf-8", min_length=1, description="Text encoding")


class DeleteFileArgs(FilePathArgs):
    recursive: bool = Field(False, description="Allow recursive directory deletion")


class ScreenshotDeleteArgs(BaseModel):
    filename: Optional[str] = Field(None, description="Screenshot filename; defaults to latest")


class ScreenshotSaveArgs(BaseModel):
    save_path: Optional[str] = Field(None, description="Destination path")


class ScreenshotOpenArgs(BaseModel):
    filename: Optional[str] = Field(None, description="Screenshot filename; defaults to latest")


class ScreenshotIndexArgs(BaseModel):
    index: int = Field(..., ge=1, description="One-based screenshot index, newest first")


class RegionScreenshotArgs(BaseModel):
    x: int = Field(..., description="Region left coordinate")
    y: int = Field(..., description="Region top coordinate")
    width: int = Field(..., gt=0, description="Region width")
    height: int = Field(..., gt=0, description="Region height")
    save_path: Optional[str] = Field(None, description="Destination path")


class ScreenDescriptionArgs(BaseModel):
    x: Optional[int] = Field(None, description="Optional region left coordinate")
    y: Optional[int] = Field(None, description="Optional region top coordinate")
    width: Optional[int] = Field(None, gt=0, description="Optional region width")
    height: Optional[int] = Field(None, gt=0, description="Optional region height")


class VisionDescribeArgs(BaseModel):
    x: Optional[int] = Field(None, description="Optional region left coordinate")
    y: Optional[int] = Field(None, description="Optional region top coordinate")
    width: Optional[int] = Field(None, gt=0, description="Optional region width")
    height: Optional[int] = Field(None, gt=0, description="Optional region height")
    question: Optional[str] = Field(None, description="Specific question to answer about the screen")


class VisionFindArgs(BaseModel):
    description: str = Field(..., min_length=1, description="Natural-language description of the UI element to find")


class BrowserNavigateArgs(BaseModel):
    url: str = Field(..., min_length=1, description="URL to navigate to (http/https or bare domain)")


class BrowserClickArgs(BaseModel):
    text: str = Field(..., min_length=1, description="Visible text or ARIA label of the element to click")
    selector_hint: Optional[str] = Field(None, description="Optional CSS or ARIA selector")


class BrowserFillArgs(BaseModel):
    label: str = Field(..., min_length=1, description="Label or placeholder text of the input field")
    value: str = Field(..., description="Value to type into the field")


class BrowserRunJsArgs(BaseModel):
    script: str = Field(..., min_length=1, description="JavaScript expression to evaluate in the page")


class PressKeyArgs(BaseModel):
    key: str = Field(..., min_length=1, description="Keyboard key to press")


class PressHotkeyArgs(BaseModel):
    keys: List[str] = Field(..., min_length=1, description="Keyboard shortcut keys")


class MouseScrollArgs(BaseModel):
    direction: Literal["up", "down"] = Field("down", description="Scroll direction")
    clicks: int = Field(500, ge=1, le=1500, description="Scroll wheel steps")


class MousePointArgs(BaseModel):
    x: Optional[int] = Field(None, description="Screen x coordinate")
    y: Optional[int] = Field(None, description="Screen y coordinate")


class MouseMoveArgs(BaseModel):
    x: int = Field(..., description="Screen x coordinate")
    y: int = Field(..., description="Screen y coordinate")
    duration: float = Field(0, ge=0, description="Move duration in seconds")


class TypeTextArgs(BaseModel):
    text: str = Field(..., min_length=1, description="Text to type")
    interval: float = Field(0, ge=0, description="Delay between keystrokes")


class OcrClickArgs(BaseModel):
    text: str = Field(..., min_length=1, description="Visible screen text to click")
    double_click: bool = Field(False, description="Double click instead of single click")
    right_click: bool = Field(False, description="Right click instead of single click")
    preview: bool = Field(False, description="Return click target metadata without clicking")


class CloseAppArgs(BaseModel):
    app_name: str = Field(..., min_length=1, description="Application name to close")


class CloseWindowArgs(BaseModel):
    title: Optional[str] = Field(None, description="Window title; defaults to active window")


class MoveWindowArgs(CloseWindowArgs):
    x: int = Field(0, description="New left coordinate")
    y: int = Field(0, description="New top coordinate")


class ResizeWindowArgs(CloseWindowArgs):
    width: int = Field(800, gt=0, description="New window width")
    height: int = Field(600, gt=0, description="New window height")


class DirectionArgs(BaseModel):
    direction: Literal["next", "previous"] = Field("next", description="Direction")


class BrowserTabNumberArgs(BaseModel):
    number: int = Field(..., ge=1, le=9, description="Browser tab number")


class OpenNewBrowserTabArgs(BaseModel):
    url: str = Field("", description="Optional URL for the new tab")


class BrowserFindArgs(BaseModel):
    query: str = Field(..., min_length=1, description="Text to find on the current page")


class BrowserZoomArgs(BaseModel):
    direction: Literal["in", "out", "reset"] = Field("in", description="Zoom direction")


class OptionalAppNameArgs(BaseModel):
    app_name: Optional[str] = Field(None, description="Application name")


class DownloadFileArgs(BaseModel):
    url: str = Field(..., min_length=1, description="HTTP or HTTPS URL to download")
    save_path: Optional[str] = Field(None, description="Destination directory")
    filename: Optional[str] = Field(None, description="Optional output filename")
    expected_kind: Optional[str] = Field(None, description="Expected content kind, such as file or image")
    allowed_extensions: Optional[List[str]] = Field(None, description="Allowed file extensions")
    source_query: Optional[str] = Field(None, description="Query that produced this download")


class DownloadFromQueryArgs(BaseModel):
    query: str = Field(..., min_length=1, description="Download search query")
    content_kind: str = Field("file", min_length=1, description="Content kind, such as file or image")
    file_ext: Optional[str] = Field(None, description="Requested file extension")
    auto_download: bool = Field(False, description="Download the top result immediately")
    max_results: int = Field(5, ge=1, le=10, description="Maximum candidates to return")
    provider: str = Field("auto", min_length=1, description="Search provider")


class FindDownloadCandidatesArgs(BaseModel):
    query: str = Field(..., min_length=1, description="Download search query")
    content_kind: str = Field("file", min_length=1, description="Content kind, such as file or image")
    file_ext: Optional[str] = Field(None, description="Requested file extension")
    provider: str = Field("auto", min_length=1, description="Search provider")
    max_results: int = Field(5, ge=1, le=10, description="Maximum candidates to return")


class DownloadFromCacheArgs(BaseModel):
    index: int = Field(..., ge=1, description="One-based candidate index")


class DownloadCandidateArgs(BaseModel):
    candidate: Dict[str, Any] = Field(..., description="Resolved download candidate")
    save_path: Optional[str] = Field(None, description="Destination directory")
    filename: Optional[str] = Field(None, description="Optional output filename")


class YouTubeDownloadArgs(BaseModel):
    url: str = Field(..., min_length=1, description="YouTube URL")
    format: str = Field("mp4", min_length=1, description="Output format")
    quality: str = Field("best", min_length=1, description="Download quality")


class SearchArgs(BaseModel):
    query: str = Field(..., min_length=1, description="Search query")
    max_results: Optional[int] = Field(None, ge=1, le=20, description="Maximum results")
    provider: Optional[str] = Field(None, description="Search provider")


class BingSearchArgs(BaseModel):
    query: str = Field(..., min_length=1, description="Search query")
    kind: str = Field("web", min_length=1, description="Search kind")
    max_results: Optional[int] = Field(None, ge=1, le=20, description="Maximum results")


class ImageSearchArgs(BaseModel):
    query: str = Field(..., min_length=1, description="Image search query")
    max_results: Optional[int] = Field(None, ge=1, le=20, description="Maximum results")
    provider: Optional[str] = Field(None, description="Search provider")


class FileSearchArgs(ImageSearchArgs):
    file_ext: Optional[str] = Field(None, description="Requested file extension")


class WikipediaSearchArgs(BaseModel):
    query: str = Field(..., min_length=1, description="Wikipedia query")
    sentences: int = Field(3, ge=1, le=10, description="Number of summary sentences")


class NewsSearchArgs(BaseModel):
    query: str = Field("", description="News query")
    max_results: Optional[int] = Field(None, ge=1, le=20, description="Maximum results")


class SearchResultArgs(BaseModel):
    result_ref: str = Field(..., min_length=1, description="Result index or reference")


class ClipboardTextArgs(BaseModel):
    text: str = Field(..., description="Clipboard text")


class DirectoryPathArgs(BaseModel):
    dir_path: Optional[str] = Field(None, description="Directory path")


class RequiredDirectoryPathArgs(BaseModel):
    dir_path: str = Field(..., min_length=1, description="Directory path")


def _model_fields(schema_model: Type[BaseModel]) -> Dict[str, Any]:
    fields = getattr(schema_model, "model_fields", None)
    if fields is not None:
        return fields
    return getattr(schema_model, "__fields__", {})


def _model_json_schema(schema_model: Type[BaseModel]) -> Dict[str, Any]:
    if hasattr(schema_model, "model_json_schema"):
        return schema_model.model_json_schema()
    return schema_model.schema()


def _parameters_from_schema(schema_model: Type[BaseModel]) -> Dict[str, Any]:
    json_schema = _model_json_schema(schema_model)
    properties = json_schema.get("properties", {})
    required = set(json_schema.get("required", []))
    parameters: Dict[str, Any] = {}

    for name, field in _model_fields(schema_model).items():
        prop = properties.get(name, {})
        parameters[name] = {
            "type": prop.get("type") or prop.get("anyOf") or prop.get("allOf") or "string",
            "required": name in required,
        }
        if prop.get("description"):
            parameters[name]["description"] = prop["description"]
        if "default" in prop:
            parameters[name]["default"] = prop["default"]

    return parameters


@dataclass
class Tool:
    """Represents a single tool."""
    name: str
    description: str
    function: Callable
    parameters: Dict[str, Any] = field(default_factory=dict)
    category: str = "general"
    requires_confirmation: bool = False
    retryable: bool = False
    arg_schema: Optional[Type[BaseModel]] = None

    def schema(self) -> Dict[str, Any]:
        schema = {
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "parameters": self.parameters,
            "requires_confirmation": self.requires_confirmation,
            "retryable": self.retryable,
        }
        if self.arg_schema is not None:
            schema["arg_schema"] = self.arg_schema.__name__
            schema["json_schema"] = _model_json_schema(self.arg_schema)
        return schema

    def validate_args(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and coerce arguments through the optional Pydantic schema."""
        if self.arg_schema is None:
            return dict(kwargs)

        if hasattr(self.arg_schema, "model_validate"):
            model = self.arg_schema.model_validate(kwargs)
            return model.model_dump(exclude_none=True)

        model = self.arg_schema.parse_obj(kwargs)
        return model.dict(exclude_none=True)
    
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
                    error=result.get("error"),
                    needs_confirmation=bool(
                        result.get("needs_confirmation") or result.get("requires_confirmation")
                    ),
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
            return "Opening the website."
            
        # Window management
        if name == "minimize_window": return "Window minimized."
        if name == "maximize_window": return "Window maximized."
        if name == "close_window": return "Window closed."
        if name == "reload_tab": return "Reloading page."
        if name == "browser_back": return "Going back."
        if name == "browser_forward": return "Going forward."
        if name == "focus_address_bar": return "Address bar focused."
        if name == "browser_find_text":
            query = clean_action_label(kwargs.get("query") or "that")
            return f"Searching this page for {query}."
        if name == "copy_current_url": return "Copied current page URL."
        if name == "browser_zoom":
            direction = kwargs.get("direction") or "in"
            if direction == "out":
                return "Zooming out."
            if direction == "reset":
                return "Resetting zoom."
            return "Zooming in."
        if name == "activate_app_by_name":
            app = kwargs.get("app_name") or "the application"
            return f"Switching to {app}."
        if name == "close_app_by_name":
            app = kwargs.get("app_name") or "the application"
            return f"Closing {app}."
            
        # System tools
        if name == "mute_audio":
            is_mute = kwargs.get("mute", True)
            return "Audio muted." if is_mute else "Audio unmuted."
        if name == "lock_pc": return "PC locked."
        if name == "sleep_pc": return "Putting the PC to sleep."
        if name == "take_screenshot": return "Screenshot taken."
        if name in {"open_latest_screenshot", "open_screenshot_index"}:
            return "Opening screenshot."

        # GUI automation
        if name == "mouse_click": return "Clicked."
        if name == "mouse_double_click": return "Double-clicked."
        if name == "mouse_right_click": return "Right-clicked."
        if name == "mouse_move": return "Moved the mouse."
        if name == "type_text": return "Typed the text."
        if name == "press_key":
            key = clean_action_label(kwargs.get("key") or "the key")
            return f"Pressed {key}."
        if name == "press_hotkey": return "Pressed the shortcut."
        if name == "mouse_scroll":
            direction = clean_action_label(kwargs.get("direction") or "down")
            return f"Scrolled {direction}."
        if name == "find_and_click":
            target = clean_action_label(kwargs.get("text") or "that")
            if kwargs.get("double_click"):
                return f"Double-clicked on {target}."
            if kwargs.get("right_click"):
                return f"Right-clicked on {target}."
            return f"Clicked on {target}."
        
        # Fallback
        return "Success."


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
        retryable: bool = False,
        arg_schema: Optional[Type[BaseModel]] = None,
    ) -> None:
        # Auto-extract parameters if not provided
        if parameters is None and arg_schema is not None:
            parameters = _parameters_from_schema(arg_schema)
        elif parameters is None:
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
            retryable=retryable,
            arg_schema=arg_schema,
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
        
        logger.debug("Registered tool: %s (%s)", name, category)
    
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

    def schemas(self) -> List[Dict[str, Any]]:
        return [tool.schema() for tool in self.get_all_tools()]


def get_registry() -> ToolRegistry:
    return ToolRegistry()


_tools_registered = False


def register_all_tools(force: bool = False):
    """Register all available tools.

    By default this is idempotent. Passing ``force=True`` refreshes function
    references while preserving the singleton registry object used by agents.
    """
    global _tools_registered
    registry = get_registry()
    if _tools_registered and not force:
        return registry

    # System tools
    from backend.tools import system
    registry.register("adjust_volume", system.adjust_volume, "Set system volume (0-100)", "system", arg_schema=LevelArgs)
    registry.register("increase_volume", system.increase_volume, "Increase volume", "system", arg_schema=AmountArgs)
    registry.register("decrease_volume", system.decrease_volume, "Decrease volume", "system", arg_schema=AmountArgs)
    registry.register("adjust_brightness", system.adjust_brightness, "Set screen brightness (0-100)", "system", arg_schema=LevelArgs)
    registry.register("increase_brightness", system.increase_brightness, "Increase brightness", "system", arg_schema=AmountArgs)
    registry.register("decrease_brightness", system.decrease_brightness, "Decrease brightness", "system", arg_schema=AmountArgs)
    registry.register("mute_audio", system.mute_audio, "Mute audio", "system", arg_schema=MuteArgs)
    registry.register("unmute_audio", system.unmute_audio, "Unmute audio", "system", arg_schema=EmptyArgs)
    registry.register(
        "shutdown_pc",
        system.shutdown_pc,
        "Shutdown the computer",
        "system",
        requires_confirmation=True,
        arg_schema=DelayArgs,
    )
    registry.register(
        "restart_pc",
        system.restart_pc,
        "Restart the computer",
        "system",
        requires_confirmation=True,
        arg_schema=DelayArgs,
    )
    registry.register("lock_pc", system.lock_pc, "Lock the screen", "system", arg_schema=EmptyArgs)
    registry.register("sleep_pc", system.sleep_pc, "Put computer to sleep", "system", arg_schema=EmptyArgs)
    registry.register("hibernate_pc", system.hibernate_pc, "Hibernate the computer", "system", arg_schema=EmptyArgs)
    registry.register("system_info", system.system_info, "Get system information", "system", arg_schema=EmptyArgs)
    registry.register("get_time", system.get_time, "Get current time and date", "system", arg_schema=EmptyArgs)
    registry.register("get_weather", system.get_weather, "Get weather for a location", "system", arg_schema=WeatherArgs)
    registry.register(
        "get_foreground_app_info",
        system.get_foreground_app_info,
        "Get the active foreground window's app name, title, and context tag",
        "system",
        arg_schema=EmptyArgs,
    )

    # App tools
    from backend.tools import apps
    registry.register("open_app", apps.open_app, "Open an application", "apps", arg_schema=AppNameArgs)
    registry.register("close_app", apps.close_app, "Close an application", "apps", arg_schema=CloseAppArgs)
    registry.register("open_url", apps.open_url, "Open URL in browser", "apps", arg_schema=UrlArgs)
    registry.register("list_installed_apps", apps.list_installed_apps, "List all installed apps", "apps", arg_schema=EmptyArgs)
    
    # Window tools
    from backend.tools import window
    registry.register("minimize_window", window.minimize_window, "Minimize window", "window", arg_schema=CloseWindowArgs)
    registry.register("maximize_window", window.maximize_window, "Maximize window", "window", arg_schema=CloseWindowArgs)
    registry.register("close_window", window.close_window, "Close window", "window", arg_schema=CloseWindowArgs)
    registry.register("move_window", window.move_window, "Move window", "window", arg_schema=MoveWindowArgs)
    registry.register("resize_window", window.resize_window, "Resize window", "window", arg_schema=ResizeWindowArgs)
    registry.register("list_windows", window.list_windows, "List all windows", "window", arg_schema=EmptyArgs)
    registry.register("get_active_window", window.get_active_window, "Get active window", "window", arg_schema=EmptyArgs)
    registry.register("close_browser_tab", window.close_browser_tab, "Close current browser tab", "window", arg_schema=EmptyArgs)
    registry.register("reload_tab", window.reload_tab, "Reload current browser tab or page", "window", arg_schema=EmptyArgs)
    registry.register("browser_back", window.browser_back, "Navigate back in active browser or Explorer window", "window", arg_schema=EmptyArgs)
    registry.register("browser_forward", window.browser_forward, "Navigate forward in active browser or Explorer window", "window", arg_schema=EmptyArgs)
    registry.register("focus_address_bar", window.focus_address_bar, "Focus browser or Explorer address bar", "window", arg_schema=EmptyArgs)
    registry.register("browser_find_text", window.browser_find_text, "Find text on current browser page", "window", arg_schema=BrowserFindArgs)
    registry.register("copy_current_url", window.copy_current_url, "Copy current browser URL or Explorer path", "window", arg_schema=EmptyArgs)
    registry.register("browser_zoom", window.browser_zoom, "Zoom current browser page", "window", arg_schema=BrowserZoomArgs)
    registry.register("switch_browser_tab", window.switch_browser_tab, "Switch to next/previous browser tab", "window", arg_schema=DirectionArgs)
    registry.register("switch_to_browser_tab", window.switch_to_browser_tab, "Switch to specific browser tab (1-9)", "window", arg_schema=BrowserTabNumberArgs)
    registry.register("open_new_browser_tab", window.open_new_browser_tab, "Open new browser tab", "window", arg_schema=OpenNewBrowserTabArgs)
    registry.register("close_app_by_name", window.close_app_by_name, "Close app by name", "window", arg_schema=AppNameArgs)
    registry.register("minimize_app_by_name", window.minimize_app_by_name, "Minimize app by name", "window", arg_schema=AppNameArgs)
    registry.register("maximize_app_by_name", window.maximize_app_by_name, "Maximize app by name", "window", arg_schema=AppNameArgs)
    registry.register("switch_to_app", window.switch_to_app, "Switch to next application", "window", arg_schema=OptionalAppNameArgs)
    registry.register("switch_to_previous_app", window.switch_to_previous_app, "Switch to previous application", "window", arg_schema=EmptyArgs)
    registry.register("activate_app_by_name", window.activate_app_by_name, "Activate (bring to front) app by name", "window", arg_schema=AppNameArgs)
    
    # DOM / CDP Browser automation (requires playwright + --remote-debugging-port)
    from backend.tools import browser as browser_mod
    registry.register(
        "browser_connect_check",
        browser_mod.browser_connect_check,
        "Check whether a CDP browser session is reachable",
        "browser",
        arg_schema=EmptyArgs,
    )
    registry.register(
        "browser_get_page_info",
        browser_mod.browser_get_page_info,
        "Get the URL, title, and domain of the active browser tab",
        "browser",
        arg_schema=EmptyArgs,
    )
    registry.register(
        "browser_navigate",
        browser_mod.browser_navigate,
        "Navigate the active browser tab to a URL",
        "browser",
        arg_schema=BrowserNavigateArgs,
    )
    registry.register(
        "browser_click_selector",
        browser_mod.browser_click_selector,
        "Click a DOM element by visible text or selector",
        "browser",
        arg_schema=BrowserClickArgs,
    )
    registry.register(
        "browser_fill_field",
        browser_mod.browser_fill_field,
        "Fill a form input field identified by label or placeholder",
        "browser",
        arg_schema=BrowserFillArgs,
    )
    registry.register(
        "browser_get_page_text",
        browser_mod.browser_get_page_text,
        "Return the visible body text of the active browser page",
        "browser",
        arg_schema=EmptyArgs,
    )
    registry.register(
        "browser_run_js",
        browser_mod.browser_run_js,
        "Run JavaScript in the active browser page",
        "browser",
        requires_confirmation=True,
        arg_schema=BrowserRunJsArgs,
    )

    # Clipboard
    from backend.tools import clipboard
    registry.register("read_clipboard", clipboard.read_clipboard, "Read clipboard content", "clipboard", arg_schema=EmptyArgs)
    registry.register("write_clipboard", clipboard.write_clipboard, "Write to clipboard", "clipboard", arg_schema=ClipboardTextArgs)
    registry.register("clipboard_history", clipboard.get_clipboard_history, "Get clipboard history", "clipboard", arg_schema=EmptyArgs)
    registry.register("copy_files", clipboard.copy_files, "Copy files to clipboard", "clipboard", arg_schema=EmptyArgs)
    registry.register("paste_files", clipboard.paste_files, "Paste files from clipboard", "clipboard", arg_schema=EmptyArgs)
    
    # Screenshot
    from backend.tools import screenshot
    registry.register("take_screenshot", screenshot.take_screenshot, "Take screenshot", "screenshot", arg_schema=ScreenshotSaveArgs)
    registry.register("take_region_screenshot", screenshot.take_region_screenshot, "Take region screenshot", "screenshot", arg_schema=RegionScreenshotArgs)
    registry.register("describe_screen", screenshot.describe_screen, "Describe screen or region using local OCR", "screenshot", arg_schema=ScreenDescriptionArgs)
    registry.register(
        "describe_screen_with_vision",
        screenshot.describe_screen_with_vision,
        "Describe the screen or a region using the vision LLM",
        "screenshot",
        arg_schema=VisionDescribeArgs,
    )
    registry.register(
        "find_element_with_vision",
        screenshot.find_element_with_vision,
        "Find a UI element on screen using natural language and vision LLM",
        "screenshot",
        arg_schema=VisionFindArgs,
    )
    registry.register("take_and_open_screenshot", screenshot.take_and_open_screenshot, "Take screenshot and open it", "screenshot", arg_schema=EmptyArgs)
    registry.register("open_latest_screenshot", screenshot.open_screenshot, "Open the latest screenshot", "screenshot", arg_schema=ScreenshotOpenArgs)
    registry.register("open_screenshot_index", screenshot.open_screenshot_index, "Open a screenshot by index", "screenshot", arg_schema=ScreenshotIndexArgs)
    registry.register(
        "delete_screenshot",
        screenshot.delete_screenshot,
        "Delete the latest screenshot",
        "screenshot",
        requires_confirmation=True,
        arg_schema=ScreenshotDeleteArgs,
    )
    registry.register(
        "delete_screenshot_index",
        screenshot.delete_screenshot_index,
        "Delete a screenshot by index",
        "screenshot",
        requires_confirmation=True,
        arg_schema=ScreenshotIndexArgs,
    )
    registry.register(
        "delete_all_screenshots",
        screenshot.delete_all_screenshots,
        "Delete all screenshots",
        "screenshot",
        requires_confirmation=True,
        arg_schema=EmptyArgs,
    )
    registry.register("list_screenshots", screenshot.list_screenshots, "List all screenshots", "screenshot", arg_schema=EmptyArgs)
    registry.register("take_picture", screenshot.take_picture, "Open camera", "screenshot", arg_schema=EmptyArgs)
    
    # Automation
    from backend.tools import automation
    registry.register("mouse_click", automation.mouse_click, "Click mouse", "automation", arg_schema=MousePointArgs)
    registry.register("mouse_double_click", automation.mouse_double_click, "Double click", "automation", arg_schema=MousePointArgs)
    registry.register("mouse_right_click", automation.mouse_right_click, "Right click", "automation", arg_schema=MousePointArgs)
    registry.register("mouse_move", automation.mouse_move, "Move mouse", "automation", arg_schema=MouseMoveArgs)
    registry.register("type_text", automation.type_text, "Type text", "automation", arg_schema=TypeTextArgs)
    registry.register("press_key", automation.press_key, "Press key", "automation", arg_schema=PressKeyArgs)
    registry.register("press_hotkey", automation.press_hotkey, "Press hotkey", "automation", arg_schema=PressHotkeyArgs)
    registry.register("mouse_scroll", automation.mouse_scroll, "Scroll mouse wheel", "automation", arg_schema=MouseScrollArgs)
    registry.register("find_and_click", automation.find_and_click, "OCR find text and click it", "automation", arg_schema=OcrClickArgs)
    
    # Files
    from backend.tools import files
    registry.register("read_file", files.read_file, "Read file", "files", arg_schema=EncodingFilePathArgs)
    registry.register("write_file", files.write_file, "Write file", "files", arg_schema=WriteFileArgs)
    registry.register(
        "delete_file",
        files.delete_file,
        "Delete file",
        "files",
        requires_confirmation=True,
        arg_schema=DeleteFileArgs,
    )
    registry.register("list_directory", files.list_directory, "List directory", "files", arg_schema=DirectoryPathArgs)
    registry.register("create_directory", files.create_directory, "Create directory", "files", arg_schema=RequiredDirectoryPathArgs)
    registry.register("file_exists", files.file_exists, "Check if file exists", "files", arg_schema=FilePathArgs)
    
    # Download
    from backend.tools import downloader
    registry.register("download_file", downloader.download_file, "Download file from URL", "download", arg_schema=DownloadFileArgs)
    registry.register("find_download_candidates", downloader.find_download_candidates, "Find downloadable files or images from a query", "download", arg_schema=FindDownloadCandidatesArgs)
    registry.register("download_candidate", downloader.download_candidate, "Download a previously resolved candidate", "download", arg_schema=DownloadCandidateArgs)
    registry.register(
        "download_from_query",
        downloader.download_from_query,
        "Search for a downloadable asset and optionally download it",
        "download",
        arg_schema=DownloadFromQueryArgs,
    )
    registry.register("download_youtube", downloader.download_youtube, "Download YouTube video", "download", arg_schema=YouTubeDownloadArgs)
    registry.register("get_download_path", downloader.get_download_path, "Get download path", "download", arg_schema=EmptyArgs)
    registry.register(
        "download_from_cache",
        downloader.download_from_cache,
        "Download specific result from cache (index 1-10)",
        "download",
        arg_schema=DownloadFromCacheArgs,
    )
    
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
    registry.register("search", search_func, "Unified free-provider search", "search", arg_schema=BingSearchArgs)
    registry.register("web_search", web_search, "Search the web", "search", arg_schema=SearchArgs)
    registry.register("bing_search", bing_search, "Search Bing", "search", arg_schema=BingSearchArgs)
    registry.register("image_search", image_search, "Search images", "search", arg_schema=ImageSearchArgs)
    registry.register("file_search", file_search, "Search downloadable files", "search", arg_schema=FileSearchArgs)
    registry.register("youtube_search", youtube_search, "Search YouTube", "search", arg_schema=SearchArgs)
    registry.register("wikipedia_search", wikipedia_search, "Search Wikipedia", "search", arg_schema=WikipediaSearchArgs)
    registry.register("news_search", news_search, "Search news", "search", arg_schema=NewsSearchArgs)
    registry.register("open_search_result", open_search_result, "Open a search result from last search (index or 'first')", "search", arg_schema=SearchResultArgs)
    
    _tools_registered = True
    logger.info("Registered %d tools", len(registry.list_tool_names()))
    return registry
