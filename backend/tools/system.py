"""
System Control Tools - Volume, Brightness, Power, Info
"""

import os
import platform
import subprocess
import logging
import warnings
from cachetools import cached, TTLCache
from contextlib import contextmanager, redirect_stderr
from typing import Dict, Any

logger = logging.getLogger(__name__)

warnings.filterwarnings("ignore", message=".*Win32 exception.*")

IS_WINDOWS = platform.system() == "Windows"
IS_MAC = platform.system() == "Darwin"
IS_LINUX = platform.system() == "Linux"


@contextmanager
def _suppress_windows_com_stderr():
    """
    Suppress noisy COM teardown messages such as:
    "Win32 exception occurred releasing IUnknown ..."
    """
    if not IS_WINDOWS:
        yield
        return

    with open(os.devnull, "w", encoding="utf-8") as devnull:
        with redirect_stderr(devnull):
            yield


@contextmanager
def _windows_endpoint_volume():
    """Yield pycaw's endpoint volume interface across pycaw API variants."""
    import comtypes
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

    comtypes.CoInitialize()
    try:
        device = AudioUtilities.GetSpeakers()
        endpoint = None
        volume = getattr(device, "EndpointVolume", None)

        if volume is None:
            activate = getattr(device, "Activate", None)
            if not callable(activate):
                raise AttributeError(
                    "pycaw speaker device exposes neither EndpointVolume nor Activate"
                )

            from comtypes import CLSCTX_ALL

            endpoint = activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            query_interface = getattr(endpoint, "QueryInterface", None)
            volume = (
                query_interface(IAudioEndpointVolume)
                if callable(query_interface)
                else endpoint
            )

        try:
            yield volume
        finally:
            del volume, endpoint, device
    finally:
        comtypes.CoUninitialize()


class _SystemController:
    """Singleton system controller."""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.platform = platform.system()
    
    def get_volume(self) -> int:
        """Get current volume (0-100)."""
        if IS_WINDOWS:
            try:
                with _suppress_windows_com_stderr():
                    with _windows_endpoint_volume() as volume:
                        level = int(volume.GetMasterVolumeLevelScalar() * 100)
                    return level
            except Exception as e:
                logger.warning("pycaw get_volume failed: %s", e, exc_info=True)
                pass
        
        if IS_MAC:
            try:
                result = subprocess.run(
                    ["osascript", "-e", "output volume of (get volume settings)"],
                    capture_output=True, text=True, timeout=2
                )
                return int(result.stdout.strip())
            except:
                pass
        return 50
    
    def set_volume(self, level: int) -> Dict[str, Any]:
        """Set volume (0-100)."""
        level = int(level)
        level = max(0, min(100, level))
        
        if IS_WINDOWS:
            try:
                with _suppress_windows_com_stderr():
                    with _windows_endpoint_volume() as volume:
                        volume.SetMasterVolumeLevelScalar(level / 100.0, None)

                    return {"success": True, "volume": level, "message": f"Volume set to {level}%"}
            except Exception as e:
                logger.exception("pycaw set_volume failed")
                return {"success": False, "error": str(e)}
        
        if IS_MAC:
            try:
                subprocess.run(["osascript", "-e", f"set volume output volume {level}"], timeout=2)
                return {"success": True, "volume": level, "message": f"Volume set to {level}%"}
            except Exception as e:
                logger.exception("Mac volume set failed")
                return {"success": False, "error": str(e)}
        
        return {"success": False, "error": "Platform not supported"}

    def mute(self, mute: bool = True) -> Dict[str, Any]:
        """Mute or unmute audio."""
        if IS_WINDOWS:
            try:
                with _suppress_windows_com_stderr():
                    with _windows_endpoint_volume() as volume:
                        volume.SetMute(1 if mute else 0, None)
                    return {"success": True, "muted": mute, "message": "Audio muted" if mute else "Audio unmuted"}
            except Exception as e:
                logger.exception("Mute operation failed")
                return {"success": False, "error": str(e)}
        return {"success": False, "error": "Platform not supported"}
    
    def get_brightness(self) -> int:
        """Get brightness (0-100)."""
        if IS_WINDOWS:
            try:
                with _suppress_windows_com_stderr():
                    import screen_brightness_control as sbc
                    return sbc.get_brightness(display=0)[0]
            except Exception as exc:
                logger.warning(
                    "screen_brightness_control get_brightness failed: %s",
                    exc,
                    exc_info=True,
                )
        return 50
    
    def set_brightness(self, level: int) -> Dict[str, Any]:
        """Set brightness (0-100)."""
        level = int(level)
        level = max(0, min(100, level))
        
        if IS_WINDOWS:
            try:
                with _suppress_windows_com_stderr():
                    import screen_brightness_control as sbc
                    sbc.set_brightness(level, display=0)
                    return {"success": True, "brightness": level, "message": f"Brightness set to {level}%"}
            except Exception as e:
                logger.warning(
                    "screen_brightness_control set_brightness failed: %s",
                    e,
                    exc_info=True,
                )
                return {"success": False, "error": str(e)}
        
        return {"success": False, "error": "Platform not supported"}

    def adjust_relative(self, target: str, amount: int) -> Dict[str, Any]:
        """Adjust volume or brightness relatively."""
        if target == "volume":
            current = self.get_volume()
            return self.set_volume(current + amount)
        elif target == "brightness":
            current = self.get_brightness()
            return self.set_brightness(current + amount)
        return {"success": False, "error": f"Unknown target: {target}"}
    
    def shutdown(self, delay: int = 0) -> Dict[str, Any]:
        """Shutdown PC."""
        try:
            if IS_WINDOWS:
                subprocess.run(["shutdown", "/s", "/t", str(delay)], check=False)
            elif IS_MAC:
                subprocess.run(["osascript", "-e", 'tell app "System Events" to shut down'], check=False)
            elif IS_LINUX:
                subprocess.run(["sudo", "shutdown", "-h", f"+{delay}"], check=False)
            return {"success": True, "action": "shutdown"}
        except Exception as e:
            logger.exception("Shutdown command failed")
            return {"success": False, "error": str(e)}
    
    def restart(self, delay: int = 0) -> Dict[str, Any]:
        """Restart PC."""
        try:
            if IS_WINDOWS:
                subprocess.run(["shutdown", "/r", "/t", str(delay)], check=False)
            elif IS_MAC:
                subprocess.run(["osascript", "-e", 'tell app "System Events" to restart'], check=False)
            elif IS_LINUX:
                subprocess.run(["sudo", "reboot"], check=False)
            return {"success": True, "action": "restart"}
        except Exception as e:
            logger.exception("Restart command failed")
            return {"success": False, "error": str(e)}
    
    def sleep(self) -> Dict[str, Any]:
        """Sleep PC - same as lock (both lock screen)."""
        return self.lock()
    
    def hibernate(self) -> Dict[str, Any]:
        """Hibernate PC."""
        try:
            if IS_WINDOWS:
                # Hibernate - saves state to disk and powers off
                subprocess.Popen(
                    ["powershell", "-NoProfile", "-Command", 
                     "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Application]::SetSuspendState('Hibernate', $false, $false)"],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                )
            elif IS_MAC:
                subprocess.Popen(["pmset", "hibernate"])
            elif IS_LINUX:
                subprocess.Popen(["systemctl", "hibernate"])
            return {"success": True, "action": "hibernate"}
        except Exception as e:
            logger.exception("Hibernate command failed")
            return {"success": False, "error": str(e)}
    
    def lock(self) -> Dict[str, Any]:
        """Lock screen."""
        try:
            if IS_WINDOWS:
                subprocess.Popen(["rundll32.exe", "user32.dll,LockWorkStation"])
            elif IS_MAC:
                subprocess.Popen(["pmset", "displaysleepnow"])
            elif IS_LINUX:
                subprocess.Popen(["loginctl", "lock-session"])
            return {"success": True, "action": "lock"}
        except Exception as e:
            logger.exception("Lock command failed")
            return {"success": False, "error": str(e)}
    
    def info(self) -> Dict[str, Any]:
        """Get system info."""
        try:
            import psutil
            battery = psutil.sensors_battery()
            return {
                "success": True,
                "platform": platform.system(),
                "cpu_percent": psutil.cpu_percent(interval=0.1),
                "memory_percent": psutil.virtual_memory().percent,
                "battery": battery.percent if battery else None,
                "disk_percent": psutil.disk_usage('/').percent,
            }
        except Exception as e:
            logger.exception("System info failed")
            return {"success": False, "error": str(e)}

    def get_time(self) -> str:
        """Get current time and date."""
        from datetime import datetime
        now = datetime.now()
        time_str = now.strftime("%I:%M %p")
        date_str = now.strftime("%A, %B %d, %Y")
        return f"The current time is {time_str} on {date_str}."

    @cached(cache=TTLCache(maxsize=64, ttl=300))
    def get_weather(self, location: str = "") -> str:
        """Get weather for a location."""
        import requests
        try:
            # Clean location string
            loc = location.replace("weather", "").replace("temperature", "").strip()
            url = f"https://wttr.in/{loc}?format=j1"
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                current = data.get("current_condition", [{}])[0]
                temp_c = current.get("temp_C", "N/A")
                weather = current.get("weatherDesc", [{}])[0].get("value", "Unknown")
                location_name = data.get("nearest_area", [{}])[0].get("areaName", [{}])[0].get("value", loc or "Your location")
                return f"Weather in {location_name}: {weather}. Temperature: {temp_c}°C."
            return "Could not fetch weather data."
        except Exception as e:
            logger.exception("Weather service request failed")
            return f"Weather service error: {str(e)}"


_controller = _SystemController()

# Public API
def adjust_volume(level: int) -> Dict[str, Any]:
    return _controller.set_volume(level)

def get_volume_level() -> int:
    """Get current volume level (0-100)."""
    return _controller.get_volume()

def mute_audio(mute: bool = True) -> Dict[str, Any]:
    return _controller.mute(mute)

def unmute_audio() -> Dict[str, Any]:
    return _controller.mute(False)

def adjust_brightness(level: int) -> Dict[str, Any]:
    return _controller.set_brightness(level)

def get_brightness_level() -> int:
    return _controller.get_brightness()

def increase_volume(amount: int = 10) -> Dict[str, Any]:
    return _controller.adjust_relative("volume", amount)

def decrease_volume(amount: int = 10) -> Dict[str, Any]:
    return _controller.adjust_relative("volume", -amount)

def increase_brightness(amount: int = 10) -> Dict[str, Any]:
    return _controller.adjust_relative("brightness", amount)

def decrease_brightness(amount: int = 10) -> Dict[str, Any]:
    return _controller.adjust_relative("brightness", -amount)

def shutdown_pc(delay: int = 0) -> Dict[str, Any]:
    return _controller.shutdown(delay)

def restart_pc(delay: int = 0) -> Dict[str, Any]:
    return _controller.restart(delay)

def sleep_pc() -> Dict[str, Any]:
    return _controller.sleep()

def hibernate_pc() -> Dict[str, Any]:
    return _controller.hibernate()

def lock_pc() -> Dict[str, Any]:
    return _controller.lock()

def system_info() -> Dict[str, Any]:
    return _controller.info()

def get_time() -> str:
    return _controller.get_time()

def get_weather(location: str = "") -> str:
    return _controller.get_weather(location)


# ---------------------------------------------------------------------------
# Foreground app context
# ---------------------------------------------------------------------------

_APP_TAG_MAP: dict[str, str] = {
    # Browsers
    "chrome": "browser",
    "msedge": "browser",
    "firefox": "browser",
    "opera": "browser",
    "brave": "browser",
    # Editors / IDEs
    "code": "vscode",
    "code - insiders": "vscode",
    "devenv": "vscode",
    "pycharm": "vscode",
    "idea": "vscode",
    "notepad": "editor",
    "notepad++": "editor",
    "wordpad": "editor",
    # File Explorer
    "explorer": "explorer",
    # Media players
    "vlc": "media",
    "wmplayer": "media",
    "mpc-hc": "media",
    "mpc-be": "media",
    "spotify": "media",
    "groove": "media",
    "films & tv": "media",
    # Office
    "winword": "office",
    "excel": "office",
    "powerpnt": "office",
    "onenote": "office",
    "outlook": "office",
    # Terminal
    "windowsterminal": "terminal",
    "wt": "terminal",
    "cmd": "terminal",
    "powershell": "terminal",
    "pwsh": "terminal",
}


@cached(cache=TTLCache(maxsize=1, ttl=60))
def get_foreground_app_info() -> dict:
    """Return the active foreground window's process name, title, and app tag."""
    try:
        import win32gui
        import win32process
        import psutil

        hwnd = win32gui.GetForegroundWindow()
        if not hwnd:
            return {"success": False, "error": "No foreground window"}

        window_title = win32gui.GetWindowText(hwnd) or ""
        _, pid = win32process.GetWindowThreadProcessId(hwnd)

        try:
            proc = psutil.Process(pid)
            exe_name = proc.name() or ""
            exe_path = ""
            try:
                exe_path = proc.exe()
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                pass
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            exe_name = ""
            exe_path = ""

        exe_stem = exe_name.lower().replace(".exe", "")
        app_tag = _APP_TAG_MAP.get(exe_stem, "generic")

        return {
            "success": True,
            "app_name": exe_stem,
            "exe_name": exe_name,
            "exe_path": exe_path,
            "window_title": window_title,
            "pid": pid,
            "app_tag": app_tag,
        }

    except ImportError:
        return {"success": False, "error": "pywin32 or psutil not installed"}
    except Exception as exc:
        logger.warning("get_foreground_app_info failed: %s", exc)
        return {"success": False, "error": str(exc)}
