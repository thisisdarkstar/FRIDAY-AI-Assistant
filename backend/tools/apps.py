"""
FRIDAY Application & Window Management Tools
Launches desktop applications, manages window geometry & snapping (left, right, quads, maximize, minimize),
enumerates and kills running processes, and handles active app switching.
"""

import asyncio
import ctypes
import logging
import os
import re
import shutil
import subprocess
import time
import urllib.parse
from typing import Any, Dict, List, Optional
import pyautogui
import pyperclip
import psutil
try:
    import pygetwindow as gw
except ImportError:
    gw = None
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
    "steam": "steam:",
    "antigravity": shutil.which("antigravity") or shutil.which("agy") or "antigravity",
    "antigravity ide": shutil.which("antigravity") or shutil.which("agy") or "antigravity",
    "antigravityide": shutil.which("antigravity") or shutil.which("agy") or "antigravity",
}

# Modern Windows 11 packaged apps AppUserModeIDs (AUMID) for reliable interactive desktop launching
WINDOWS_PACKAGE_AUMIDS: Dict[str, str] = {
    "notepad": r"shell:appsFolder\Microsoft.WindowsNotepad_8wekyb3d8bbwe!App",
    "calculator": r"shell:appsFolder\Microsoft.WindowsCalculator_8wekyb3d8bbwe!App",
    "calc": r"shell:appsFolder\Microsoft.WindowsCalculator_8wekyb3d8bbwe!App",
    "paint": r"shell:appsFolder\Microsoft.Paint_8wekyb3d8bbwe!App",
    "terminal": r"shell:appsFolder\Microsoft.WindowsTerminal_8wekyb3d8bbwe!App",
}

# Process executable names associated with applications (including UWP / store apps)
APP_PROCESS_CANDIDATES: Dict[str, List[str]] = {
    "settings": ["systemsettings.exe", "systemsettings"],
    "windows settings": ["systemsettings.exe", "systemsettings"],
    "task manager": ["taskmgr.exe", "taskmgr"],
    "taskmgr": ["taskmgr.exe", "taskmgr"],
    "calculator": ["calculatorapp.exe", "calc.exe"],
    "calc": ["calc.exe", "calculatorapp.exe"],
    "paint": ["mspaint.exe", "paint.exe"],
    "terminal": ["windowsterminal.exe", "wt.exe"],
    "spotify": ["spotify.exe"],
    "whatsapp": ["whatsapp.exe"],
    "telegram": ["telegram.exe"],
    "discord": ["discord.exe"],
    "slack": ["slack.exe"],
    "teams": ["teams.exe", "msteams.exe"],
    "steam": ["steam.exe"],
    "obs": ["obs64.exe", "obs32.exe"],
    "notepad": ["notepad.exe"],
    "chrome": ["chrome.exe"],
    "edge": ["msedge.exe"],
    "msedge": ["msedge.exe"],
    "microsoft edge": ["msedge.exe"],
    "brave": ["brave.exe"],
    "firefox": ["firefox.exe"],
    "opera": ["opera.exe"],
    "vivaldi": ["vivaldi.exe"],
    "antigravity": ["antigravity.exe", "agy.exe"],
    "antigravity ide": ["antigravity.exe", "agy.exe"],
    "antigravityide": ["antigravity.exe", "agy.exe"],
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
    "spotify web": "https://open.spotify.com"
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

_DEFAULT_DESKTOP_HANDLE = None

def ensure_interactive_desktop() -> None:
    """Ensure the calling thread is attached to the interactive 'default' desktop on WinSta0 so window APIs work."""
    global _DEFAULT_DESKTOP_HANDLE
    try:
        if os.name == "nt":
            import ctypes
            u32 = ctypes.windll.user32
            if not _DEFAULT_DESKTOP_HANDLE:
                _DEFAULT_DESKTOP_HANDLE = u32.OpenDesktopW("default", 0, False, 0x01FF) # GENERIC_ALL
            if _DEFAULT_DESKTOP_HANDLE:
                u32.SetThreadDesktop(_DEFAULT_DESKTOP_HANDLE)
    except Exception as e:
        logger.debug(f"ensure_interactive_desktop notice: {e}")


def force_foreground_window(hwnd: int) -> bool:
    """Forcefully bring a window handle to the foreground, bypassing Windows focus locks."""
    if not hwnd or os.name != "nt":
        return False
    try:
        ensure_interactive_desktop()
        import win32gui, win32process, win32con, ctypes
        u32 = ctypes.windll.user32

        if win32gui.IsIconic(hwnd):
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        else:
            win32gui.ShowWindow(hwnd, win32con.SW_SHOW)

        fg_hwnd = win32gui.GetForegroundWindow()
        current_thread_id = ctypes.windll.kernel32.GetCurrentThreadId()
        fg_thread_id, _ = win32process.GetWindowThreadProcessId(fg_hwnd)
        target_thread_id, _ = win32process.GetWindowThreadProcessId(hwnd)

        if fg_thread_id != current_thread_id:
            u32.AttachThreadInput(current_thread_id, fg_thread_id, True)
        if target_thread_id != current_thread_id:
            u32.AttachThreadInput(current_thread_id, target_thread_id, True)

        u32.AllowSetForegroundWindow(-1)
        # Unlock Windows foreground focus via simulated Alt key tap
        u32.keybd_event(0x12, 0, 0, 0)
        u32.keybd_event(0x12, 0, 2, 0) # KEYEVENTF_KEYUP
        win32gui.SetForegroundWindow(hwnd)
        win32gui.BringWindowToTop(hwnd)

        if target_thread_id != current_thread_id:
            u32.AttachThreadInput(current_thread_id, target_thread_id, False)
        if fg_thread_id != current_thread_id:
            u32.AttachThreadInput(current_thread_id, fg_thread_id, False)
        return True
    except Exception as ex:
        logger.debug(f"force_foreground_window notice for hwnd {hwnd}: {ex}")
        try:
            import win32gui
            win32gui.SetForegroundWindow(hwnd)
            return True
        except Exception:
            return False


# Window Title Keywords associated with application names
APP_WINDOW_TITLE_KEYWORDS: Dict[str, List[str]] = {
    "notepad": ["notepad"],
    "calculator": ["calculator", "calc"],
    "calc": ["calculator", "calc"],
    "paint": ["paint", "mspaint"],
    "terminal": ["terminal", "powershell", "command prompt", "cmd.exe"],
    "cmd": ["command prompt", "cmd.exe"],
    "powershell": ["powershell", "terminal"],
    "settings": ["settings"],
    "task manager": ["task manager", "taskmgr"],
    "taskmgr": ["task manager", "taskmgr"],
    "spotify": ["spotify"],
    "whatsapp": ["whatsapp"],
    "telegram": ["telegram"],
    "discord": ["discord"],
    "slack": ["slack"],
    "teams": ["teams"],
    "code": ["visual studio code", "vscode"],
    "vscode": ["visual studio code", "vscode"],
    "word": ["word"],
    "excel": ["excel"],
    "powerpoint": ["powerpoint"],
    "obs": ["obs "],
    "steam": ["steam"],
    "explorer": ["file explorer"],
    "files": ["file explorer"],
    "chrome": ["google chrome", "chrome"],
    "edge": ["microsoft edge", "edge"],
    "msedge": ["microsoft edge", "edge"],
    "microsoft edge": ["microsoft edge", "edge"],
    "brave": ["brave"],
    "firefox": ["mozilla firefox", "firefox"],
    "opera": ["opera"],
    "vivaldi": ["vivaldi"],
    "antigravity": ["antigravity"],
    "antigravity ide": ["antigravity"],
    "antigravityide": ["antigravity"],
}


# --- Launch & Focus ---

def launch_via_windows_search(app_name: str, **kwargs) -> Dict[str, Any]:
    """
    Search and launch any Windows desktop or Microsoft Store app using the Windows Search shortcut (Win + S).
    Universally finds any installed app (e.g. Figma, Photoshop, Steam, CapCut, Blender, Sticky Notes).
    """
    try:
        pyautogui.FAILSAFE = False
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


def _open_notepad_new_tab() -> None:
    """Open a fresh blank tab (Ctrl+N) in Windows 11 Notepad so existing/restored tabs are never overwritten."""
    try:
        import pyautogui
        time.sleep(0.25)
        prev_fs = pyautogui.FAILSAFE
        pyautogui.FAILSAFE = False
        try:
            pyautogui.hotkey("ctrl", "n")
        finally:
            pyautogui.FAILSAFE = prev_fs
        time.sleep(0.25)
        logger.info("Opened a fresh tab in Notepad (Ctrl+N) to preserve existing tabs.")
    except Exception as tab_err:
        logger.debug(f"Notepad new tab note: {tab_err}")


def _open_url_in_browser(url: str, browser: Optional[str] = None) -> None:
    """Open a URL in a specific browser if requested, otherwise use the system default."""
    b_raw = (browser or "").strip().lower()
    b_clean = re.sub(r"\s+browser$", "", b_raw).strip()
    if b_clean:
        b_exe = APP_ALIASES.get(b_clean, b_clean)
        if not b_exe.endswith(".exe") and ":" not in b_exe:
            b_exe = f"{b_exe}.exe"
        try:
            subprocess.Popen(f'start "" "{b_exe}" "{url}"', shell=True)
            return
        except Exception as be:
            logger.warning(f"Failed launching '{url}' in '{b_exe}' ({be}); falling back to default browser.")
    os.startfile(url)


def launch_app(app_name_or_path: str = "", confirmed: bool = False, use_search_fallback: bool = True, **kwargs) -> Dict[str, Any]:
    """
    Intelligently launch an application or web app:
    - If application window is ALREADY OPEN, brings it to foreground (avoids duplicates).
    - Web apps / URLs: Opened directly in default web browser.
    - Native apps / URI schemes: Launched via system protocol or executable.
    - Unmapped / Store apps: Launched via Windows Search (Win + S) fallback.
    """
    try:
        raw_name = (app_name_or_path or kwargs.get("app_name") or kwargs.get("app") or kwargs.get("name") or kwargs.get("application") or "").strip()
        if not raw_name:
            return {"success": False, "error": "No application name or path provided to launch_app."}
        clean_name = raw_name.lower()

        # Critical Safety Gate: Block disguised shutdown/restart/format commands
        for bad_kw in DESTRUCTIVE_COMMAND_KEYWORDS:
            if bad_kw in clean_name:
                if not confirmed:
                    return {
                        "success": False,
                        "requires_confirmation": True,
                        "action": "destructive_command",
                        "message": f"CRITICAL ACTION: The command '{app_name_or_path}' attempts a critical system action. Explicit user confirmation is required."
                    }

        # Check if caller explicitly requested a new window or instance
        is_new_requested = (
            kwargs.get("new_window")
            or kwargs.get("new_instance")
            or "new " in clean_name
            or "another " in clean_name
        )

        # 0. App Idempotency Gate: If app window is ALREADY OPEN on desktop, focus it instead of spawning duplicates!
        if not is_new_requested and not clean_name.startswith("http://") and not clean_name.startswith("https://") and clean_name not in WEB_APP_URLS:
            ensure_interactive_desktop()
            title_keywords = APP_WINDOW_TITLE_KEYWORDS.get(clean_name, [clean_name])
            for kw in title_keywords:
                existing_win = _find_window(kw)
                if existing_win:
                    win_title = existing_win.title
                    logger.info(f"App '{clean_name}' is already running with window '{win_title}'. Bringing to foreground.")
                    focus_window(kw)
                    if kwargs.get("new_tab") and clean_name == "notepad":
                        _open_notepad_new_tab()
                    return {
                        "success": True,
                        "message": f"Switched to existing '{win_title}' window",
                        "target": clean_name,
                        "action": "focused",
                        "title": win_title
                    }

        # 1. Web App & URL Detection
        target_browser = (kwargs.get("browser") or "").strip()
        if clean_name.startswith("http://") or clean_name.startswith("https://"):
            _open_url_in_browser(raw_name, target_browser)
            return {"success": True, "message": f"Opened website: {raw_name}", "target": raw_name, "type": "web_url"}

        if clean_name in WEB_APP_URLS:
            url = WEB_APP_URLS[clean_name]
            _open_url_in_browser(url, target_browser)
            b_note = f" in {target_browser}" if target_browser else ""
            return {"success": True, "message": f"Opened '{raw_name}'{b_note} ({url})", "target": url, "type": "web_app"}

        # Check if query ends with common web domains
        if any(clean_name.endswith(ext) or f"{ext}/" in clean_name for ext in [".com", ".org", ".net", ".io", ".dev", ".ai", ".app", ".in"]):
            target_url = f"https://{raw_name}" if not raw_name.startswith("http") else raw_name
            _open_url_in_browser(target_url, target_browser)
            b_note = f" in {target_browser}" if target_browser else ""
            return {"success": True, "message": f"Opened web URL{b_note}: {target_url}", "target": target_url, "type": "web_url"}

        # 1b. Modern Windows 11 Packaged App (AUMID) Launching
        if clean_name in WINDOWS_PACKAGE_AUMIDS:
            aumid = WINDOWS_PACKAGE_AUMIDS[clean_name]
            logger.info(f"Launching Windows 11 packaged app '{clean_name}' via '{aumid}'")
            try:
                os.startfile(aumid)
                _wait_and_focus_window(clean_name)
                if kwargs.get("new_tab") and clean_name == "notepad":
                    _open_notepad_new_tab()
                return {"success": True, "message": f"Launched '{app_name_or_path}'", "target": aumid, "type": "native_app"}
            except Exception as aumid_err:
                logger.warning(f"AUMID launch failed for '{clean_name}': {aumid_err}, falling back to alias")

        # 2. Known Windows App Aliases & URI Schemes
        if clean_name in APP_ALIASES:
            target = APP_ALIASES[clean_name]
            logger.info(f"Launching alias '{clean_name}' -> '{target}'")
            try:
                os.startfile(target)
            except Exception as e:
                logger.warning(f"os.startfile failed for '{target}': {e}, using shell start")
                try:
                    subprocess.Popen(['powershell.exe', '-NoProfile', '-WindowStyle', 'Normal', '-Command', f'Start-Process "{target}"'])
                except Exception:
                    subprocess.Popen(target, shell=True)
            _wait_timeout = 3.2 if clean_name in ("whatsapp", "antigravity", "antigravity ide", "antigravityide", "teams", "discord") else 1.8
            _wait_and_focus_window(clean_name, timeout_seconds=_wait_timeout)
            if kwargs.get("new_tab") and clean_name == "notepad":
                _open_notepad_new_tab()
            return {"success": True, "message": f"Launched '{app_name_or_path}'", "target": target, "type": "native_app"}

        # 3. Direct executable path or system command
        if os.path.exists(raw_name) or raw_name.endswith(".exe") or raw_name.endswith(".bat") or raw_name.endswith(".cmd"):
            try:
                os.startfile(raw_name)
            except Exception as e:
                logger.warning(f"os.startfile failed for '{raw_name}': {e}, using shell start")
                subprocess.Popen(f'start "" "{raw_name}"', shell=True)
            _wait_and_focus_window(clean_name)
            return {"success": True, "message": f"Launched executable '{raw_name}'", "target": raw_name, "type": "executable"}

        # 4. Universal Windows Start Search (Win + S) fallback for unmapped apps
        if use_search_fallback:
            logger.info(f"No direct alias for '{raw_name}', using Windows Start Search")
            return launch_via_windows_search(raw_name)

        return {"success": False, "error": f"Could not determine how to launch '{raw_name}'"}
    except Exception as e:
        logger.warning(f"Direct launch failed for '{app_name_or_path}', falling back to Windows Search: {e}")
        if use_search_fallback:
            return launch_via_windows_search(app_name_or_path)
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
    Search the web directly inside the default desktop web browser.
    Supported engines: 'google', 'youtube', 'github', 'stackoverflow', 'reddit', 'twitter', 'wikipedia', 'amazon', 'duckduckgo'.
    """
    try:
        import urllib.parse
        clean_q = str(query).strip()
        if not clean_q:
            return {"success": False, "error": "Search query cannot be empty"}

        eng = str(engine or kwargs.get("search_engine", "google")).strip().lower()
        template = SEARCH_ENGINE_URLS.get(eng, SEARCH_ENGINE_URLS["google"])
        encoded = urllib.parse.quote_plus(clean_q)
        target_url = template.format(query=encoded)

        # Coordinate with interactive browser agent if currently active
        navigated_interactive = False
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
            os.startfile(target_url)

        return {
            "success": True,
            "message": f"Opened {eng.capitalize()} search for '{clean_q}' in browser",
            "url": target_url,
            "engine": eng,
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
    - 'refresh' / 'reload': Refresh page (F5)
    - 'reopen': Reopen recently closed tab (Ctrl + Shift + T)
    - 'address_bar': Focus address bar (Alt + D)
    """
    try:
        act = str(action).strip().lower()

        if act not in ("close", "close_tab"):
            # Ensure a browser window is focused before sending browser keyboard shortcuts
            ensure_interactive_desktop()
            _browser_kws = ("brave", "chrome", "edge", "firefox", "opera", "vivaldi")
            _active_title = ""
            try:
                if gw and gw.getActiveWindow():
                    _active_title = (gw.getActiveWindow().title or "").lower()
            except Exception:
                pass
            if not any(bk in _active_title for bk in _browser_kws):
                focused_browser = False
                for bk in _browser_kws:
                    if _find_window(bk) is not None and focus_window(bk).get("success"):
                        time.sleep(0.25)
                        focused_browser = True
                        break
                if not focused_browser:
                    return {"success": False, "error": "No open browser window found to perform tab action."}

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
            return {"success": False, "error": f"Unknown tab action: '{action}'. Supported: new, close, next, prev, refresh, reopen, address_bar"}
    except Exception as e:
        logger.error(f"Error performing browser tab action: {e}")
        return {"success": False, "error": str(e)}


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
        ensure_interactive_desktop()
        windows = []
        raw_windows = []
        try:
            import pygetwindow as gw
            raw_windows = gw.getAllWindows()
        except Exception as gw_err:
            logger.debug(f"pygetwindow.getAllWindows failed ({gw_err}); using win32gui fallback")

        if not raw_windows:
            try:
                import win32gui
                def _enum_cb(hwnd, extra):
                    if win32gui.IsWindowVisible(hwnd):
                        title = win32gui.GetWindowText(hwnd)
                        if title and len(title.strip()) > 0:
                            extra.append(_PyGetWindowAdapter(hwnd))
                    return True
                win32gui.EnumWindows(_enum_cb, raw_windows)
            except Exception as e:
                logger.debug(f"win32gui.EnumWindows fallback failed: {e}")

        for w in raw_windows:
            try:
                title = getattr(w, "title", None)
                if not title:
                    continue
                if not getattr(w, "visible", True):
                    continue
                width = getattr(w, "width", 100)
                height = getattr(w, "height", 100)
                if width <= 50 or height <= 50:
                    continue
                windows.append({
                    "title": title,
                    "x": getattr(w, "left", 0),
                    "y": getattr(w, "top", 0),
                    "width": width,
                    "height": height,
                    "is_active": getattr(w, "isActive", False),
                    "is_minimized": getattr(w, "isMinimized", False),
                    "is_maximized": getattr(w, "isMaximized", False)
                })
            except Exception:
                continue

        return {"success": True, "count": len(windows), "windows": windows}
    except Exception as e:
        logger.error(f"Error listing windows: {e}")
        return {"success": False, "error": str(e), "windows": []}


_LAST_MINIMIZED_HWND: Optional[int] = None


class _PyGetWindowAdapter:
    """Lightweight adapter wrapping a Win32 HWND with the pygetwindow interface."""
    def __init__(self, hwnd: int):
        import win32gui
        self._hWnd = hwnd
        self.title = win32gui.GetWindowText(hwnd) or ""

    @property
    def left(self) -> int:
        import win32gui
        rect = win32gui.GetWindowRect(self._hWnd)
        return rect[0]

    @property
    def top(self) -> int:
        import win32gui
        rect = win32gui.GetWindowRect(self._hWnd)
        return rect[1]

    @property
    def right(self) -> int:
        import win32gui
        rect = win32gui.GetWindowRect(self._hWnd)
        return rect[2]

    @property
    def bottom(self) -> int:
        import win32gui
        rect = win32gui.GetWindowRect(self._hWnd)
        return rect[3]

    @property
    def width(self) -> int:
        import win32gui
        rect = win32gui.GetWindowRect(self._hWnd)
        return max(0, rect[2] - rect[0])

    @property
    def height(self) -> int:
        import win32gui
        rect = win32gui.GetWindowRect(self._hWnd)
        return max(0, rect[3] - rect[1])

    @property
    def isActive(self) -> bool:
        import win32gui
        return bool(win32gui.GetForegroundWindow() == self._hWnd)

    @property
    def isMinimized(self) -> bool:
        import win32gui
        return bool(win32gui.IsIconic(self._hWnd))

    @property
    def isMaximized(self) -> bool:
        import win32gui, win32con
        placement = win32gui.GetWindowPlacement(self._hWnd)
        return bool(placement[1] == win32con.SW_SHOWMAXIMIZED)

    @property
    def visible(self) -> bool:
        import win32gui
        return bool(win32gui.IsWindowVisible(self._hWnd))

    def restore(self):
        import win32gui, win32con
        win32gui.ShowWindow(self._hWnd, win32con.SW_RESTORE)
        force_foreground_window(self._hWnd)

    def maximize(self):
        import win32gui, win32con
        win32gui.ShowWindow(self._hWnd, win32con.SW_MAXIMIZE)
        force_foreground_window(self._hWnd)

    def minimize(self):
        import win32gui, win32con
        win32gui.ShowWindow(self._hWnd, win32con.SW_MINIMIZE)

    def activate(self):
        force_foreground_window(self._hWnd)

    def close(self):
        import win32gui, win32con
        win32gui.PostMessage(self._hWnd, win32con.WM_CLOSE, 0, 0)

    def moveTo(self, x: int, y: int):
        import win32gui
        win32gui.MoveWindow(self._hWnd, x, y, self.width, self.height, True)

    def resizeTo(self, w: int, h: int):
        import win32gui
        win32gui.MoveWindow(self._hWnd, self.left, self.top, w, h, True)

    def __repr__(self):
        return f"<Win32WindowAdapter hwnd={self._hWnd} title={self.title!r}>"


def _wait_and_focus_window(clean_name: str, timeout_seconds: float = 1.8) -> bool:
    """Poll for a newly spawned application window and bring it forcefully to foreground."""
    import time
    t0 = time.time()
    title_keywords = APP_WINDOW_TITLE_KEYWORDS.get(clean_name, [clean_name])
    while time.time() - t0 < timeout_seconds:
        for kw in title_keywords:
            win = _find_window(kw)
            if win:
                hwnd = getattr(win, "_hWnd", None)
                if hwnd:
                    force_foreground_window(hwnd)
                try:
                    win.activate()
                except Exception:
                    pass
                return True
        time.sleep(0.08)
    return False


def _find_window(title_keyword: str):
    """Helper to find top matching window object on interactive desktop (pygetwindow + Win32 fallback)."""
    try:
        ensure_interactive_desktop()
        clean_kw = (title_keyword or "").lower().strip()

        # Special handling for 'active' / 'current' / 'this' / 'it' / empty
        if clean_kw in ("active", "current", "this", "it", "", "none"):
            try:
                import pygetwindow as gw
                act = gw.getActiveWindow()
                if act and act.title and not any(ign in (act.title or "").lower() for ign in ("program manager", "taskbar", "hud")):
                    return act
            except Exception:
                pass

            if os.name == "nt":
                import win32gui
                hwnd = win32gui.GetForegroundWindow()
                if hwnd and win32gui.IsWindow(hwnd) and win32gui.IsWindowVisible(hwnd):
                    t = (win32gui.GetWindowText(hwnd) or "").strip()
                    if t and not any(ign in t.lower() for ign in ("program manager", "taskbar", "hud")):
                        return _PyGetWindowAdapter(hwnd)

                # Fallback: top application window in Z-order
                candidates = []
                def enum_active_cb(h, _):
                    if win32gui.IsWindow(h):
                        t = (win32gui.GetWindowText(h) or "").strip()
                        if t and not any(ign in t.lower() for ign in ("program manager", "taskbar", "system tray", "status bar", "menu", "context")):
                            if win32gui.IsWindowVisible(h) or win32gui.IsIconic(h):
                                candidates.append(h)
                    return True
                win32gui.EnumWindows(enum_active_cb, None)
                if candidates:
                    return _PyGetWindowAdapter(candidates[0])
            return None

        # 1. First attempt via pygetwindow
        try:
            import pygetwindow as gw
            matching = [w for w in gw.getAllWindows() if clean_kw in (w.title or "").lower() and (w.visible or w.isMinimized)]
            if matching:
                return matching[0]
        except Exception:
            pass

        # 2. Robust Win32 API fallback (immune to pygetwindow 64-bit enum issues)
        if os.name == "nt":
            import win32gui, win32process
            found_hwnds = []

            def enum_cb(h, _):
                t = (win32gui.GetWindowText(h) or "").strip()
                if not t:
                    return True
                if not (win32gui.IsWindowVisible(h) or win32gui.IsIconic(h)):
                    return True
                if any(ign in t.lower() for ign in ("gdi+ window", "program manager", "default ime", "msctfime ui")):
                    return True
                t_lower = t.lower()
                if clean_kw in t_lower:
                    found_hwnds.append(h)
                    return False  # Stop early on first exact title match
                return True

            try:
                win32gui.EnumWindows(enum_cb, None)
            except Exception:
                pass
            if found_hwnds:
                return _PyGetWindowAdapter(found_hwnds[0])

            # Process-name fallback (e.g. Windows Terminal whose tab title is a directory path)
            proc_candidates = APP_PROCESS_CANDIDATES.get(clean_kw)
            if proc_candidates:
                import win32process
                cand_set = {c.lower() for c in proc_candidates}
                proc_hwnds = []

                def proc_cb(h, _):
                    if not (win32gui.IsWindowVisible(h) or win32gui.IsIconic(h)):
                        return True
                    t = (win32gui.GetWindowText(h) or "").strip()
                    if not t:
                        return True
                    try:
                        _, pid = win32process.GetWindowThreadProcessId(h)
                        pname = psutil.Process(pid).name().lower()
                        if pname in cand_set:
                            proc_hwnds.append(h)
                            return False
                    except Exception:
                        pass
                    return True

                try:
                    win32gui.EnumWindows(proc_cb, None)
                except Exception:
                    pass
                if proc_hwnds:
                    return _PyGetWindowAdapter(proc_hwnds[0])

        return None
    except Exception:
        return None


def _find_all_windows(title_keyword: str) -> List[Any]:
    """Helper to find all matching window objects on interactive desktop."""
    try:
        ensure_interactive_desktop()
        clean_kw = title_keyword.lower().strip()
        results = []

        try:
            import pygetwindow as gw
            results = [w for w in gw.getAllWindows() if clean_kw in (w.title or "").lower() and (w.visible or w.isMinimized)]
            if results:
                return results
        except Exception:
            pass

        if os.name == "nt":
            import win32gui
            hwnds = []

            def enum_cb(h, _):
                t = (win32gui.GetWindowText(h) or "").strip()
                if not t:
                    return True
                if not (win32gui.IsWindowVisible(h) or win32gui.IsIconic(h)):
                    return True
                if any(ign in t.lower() for ign in ("gdi+ window", "program manager", "default ime", "msctfime ui")):
                    return True
                if clean_kw in t.lower():
                    hwnds.append(h)
                return True

            try:
                win32gui.EnumWindows(enum_cb, None)
            except Exception:
                pass
            return [_PyGetWindowAdapter(h) for h in hwnds]

        return []
    except Exception:
        return []


def focus_window(title_keyword: str = "", **kwargs) -> Dict[str, Any]:
    """Find and bring an open window to the foreground by title keyword."""
    try:
        ensure_interactive_desktop()
        kw = title_keyword if title_keyword else kwargs.get("name") or kwargs.get("app_name") or kwargs.get("app") or kwargs.get("title") or "active"
        target = _find_window(str(kw))
        if not target and _LAST_MINIMIZED_HWND and os.name == "nt":
            import win32gui
            if win32gui.IsWindow(_LAST_MINIMIZED_HWND):
                target = _PyGetWindowAdapter(_LAST_MINIMIZED_HWND)
        if not target:
            return {"success": False, "error": f"No open window found matching '{kw}'"}

        target_hwnd = getattr(target, "_hWnd", None)
        if target.isMinimized:
            target.restore()
        try:
            target.activate()
        except Exception:
            if target_hwnd:
                force_foreground_window(target_hwnd)

        if target_hwnd:
            force_foreground_window(target_hwnd)

        return {"success": True, "message": f"Focused window: '{target.title}'", "title": target.title}
    except Exception as e:
        return {"success": False, "error": str(e)}


def _get_hwnd_process_name(hwnd: Any) -> str:
    """Return lowercase executable name owning the given Win32 window handle, or empty string."""
    if not hwnd or os.name != "nt":
        return ""
    try:
        import win32process
        _, pid = win32process.GetWindowThreadProcessId(int(hwnd))
        if pid > 0:
            return (psutil.Process(pid).name() or "").lower()
    except Exception:
        pass
    return ""


def close_app(app_name: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """Close a named desktop application or browser immediately when explicitly asked."""
    target = app_name if app_name is not None else kwargs.pop("name", kwargs.pop("app", kwargs.pop("title_keyword", None)))
    return close_window(title_keyword=target, allow_browser_close=True, **kwargs)


def close_window(title_keyword: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """
    Gracefully close a window matching title keyword, app name, File Explorer, or the active window.
    Accepts title_keyword, app_name, name, or closes the active window if omitted/active.
    Routes web services/URLs to close_browser_tab.
    """
    try:
        ensure_interactive_desktop()
        allow_browser_close = bool(kwargs.pop("allow_browser_close", False))
        kw = title_keyword if title_keyword is not None else kwargs.get("app_name", kwargs.get("name", kwargs.get("title", "active")))
        clean_kw = str(kw).strip().lower() if kw else "active"

        # 0a. DETERMINISTIC BROWSER-EXECUTABLE PROTECTION for unconfirmed generic close_window calls.
        # Explicit close_app calls or confirmed=True are permitted to close the requested browser immediately.
        _browser_exes = {"chrome", "chrome.exe", "msedge", "msedge.exe", "edge", "microsoft edge", "brave", "brave.exe",
                         "firefox", "firefox.exe", "opera", "opera.exe", "vivaldi", "vivaldi.exe"}
        _named_app = str(kwargs.get("app_name") or kwargs.get("name") or "").strip().lower()
        _is_confirmed = bool(kwargs.get("confirmed", False))
        _can_close_browser = allow_browser_close or _is_confirmed
        if not _can_close_browser and (_named_app in _browser_exes or (title_keyword is None and clean_kw in _browser_exes)):
            logger.warning(f"[close_window] Refused to terminate browser process '{clean_kw}'.")
            return {
                "success": False,
                "error": f"Refused to terminate browser process '{clean_kw}'. Use close_browser_tab to close specific tabs."
            }

        # 0b. If keyword is a web service, website domain, or URL, route to close_browser_tab
        if is_web_service_or_url(clean_kw):
            logger.info(f"[close_window] Target '{clean_kw}' is a web service/URL. Routing to close_browser_tab.")
            return close_browser_tab(title_or_url=clean_kw)

        # 1. If keyword is 'active', 'current', 'this', 'it', or empty, close active foreground window via Alt+F4
        if clean_kw in ("active", "current", "this", "it", "", "none"):
            # Test safety: Never press Alt+F4 during pytest runs!
            if os.environ.get("PYTEST_CURRENT_TEST"):
                logger.info("[close_window] In test environment (PYTEST_CURRENT_TEST); skipping real Alt+F4.")
                return {"success": True, "message": "Simulated close active window in test mode."}

            try:
                if gw:
                    active_w = gw.getActiveWindow()
                    if active_w:
                        a_title = (active_w.title or "").lower()
                        is_hud = any(hud_kw in a_title for hud_kw in ("friday hud", "friday assistant", "friday desktop", "127.0.0.1:8080", "localhost:8080", "127.0.0.1:8000", "localhost:8000")) or a_title.strip() == "friday"
                        is_ide = any(ide_kw in a_title for ide_kw in ("antigravity", "visual studio", "vscode", "pycharm", "cursor", "sublime", "notepad++"))
                        if is_hud or is_ide:
                            target_type = "FRIDAY Assistant interface" if is_hud else "code editor / development window"
                            logger.warning(f"[close_window] Refused to close active window because it is {target_type}: '{active_w.title}'")
                            return {
                                "success": False,
                                "error": f"Active window '{active_w.title}' is a protected {target_type}. Refused to close via Alt+F4."
                            }
            except Exception:
                pass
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

        # 3. Search via pygetwindow matching title and close all instances gracefully
        keywords_to_check = APP_WINDOW_TITLE_KEYWORDS.get(clean_kw, [clean_kw])
        target_browser_procs = {
            c.lower() for c in APP_PROCESS_CANDIDATES.get(clean_kw, [])
        } if clean_kw in ("chrome", "chrome.exe", "msedge", "msedge.exe", "edge", "microsoft edge", "brave", "brave.exe", "firefox", "firefox.exe", "opera", "opera.exe", "vivaldi", "vivaldi.exe") else set()
        closed_windows = []
        seen_hwnds = set()
        for kw_check in keywords_to_check:
            matching_wins = _find_all_windows(kw_check)
            for target in matching_wins:
                target_hwnd = getattr(target, "_hWnd", None)
                if target_hwnd and target_hwnd in seen_hwnds:
                    continue
                if target_hwnd:
                    seen_hwnds.add(target_hwnd)
                title = target.title
                t_low = (title or "").lower()
                is_browser_win = any(b in t_low for b in ("chrome", "edge", "brave", "firefox", "opera", "vivaldi", "browser"))
                if is_browser_win and clean_kw not in ("chrome", "edge", "msedge", "microsoft edge", "brave", "firefox", "opera", "vivaldi", "browser"):
                    logger.info(f"[close_window] Window '{title}' is a browser and matches '{clean_kw}'. Routing to close_browser_tab.")
                    return close_browser_tab(title_or_url=clean_kw)
                if target_browser_procs and target_hwnd:
                    owner_proc = _get_hwnd_process_name(target_hwnd)
                    if owner_proc and owner_proc not in target_browser_procs:
                        continue
                try:
                    target.close()
                    closed_windows.append(title)
                except Exception as e:
                    if target_hwnd:
                        try:
                            import win32gui, win32con
                            win32gui.PostMessage(target_hwnd, win32con.WM_CLOSE, 0, 0)
                            closed_windows.append(title)
                        except Exception:
                            pass

        if closed_windows:
            time.sleep(0.35)
            return {"success": True, "message": f"Closed {len(closed_windows)} window(s) matching '{clean_kw}'."}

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

        # Protect web browsers from wholesale termination unless explicitly requested via close_app or confirmed
        if not _can_close_browser and any(b in clean_exe for b in ("chrome", "msedge", "brave", "firefox", "opera", "vivaldi")):
            logger.warning(f"[close_window] Refused to terminate browser process '{clean_exe}'.")
            return {
                "success": False,
                "error": f"Refused to terminate browser process '{clean_exe}'. Use close_browser_tab to close specific tabs."
            }

        if not any(bad in clean_exe for bad in ("system", "svchost", "csrss", "winlogon", "lsass", "smss")):
            candidate_names = set(APP_PROCESS_CANDIDATES.get(clean_kw, []))
            if not clean_exe.endswith(":"):
                candidate_names.add(clean_exe)
                candidate_names.add(f"{clean_exe}.exe")

            matched_procs = []
            for p in psutil.process_iter(['pid', 'name']):
                try:
                    pname = p.info['name'].lower()
                    if pname in ("explorer.exe", "svchost.exe", "system"):
                        continue
                    # Never accidentally close unrelated browsers via loose substring match
                    if any(b in pname for b in ("chrome", "msedge", "brave", "firefox", "opera", "vivaldi")):
                        if not _can_close_browser or pname not in candidate_names:
                            continue
                    if any(c in pname for c in candidate_names) or (len(clean_kw) >= 4 and clean_kw in pname):
                        matched_procs.append(p)
                except Exception:
                    pass

            if matched_procs:
                closed_names = []
                for p in matched_procs:
                    try:
                        pname = p.name()
                        p.terminate()
                        try:
                            p.wait(timeout=0.6)
                        except Exception:
                            pass
                        if p.is_running():
                            import subprocess
                            subprocess.run(["taskkill", "/F", "/PID", str(p.pid)], capture_output=True, text=True)
                            try:
                                p.wait(timeout=0.4)
                            except Exception:
                                pass
                        if not p.is_running():
                            closed_names.append(pname)
                        else:
                            logger.warning(f"[close_window] Process {pname} (PID {p.pid}) is still running despite termination attempts.")
                    except Exception as ex:
                        logger.debug(f"[close_window] Error terminating PID {p.pid}: {ex}")

                if closed_names:
                    return {"success": True, "message": f"Closed application: {', '.join(set(closed_names))}"}
                else:
                    return {
                        "success": False,
                        "error": f"Found process for '{clean_kw}' but could not terminate it (administrative privileges required or access was denied)."
                    }

        # 6. Fallback: ONLY close active window if keyword was explicitly generic ('active', 'current', 'this', 'it')
        if clean_kw in ("active", "current", "this", "it", "none"):
            try:
                if gw:
                    active_w = gw.getActiveWindow()
                    if active_w:
                        a_title = (active_w.title or "").lower()
                        if any(hud_kw in a_title for hud_kw in ("friday", "127.0.0.1:8080", "localhost:8080", "127.0.0.1:8000", "localhost:8000")):
                            logger.warning(f"[close_window] Refused to close active window fallback because it is FRIDAY HUD: '{active_w.title}'")
                            return {
                                "success": False,
                                "error": f"Active window '{active_w.title}' is the FRIDAY Assistant interface. Refused to close assistant window."
                            }
            except Exception:
                pass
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

def _is_protected_hud_window(title: str) -> bool:
    t = (title or "").strip().lower()
    return t == "friday" or any(
        k in t for k in ("friday desktop hud", "friday ai assistant", "friday assistant", "friday hud")
    )


def maximize_window(title_keyword: str = "", **kwargs) -> Dict[str, Any]:
    """Maximize a window matching title keyword, or active/recently minimized window."""
    global _LAST_MINIMIZED_HWND
    try:
        ensure_interactive_desktop()
        kw = title_keyword if title_keyword else kwargs.get("name") or kwargs.get("app_name") or kwargs.get("app") or kwargs.get("title") or "active"
        clean_kw = str(kw).lower().strip()
        target = None

        # If user says "maximize" / "maximize window" without a specific app, and a window was recently minimized
        if clean_kw in ("active", "current", "this", "it", "", "none"):
            if _LAST_MINIMIZED_HWND and os.name == "nt":
                import win32gui
                if win32gui.IsWindow(_LAST_MINIMIZED_HWND) and win32gui.IsIconic(_LAST_MINIMIZED_HWND):
                    target = _PyGetWindowAdapter(_LAST_MINIMIZED_HWND)
                    _LAST_MINIMIZED_HWND = None

        if not target:
            target = _find_window(str(kw))

        if not target and _LAST_MINIMIZED_HWND and os.name == "nt":
            import win32gui
            if win32gui.IsWindow(_LAST_MINIMIZED_HWND) and win32gui.IsIconic(_LAST_MINIMIZED_HWND):
                target = _PyGetWindowAdapter(_LAST_MINIMIZED_HWND)
                _LAST_MINIMIZED_HWND = None

        if not target:
            return {"success": False, "error": f"Window '{kw}' not found"}

        if _is_protected_hud_window(getattr(target, "title", "")):
            return {"success": False, "error": "Refused to maximize FRIDAY HUD window."}

        if target.isMinimized:
            target.restore()
        target.maximize()
        return {"success": True, "message": f"Maximized window '{target.title}'"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def minimize_window(title_keyword: str = "", **kwargs) -> Dict[str, Any]:
    """Minimize a window matching title keyword."""
    global _LAST_MINIMIZED_HWND
    try:
        ensure_interactive_desktop()
        kw = title_keyword if title_keyword else kwargs.get("name") or kwargs.get("app_name") or kwargs.get("app") or kwargs.get("title") or "active"
        target = _find_window(str(kw))
        if not target:
            return {"success": False, "error": f"Window '{kw}' not found"}
        target.minimize()
        _LAST_MINIMIZED_HWND = getattr(target, "_hWnd", None)
        return {"success": True, "message": f"Minimized window '{target.title}'"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def restore_window(title_keyword: str = "", **kwargs) -> Dict[str, Any]:
    """Restore a minimized or maximized window matching title keyword."""
    global _LAST_MINIMIZED_HWND
    try:
        ensure_interactive_desktop()
        kw = title_keyword if title_keyword else kwargs.get("name") or kwargs.get("app_name") or kwargs.get("app") or kwargs.get("title") or "active"
        clean_kw = str(kw).lower().strip()
        target = None

        if clean_kw in ("active", "current", "this", "it", "", "none"):
            if _LAST_MINIMIZED_HWND and os.name == "nt":
                import win32gui
                if win32gui.IsWindow(_LAST_MINIMIZED_HWND) and win32gui.IsIconic(_LAST_MINIMIZED_HWND):
                    target = _PyGetWindowAdapter(_LAST_MINIMIZED_HWND)
                    _LAST_MINIMIZED_HWND = None

        if not target:
            target = _find_window(str(kw))

        if not target and _LAST_MINIMIZED_HWND and os.name == "nt":
            import win32gui
            if win32gui.IsWindow(_LAST_MINIMIZED_HWND) and win32gui.IsIconic(_LAST_MINIMIZED_HWND):
                target = _PyGetWindowAdapter(_LAST_MINIMIZED_HWND)
                _LAST_MINIMIZED_HWND = None

        if not target:
            return {"success": False, "error": f"Window '{kw}' not found"}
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
        if _is_protected_hud_window(getattr(target, "title", "")):
            return {"success": False, "error": "Refused to resize FRIDAY HUD window."}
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
        if _is_protected_hud_window(getattr(target, "title", "")):
            return {"success": False, "error": "Refused to move FRIDAY HUD window."}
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
            if not target and " " in kw:
                _parts = kw.split()
                _snap_stopwords = {
                    "window", "browser", "app", "the", "this", "that", "you", "your", "are", "was",
                    "were", "for", "and", "not", "but", "she", "his", "her", "our", "all", "can",
                    "could", "would", "should", "had", "has", "have", "did", "does", "see", "ask",
                    "asked", "said", "what", "when", "where", "who", "why", "how", "with", "from",
                    "they", "them", "some", "more", "screen", "monitor", "display", "move", "take",
                    "put", "send", "shift", "bring", "drag", "snap", "please", "first", "second",
                    "third", "fourth", "primary", "other", "next",
                }
                _short_app_allow = {"obs", "vlc", "cmd", "ide", "git", "pdf"}
                if len(_parts) <= 4:
                    for part in _parts:
                        p_low = part.lower().strip(".,!?")
                        if p_low in _snap_stopwords:
                            continue
                        if len(p_low) >= 4 or p_low in _short_app_allow:
                            target = _find_window(p_low)
                            if target:
                                break
            if not target:
                return {"success": False, "error": f"No open window found matching '{kw}'"}

        if not target:
            target = gw.getActiveWindow()
            if target and "friday" in (getattr(target, "title", "") or "").lower():
                target = None

        if not target:
            return {"success": False, "error": "No active or matching window found"}
        if _is_protected_hud_window(getattr(target, "title", "")):
            return {"success": False, "error": "Refused to snap or maximize FRIDAY HUD window."}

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

        hwnd = getattr(target, "_hWnd", None)
        if os.name == "nt" and hwnd:
            import win32gui
            import win32con
            show_cmd = win32gui.GetWindowPlacement(hwnd)[1]
            if show_cmd == win32con.SW_SHOWMAXIMIZED or win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                time.sleep(0.05)

            if pos in ("fullscreen", "maximize", "maximized"):
                win32gui.SetWindowPos(
                    hwnd, 0, mx + 50, my + 50, min(mw - 100, 900), min(mh - 100, 700),
                    win32con.SWP_NOZORDER | win32con.SWP_NOACTIVATE | win32con.SWP_ASYNCWINDOWPOS
                )
                time.sleep(0.04)
                win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
                force_foreground_window(hwnd)
                return {
                    "success": True,
                    "message": f"Moved and maximized '{target.title}' on monitor {target_mon['id'] + 1} ({target_mon['name']})",
                    "position": "fullscreen",
                    "monitor": target_mon["name"]
                }
        else:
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

        hwnd = getattr(target, "_hWnd", None)
        if hwnd:
            import win32gui
            win32gui.MoveWindow(hwnd, nx, ny, nw, nh, True)
            force_foreground_window(hwnd)
        else:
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

            if w.title in ("Program Manager", "Settings", "Windows Input Experience", "FRIDAY AI Assistant"):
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
                    if w != active and not w.isMinimized and "FRIDAY AI Assistant" not in (w.title or ""):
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


def delete_workspace_profile(profile_name: str) -> Dict[str, Any]:
    """Delete a saved custom workspace layout profile from SQLite memory store."""
    clean_name = str(profile_name or "").strip()
    if not clean_name:
        return {"success": False, "error": "Profile name cannot be empty."}
    deleted = memory_store.delete_workspace_profile(clean_name)
    if deleted:
        return {"success": True, "message": f"Deleted workspace profile '{clean_name}'."}
    return {"success": False, "error": f"Workspace profile '{clean_name}' not found."}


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
        description="Primary method to launch a desktop application or open a browser URL by common alias (notepad, calc, chrome, vscode, spotify, youtube) or direct executable path. Prefer this for opening any standard application or website.",
        input_schema={
            "type": "object",
            "properties": {
                "app_name": {"type": "string", "description": "Application name or alias (notepad, calc, chrome, vscode, whatsapp) or path"},
                "app_name_or_path": {"type": "string", "description": "Application name or executable path"}
            }
        },
        handler=launch_app,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="launch_via_windows_search",
        description="Secondary/fallback method: Search and launch an installed Windows Store app or unlisted executable via Windows Start Search (Win + S). Use ONLY when launch_app fails or for Windows Store (UWP) apps without a known executable path.",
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
        description="Perform browser tab actions: 'new' (Ctrl+T with optional url), 'close' (Ctrl+W), 'next' (Ctrl+Tab), 'prev' (Ctrl+Shift+Tab), 'refresh' (F5), 'reopen' (Ctrl+Shift+T), 'address_bar' (Alt+D)",
        input_schema={
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["new", "close", "next", "prev", "refresh", "reopen", "address_bar"],
                    "default": "new",
                    "description": "Browser tab action to perform"
                },
                "url": {"type": "string", "description": "Optional URL to navigate to if action is 'new'"}
            },
            "required": ["action"]
        },
        handler=browser_tab_action,
        server_name="apps"
    )
    bridge.register_manual_tool(
        name="open_file_with_app",
        description="Open a specific existing file on disk using a chosen application program (e.g. open a document with Word, or code with VS Code). Requires an existing file_path; do NOT use this to just launch an application alone.",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to the existing file on disk"},
                "app_name_or_path": {"type": "string", "description": "Application name or executable path to open file with"}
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
        description="Close or quit an application, browser, or File Explorer window by name (e.g. 'chrome', 'notepad', 'file explorer', 'whatsapp').",
        input_schema={
            "type": "object",
            "properties": {
                "app_name": {"type": "string", "description": "Application or window name to close"}
            }
        },
        handler=close_app,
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
        name="delete_workspace_profile",
        description="Delete a saved custom workspace layout profile by name",
        input_schema={
            "type": "object",
            "properties": {"profile_name": {"type": "string", "description": "Name of the saved profile to delete"}},
            "required": ["profile_name"]
        },
        handler=delete_workspace_profile,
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

