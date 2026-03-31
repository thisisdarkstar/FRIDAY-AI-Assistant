"""
System Control Tools - Volume, Brightness, Power, Info
"""

import os
import sys
import platform
import subprocess
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

IS_WINDOWS = platform.system() == "Windows"
IS_MAC = platform.system() == "Darwin"
IS_LINUX = platform.system() == "Linux"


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
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                return int(volume.GetMasterVolumeLevelScalar() * 100)
            except:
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
        level = max(0, min(100, level))
        
        if IS_WINDOWS:
            try:
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                
                # Get current to verify
                current = volume.GetMasterVolumeLevelScalar()
                logger.info(f"Current volume: {current * 100:.0f}%")
                
                # Set new volume
                volume.SetMasterVolumeLevelScalar(level / 100.0, None)
                
                # Verify it was set
                new = volume.GetMasterVolumeLevelScalar()
                logger.info(f"New volume: {new * 100:.0f}%")
                
                return {"success": True, "volume": level}
            except Exception as e:
                logger.error(f"pycaw set_volume failed: {e}")
                return {"success": False, "error": str(e)}
        
        if IS_MAC:
            try:
                subprocess.run(["osascript", "-e", f"set volume output volume {level}"], timeout=2)
                return {"success": True, "volume": level}
            except:
                pass
        
        if IS_LINUX:
            try:
                subprocess.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{level}%"], timeout=2)
                return {"success": True, "volume": level}
            except:
                pass
        
        return {"success": False, "error": "Platform not supported"}
    
    def mute(self, mute: bool = True) -> Dict[str, Any]:
        """Mute or unmute."""
        if IS_WINDOWS:
            # Try pycaw first
            try:
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                volume.SetMute(mute, None)
                return {"success": True, "muted": mute}
            except Exception as e:
                logger.warning(f"pycaw mute failed: {e}")
            
            # Fallback to PowerShell
            try:
                mute_val = "true" if mute else "false"
                subprocess.run(
                    ["powershell", "-Command", f"Set-AudioDevice -PlaybackMute {mute_val}"],
                    capture_output=True, timeout=5
                )
                return {"success": True, "muted": mute, "method": "powershell"}
            except Exception as e:
                return {"success": False, "error": str(e)}
        
        if IS_MAC:
            try:
                subprocess.run(["osascript", "-e", f"set volume input volume {0 if mute else 100}"], timeout=2)
                return {"success": True, "muted": mute}
            except:
                pass
        
        return {"success": False, "error": "Platform not supported"}
    
    def get_brightness(self) -> int:
        """Get brightness (0-100)."""
        if IS_WINDOWS:
            try:
                import screen_brightness_control as sbc
                return sbc.get_brightness()[0]
            except:
                pass
        return 50
    
    def set_brightness(self, level: int) -> Dict[str, Any]:
        """Set brightness (0-100)."""
        level = max(0, min(100, level))
        
        if IS_WINDOWS:
            try:
                import screen_brightness_control as sbc
                sbc.set_brightness(level)
                return {"success": True, "brightness": level}
            except Exception as e:
                return {"success": False, "error": str(e)}
        
        if IS_MAC:
            try:
                subprocess.run(["brightness", str(level / 100.0)], timeout=2)
                return {"success": True, "brightness": level}
            except:
                pass
        
        if IS_LINUX:
            try:
                subprocess.run(["ddcutil", "setvcp", "10", str(level)], timeout=2)
                return {"success": True, "brightness": level}
            except:
                pass
        
        return {"success": False, "error": "Platform not supported"}
    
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
            return {"success": False, "error": str(e)}
    
    def sleep(self) -> Dict[str, Any]:
        """Sleep PC."""
        try:
            if IS_WINDOWS:
                subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0", "1", "0"], check=False)
            elif IS_MAC:
                subprocess.run(["pmset", "sleepnow"], check=False)
            elif IS_LINUX:
                subprocess.run(["systemctl", "suspend"], check=False)
            return {"success": True, "action": "sleep"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def lock(self) -> Dict[str, Any]:
        """Lock screen."""
        try:
            if IS_WINDOWS:
                subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"], check=False)
            elif IS_MAC:
                subprocess.run(["pmset", "displaysleepnow"], check=False)
            elif IS_LINUX:
                subprocess.run(["loginctl", "lock-session"], check=False)
            return {"success": True, "action": "lock"}
        except Exception as e:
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
            return {"success": False, "error": str(e)}


_controller = _SystemController()


# Public API
def adjust_volume(level: int) -> Dict[str, Any]:
    return _controller.set_volume(level)

def get_volume_level() -> int:
    """Get current volume level (0-100)."""
    try:
        from ctypes import cast, POINTER
        from comtypes import CLSCTX_ALL
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
        
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        return int(volume.GetMasterVolumeLevelScalar() * 100)
    except Exception as e:
        logger.warning(f"get_volume failed: {e}")
        return 50

def mute_audio(mute: bool = True) -> Dict[str, Any]:
    return _controller.mute(mute)

def adjust_brightness(level: int) -> Dict[str, Any]:
    return _controller.set_brightness(level)

def get_brightness_level() -> int:
    return _controller.get_brightness()

def shutdown_pc(delay: int = 0) -> Dict[str, Any]:
    return _controller.shutdown(delay)

def restart_pc(delay: int = 0) -> Dict[str, Any]:
    return _controller.restart(delay)

def sleep_pc() -> Dict[str, Any]:
    return _controller.sleep()

def lock_pc() -> Dict[str, Any]:
    return _controller.lock()

def system_info() -> Dict[str, Any]:
    return _controller.info()
