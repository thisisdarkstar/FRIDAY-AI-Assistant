"""
App Management Tools - Open, Close, Discover apps across all drives
Uses AppLauncher for better app discovery and website fallback
"""

import os
import shutil
import subprocess
import logging
import platform
import webbrowser
import json
from typing import Dict, Any, List, Optional
from pathlib import Path
from dataclasses import dataclass

logger = logging.getLogger(__name__)

IS_WINDOWS = platform.system() == "Windows"
IS_MAC = platform.system() == "Darwin"
IS_LINUX = platform.system() == "Linux"

WEBSITE_MAP = {
    "facebook": "https://facebook.com",
    "fb": "https://facebook.com",
    "instagram": "https://instagram.com",
    "insta": "https://instagram.com",
    "twitter": "https://twitter.com",
    "reddit": "https://reddit.com",
    "youtube": "https://youtube.com",
    "yt": "https://youtube.com",
    "gmail": "https://gmail.com",
    "google": "https://google.com",
    "github": "https://github.com",
    "discord": "https://discord.com",
    "linkedin": "https://linkedin.com",
    "spotify": "https://open.spotify.com",
    "netflix": "https://netflix.com",
    "amazon": "https://amazon.com",
    "tiktok": "https://tiktok.com",
    "browser": "https://google.com",
    "email": "https://gmail.com",
    "emails": "https://gmail.com",
    "my emails": "https://gmail.com",
    "my email": "https://gmail.com",
}


@dataclass
class AppPaths:
    """Container for application path information."""
    start_menu: List[Path]
    program_files: List[Path]
    system_paths: List[str]


class AppLauncher:
    """Handles finding and launching applications on Windows."""
    
    # Common app name aliases (user input -> actual executable name)
    APP_ALIASES = {
        # VS Code
        "visual studio code": "code",
        "vscode": "code",
        "vs code": "code",
        "visualstudio": "code",
        "code": "code",
        
        # Notepad
        "notepad": "notepad",
        "notepad++": "notepad++",
        "notepad plus plus": "notepad++",
        "note pad": "notepad",
        "note bad": "notepad",
        "not pad": "notepad",
        "note": "notepad",
        
        # Calculator
        "calculator": "Calculator",
        "calc": "Calculator",
        
        # File Explorer
        "explorer": "explorer",
        "file explorer": "explorer",
        "windows explorer": "explorer",
        "files": "explorer",
        "my files": "explorer",
        
        # Browser
        "chrome": "chrome",
        "google chrome": "chrome",
        "edge": "msedge",
        "microsoft edge": "msedge",
        "browser": "msedge",
        
        # Firefox
        "firefox": "firefox",
        "mozilla": "firefox",
        
        # Media
        "spotify": "Spotify",
        "discord": "Discord",
        
        # Messaging
        "whatsapp": "WhatsApp",
        "whats app": "WhatsApp",
        "whats": "WhatsApp",
        "whatspp": "WhatsApp",
        "telegram": "Telegram",
        "teams": "Teams",
        "team": "Teams",
        
        # Social
        "facebook": "msedge",
        "fb": "msedge",
        "messenger": "msedge",
        "instagram": "msedge",
        "insta": "msedge",
        "twitter": "msedge",
        "x": "msedge",
        
        # Productivity
        "slack": "slack",
        "zoom": "Zoom",
        "excel": "excel",
        "word": "winword",
        "powerpoint": "powerpnt",
        "outlook": "outlook",
        
        # System
        "paint": "mspaint",
        "paintbrush": "mspaint",
        "powershell": "powershell",
        "ps": "powershell",
        "cmd": "cmd",
        "command prompt": "cmd",
        "terminal": "WindowsTerminal",
        
        # Notes
        "sticky notes": "StickyNotes",
        "sticky note": "StickyNotes",
        "sticky": "StickyNotes",
        "sticky notes app": "StickyNotes",
        
        # Game store
        "epic games": "epic"
    }
    
    def __init__(self):
        """Initialize with common search paths."""
        self.paths = AppPaths(
            start_menu=[
                Path(os.environ.get("ProgramData", r"C:\ProgramData")) / "Microsoft" / "Windows" / "Start Menu" / "Programs",
                Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs"
            ],
            program_files=[
                Path(os.environ.get("ProgramFiles", r"C:\Program Files")),
                Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")),
                Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32",
            ],
            system_paths=os.environ.get('PATH', '').split(os.pathsep)
        )
    
    def _normalize_app_name(self, app_name: str) -> str:
        """Normalize app name using aliases."""
        app_lower = app_name.lower().strip()
        return self.APP_ALIASES.get(app_lower, app_name)
    
    def find_in_path(self, app_name: str) -> Optional[Path]:
        """Find application in system PATH."""
        exe_path = shutil.which(app_name)
        return Path(exe_path) if exe_path else None
    
    def find_in_program_files(self, app_name: str) -> Optional[Path]:
        """Search for application in Program Files directories with depth limit."""
        app_name_lower = app_name.lower()
        MAX_SEARCH_DEPTH = 3
        
        for base in self.paths.program_files:
            try:
                if not base.exists():
                    continue
                
                base_parts_len = len(base.parts)
                
                for root, dirs, files in os.walk(base):
                    current_path = Path(root)
                    depth = len(current_path.parts) - base_parts_len
                    
                    if depth > MAX_SEARCH_DEPTH:
                        dirs[:] = []
                        continue
                        
                    for file in files:
                        if file.lower().endswith('.exe'):
                            if app_name_lower in file.lower():
                                return current_path / file
            except (PermissionError, OSError):
                pass
        return None
    
    def find_in_start_menu(self, app_name: str) -> Optional[Path]:
        """Search for application shortcuts in Start Menu."""
        app_name_lower = app_name.lower()
        for base in self.paths.start_menu:
            try:
                if base.is_dir():
                    for path in base.rglob("*.lnk"):
                        if app_name_lower in path.stem.lower():
                            return path
            except (PermissionError, OSError):
                pass
        return None
    
    def find_uwp_app(self, app_name: str) -> Optional[str]:
        """Find UWP application by name."""
        try:
            result = subprocess.run(
                ["powershell", "-Command", "Get-StartApps | Select-Object Name,AppID | ConvertTo-Json"],
                capture_output=True, text=True, timeout=10
            )
            
            try:
                apps = json.loads(result.stdout)
                if not isinstance(apps, list):
                    apps = [apps]
                
                app_name_lower = app_name.lower()
                for app in apps:
                    if app_name_lower in app.get('Name', '').lower():
                        return app.get('AppID')
            except json.JSONDecodeError:
                for line in result.stdout.splitlines():
                    if app_name.lower() in line.lower():
                        parts = line.strip().split(None, 1)
                        if len(parts) == 2:
                            return parts[1].strip()
        except:
            pass
        return None
    
    def launch_app(self, app_name: str) -> Dict[str, Any]:
        """
        Attempt to launch an Application using various methods.
        Returns dict with success status and details.
        """
        # Normalize app name first
        normalized_name = self._normalize_app_name(app_name)
        
        # Try different methods to find and launch the app
        methods = [
            ("PATH", self.find_in_path),
            ("Start Menu", self.find_in_start_menu),
            ("Program Files", self.find_in_program_files),
        ]
        
        for method_name, finder in methods:
            try:
                # Try with normalized name first, then original
                path = finder(normalized_name)
                if not path:
                    path = finder(app_name)
                    
                if path and path.exists():
                    if IS_WINDOWS:
                        os.startfile(str(path))
                    elif IS_MAC:
                        subprocess.Popen(["open", "-a", str(path)])
                    else:
                        subprocess.Popen([str(path)])
                    return {"success": True, "method": method_name, "app": app_name, "path": str(path)}
            except Exception as e:
                logger.warning(f"Error launching via {method_name}: {e}")
                continue
        
        # Try UWP apps
        try:
            app_id = self.find_uwp_app(normalized_name)
            if not app_id:
                app_id = self.find_uwp_app(app_name)
            if app_id:
                subprocess.run(["explorer.exe", f"shell:AppsFolder\\{app_id}"], check=False)
                return {"success": True, "method": "UWP", "app": app_name, "app_id": app_id}
        except:
            pass
        
        return {"success": False, "error": f"App not found: {app_name}"}


# Singleton instance
_launcher = None

def get_launcher() -> AppLauncher:
    global _launcher
    if _launcher is None:
        _launcher = AppLauncher()
    return _launcher


class AppManager:
    """Manage applications."""
    
    @staticmethod
    def open(app_name: str) -> Dict[str, Any]:
        """Open an application or website - try desktop app first, then website."""
        app_lower = app_name.lower().strip()
        
        # Check if URL
        if app_name.startswith(("http://", "https://")):
            webbrowser.open(app_name)
            return {"success": True, "method": "url", "url": app_name}
        
        # Priority desktop apps - checked BEFORE the website map so that installed
        # desktop apps (e.g. WhatsApp) are opened instead of their web counterpart.
        priority_desktop = {
            "whatsapp": ["WhatsApp.exe", "WhatsApp"],
            "whats app": ["WhatsApp.exe", "WhatsApp"],
            "whatsup": ["WhatsApp.exe", "WhatsApp"],
            "watsapp": ["WhatsApp.exe", "WhatsApp"],
        }

        if app_lower in priority_desktop:
            for exe in priority_desktop[app_lower]:
                if not exe:
                    break
                try:
                    result = subprocess.run(["where", exe], capture_output=True, text=True, timeout=5)
                    if result.returncode == 0:
                        exe_path = result.stdout.strip().split('\n')[0]
                        if exe_path:
                            os.startfile(exe_path)
                            return {"success": True, "method": "desktop_priority", "app": app_name, "path": exe_path}
                except Exception:
                    pass

        # Check WEBSITE_MAP for known sites (only reached if no desktop priority match)
        for site, url in WEBSITE_MAP.items():
            if app_lower == site or site in app_lower:
                webbrowser.open(url)
                return {"success": True, "method": "website", "app": site, "url": url}
        
        # FIRST: Try to find and launch desktop app using AppLauncher
        launcher = get_launcher()
        result = launcher.launch_app(app_name)
        
        if result.get("success"):
            return result
        
        # THIRD: If not found, try Google search
        try:
            search_url = f"https://www.google.com/search?q={app_name.replace(' ', '+')}"
            webbrowser.open(search_url)
            return {"success": True, "method": "search", "app": app_name, "url": search_url}
        except:
            pass
        
        return {"success": False, "error": f"Could not find: {app_name}"}
    
    @staticmethod
    def close(app_name: str) -> Dict[str, Any]:
        """Close an application."""
        if IS_WINDOWS:
            try:
                import psutil
                for proc in psutil.process_iter(['name', 'pid']):
                    try:
                        if app_name.lower() in proc.info['name'].lower():
                            proc.kill()
                    except:
                        continue
                return {"success": True, "app": app_name}
            except:
                try:
                    subprocess.run(["taskkill", "/F", "/IM", f"{app_name}.exe"], timeout=5)
                    return {"success": True, "app": app_name}
                except:
                    return {"success": False, "error": "Could not close"}
        
        if IS_MAC:
            try:
                subprocess.run(["osascript", "-e", f'tell app "{app_name}" to quit'], check=True)
                return {"success": True, "app": app_name}
            except:
                pass
        
        return {"success": False, "error": "Platform not supported"}
    
    @staticmethod
    def close_window(window_title: str = None) -> Dict[str, Any]:
        """Close image viewer window (Photos app) or screenshot window."""
        if not IS_WINDOWS:
            return {"success": False, "error": "Only Windows supported"}
        
        try:
            import ctypes
            import psutil
            
            # First, check if Photos app is running and kill it
            for proc in psutil.process_iter(['name', 'pid']):
                try:
                    name = proc.info['name'].lower()
                    if 'photos' in name or 'microsoft.photos' in name:
                        proc.kill()
                        return {"success": True, "app": "photos"}
                except:
                    continue
            
            # Also try to close by .exe name directly
            import subprocess
            try:
                subprocess.run(['taskkill', '/F', '/IM', 'Microsoft.Photos.exe'], 
                             capture_output=True, timeout=3)
                return {"success": True, "app": "photos"}
            except:
                pass
            
            # If Photos not running, try to find any window with image extension in title
            user32 = ctypes.windll.user32
            get_window_text = ctypes.windll.user32.GetWindowTextW
            get_window_text_length = ctypes.windll.user32.GetWindowTextLengthW
            is_window_visible = ctypes.windll.user32.IsWindowVisible
            post_message = ctypes.windll.user32.PostMessageW
            
            image_exts = [".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"]
            
            def find_image_window():
                """Enumerate windows to find one with image in title."""
                windows = []
                
                @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int))
                def callback(hwnd, lparam):
                    if is_window_visible(hwnd):
                        length = get_window_text_length(hwnd)
                        if 0 < length < 150:
                            buff = ctypes.create_unicode_buffer(length + 1)
                            get_window_text(hwnd, buff, length + 1)
                            title = buff.value
                            # Check if title has image extension
                            title_lower = title.lower()
                            for ext in image_exts:
                                if ext in title_lower:
                                    windows.append((hwnd, title))
                                    return False
                    return True
                
                ctypes.windll.user32.EnumWindows(callback, 0)
                return windows
            
            # Find and close image window
            img_windows = find_image_window()
            if img_windows:
                hwnd, title = img_windows[0]
                post_message(hwnd, 0x0010, 0, 0)
                return {"success": True, "window": title}
            
            return {"success": False, "error": "No image viewer found"}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def open_url(url: str) -> Dict[str, Any]:
        """Open URL in browser."""
        try:
            webbrowser.open(url)
            return {"success": True, "url": url}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def list_apps() -> List[str]:
        """List all discovered apps - limited for performance."""
        return ["Use 'open [app name]' to launch apps"]


# Public API
def open_app(app_name: str) -> Dict[str, Any]:
    result = AppManager.open(app_name)
    if result.get("success"):
        try:
            from backend.core.user_profile import get_profile
            get_profile().record_app_open(app_name)
        except Exception:
            pass
    return result

def close_app(app_name: str) -> Dict[str, Any]:
    return AppManager.close(app_name)

def close_window(window_title: str = None) -> Dict[str, Any]:
    return AppManager.close_window(window_title)

def open_url(url: str) -> Dict[str, Any]:
    return AppManager.open_url(url)

def list_installed_apps() -> List[str]:
    return AppManager.list_apps()
