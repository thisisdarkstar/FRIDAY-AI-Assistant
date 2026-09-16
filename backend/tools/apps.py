"""
FRIDAY Application & Window Management Tools
Launches desktop applications, manages window geometry & snapping (left, right, quads, maximize, minimize),
enumerates and kills running processes, and handles active app switching.
"""

import asyncio
import ctypes
import logging
import os
import shutil
import subprocess
import time
import urllib.parse
from typing import Any, Dict, List, Optional
import pyautogui
import pyperclip
import psutil
from backend.tools.display import get_monitors_info
from backend.memory.store import memory_store

logger = logging.getLogger(__name__)

# Common Windows App Aliases and URI Schemes
APP_ALIASES = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "cmd": "cmd.exe",
    "powershell": "powershell.exe",
    "terminal": "wt.exe",
    "explorer": "explorer.exe",
    "file explorer": "explorer.exe",
    "files": "explorer.exe",
    "paint": "mspaint.exe",
    "settings": "ms-settings:",
    "taskmgr": "taskmgr.exe",
    "task manager": "taskmgr.exe",
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "msedge": "msedge.exe",
    "browser": "msedge.exe",
    "brave": "brave.exe",
    "firefox": "firefox.exe",
    "spotify": "spotify:",
    "code": "code.cmd",
    "vscode": "code.cmd",
    "visual studio code": "code.cmd",
    "word": "winword.exe",
    "excel": "excel.exe",
    "powerpoint": "powerpnt.exe",
    "vlc": "vlc.exe",
    "whatsapp": "whatsapp:",
    "telegram": "tg:",
    "discord": "discord:",
    "slack": "slack:",
    "teams": "msteams:",
    "zoom": "zoommtg:",
    "notion": "notion:",
    "obs": "obs64.exe",
    "steam": "steam:"
}

# Popular Web Applications & Online Portals
WEB_APP_URLS = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://www.github.com",
    "reddit": "https://www.reddit.com",
    "twitter": "https://www.x.com",
    "x": "https://www.x.com",
    "gmail": "https://mail.google.com",
    "chatgpt": "https://chatgpt.com",
    "claude": "https://claude.ai",
    "netflix": "https://www.netflix.com",
    "instagram": "https://www.instagram.com",
    "facebook": "https://www.facebook.com",
    "linkedin": "https://www.linkedin.com",
    "amazon": "https://www.amazon.com",
    "maps": "https://maps.google.com",
    "google maps": "https://maps.google.com",
    "whatsapp web": "https://web.whatsapp.com",
    "spotify web": "https://open.spotify.com",
    "tube": "https://www.youtube.com",
    "yt": "https://www.youtube.com"
}

BROWSER_EXECUTABLES = {
    "chrome.exe", "msedge.exe", "brave.exe", "firefox.exe", "opera.exe", "vivaldi.exe", "browser.exe"
}

WEB_SERVICE_DOMAINS = {
    "youtube", "yt", "youtube.com", "youtu.be",
    "google", "google.com",
    "reddit", "reddit.com",
    "twitter", "twitter.com", "x", "x.com",
    "github", "github.com",
    "netflix", "netflix.com",
    "spotify", "spotify.com",
    "facebook", "facebook.com",
    "instagram", "instagram.com",
    "linkedin", "linkedin.com",
    "amazon", "amazon.com",
    "twitch", "twitch.tv",
    "wikipedia", "wikipedia.org",
    "whatsapp web", "web.whatsapp.com",
    "discord", "discord.com",
    "chatgpt", "chatgpt.com",
    "claude", "claude.ai",
    "gmail", "mail.google.com",
}


def is_web_service_or_url(target: str) -> bool:
    """Check if target refers to a web service, website, or URL rather than an OS desktop application."""
    if not target:
        return False
    t = str(target).strip().lower()
    if t in WEB_SERVICE_DOMAINS or t in WEB_APP_URLS:
        return True
    if any(t.startswith(prefix) for prefix in ("http://", "https://", "www.")):
        return True
    if any(t.endswith(ext) for ext in (".com", ".org", ".net", ".io", ".app", ".tv", ".co", ".ai", ".me", ".edu", ".gov")):
        return True
    if "/" in t or ".com/" in t:
        return True
    return False


DESTRUCTIVE_COMMAND_KEYWORDS = [
    "shutdown", "restart-computer", "stop-computer", "reboot",
    "format ", "rmdir /s", "del /f /s", "del /s /f"
]



# --- Executable Resolution & Launch ---

def resolve_app_executable(app_name_or_exe: str) -> Optional[str]:
    """
    Resolve full executable path on Windows using Windows Registry App Paths,
    well-known application installation paths, and PATH.
    """
    if not app_name_or_exe:
        return None
    raw = str(app_name_or_exe).strip()
    exe_name = raw if raw.endswith(".exe") else f"{raw}.exe"

    # 1. Direct path or shutil.which
    import shutil
    w = shutil.which(raw) or shutil.which(exe_name)
    if w and os.path.isfile(w):
        return w

    # 2. Windows Registry App Paths
    try:
        import winreg
        for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            for subkey in (
                rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{exe_name}",
                rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{raw}"
            ):
                try:
                    with winreg.OpenKey(root, subkey) as k:
                        val, _ = winreg.QueryValueEx(k, "")
                        if val and os.path.exists(val):
                            return val
                except Exception:
                    pass
    except Exception:
        pass

    # 3. Known application paths
    known_paths = [
        # Brave
        os.path.expandvars(r"%PROGRAMFILES%\BraveSoftware\Brave-Browser\Application\brave.exe"),
        os.path.expandvars(r"%PROGRAMFILES(X86)%\BraveSoftware\Brave-Browser\Application\brave.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe"),
        # Chrome
        os.path.expandvars(r"%PROGRAMFILES%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%PROGRAMFILES(X86)%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        # Edge
        os.path.expandvars(r"%PROGRAMFILES(X86)%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%PROGRAMFILES%\Microsoft\Edge\Application\msedge.exe"),
        # Firefox
        os.path.expandvars(r"%PROGRAMFILES%\Mozilla Firefox\firefox.exe"),
        os.path.expandvars(r"%PROGRAMFILES(X86)%\Mozilla Firefox\firefox.exe"),
        # VS Code
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
        os.path.expandvars(r"%PROGRAMFILES%\Microsoft VS Code\Code.exe"),
    ]
    for p in known_paths:
        if os.path.exists(p) and (raw.lower() in p.lower() or exe_name.lower() in p.lower()):
            return p

    return None


def launch_via_windows_search(app_name: str, **kwargs) -> Dict[str, Any]:
    """
    Search and launch any Windows desktop or Microsoft Store app using the Windows Search shortcut (Win + S).
    Universally finds any installed app (e.g. Figma, Photoshop, Steam, CapCut, Blender, Sticky Notes).
    """
    try:
        clean_name = str(app_name).strip()
        if not clean_name:
            return {"success": False, "error": "No app name provided"}

        logger.info(f"Opening Windows Start Search (Win + S) for '{clean_name}'")
        # 1. Open Windows Search
        pyautogui.hotkey("win", "s")
        time.sleep(0.35)

        # 2. Paste search query
        pyperclip.copy(clean_name)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.5)

        # 3. Press Enter to launch top match
        pyautogui.press("enter")
        return {
            "success": True,
            "message": f"Searched and launched '{clean_name}' via Windows Start Search",
            "method": "windows_search"
        }
    except Exception as e:
        logger.error(f"Error launching via Windows Search: {e}")
        return {"success": False, "error": str(e)}


def launch_app(
    app_name_or_path: Optional[str] = None,
    confirmed: bool = False,
    use_search_fallback: bool = True,
    browser: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Intelligently launch an application or web app:
    - Targeted browser/app launch (e.g. 'open youtube on brave' or browser='brave'): Resolves browser binary and opens URL directly.
    - Web apps / URLs: Opened directly in default web browser.
    - Native apps / URI schemes: Launched via system protocol or executable.
    - Unmapped / Store apps: Launched via Windows Search (Win + S) fallback.
    """
    try:
        import re

        # Support flexible argument naming from LLMs (e.g. {'app_name': 'brave', 'target_url': 'https://www.youtube.com'})
        target_url_arg = kwargs.get("target_url") or kwargs.get("url")
        app_name_arg = kwargs.get("app_name") or kwargs.get("app") or kwargs.get("name")
        target_arg = kwargs.get("target")

        target_browser = browser or kwargs.get("target_app")
        target_entity = app_name_or_path or ""

        if not target_entity:
            if target_url_arg and app_name_arg:
                target_browser = target_browser or app_name_arg
                target_entity = target_url_arg
            elif target_url_arg:
                target_entity = target_url_arg
            elif app_name_arg:
                target_entity = app_name_arg
            elif target_arg:
                target_entity = target_arg

        # Handle case where LLM passes app_name_or_path="brave" and target_url="https://www.youtube.com"
        if target_url_arg and target_entity.lower() in ("brave", "chrome", "edge", "msedge", "firefox", "opera", "vivaldi"):
            target_browser = target_entity.lower()
            target_entity = target_url_arg

        raw_name = target_entity.strip()
        clean_name = raw_name.lower()

        # Critical Safety Gate: Block disguised shutdown/restart/format commands
        for bad_kw in DESTRUCTIVE_COMMAND_KEYWORDS:
            if bad_kw in clean_name:
                if not confirmed:
                    return {
                        "success": False,
                        "requires_confirmation": True,
                        "action": "destructive_command",
                        "message": f"CRITICAL ACTION: The command '{raw_name}' attempts a critical system action. Explicit user confirmation is required."
                    }

        # 0. Check for explicit targeted browser/app launch syntax: e.g. "youtube on brave", "reddit in chrome"
        if not target_browser:
            m_target = re.search(
                r'^(?:open\s+|launch\s+|start\s+|run\s+)?(.+?)\s+(?:on|in|with|using)\s+([a-zA-Z0-9\s]+?)(?:\s+browser|\s+app)?$',
                raw_name,
                re.IGNORECASE
            )
            if m_target:
                target_entity = m_target.group(1).strip()
                target_browser = m_target.group(2).strip()

        if target_browser:
            clean_br = re.sub(r'\s+(?:browser|app)$', '', target_browser.lower()).strip()
            # Resolve target URL if it's a web service or URL
            target_url = None
            clean_entity = target_entity.lower().strip()
            if clean_entity == "tube":
                clean_entity = "youtube"
            if clean_entity in WEB_APP_URLS:
                target_url = WEB_APP_URLS[clean_entity]
            elif clean_entity.startswith(("http://", "https://", "www.")):
                target_url = target_entity if target_entity.startswith("http") else f"https://{target_entity}"
            elif any(clean_entity.endswith(ext) or f"{ext}/" in clean_entity for ext in (".com", ".org", ".net", ".io", ".dev", ".tv", ".ai")):
                target_url = f"https://{target_entity}"

            # Check if target_browser is a recognized browser
            br_aliases = {
                "brave": "brave.exe",
                "chrome": "chrome.exe",
                "edge": "msedge.exe",
                "msedge": "msedge.exe",
                "firefox": "firefox.exe",
                "opera": "opera.exe",
                "vivaldi": "vivaldi.exe",
            }
            exe_lookup = br_aliases.get(clean_br, clean_br)
            br_exe_path = resolve_app_executable(exe_lookup) or shutil.which(exe_lookup)

            if br_exe_path and target_url:
                logger.info(f"Targeted launch: opening '{target_url}' on '{target_browser}' ({br_exe_path})")
                launch_args = [br_exe_path]
                if "firefox" in clean_br:
                    launch_args.extend(["-new-tab", target_url])
                else:
                    # Chromium browsers (Brave, Chrome, Edge, Opera, Vivaldi) natively attach
                    # to the existing running instance via their single-instance IPC architecture
                    # and open as a new tab in the active window without opening a separate window.
                    launch_args.append(target_url)

                subprocess.Popen(launch_args)
                return {
                    "success": True,
                    "message": f"Opened '{target_entity}' on {target_browser} browser ({target_url}) in a new tab",
                    "target": target_url,
                    "browser": target_browser,
                    "executable": br_exe_path,
                    "type": "targeted_browser"
                }
            elif br_exe_path and not target_url:
                # Target is a file to open with specific app
                subprocess.Popen([br_exe_path, target_entity])
                return {
                    "success": True,
                    "message": f"Opened '{target_entity}' using '{target_browser}'",
                    "target": target_entity,
                    "app": target_browser,
                    "type": "targeted_app"
                }

        # 1. Web App & URL Detection
        if clean_name.startswith("http://") or clean_name.startswith("https://"):
            os.startfile(raw_name)
            return {"success": True, "message": f"Opened website: {raw_name}", "target": raw_name, "type": "web_url"}

        if clean_name in WEB_APP_URLS:
            url = WEB_APP_URLS[clean_name]
            os.startfile(url)
            return {"success": True, "message": f"Opened web application '{raw_name}' ({url})", "target": url, "type": "web_app"}

        # Check if query ends with common web domains
        if any(clean_name.endswith(ext) or f"{ext}/" in clean_name for ext in [".com", ".org", ".net", ".io", ".dev", ".ai", ".app", ".in"]):
            target_url = f"https://{raw_name}" if not raw_name.startswith("http") else raw_name
            os.startfile(target_url)
            return {"success": True, "message": f"Opened web URL: {target_url}", "target": target_url, "type": "web_url"}

        # 2. Known Windows App Aliases & URI Schemes
        if clean_name in APP_ALIASES:
            target = APP_ALIASES[clean_name]
            logger.info(f"Launching alias '{clean_name}' -> '{target}'")
            if target.endswith(":") or target.startswith("http"):
                os.startfile(target)
            else:
                subprocess.Popen(target, shell=True)
            return {"success": True, "message": f"Launched '{raw_name}'", "target": target, "type": "native_app"}

        # 3. Direct executable path or system command
        resolved_exe = resolve_app_executable(raw_name)
        if resolved_exe:
            subprocess.Popen(f'"{resolved_exe}"', shell=True)
            return {"success": True, "message": f"Launched application '{raw_name}' ({resolved_exe})", "target": resolved_exe, "type": "executable"}

        if os.path.exists(raw_name) or raw_name.endswith(".exe") or raw_name.endswith(".bat") or raw_name.endswith(".cmd"):
            subprocess.Popen(f'"{raw_name}"', shell=True)
            return {"success": True, "message": f"Launched executable '{raw_name}'", "target": raw_name, "type": "executable"}

        # 4. Universal Windows Start Search (Win + S) fallback for unmapped apps
        if use_search_fallback:
            logger.info(f"No direct alias for '{raw_name}', using Windows Start Search")
            return launch_via_windows_search(raw_name)

        return {"success": False, "error": f"Could not determine how to launch '{raw_name}'"}
    except Exception as e:
        logger.warning(f"Direct launch failed for '{raw_name}', falling back to Windows Search: {e}")
        if use_search_fallback:
            return launch_via_windows_search(raw_name)
        return {"success": False, "error": str(e)}


SEARCH_ENGINE_URLS = {
    "google": "https://www.google.com/search?q={query}",
    "youtube": "https://www.youtube.com/results?search_query={query}",
    "github": "https://github.com/search?q={query}&type=repositories",
    "stackoverflow": "https://stackoverflow.com/search?q={query}",
    "reddit": "https://www.reddit.com/search/?q={query}",
    "twitter": "https://x.com/search?q={query}",
    "x": "https://x.com/search?q={query}",
    "wikipedia": "https://en.wikipedia.org/wiki/Special:Search?search={query}",
    "amazon": "https://www.amazon.com/s?k={query}",
    "duckduckgo": "https://duckduckgo.com/?q={query}",
    "bing": "https://www.bing.com/search?q={query}",
}


def search_in_browser(query: str, engine: str = "google", **kwargs) -> Dict[str, Any]:
    """
    Search the web directly inside the default or specified desktop web browser.
    Supported engines/platforms: 'google', 'youtube', 'github', 'stackoverflow', 'reddit', 'twitter', 'wikipedia', 'amazon', 'duckduckgo'.
    Supports explicit browser parameter (e.g. 'brave', 'chrome', 'edge').
    """
    try:
        import urllib.parse
        clean_q = str(query).strip()
        if not clean_q:
            return {"success": False, "error": "Search query cannot be empty"}

        # Support flexible engine / platform / site arguments from LLM
        raw_engine = (
            kwargs.get("site")
            or kwargs.get("platform")
            or kwargs.get("engine")
            or kwargs.get("search_engine")
            or kwargs.get("website")
            or kwargs.get("service")
            or (engine if engine != "google" else None)
            or "google"
        )
        eng = str(raw_engine).strip().lower()
        if eng in ("yt", "youtube", "youtube_music", "video", "youtube.com", "www.youtube.com"):
            eng = "youtube"

        target_browser = kwargs.get("browser") or kwargs.get("target_app")

        template = SEARCH_ENGINE_URLS.get(eng, SEARCH_ENGINE_URLS["google"])
        encoded = urllib.parse.quote_plus(clean_q)
        target_url = template.format(query=encoded)

        # Coordinate with interactive browser agent if currently active and no specific desktop browser requested
        navigated_interactive = False
        if not target_browser:
            try:
                import asyncio
                from backend.tools.browser_agent import browser_agent
                if browser_agent.active_page and not browser_agent.active_page.is_closed():
                    try:
                        loop = asyncio.get_event_loop()
                        if loop.is_running():
                            asyncio.create_task(browser_agent.navigate(target_url))
                            navigated_interactive = True
                    except Exception:
                        pass
            except Exception:
                pass

        if not navigated_interactive:
            if target_browser:
                # Use targeted browser (e.g. Brave) with new tab detection
                launch_app(app_name_or_path=target_browser, target_url=target_url)
            else:
                os.startfile(target_url)

        return {
            "success": True,
            "message": f"Opened {eng.capitalize()} search for '{clean_q}' in {target_browser or 'browser'}",
            "url": target_url,
            "engine": eng,
            "browser": target_browser,
            "interactive": navigated_interactive
        }
    except Exception as e:
        logger.error(f"Error searching in browser: {e}")
        return {"success": False, "error": str(e)}


def close_browser_tab(title_or_url: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """
    Safely close a specific browser tab by site name or URL (e.g. 'youtube', 'reddit')
    or close the current tab in the active browser window.
    Guarantees:
    - Never terminates browser processes (chrome.exe, msedge.exe, etc.)
    - Never closes unrelated tabs or windows
    - Verifies window/tab context before sending a single Ctrl+W
    - Aborts safely with a clear error if the target tab is not found
    """
    try:
        import pygetwindow as gw
        target_raw = title_or_url if title_or_url is not None else kwargs.get("title", kwargs.get("url", kwargs.get("keyword", kwargs.get("target", "current"))))
        clean_kw = str(target_raw).strip().lower() if target_raw else "current"

        # 1. Close current active tab if explicitly requested or keyword is generic
        if clean_kw in ("active", "current", "this", "it", "", "none"):
            try:
                active_win = gw.getActiveWindow()
                if active_win and getattr(active_win, "title", None):
                    title_lower = active_win.title.lower()
                    is_browser = any(b in title_lower for b in ("chrome", "edge", "brave", "firefox", "opera", "vivaldi", "browser"))
                    if not is_browser:
                        return {
                            "success": False,
                            "error": f"Active window '{active_win.title}' is not a recognized browser. Aborted tab close to protect other applications."
                        }
            except Exception as gw_err:
                logger.debug(f"Could not inspect active window in close_browser_tab: {gw_err}")

            pyautogui.hotkey("ctrl", "w")
            time.sleep(0.2)
            return {"success": True, "message": "Closed current browser tab."}

        # Normalize keyword: e.g. "https://www.youtube.com" -> "youtube"
        search_term = clean_kw
        if search_term.startswith("http://") or search_term.startswith("https://"):
            try:
                parsed = urllib.parse.urlparse(search_term)
                search_term = parsed.netloc.replace("www.", "").split(".")[0] or clean_kw
            except Exception:
                pass
        search_term = search_term.replace(".com", "").replace(".org", "").replace(".net", "").strip()

        # 2. Check Playwright Browser Agent if active
        try:
            from backend.tools.browser_agent import browser_agent
            if browser_agent.context:
                pages = browser_agent.context.pages
                for p in pages:
                    try:
                        p_url = p.url.lower()
                        if clean_kw in p_url or search_term in p_url:
                            try:
                                loop = asyncio.get_event_loop()
                                if loop.is_running():
                                    asyncio.run_coroutine_threadsafe(p.close(), loop)
                                else:
                                    loop.run_until_complete(p.close())
                            except Exception:
                                pass
                            return {"success": True, "message": f"Closed Playwright browser tab for '{clean_kw}'."}
                    except Exception:
                        pass
        except Exception as e:
            logger.debug(f"Playwright check in close_browser_tab skipped: {e}")

        # 3. Check Desktop Windows via pygetwindow
        browser_windows = []
        matching_window = None

        for w in gw.getAllWindows():
            if not w.title:
                continue
            t_low = w.title.lower()
            is_browser_win = any(b in t_low for b in ("chrome", "edge", "brave", "firefox", "opera", "vivaldi", "browser"))
            if is_browser_win:
                browser_windows.append(w)
                if (search_term in t_low or clean_kw in t_low):
                    matching_window = w

        if matching_window:
            logger.info(f"[close_browser_tab] Found window matching '{clean_kw}': '{matching_window.title}'")
            try:
                if matching_window.isMinimized:
                    matching_window.restore()
                matching_window.activate()
                time.sleep(0.35)
                pyautogui.hotkey("ctrl", "w")
                time.sleep(0.3)
                return {"success": True, "message": f"Focused and closed '{clean_kw}' tab in '{matching_window.title}'."}
            except Exception as e:
                logger.warning(f"Error closing tab in window '{matching_window.title}': {e}")

        # 4. Check UI Automation for background tabs in open browser windows
        try:
            import uiautomation as auto
            for b_win in browser_windows:
                try:
                    hwnd = getattr(b_win, "_hWnd", None)
                    if not hwnd:
                        continue
                    win_ctrl = auto.ControlFromHandle(hwnd)
                    if not win_ctrl:
                        continue
                    for item in win_ctrl.FindAll(auto.TreeScope.Descendants, auto.Condition(ControlTypeName="TabItemControl")):
                        tab_name = getattr(item, "Name", "").lower()
                        if search_term in tab_name or clean_kw in tab_name:
                            logger.info(f"[close_browser_tab] Found background tab via UIA: '{getattr(item, 'Name', '')}'")
                            if b_win.isMinimized:
                                b_win.restore()
                            b_win.activate()
                            time.sleep(0.2)
                            invoke = getattr(item, "GetInvokePattern", lambda: None)()
                            if invoke:
                                invoke.Invoke()
                            else:
                                item.Click()
                            time.sleep(0.2)
                            pyautogui.hotkey("ctrl", "w")
                            time.sleep(0.3)
                            return {"success": True, "message": f"Switched to and closed background tab '{getattr(item, 'Name', '')}'."}
                except Exception as ex:
                    logger.debug(f"UIA tab search on window failed: {ex}")
        except Exception as e:
            logger.debug(f"UIA scan skipped: {e}")

        # 5. Tab NOT found anywhere: SAFELY ABORT!
        logger.warning(f"[close_browser_tab] No browser tab found matching '{clean_kw}'. Aborting safely.")
        return {
            "success": False,
            "error": f"No open browser tab matching '{clean_kw}' was found. Aborted safely without closing other tabs or applications."
        }
    except Exception as e:
        logger.error(f"Error in close_browser_tab: {e}")
        return {"success": False, "error": str(e)}


def browser_tab_action(action: str = "new", url: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """
    Perform common browser tab actions on the active browser window:
    - 'new': Open new tab (Ctrl + T) and optionally navigate to URL
    - 'close': Close current tab (Ctrl + W) or specific tab safely via close_browser_tab
    - 'next': Switch to next tab (Ctrl + Tab)
    - 'previous' / 'prev': Switch to previous tab (Ctrl + Shift + Tab)
    - 'shift' / 'move': Move tab position left/right (Ctrl + Shift + PageUp / PageDown)
    - 'jump' / 'switch_tab': Jump directly to tab index 1-9 (Ctrl + 1..9)
    - 'mute' / 'unmute': Toggle mute on current tab (Ctrl + M)
    - 'duplicate': Duplicate current tab in new tab
    - 'search_tabs': Open browser tab search (Ctrl + Shift + A)
    - 'refresh' / 'reload': Refresh page (F5)
    - 'reopen': Reopen recently closed tab (Ctrl + Shift + T)
    - 'address_bar': Focus address bar (Alt + D)
    """
    try:
        act = str(action).strip().lower()

        if act in ("new", "new_tab", "open_tab"):
            pyautogui.hotkey("ctrl", "t")
            if url:
                time.sleep(0.3)
                pyperclip.copy(str(url).strip())
                pyautogui.hotkey("ctrl", "v")
                time.sleep(0.1)
                pyautogui.press("enter")
            return {"success": True, "message": f"Opened new browser tab{f' navigating to {url}' if url else ''}"}

        elif act in ("close", "close_tab"):
            target = url or kwargs.get("title") or kwargs.get("keyword") or kwargs.get("target")
            return close_browser_tab(title_or_url=target or "current")

        elif act in ("next", "next_tab"):
            pyautogui.hotkey("ctrl", "tab")
            return {"success": True, "message": "Switched to next tab"}

        elif act in ("previous", "prev", "prev_tab"):
            pyautogui.hotkey("ctrl", "shift", "tab")
            return {"success": True, "message": "Switched to previous tab"}

        elif act in ("shift", "shift_tab", "move", "move_tab"):
            direction = str(kwargs.get("direction", kwargs.get("pos", "left"))).lower()
            if direction in ("right", "forward", "next"):
                pyautogui.hotkey("ctrl", "shift", "pagedown")
                return {"success": True, "message": "Moved browser tab to the right"}
            else:
                pyautogui.hotkey("ctrl", "shift", "pageup")
                return {"success": True, "message": "Moved browser tab to the left"}

        elif act in ("jump", "jump_tab", "switch_tab", "go_to_tab"):
            raw_idx = kwargs.get("index", kwargs.get("tab_index", 1))
            try:
                idx = int(raw_idx)
            except Exception:
                idx = 1
            idx = max(1, min(9, idx))
            pyautogui.hotkey("ctrl", str(idx))
            return {"success": True, "message": f"Switched to browser tab {idx}", "index": idx}

        elif act in ("mute", "mute_tab", "unmute", "unmute_tab"):
            pyautogui.hotkey("ctrl", "m")
            return {"success": True, "message": "Toggled mute on current browser tab"}

        elif act in ("duplicate", "duplicate_tab", "clone_tab"):
            pyautogui.hotkey("alt", "d")
            time.sleep(0.15)
            pyautogui.hotkey("alt", "enter")
            return {"success": True, "message": "Duplicated current browser tab"}

        elif act in ("search_tabs", "tab_search"):
            pyautogui.hotkey("ctrl", "shift", "a")
            return {"success": True, "message": "Opened browser tab search"}

        elif act in ("refresh", "reload"):
            pyautogui.press("f5")
            return {"success": True, "message": "Refreshed browser page"}

        elif act in ("reopen", "undo_close"):
            pyautogui.hotkey("ctrl", "shift", "t")
            return {"success": True, "message": "Reopened closed tab"}

        elif act in ("address_bar", "focus_url"):
            pyautogui.hotkey("alt", "d")
            return {"success": True, "message": "Focused browser address bar"}

        else:
            return {"success": False, "error": f"Unknown tab action: '{action}'. Supported: new, close, next, prev, shift, jump, mute, duplicate, search_tabs, refresh, reopen, address_bar"}
    except Exception as e:
        logger.error(f"Error performing browser tab action: {e}")
        return {"success": False, "error": str(e)}


def show_desktop() -> Dict[str, Any]:
    """Minimize all open windows and show desktop (Win + D)."""
    try:
        pyautogui.hotkey("win", "d")
        return {"success": True, "message": "Toggled Show Desktop (minimized/restored all windows)"}
    except Exception as e:
        logger.error(f"Error toggling show desktop: {e}")
        return {"success": False, "error": str(e)}


def robust_activate_window(hwnd: int) -> bool:
    """
    Forcefully bring a window to foreground even if Windows 11 foreground lock is active.
    Uses AttachThreadInput to bypass LockSetForegroundWindow restrictions.
    """
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32

        cur_thread_id = kernel32.GetCurrentThreadId()
        fg_hwnd = user32.GetForegroundWindow()
        fg_thread_id = user32.GetWindowThreadProcessId(fg_hwnd, None)

        if fg_thread_id != cur_thread_id:
            user32.AttachThreadInput(cur_thread_id, fg_thread_id, True)

        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        user32.SetForegroundWindow(hwnd)
        user32.BringWindowToTop(hwnd)

        if fg_thread_id != cur_thread_id:
            user32.AttachThreadInput(cur_thread_id, fg_thread_id, False)

        return True
    except Exception as e:
        logger.debug(f"robust_activate_window failed: {e}")
        return False


def open_file_with_app(file_path: str, app_name_or_path: str) -> Dict[str, Any]:
    """Open a specific file using a designated application executable or alias."""
    try:
        norm_file = os.path.abspath(os.path.expanduser(file_path))
        if not os.path.exists(norm_file):
            return {"success": False, "error": f"File does not exist: {file_path}"}

        clean_app = app_name_or_path.strip().lower()
        target_app = APP_ALIASES.get(clean_app, app_name_or_path.strip())

        subprocess.Popen(f'"{target_app}" "{norm_file}"', shell=True)
        return {"success": True, "message": f"Opened '{norm_file}' with '{target_app}'"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def list_windows() -> Dict[str, Any]:
    """Enumerate all open, visible Windows with titles and geometry."""
    try:
        import pygetwindow as gw
        windows = []
        for w in gw.getAllWindows():
            if w.title and w.visible and w.width > 50 and w.height > 50:
                windows.append({
                    "title": w.title,
                    "x": w.left,
                    "y": w.top,
                    "width": w.width,
                    "height": w.height,
                    "is_active": w.isActive,
                    "is_minimized": w.isMinimized,
                    "is_maximized": w.isMaximized
                })

        return {"success": True, "count": len(windows), "windows": windows}
    except Exception as e:
        logger.error(f"Error listing windows: {e}")
        return {"success": False, "error": str(e), "windows": []}


def _find_window(title_keyword: str):
    """Helper to find top matching pygetwindow object."""
    try:
        import pygetwindow as gw
        clean_kw = title_keyword.lower().strip()
        matching = [w for w in gw.getAllWindows() if clean_kw in w.title.lower() and (w.visible or w.isMinimized)]
        return matching[0] if matching else None
    except Exception:
        return None


def focus_window(title_keyword: str, **kwargs) -> Dict[str, Any]:
    """Find and bring an open window to the foreground by title keyword."""
    try:
        kw = title_keyword if title_keyword is not None else kwargs.get("name", kwargs.get("app_name", ""))
        target = _find_window(str(kw))
        if not target:
            return {"success": False, "error": f"No open window found matching '{kw}'"}

        if target.isMinimized:
            target.restore()

        hwnd = getattr(target, "_hWnd", None)
        activated = False
        if hwnd:
            activated = robust_activate_window(hwnd)

        if not activated:
            target.activate()

        return {"success": True, "message": f"Focused window: '{target.title}'", "title": target.title}
    except Exception as e:
        return {"success": False, "error": str(e)}


def close_window(title_keyword: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """
    Gracefully close a window matching title keyword, app name, File Explorer, or the active window.
    Accepts title_keyword, app_name, name, or closes the active window if omitted/active.
    Routes web services/URLs to close_browser_tab.
    """
    try:
        kw = title_keyword if title_keyword is not None else kwargs.get("app_name", kwargs.get("name", kwargs.get("title", "active")))
        clean_kw = str(kw).strip().lower() if kw else "active"

        # 0. If keyword is a web service, website domain, or URL, route to close_browser_tab
        if is_web_service_or_url(clean_kw):
            logger.info(f"[close_window] Target '{clean_kw}' is a web service/URL. Routing to close_browser_tab.")
            return close_browser_tab(title_or_url=clean_kw)

        # 1. If keyword is 'active', 'current', 'this', 'it', or empty, close active foreground window via Alt+F4
        if clean_kw in ("active", "current", "this", "it", "", "none"):
            pyautogui.hotkey("alt", "f4")
            return {"success": True, "message": "Closed active foreground window."}

        # 2. If keyword refers to File Explorer (e.g. 'explorer', 'file explorer', 'files', 'this pc', 'folder')
        if any(x in clean_kw for x in ("explorer", "file explorer", "files", "folder", "this pc")):
            closed_count = 0
            try:
                import win32com.client
                shell = win32com.client.Dispatch("Shell.Application")
                windows = shell.Windows()
                for i in range(windows.Count - 1, -1, -1):
                    try:
                        w = windows.Item(i)
                        w.Quit()
                        closed_count += 1
                    except Exception:
                        pass
            except Exception as e:
                logger.debug(f"Shell.Application explorer close error: {e}")

            if closed_count > 0:
                return {"success": True, "message": f"Closed {closed_count} File Explorer window(s)."}
            else:
                return {"success": True, "message": "No open File Explorer windows were found to close."}

        # 3. Search via pygetwindow matching title
        target = _find_window(clean_kw)
        if target:
            title = target.title
            t_low = title.lower()
            is_browser_win = any(b in t_low for b in ("chrome", "edge", "brave", "firefox", "opera", "vivaldi", "browser"))
            if is_browser_win and clean_kw not in ("chrome", "edge", "brave", "firefox", "opera", "vivaldi", "browser"):
                logger.info(f"[close_window] Window '{title}' is a browser and matches '{clean_kw}'. Routing to close_browser_tab.")
                return close_browser_tab(title_or_url=clean_kw)
            try:
                target.close()
                return {"success": True, "message": f"Closed window: '{title}'"}
            except Exception:
                pass

        # 4. Search via COM Shell.Application for any specific folder location matching keyword
        try:
            import win32com.client
            shell = win32com.client.Dispatch("Shell.Application")
            windows = shell.Windows()
            for i in range(windows.Count - 1, -1, -1):
                w = windows.Item(i)
                loc_name = str(getattr(w, "LocationName", "")).lower()
                loc_url = str(getattr(w, "LocationURL", "")).lower()
                if clean_kw in loc_name or clean_kw in loc_url:
                    w.Quit()
                    return {"success": True, "message": f"Closed folder window: '{loc_name or loc_url}'"}
        except Exception:
            pass

        # 5. Search via psutil for matching user desktop processes (e.g. notepad.exe, calc.exe, whatsapp.exe)
        target_exe = APP_ALIASES.get(clean_kw, clean_kw)
        clean_exe = target_exe.replace(".exe", "").replace(".cmd", "").lower()

        # Protect web browsers from wholesale termination
        if any(b in clean_exe for b in ("chrome", "msedge", "brave", "firefox", "opera", "vivaldi")):
            logger.warning(f"[close_window] Refused to terminate browser process '{clean_exe}'.")
            return {
                "success": False,
                "error": f"Refused to terminate browser process '{clean_exe}'. Use close_browser_tab to close specific tabs."
            }

        if not any(bad in clean_exe for bad in ("system", "svchost", "csrss", "winlogon", "lsass", "smss")):
            matched_procs = []
            for p in psutil.process_iter(['pid', 'name']):
                try:
                    pname = p.info['name'].lower()
                    if (clean_exe in pname or clean_kw in pname) and pname not in ("explorer.exe", "svchost.exe", "system"):
                        # Double check browser protection
                        if any(b in pname for b in ("chrome", "msedge", "brave", "firefox", "opera", "vivaldi")):
                            continue
                        matched_procs.append(p)
                except Exception:
                    pass

            if matched_procs:
                closed_names = []
                for p in matched_procs:
                    try:
                        pname = p.name()
                        p.terminate()
                        closed_names.append(pname)
                    except Exception:
                        pass
                if closed_names:
                    return {"success": True, "message": f"Closed application: {', '.join(set(closed_names))}"}

        # 6. Fallback: ONLY close active window if keyword was explicitly generic ('active', 'current', 'this', 'it')
        if clean_kw in ("active", "current", "this", "it", "none"):
            pyautogui.hotkey("alt", "f4")
            return {"success": True, "message": "Closed active foreground window."}

        return {
            "success": False,
            "error": f"No open window or application found matching '{clean_kw}'. Aborted safely without closing unrelated windows."
        }
    except Exception as e:
        logger.error(f"Error closing window/app '{title_keyword}': {e}")
        return {"success": False, "error": str(e)}


# --- Window Geometry & Snapping ---

def maximize_window(title_keyword: str) -> Dict[str, Any]:
    """Maximize a window matching title keyword."""
    try:
        target = _find_window(title_keyword)
        if not target:
            return {"success": False, "error": f"Window '{title_keyword}' not found"}
        target.maximize()
        return {"success": True, "message": f"Maximized window '{target.title}'"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def minimize_window(title_keyword: str) -> Dict[str, Any]:
    """Minimize a window matching title keyword."""
    try:
        target = _find_window(title_keyword)
        if not target:
            return {"success": False, "error": f"Window '{title_keyword}' not found"}
        target.minimize()
        return {"success": True, "message": f"Minimized window '{target.title}'"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def restore_window(title_keyword: str) -> Dict[str, Any]:
    """Restore a minimized or maximized window matching title keyword."""
    try:
        target = _find_window(title_keyword)
        if not target:
            return {"success": False, "error": f"Window '{title_keyword}' not found"}
        target.restore()
        return {"success": True, "message": f"Restored window '{target.title}'"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def resize_window(title_keyword: str, width: int, height: int) -> Dict[str, Any]:
    """Resize a window to specific width and height in pixels."""
    try:
        target = _find_window(title_keyword)
        if not target:
            return {"success": False, "error": f"Window '{title_keyword}' not found"}
        if target.isMaximized:
            target.restore()
        target.resizeTo(width, height)
        return {"success": True, "message": f"Resized '{target.title}' to {width}x{height}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def move_window(title_keyword: str, x: int, y: int) -> Dict[str, Any]:
    """Move a window to specific screen (x, y) coordinates."""
    try:
        target = _find_window(title_keyword)
        if not target:
            return {"success": False, "error": f"Window '{title_keyword}' not found"}
        if target.isMaximized:
            target.restore()
        target.moveTo(x, y)
        return {"success": True, "message": f"Moved '{target.title}' to ({x}, {y})"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def snap_window(
    title_keyword: Optional[str] = None,
    position: str = "left",
    monitor_index: Optional[int] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Snap a window to screen layouts across any connected display monitor:
    - 'left': Left half
    - 'right': Right half
    - 'top': Top half
    - 'bottom': Bottom half
    - 'top-left', 'top-right', 'bottom-left', 'bottom-right': Screen quadrants
    - 'center': Centered window (75% size)
    - 'fullscreen' / 'maximize': Maximized on target monitor
    - 'minimize': Minimized
    Supports monitor_index (0 for primary, 1 for secondary, etc.).
    If monitor_index is omitted, automatically detects the monitor the window is currently on.
    """
    try:
        import pygetwindow as gw
        target = None
        kw = title_keyword or kwargs.get("window", kwargs.get("title", ""))

        if kw:
            target = _find_window(kw)

        if not target:
            target = gw.getActiveWindow()

        if not target:
            return {"success": False, "error": "No active or matching window found"}

        pos = (position or kwargs.get("layout", "left")).lower().strip()

        if pos in ("minimize", "minimized"):
            target.minimize()
            return {"success": True, "message": f"Minimized '{target.title}'", "position": "minimize"}

        # Get display monitors info
        mons_info = get_monitors_info()
        mon_list = mons_info.get("monitors", [])
        if not mon_list:
            sw, sh = pyautogui.size()
            mon_list = [{
                "id": 0, "name": "Default_Display", "is_primary": True,
                "bounds": {"left": 0, "top": 0, "right": sw, "bottom": sh, "width": sw, "height": sh},
                "work_area": {"left": 0, "top": 0, "right": sw, "bottom": sh, "width": sw, "height": sh},
                "scale_factor": 1.0
            }]

        # Detect target monitor
        target_mon = None
        if monitor_index is not None and 0 <= monitor_index < len(mon_list):
            target_mon = mon_list[monitor_index]
        else:
            try:
                cx = target.left + max(target.width, 100) // 2
                cy = target.top + max(target.height, 100) // 2
                for m in mon_list:
                    b = m["bounds"]
                    if b["left"] <= cx <= b["right"] and b["top"] <= cy <= b["bottom"]:
                        target_mon = m
                        break
            except Exception:
                pass

        if not target_mon:
            target_mon = next((m for m in mon_list if m.get("is_primary")), mon_list[0])

        area = target_mon.get("work_area", target_mon["bounds"])
        mx = area["left"]
        my = area["top"]
        mw = area["width"]
        mh = area["height"]

        if target.isMaximized:
            target.restore()

        if pos in ("fullscreen", "maximize", "maximized"):
            target.moveTo(mx + 50, my + 50)
            target.maximize()
            target.activate()
            return {
                "success": True,
                "message": f"Maximized '{target.title}' on monitor {target_mon['id']} ({target_mon['name']})",
                "position": "fullscreen",
                "monitor": target_mon["name"]
            }

        half_w = mw // 2
        half_h = mh // 2

        if pos == "left":
            nx, ny, nw, nh = mx, my, half_w, mh
        elif pos == "right":
            nx, ny, nw, nh = mx + half_w, my, mw - half_w, mh
        elif pos == "top":
            nx, ny, nw, nh = mx, my, mw, half_h
        elif pos == "bottom":
            nx, ny, nw, nh = mx, my + half_h, mw, mh - half_h
        elif pos in ("top-left", "topleft"):
            nx, ny, nw, nh = mx, my, half_w, half_h
        elif pos in ("top-right", "topright"):
            nx, ny, nw, nh = mx + half_w, my, mw - half_w, half_h
        elif pos in ("bottom-left", "bottomleft"):
            nx, ny, nw, nh = mx, my + half_h, half_w, mh - half_h
        elif pos in ("bottom-right", "bottomright"):
            nx, ny, nw, nh = mx + half_w, my + half_h, mw - half_w, mh - half_h
        elif pos == "center":
            cw, ch = int(mw * 0.75), int(mh * 0.75)
            nx = mx + (mw - cw) // 2
            ny = my + (mh - ch) // 2
            nw, nh = cw, ch
        else:
            return {"success": False, "error": f"Unknown snap position: '{position}'"}

        target.moveTo(nx, ny)
        target.resizeTo(nw, nh)
        target.activate()
        return {
            "success": True,
            "message": f"Snapped '{target.title}' to {pos} on monitor {target_mon['id']} ({target_mon['name']})",
            "position": pos,
            "monitor": target_mon["name"],
            "geometry": {"x": nx, "y": ny, "width": nw, "height": nh}
        }
    except Exception as e:
        logger.error(f"Error snapping window: {e}")
        return {"success": False, "error": str(e)}


# --- Workspace Profiles & Presets ---

def save_workspace_profile(profile_name: str, description: Optional[str] = None) -> Dict[str, Any]:
    """
    Capture open visible application windows and save their layout geometry and monitor assignment
    into SQLite persistent memory store.
    """
    try:
        import pygetwindow as gw
        clean_name = str(profile_name).strip()
        if not clean_name:
            return {"success": False, "error": "Profile name cannot be empty"}

        mons = get_monitors_info().get("monitors", [])
        saved_windows = []

        for w in gw.getAllWindows():
            if not w.title or not w.visible or w.width < 100 or w.height < 100:
                continue

            if w.title in ("Program Manager", "Settings", "Windows Input Experience"):
                continue

            cx = w.left + w.width // 2
            cy = w.top + w.height // 2
            mon_id = 0
            for m in mons:
                b = m["bounds"]
                if b["left"] <= cx <= b["right"] and b["top"] <= cy <= b["bottom"]:
                    mon_id = m["id"]
                    break

            saved_windows.append({
                "title": w.title,
                "x": w.left,
                "y": w.top,
                "width": w.width,
                "height": w.height,
                "monitor_id": mon_id,
                "is_maximized": bool(w.isMaximized),
                "is_minimized": bool(w.isMinimized)
            })

        profile_config = {
            "saved_at": time.time(),
            "windows": saved_windows
        }

        memory_store.save_workspace_profile(
            clean_name,
            profile_config,
            description=description or f"Workspace layout with {len(saved_windows)} window(s)"
        )

        return {
            "success": True,
            "message": f"Successfully saved workspace profile '{clean_name}' with {len(saved_windows)} window(s)",
            "profile_name": clean_name,
            "window_count": len(saved_windows),
            "windows": saved_windows
        }
    except Exception as e:
        logger.error(f"Error saving workspace profile '{profile_name}': {e}")
        return {"success": False, "error": str(e)}


def load_workspace_profile(profile_name: str) -> Dict[str, Any]:
    """
    Restore a saved desktop workspace layout profile from SQLite memory store.
    Moves, resizes, and repositions existing windows to their saved locations.
    """
    try:
        import pygetwindow as gw
        clean_name = str(profile_name).strip()
        data = memory_store.get_workspace_profile(clean_name)
        if not data:
            return {"success": False, "error": f"Workspace profile '{clean_name}' not found in database"}

        config = data.get("config", {})
        windows_config = config.get("windows", [])
        if not windows_config:
            return {"success": False, "error": f"Workspace profile '{clean_name}' contains no window configurations"}

        restored_count = 0
        open_windows = gw.getAllWindows()

        for win_entry in windows_config:
            target_title = win_entry.get("title", "")
            if not target_title:
                continue

            matched = None
            for w in open_windows:
                if w.title and (target_title.lower() in w.title.lower() or w.title.lower() in target_title.lower()):
                    matched = w
                    break

            if matched:
                try:
                    if win_entry.get("is_maximized"):
                        matched.moveTo(win_entry.get("x", 0), win_entry.get("y", 0))
                        matched.maximize()
                    elif win_entry.get("is_minimized"):
                        matched.minimize()
                    else:
                        if matched.isMaximized:
                            matched.restore()
                        matched.moveTo(win_entry["x"], win_entry["y"])
                        matched.resizeTo(win_entry["width"], win_entry["height"])
                    restored_count += 1
                except Exception as ex:
                    logger.debug(f"Could not restore window '{target_title}': {ex}")

        return {
            "success": True,
            "message": f"Restored workspace profile '{clean_name}': repositioned {restored_count}/{len(windows_config)} window(s)",
            "profile_name": clean_name,
            "restored_count": restored_count,
            "total_saved": len(windows_config)
        }
    except Exception as e:
        logger.error(f"Error loading workspace profile '{profile_name}': {e}")
        return {"success": False, "error": str(e)}


def arrange_workspace_preset(preset_name: str) -> Dict[str, Any]:
    """
    Arrange open application windows into intelligent preset layouts:
    - 'coding': IDE on Left Half, Terminal on Bottom-Right, Browser on Top-Right.
    - 'research': Browser on Left 60%, Notes / Text Editor on Right 40%.
    - 'dual_screen_coding': IDE on Primary Monitor, Browser + Terminal split on Secondary Monitor.
    - 'focus' / 'clean': Centers the active application window and minimizes background clutter.
    """
    try:
        import pygetwindow as gw
        clean_preset = preset_name.strip().lower()
        open_wins = [w for w in gw.getAllWindows() if w.title and w.width > 50 and w.height > 50 and w.title not in ("Program Manager", "Settings", "Windows Input Experience")]
        mons_info = get_monitors_info()
        mon_list = mons_info.get("monitors", [])
        primary_mon_idx = 0
        for i, m in enumerate(mon_list):
            if m.get("is_primary"):
                primary_mon_idx = i
                break

        def match_win(keywords: List[str]):
            for w in open_wins:
                t = w.title.lower()
                if any(k in t for k in keywords):
                    return w
            return None

        arranged = []

        if clean_preset == "coding":
            ide = match_win(["code", "visual studio", "pycharm", "sublime", "cursor", "intellij", "clion"])
            if ide:
                snap_window(title_keyword=ide.title, position="left", monitor_index=primary_mon_idx)
                arranged.append(f"IDE ({ide.title}) -> Left Half")

            term = match_win(["terminal", "powershell", "command prompt", "cmd.exe", "wt.exe", "bash"])
            if term:
                snap_window(title_keyword=term.title, position="bottom-right", monitor_index=primary_mon_idx)
                arranged.append(f"Terminal ({term.title}) -> Bottom-Right")

            browser = match_win(["chrome", "edge", "firefox", "brave", "opera"])
            if browser:
                snap_window(title_keyword=browser.title, position="top-right", monitor_index=primary_mon_idx)
                arranged.append(f"Browser ({browser.title}) -> Top-Right")

        elif clean_preset == "research":
            browser = match_win(["chrome", "edge", "firefox", "brave", "opera"])
            notes = match_win(["notepad", "word", "obsidian", "document", "notes", "code"])
            mon = mon_list[primary_mon_idx]
            area = mon.get("work_area", mon["bounds"])
            mx, my, mw, mh = area["left"], area["top"], area["width"], area["height"]

            if browser:
                if browser.isMaximized:
                    browser.restore()
                b_w = int(mw * 0.60)
                browser.moveTo(mx, my)
                browser.resizeTo(b_w, mh)
                browser.activate()
                arranged.append(f"Browser ({browser.title}) -> Left 60%")

            if notes and notes != browser:
                if notes.isMaximized:
                    notes.restore()
                n_x = mx + int(mw * 0.60)
                n_w = mw - int(mw * 0.60)
                notes.moveTo(n_x, my)
                notes.resizeTo(n_w, mh)
                notes.activate()
                arranged.append(f"Notes ({notes.title}) -> Right 40%")

        elif clean_preset in ("dual_screen_coding", "dual_screen"):
            ide = match_win(["code", "visual studio", "pycharm", "sublime", "cursor", "intellij", "clion"])
            browser = match_win(["chrome", "edge", "firefox", "brave", "opera"])
            term = match_win(["terminal", "powershell", "command prompt", "cmd.exe", "wt.exe", "bash"])

            if len(mon_list) >= 2:
                sec_mon_idx = 1 if primary_mon_idx == 0 else 0
                if ide:
                    snap_window(title_keyword=ide.title, position="fullscreen", monitor_index=primary_mon_idx)
                    arranged.append(f"IDE ({ide.title}) -> Fullscreen Primary Display {primary_mon_idx}")
                if browser:
                    snap_window(title_keyword=browser.title, position="left", monitor_index=sec_mon_idx)
                    arranged.append(f"Browser ({browser.title}) -> Secondary Display Left Half")
                if term:
                    snap_window(title_keyword=term.title, position="right", monitor_index=sec_mon_idx)
                    arranged.append(f"Terminal ({term.title}) -> Secondary Display Right Half")
            else:
                return arrange_workspace_preset("coding")

        elif clean_preset in ("focus", "clean"):
            active = gw.getActiveWindow()
            if active and active.title not in ("Program Manager", "Settings"):
                snap_window(title_keyword=active.title, position="center", monitor_index=primary_mon_idx)
                arranged.append(f"Active App ({active.title}) -> Centered Focus")
                for w in open_wins:
                    if w != active and not w.isMinimized:
                        try:
                            w.minimize()
                        except Exception:
                            pass
                arranged.append("Minimized background windows for clean focus")
            else:
                return {"success": False, "error": "No active window found to focus"}

        else:
            return {"success": False, "error": f"Unknown preset: '{preset_name}'. Supported: 'coding', 'research', 'dual_screen_coding', 'focus'"}

        return {
            "success": True,
            "message": f"Applied workspace preset '{clean_preset}' successfully.",
            "preset": clean_preset,
            "arranged": arranged
        }
    except Exception as e:
        logger.error(f"Error arranging workspace preset '{preset_name}': {e}")
        return {"success": False, "error": str(e)}


def list_workspace_profiles() -> Dict[str, Any]:
    """
    List all built-in layout presets and user-saved custom workspace profiles.
    """
    presets = [
        {"name": "coding", "description": "IDE on Left Half, Browser on Top-Right, Terminal on Bottom-Right", "type": "preset"},
        {"name": "research", "description": "Web Browser on Left 60%, Notes / Text Editor on Right 40%", "type": "preset"},
        {"name": "dual_screen_coding", "description": "IDE on Primary Monitor, Browser + Terminal split on Secondary Monitor", "type": "preset"},
        {"name": "focus", "description": "Centered active application window with minimized distractions", "type": "preset"},
    ]
    custom = memory_store.list_workspace_profiles()
    return {
        "success": True,
        "count": len(presets) + len(custom),
        "presets": presets,
        "custom_profiles": custom
    }



def switch_app() -> Dict[str, Any]:
    """Cycle to the next open window (emulating Alt+Tab)."""
    try:
        pyautogui.hotkey("alt", "tab")
        return {"success": True, "message": "Switched to next open application"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Process & Task Management ---

def list_processes(filter_name: Optional[str] = None, limit: int = 25) -> Dict[str, Any]:
    """List active running processes with PID, Name, Memory (MB), and CPU %."""
    try:
        import psutil
        procs = []
        for p in psutil.process_iter(['pid', 'name', 'memory_info', 'cpu_percent']):
            try:
                p_name = p.info['name'] or ''
                if filter_name and filter_name.lower() not in p_name.lower():
                    continue

                mem_mb = round((p.info['memory_info'].rss if p.info['memory_info'] else 0) / (1024 * 1024), 1)
                procs.append({
                    "pid": p.info['pid'],
                    "name": p_name,
                    "memory_mb": mem_mb,
                    "cpu_percent": p.info.get('cpu_percent', 0.0)
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        # Sort by memory descending
        procs.sort(key=lambda x: x["memory_mb"], reverse=True)
        return {"success": True, "total_found": len(procs), "processes": procs[:limit]}
    except Exception as e:
        return {"success": False, "error": str(e), "processes": []}


def kill_process(name_or_pid: Any, force: bool = False, confirmed: bool = False) -> Dict[str, Any]:
    """Terminate a running process by its name (e.g. 'notepad.exe') or PID. Requires confirmed=True."""
    if not confirmed:
        return {
            "success": False,
            "requires_confirmation": True,
            "action": "kill_process",
            "target": str(name_or_pid),
            "message": f"CRITICAL ACTION: Terminating process '{name_or_pid}' requires user confirmation. Ask the user: 'Are you sure you want to kill process {name_or_pid}?' and only execute when confirmed."
        }

    try:
        import psutil
        killed_count = 0

        if isinstance(name_or_pid, int) or (isinstance(name_or_pid, str) and name_or_pid.isdigit()):
            pid = int(name_or_pid)
            p = psutil.Process(pid)
            if force:
                p.kill()
            else:
                p.terminate()
            return {"success": True, "message": f"Killed process PID {pid} ({p.name()})"}
        else:
            clean_name = str(name_or_pid).lower().strip()
            for p in psutil.process_iter(['pid', 'name']):
                try:
                    if clean_name in p.info['name'].lower():
                        if force:
                            p.kill()
                        else:
                            p.terminate()
                        killed_count += 1
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            if killed_count == 0:
                return {"success": False, "error": f"No running process matching '{name_or_pid}' found"}
            return {"success": True, "message": f"Terminated {killed_count} process(es) matching '{name_or_pid}'"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def register_app_tools(bridge: Any) -> None:
    """Register application and window management tools into MCP bridge."""
    bridge.register_manual_tool(
        name="launch_app",
        description="Launch an application by name (notepad, calc, chrome, vscode, spotify, youtube) or executable path, with optional target browser",
        input_schema={
            "type": "object",
            "properties": {
                "app_name_or_path": {"type": "string", "description": "Application name, website, or executable"},
                "browser": {"type": "string", "description": "Optional target browser to open in (e.g. 'brave', 'chrome', 'edge', 'firefox')"}
            },
            "required": ["app_name_or_path"]
        },
        handler=launch_app,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="launch_via_windows_search",
        description="Search and launch any Windows desktop app or Store app via Windows Search shortcut (Win + S)",
        input_schema={
            "type": "object",
            "properties": {"app_name": {"type": "string", "description": "Name of the app to search and launch"}},
            "required": ["app_name"]
        },
        handler=launch_via_windows_search,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="search_in_browser",
        description="Search directly in web browser using Google, YouTube, GitHub, StackOverflow, Reddit, Twitter, Wikipedia, or Amazon",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search text / keywords"},
                "engine": {
                    "type": "string",
                    "enum": ["google", "youtube", "github", "stackoverflow", "reddit", "twitter", "x", "wikipedia", "amazon", "duckduckgo", "bing"],
                    "default": "google",
                    "description": "Search engine or platform to open"
                }
            },
            "required": ["query"]
        },
        handler=search_in_browser,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="browser_tab_action",
        description="Perform browser tab actions: 'new' (Ctrl+T), 'close' (Ctrl+W), 'next' (Ctrl+Tab), 'prev' (Ctrl+Shift+Tab), 'shift' (Ctrl+Shift+PgUp/PgDn), 'jump' (Ctrl+1..9), 'mute' (Ctrl+M), 'duplicate', 'search_tabs' (Ctrl+Shift+A), 'refresh' (F5), 'reopen' (Ctrl+Shift+T), 'address_bar' (Alt+D)",
        input_schema={
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["new", "close", "next", "prev", "shift", "jump", "mute", "duplicate", "search_tabs", "refresh", "reopen", "address_bar"],
                    "default": "new",
                    "description": "Browser tab action to perform"
                },
                "url": {"type": "string", "description": "Optional URL to navigate to if action is 'new'"},
                "direction": {"type": "string", "enum": ["left", "right"], "description": "Direction to move tab if action is 'shift'"},
                "index": {"type": "integer", "description": "Tab index 1-9 if action is 'jump'"}
            },
            "required": ["action"]
        },
        handler=browser_tab_action,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="show_desktop",
        description="Minimize all open windows and show the desktop (Win + D), or restore windows if already on desktop",
        input_schema={"type": "object", "properties": {}},
        handler=show_desktop,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="open_file_with_app",
        description="Open a file using a specific application",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string"},
                "app_name_or_path": {"type": "string"}
            },
            "required": ["file_path", "app_name_or_path"]
        },
        handler=open_file_with_app,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="list_windows",
        description="List all open and visible desktop application windows with position and size",
        input_schema={"type": "object", "properties": {}},
        handler=list_windows,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="focus_window",
        description="Bring an open window to the front by title keyword",
        input_schema={
            "type": "object",
            "properties": {"title_keyword": {"type": "string"}},
            "required": ["title_keyword"]
        },
        handler=focus_window,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="close_window",
        description="Close an application window, File Explorer, or active window by title keyword or app name (e.g. 'notepad', 'file explorer', 'whatsapp', 'active')",
        input_schema={
            "type": "object",
            "properties": {
                "title_keyword": {"type": "string", "description": "Optional window title, app name, or 'active' (default: active)"}
            }
        },
        handler=close_window,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="close_app",
        description="Close or quit an application or File Explorer window by name (e.g. 'notepad', 'file explorer', 'whatsapp'). Will not terminate browsers.",
        input_schema={
            "type": "object",
            "properties": {
                "app_name": {"type": "string", "description": "Application or window name to close"}
            }
        },
        handler=close_window,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="close_browser_tab",
        description="Safely close a specific browser tab by website/URL (e.g. 'youtube', 'reddit') or close the active tab. Never affects other tabs or windows.",
        input_schema={
            "type": "object",
            "properties": {
                "title_or_url": {"type": "string", "description": "Tab title, website name, or URL to close (e.g. 'youtube', 'reddit'), or 'current'"}
            }
        },
        handler=close_browser_tab,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="maximize_window",
        description="Maximize a window matching title keyword",
        input_schema={
            "type": "object",
            "properties": {"title_keyword": {"type": "string"}},
            "required": ["title_keyword"]
        },
        handler=maximize_window,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="minimize_window",
        description="Minimize a window matching title keyword",
        input_schema={
            "type": "object",
            "properties": {"title_keyword": {"type": "string"}},
            "required": ["title_keyword"]
        },
        handler=minimize_window,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="restore_window",
        description="Restore a minimized or maximized window",
        input_schema={
            "type": "object",
            "properties": {"title_keyword": {"type": "string"}},
            "required": ["title_keyword"]
        },
        handler=restore_window,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="resize_window",
        description="Resize a window to specific width and height",
        input_schema={
            "type": "object",
            "properties": {
                "title_keyword": {"type": "string"},
                "width": {"type": "integer"},
                "height": {"type": "integer"}
            },
            "required": ["title_keyword", "width", "height"]
        },
        handler=resize_window,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="move_window",
        description="Move a window to (x, y) screen coordinates",
        input_schema={
            "type": "object",
            "properties": {
                "title_keyword": {"type": "string"},
                "x": {"type": "integer"},
                "y": {"type": "integer"}
            },
            "required": ["title_keyword", "x", "y"]
        },
        handler=move_window,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="snap_window",
        description="Snap a window to layout (left, right, top, bottom, top-left, top-right, bottom-left, bottom-right, center, fullscreen) across any monitor",
        input_schema={
            "type": "object",
            "properties": {
                "title_keyword": {"type": "string", "description": "Window title to snap"},
                "position": {
                    "type": "string",
                    "enum": ["left", "right", "top", "bottom", "top-left", "top-right", "bottom-left", "bottom-right", "center", "fullscreen", "maximize", "minimize"],
                    "default": "left"
                },
                "monitor_index": {
                    "type": "integer",
                    "description": "Optional display monitor index (0 for primary, 1 for secondary)"
                }
            },
            "required": ["title_keyword", "position"]
        },
        handler=snap_window,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="save_workspace_profile",
        description="Save open window positions, geometries, and monitor assignments into a persistent workspace profile in SQLite",
        input_schema={
            "type": "object",
            "properties": {
                "profile_name": {"type": "string", "description": "Name of the workspace profile (e.g. 'coding', 'trading', 'writing')"},
                "description": {"type": "string", "description": "Optional description of what this profile is for"}
            },
            "required": ["profile_name"]
        },
        handler=save_workspace_profile,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="load_workspace_profile",
        description="Restore and rearrange desktop windows according to a previously saved workspace profile",
        input_schema={
            "type": "object",
            "properties": {
                "profile_name": {"type": "string", "description": "Name of the workspace profile to restore"}
            },
            "required": ["profile_name"]
        },
        handler=load_workspace_profile,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="arrange_workspace_preset",
        description="Instantly arrange open desktop windows into an intelligent preset grid (coding, research, dual_screen_coding, focus)",
        input_schema={
            "type": "object",
            "properties": {
                "preset_name": {
                    "type": "string",
                    "enum": ["coding", "research", "dual_screen_coding", "focus"],
                    "description": "Preset name: 'coding' (IDE left, browser top-right, terminal bottom-right), 'research' (browser 60% left, notes 40% right), 'dual_screen_coding', 'focus'"
                }
            },
            "required": ["preset_name"]
        },
        handler=arrange_workspace_preset,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="list_workspace_profiles",
        description="List all available workspace presets and user-saved custom profiles",
        input_schema={"type": "object", "properties": {}},
        handler=list_workspace_profiles,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="switch_app",
        description="Cycle to next open application (Alt+Tab)",
        input_schema={"type": "object", "properties": {}},
        handler=switch_app,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="list_processes",
        description="List active computer processes with PID, Name, and Memory consumption",
        input_schema={
            "type": "object",
            "properties": {
                "filter_name": {"type": "string", "description": "Optional process name filter"},
                "limit": {"type": "integer", "default": 25}
            }
        },
        handler=list_processes,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="kill_process",
        description="Kill or terminate a running process by name (e.g. 'notepad.exe') or PID. REQUIRES confirmed=True (ask user first)",
        input_schema={
            "type": "object",
            "properties": {
                "name_or_pid": {"type": ["string", "integer"], "description": "Process name or PID"},
                "force": {"type": "boolean", "default": False},
                "confirmed": {"type": "boolean", "default": False, "description": "Set to True ONLY after user gives explicit confirmation"}
            },
            "required": ["name_or_pid", "confirmed"]
        },
        handler=kill_process,
        server_name="apps"
    )

