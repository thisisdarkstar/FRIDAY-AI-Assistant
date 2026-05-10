"""
Tools Module - All system capabilities
"""

# System tools
from backend.tools.system import (
    adjust_volume,
    adjust_brightness,
    mute_audio,
    shutdown_pc,
    restart_pc,
    lock_pc,
    sleep_pc,
    system_info,
    get_volume_level,
    get_brightness_level
)

# App management
from backend.tools.apps import (
    open_app,
    close_app,
    open_url,
    list_installed_apps
)

# Window management
from backend.tools.window import (
    minimize_window,
    maximize_window,
    close_window,
    move_window,
    resize_window,
    list_windows,
    get_active_window,
    close_browser_tab,
    reload_tab,
    browser_back,
    browser_forward,
    focus_address_bar,
    browser_find_text,
    copy_current_url,
    browser_zoom,
    switch_browser_tab,
    switch_to_browser_tab,
    open_new_browser_tab,
    close_app_by_name,
    minimize_app_by_name,
    maximize_app_by_name,
    switch_to_app,
    switch_to_previous_app,
    activate_app_by_name
)

# Clipboard
from backend.tools.clipboard import (
    read_clipboard,
    write_clipboard,
    get_clipboard_history,
    copy_files,
    paste_files,
)

# Screenshot
from backend.tools.screenshot import (
    take_screenshot,
    take_region_screenshot
)

# Automation
from backend.tools.automation import (
    mouse_click,
    mouse_double_click,
    mouse_right_click,
    mouse_move,
    type_text,
    press_key,
    press_hotkey
)

# Files
from backend.tools.files import (
    read_file,
    write_file,
    delete_file,
    list_directory,
    create_directory,
    file_exists,
    get_file_info
)

# Download
from backend.tools.downloader import (
    download_file,
    find_download_candidates,
    download_candidate,
    download_from_query,
    download_youtube,
    get_download_path
)

# Search
from backend.tools.search import (
    search,
    web_search,
    bing_search,
    image_search,
    file_search,
    youtube_search,
    wikipedia_search,
    news_search,
    open_search_result
)

# Code tools
from backend.tools.code import (
    create_code_file,
    execute_code,
    SUPPORTED_LANGUAGES,
    LANGUAGE_NORMALISE,
)

# Registry
from backend.tools.registry import ToolRegistry, get_registry, register_all_tools

__all__ = [
    # System
    "adjust_volume", "adjust_brightness", "mute_audio",
    "shutdown_pc", "restart_pc", "lock_pc", "sleep_pc", "system_info",
    "get_volume_level", "get_brightness_level",
    # Apps
    "open_app", "close_app", "open_url", "list_installed_apps",
    # Window
    "minimize_window", "maximize_window", "close_window",
    "move_window", "resize_window", "list_windows", "get_active_window",
    "close_browser_tab", "reload_tab", "browser_back", "browser_forward",
    "focus_address_bar", "browser_find_text", "copy_current_url", "browser_zoom",
    "switch_browser_tab", "switch_to_browser_tab",
    "open_new_browser_tab", "close_app_by_name", "minimize_app_by_name", "maximize_app_by_name",
    "switch_to_app", "switch_to_previous_app", "activate_app_by_name",
    # Clipboard
    "read_clipboard", "write_clipboard", "get_clipboard_history",
    # Screenshot
    "take_screenshot", "take_region_screenshot",
    # Automation
    "mouse_click", "mouse_double_click", "mouse_right_click",
    "mouse_move", "type_text", "press_key", "press_hotkey",
    # Files
    "read_file", "write_file", "delete_file", "list_directory",
    "create_directory", "file_exists", "get_file_info",
    # Download
    "download_file", "find_download_candidates", "download_candidate",
    "download_from_query", "download_youtube", "get_download_path",
    # Search
    "search", "web_search", "bing_search", "image_search", "file_search",
    "youtube_search", "wikipedia_search", "news_search", "open_search_result",
    # Code
    "create_code_file", "execute_code", "SUPPORTED_LANGUAGES", "LANGUAGE_NORMALISE",
    # Registry
    "ToolRegistry", "get_registry", "register_all_tools"
]
