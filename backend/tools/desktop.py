"""
FRIDAY Desktop & OS Control Tools
Manages Windows audio volume/mute, display brightness, monitor power, system power states (shutdown, restart, sleep, lock),
battery telemetry, screenshots, and media playback control.
Automatically registers with MCP bridge.
"""

import ctypes
import logging
import os
import subprocess
import time
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


def _get_volume_interface():
    import comtypes
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL

    try:
        comtypes.CoInitialize()
    except Exception:
        pass

    devices = AudioUtilities.GetSpeakers()
    if hasattr(devices, "EndpointVolume"):
        return devices.EndpointVolume
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return cast(interface, POINTER(IAudioEndpointVolume))


# --- Audio & Volume Tools ---

def set_volume(level: Optional[int] = None, **kwargs) -> Dict[str, Any]:
    """Set Windows master volume level (0-100). Accepts level, volume_percent, or volume."""
    try:
        val = level if level is not None else kwargs.get("volume_percent", kwargs.get("volume", kwargs.get("val", 50)))
        val = int(val)
        volume = _get_volume_interface()
        target = max(0, min(100, val)) / 100.0
        volume.SetMasterVolumeLevelScalar(target, None)
        return {"success": True, "message": f"Volume set to {val}%", "level": val}
    except Exception as e:
        logger.error(f"Error setting volume: {e}")
        return {"success": False, "error": str(e)}


def change_volume(delta: Optional[int] = None, **kwargs) -> Dict[str, Any]:
    """Increase or decrease volume by delta (e.g., +10 or -10). Accepts delta, amount, step."""
    try:
        val = delta if delta is not None else kwargs.get("amount", kwargs.get("step", 10))
        val = int(val)
        volume = _get_volume_interface()
        current = int(round(volume.GetMasterVolumeLevelScalar() * 100))
        target = max(0, min(100, current + val))
        volume.SetMasterVolumeLevelScalar(target / 100.0, None)
        return {"success": True, "message": f"Volume changed to {target}%", "level": target}
    except Exception as e:
        logger.error(f"Error changing volume: {e}")
        return {"success": False, "error": str(e)}


def mute_volume() -> Dict[str, Any]:
    """Mute system master audio."""
    try:
        volume = _get_volume_interface()
        volume.SetMute(True, None)
        return {"success": True, "message": "Audio muted", "is_muted": True}
    except Exception as e:
        return {"success": False, "error": str(e)}


def unmute_volume() -> Dict[str, Any]:
    """Unmute system master audio."""
    try:
        volume = _get_volume_interface()
        volume.SetMute(False, None)
        return {"success": True, "message": "Audio unmuted", "is_muted": False}
    except Exception as e:
        return {"success": False, "error": str(e)}


def toggle_mute() -> Dict[str, Any]:
    """Toggle system audio mute on/off."""
    try:
        volume = _get_volume_interface()
        current_mute = bool(volume.GetMute())
        new_mute = not current_mute
        volume.SetMute(new_mute, None)
        state_str = "muted" if new_mute else "unmuted"
        return {"success": True, "message": f"Audio {state_str}", "is_muted": new_mute}
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_volume_status() -> Dict[str, Any]:
    """Get current master volume level percentage and mute status."""
    try:
        volume = _get_volume_interface()
        level = int(round(volume.GetMasterVolumeLevelScalar() * 100))
        is_muted = bool(volume.GetMute())
        return {"success": True, "level": level, "is_muted": is_muted}
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Display & Brightness Tools ---

def set_brightness(level: int) -> Dict[str, Any]:
    """Set display brightness level (0-100)."""
    try:
        import screen_brightness_control as sbc
        target = max(0, min(100, level))
        sbc.set_brightness(target)
        return {"success": True, "message": f"Brightness set to {target}%", "level": target}
    except Exception as e:
        logger.error(f"Error setting brightness: {e}")
        return {"success": False, "error": str(e)}


def turn_off_monitors() -> Dict[str, Any]:
    """Put all connected monitors to sleep (display off)."""
    try:
        # HWND_BROADCAST = 0xFFFF, WM_SYSCOMMAND = 0x0112, SC_MONITORPOWER = 0xF170, 2 = Power Off
        ctypes.windll.user32.SendMessageW(0xFFFF, 0x0112, 0xF170, 2)
        return {"success": True, "message": "Monitors turned off"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Power & System Tasks ---

def shutdown_system(delay_seconds: int = 0, force: bool = False, confirmed: bool = False) -> Dict[str, Any]:
    """Shut down the computer. Requires confirmed=True to prevent accidental shutdowns."""
    if not confirmed:
        return {
            "success": False,
            "requires_confirmation": True,
            "action": "shutdown",
            "message": "CRITICAL ACTION: System shutdown requires explicit user confirmation. Ask the user: 'Are you sure you want to shut down the computer?' and only execute when the user confirms."
        }

    try:
        cmd = ["shutdown.exe", "/s", "/t", str(delay_seconds)]
        if force:
            cmd.append("/f")
        subprocess.run(cmd, check=True)
        return {"success": True, "message": f"System shutdown initiated in {delay_seconds} seconds"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def restart_system(delay_seconds: int = 0, force: bool = False, confirmed: bool = False) -> Dict[str, Any]:
    """Restart the computer. Requires confirmed=True to prevent accidental restarts."""
    if not confirmed:
        return {
            "success": False,
            "requires_confirmation": True,
            "action": "restart",
            "message": "CRITICAL ACTION: System restart requires explicit user confirmation. Ask the user: 'Are you sure you want to restart the computer?' and only execute when the user confirms."
        }

    try:
        cmd = ["shutdown.exe", "/r", "/t", str(delay_seconds)]
        if force:
            cmd.append("/f")
        subprocess.run(cmd, check=True)
        return {"success": True, "message": f"System restart initiated in {delay_seconds} seconds"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def sleep_system() -> Dict[str, Any]:
    """Put the computer to sleep / suspend state."""
    try:
        subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])
        return {"success": True, "message": "System entering sleep mode"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def lock_workstation() -> Dict[str, Any]:
    """Lock the Windows workstation screen immediately."""
    try:
        ctypes.windll.user32.LockWorkStation()
        return {"success": True, "message": "Workstation locked successfully"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def hibernate_system(confirmed: bool = False) -> Dict[str, Any]:
    """Put the computer into hibernation mode. Requires confirmed=True."""
    if not confirmed:
        return {
            "success": False,
            "requires_confirmation": True,
            "action": "hibernate",
            "message": "CRITICAL ACTION: Hibernation requires user confirmation. Ask the user: 'Are you sure you want to hibernate the computer?'"
        }

    try:
        subprocess.run(["shutdown.exe", "/h"], check=True)
        return {"success": True, "message": "System hibernating"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def cancel_shutdown() -> Dict[str, Any]:
    """Abort a scheduled shutdown or restart."""
    try:
        subprocess.run(["shutdown.exe", "/a"], check=True)
        return {"success": True, "message": "Scheduled shutdown/restart cancelled"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Battery & Vitals ---

def get_battery_status() -> Dict[str, Any]:
    """Query current battery percentage, charging state, and estimated runtime."""
    try:
        import psutil
        battery = psutil.sensors_battery()
        if battery is None:
            return {"success": True, "has_battery": False, "message": "No battery found (Desktop PC on AC power)"}

        pct = int(battery.percent)
        plugged = bool(battery.power_plugged)
        secs_left = battery.secsleft if battery.secsleft != psutil.POWER_TIME_UNLIMITED and battery.secsleft != psutil.POWER_TIME_UNKNOWN else None
        mins_left = round(secs_left / 60) if secs_left else None

        status_str = f"Battery at {pct}%, {'Charging (Plugged in)' if plugged else 'Discharging (Battery power)'}"
        if mins_left and not plugged:
            status_str += f" (~{mins_left} minutes remaining)"

        return {
            "success": True,
            "has_battery": True,
            "percent": pct,
            "power_plugged": plugged,
            "estimated_minutes_remaining": mins_left,
            "status": status_str
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_system_telemetry() -> Dict[str, Any]:
    """Get live hardware telemetry including CPU, RAM, Disk, and Battery usage."""
    try:
        import psutil
        cpu_pct = psutil.cpu_percent(interval=0.1)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        battery_info = get_battery_status()

        return {
            "success": True,
            "cpu_percent": cpu_pct,
            "memory_percent": mem.percent,
            "memory_used_gb": round(mem.used / (1024 ** 3), 2),
            "memory_total_gb": round(mem.total / (1024 ** 3), 2),
            "disk_percent": disk.percent,
            "disk_free_gb": round(disk.free / (1024 ** 3), 2),
            "battery": battery_info
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Media Controls ---

def _send_media_key(vk_code: int) -> bool:
    """Send Windows virtual media key press."""
    try:
        # KEYEVENTF_EXTENDEDKEY = 0x0001, KEYEVENTF_KEYUP = 0x0002
        ctypes.windll.user32.keybd_event(vk_code, 0, 1, 0)
        time.sleep(0.05)
        ctypes.windll.user32.keybd_event(vk_code, 0, 1 | 2, 0)
        return True
    except Exception:
        return False


def media_play_pause() -> Dict[str, Any]:
    """Toggle media Play / Pause on active media player (Spotify, YouTube, VLC, etc.)."""
    success = _send_media_key(0xB3)  # VK_MEDIA_PLAY_PAUSE
    return {"success": success, "message": "Triggered Media Play/Pause"}


def media_next_track() -> Dict[str, Any]:
    """Skip to next media track."""
    success = _send_media_key(0xB0)  # VK_MEDIA_NEXT_TRACK
    return {"success": success, "message": "Skipped to next track"}


def media_prev_track() -> Dict[str, Any]:
    """Go to previous media track."""
    success = _send_media_key(0xB1)  # VK_MEDIA_PREV_TRACK
    return {"success": success, "message": "Returned to previous track"}


def media_stop() -> Dict[str, Any]:
    """Stop active media playback."""
    success = _send_media_key(0xB2)  # VK_MEDIA_STOP
    return {"success": success, "message": "Stopped media playback"}


def get_audio_mixer_sessions(**kwargs) -> Dict[str, Any]:
    """List all running desktop applications with active audio streams and their volume levels."""
    try:
        from pycaw.pycaw import AudioUtilities
        sessions = AudioUtilities.GetAllSessions()
        results = []
        for s in sessions:
            p = s.Process
            p_name = p.name() if p else "System"
            vol = int(round(s.SimpleAudioVolume.GetMasterVolume() * 100))
            is_muted = bool(s.SimpleAudioVolume.GetMute())
            results.append({
                "process_name": p_name,
                "pid": p.pid if p else None,
                "volume": vol,
                "is_muted": is_muted
            })
        return {"success": True, "count": len(results), "sessions": results}
    except Exception as e:
        logger.error(f"Error getting audio mixer sessions: {e}")
        return {"success": False, "error": str(e)}


def set_app_volume(app_name: str, level: int, **kwargs) -> Dict[str, Any]:
    """Set the audio volume (0-100) of a specific application (e.g. 'spotify', 'chrome', 'brave')."""
    try:
        from pycaw.pycaw import AudioUtilities
        target = app_name.lower().replace(".exe", "").strip()
        target_vol = max(0, min(100, int(level))) / 100.0
        sessions = AudioUtilities.GetAllSessions()
        matched = []
        for s in sessions:
            p = s.Process
            if p and target in p.name().lower():
                s.SimpleAudioVolume.SetMasterVolume(target_vol, None)
                matched.append(p.name())
        if matched:
            return {
                "success": True,
                "app": app_name,
                "level": int(level),
                "matched_processes": matched,
                "message": f"Volume for {app_name} set to {level}%"
            }
        return {"success": False, "error": f"No active audio session found for application '{app_name}'"}
    except Exception as e:
        logger.error(f"Error setting app volume for {app_name}: {e}")
        return {"success": False, "error": str(e)}


def get_now_playing(**kwargs) -> Dict[str, Any]:
    """
    Detect currently playing media track and playback state from active Windows media players
    (Spotify, YouTube in Chrome/Brave/Edge, VLC, Windows Media Player, etc.).
    """
    try:
        import pygetwindow as gw
        windows = gw.getAllWindows()

        # 1. Check Spotify
        for w in windows:
            title = w.title.strip()
            if not title:
                continue
            if " - Spotify" in title or title.endswith("Spotify Free") or title.endswith("Spotify Premium"):
                clean_title = title.replace(" - Spotify", "").replace("Spotify Free", "").replace("Spotify Premium", "").strip()
                if clean_title and clean_title != "Spotify":
                    parts = clean_title.split(" - ", 1)
                    artist = parts[0] if len(parts) > 1 else "Unknown"
                    track = parts[1] if len(parts) > 1 else parts[0]
                    return {
                        "success": True,
                        "is_playing": True,
                        "app": "Spotify",
                        "title": track,
                        "artist": artist,
                        "raw_title": title
                    }

        # 2. Check Browser YouTube / Media tabs in window titles
        for w in windows:
            title = w.title.strip()
            if not title:
                continue
            if " - YouTube" in title or "YouTube - " in title:
                clean_title = title.replace(" - YouTube", "").replace("YouTube - ", "")
                for browser in ["Google Chrome", "Brave", "Microsoft Edge", "Firefox"]:
                    clean_title = clean_title.replace(f" - {browser}", "").strip()
                return {
                    "success": True,
                    "is_playing": True,
                    "app": "YouTube",
                    "title": clean_title,
                    "raw_title": title
                }
            if " - VLC media player" in title:
                clean_title = title.replace(" - VLC media player", "").strip()
                return {
                    "success": True,
                    "is_playing": True,
                    "app": "VLC",
                    "title": clean_title,
                    "raw_title": title
                }

        return {
            "success": True,
            "is_playing": False,
            "message": "No active media playback title detected in foreground media players"
        }
    except Exception as e:
        logger.error(f"Error querying now playing: {e}")
        return {"success": False, "error": str(e)}


# --- Screenshots ---

def take_screenshot(save_path: Optional[str] = None) -> Dict[str, Any]:
    """Capture a screenshot of the entire screen."""
    try:
        import pyautogui
        if not save_path:
            os.makedirs("data/screenshots", exist_ok=True)
            save_path = f"data/screenshots/screen_{int(time.time())}.png"

        img = pyautogui.screenshot()
        img.save(save_path)
        return {"success": True, "message": f"Screenshot saved to {save_path}", "path": save_path}
    except Exception as e:
        logger.error(f"Error taking screenshot: {e}")
        return {"success": False, "error": str(e)}


def launch_application(app_name: str, confirmed: bool = False) -> Dict[str, Any]:
    """Open or launch a desktop application or URL."""
    try:
        clean_name = app_name.strip().lower()
        destructive_keywords = ["shutdown", "restart-computer", "stop-computer", "reboot", "format ", "rmdir /s", "del /f /s"]
        for bad_kw in destructive_keywords:
            if bad_kw in clean_name:
                if not confirmed:
                    return {
                        "success": False,
                        "requires_confirmation": True,
                        "action": "destructive_launch",
                        "message": f"CRITICAL ACTION: Launching '{app_name}' contains critical system commands. Explicit user confirmation is required."
                    }

        os.startfile(app_name)
        return {"success": True, "message": f"Launched {app_name}"}
    except Exception as e:
        try:
            subprocess.Popen(["powershell", "-Command", f"Start-Process '{app_name}'"])
            return {"success": True, "message": f"Launched {app_name} via PowerShell"}
        except Exception as e2:
            return {"success": False, "error": f"Failed to launch: {e2}"}


def register_desktop_tools(bridge: Any) -> None:
    """Register all desktop control tools into the MCP bridge."""
    # Volume
    bridge.register_manual_tool(
        name="set_volume",
        description="Set master system volume percentage (0-100)",
        input_schema={"type": "object", "properties": {"level": {"type": "integer"}}, "required": ["level"]},
        handler=set_volume,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="set_master_volume",
        description="Set master system volume percentage (0-100)",
        input_schema={"type": "object", "properties": {"volume_level": {"type": "integer"}}, "required": ["volume_level"]},
        handler=set_volume,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="change_volume",
        description="Adjust system volume up or down by delta (e.g. +10, -10)",
        input_schema={"type": "object", "properties": {"delta": {"type": "integer"}}, "required": ["delta"]},
        handler=change_volume,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="mute_volume",
        description="Mute system audio",
        input_schema={"type": "object", "properties": {}},
        handler=mute_volume,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="unmute_volume",
        description="Unmute system audio",
        input_schema={"type": "object", "properties": {}},
        handler=unmute_volume,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="toggle_mute",
        description="Toggle audio mute on or off",
        input_schema={"type": "object", "properties": {}},
        handler=toggle_mute,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="get_volume_status",
        description="Get current volume level percentage and mute state",
        input_schema={"type": "object", "properties": {}},
        handler=get_volume_status,
        server_name="system"
    )

    # Brightness & Monitors
    bridge.register_manual_tool(
        name="set_brightness",
        description="Set display brightness percentage (0-100)",
        input_schema={"type": "object", "properties": {"level": {"type": "integer"}}, "required": ["level"]},
        handler=set_brightness,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="turn_off_monitors",
        description="Put computer monitors to sleep (turn off display)",
        input_schema={"type": "object", "properties": {}},
        handler=turn_off_monitors,
        server_name="system"
    )

    # System Power
    bridge.register_manual_tool(
        name="shutdown_system",
        description="Shut down the computer. REQUIRES confirmed=True (ask user for confirmation first)",
        input_schema={
            "type": "object",
            "properties": {
                "confirmed": {"type": "boolean", "default": False, "description": "Set to True ONLY after user gives explicit confirmation"},
                "delay_seconds": {"type": "integer", "default": 0},
                "force": {"type": "boolean", "default": False}
            },
            "required": ["confirmed"]
        },
        handler=shutdown_system,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="restart_system",
        description="Restart the computer. REQUIRES confirmed=True (ask user for confirmation first)",
        input_schema={
            "type": "object",
            "properties": {
                "confirmed": {"type": "boolean", "default": False, "description": "Set to True ONLY after user gives explicit confirmation"},
                "delay_seconds": {"type": "integer", "default": 0},
                "force": {"type": "boolean", "default": False}
            },
            "required": ["confirmed"]
        },
        handler=restart_system,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="sleep_system",
        description="Put the computer into sleep / suspend mode",
        input_schema={"type": "object", "properties": {}},
        handler=sleep_system,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="lock_workstation",
        description="Lock the Windows workstation screen immediately",
        input_schema={"type": "object", "properties": {}},
        handler=lock_workstation,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="hibernate_system",
        description="Put the computer into hibernation mode. REQUIRES confirmed=True",
        input_schema={
            "type": "object",
            "properties": {
                "confirmed": {"type": "boolean", "default": False, "description": "Set to True ONLY after user confirmation"}
            },
            "required": ["confirmed"]
        },
        handler=hibernate_system,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="cancel_shutdown",
        description="Cancel a scheduled shutdown or restart",
        input_schema={"type": "object", "properties": {}},
        handler=cancel_shutdown,
        server_name="system"
    )

    # Battery
    bridge.register_manual_tool(
        name="get_battery_status",
        description="Check current battery charge percentage, charging status, and estimated remaining runtime",
        input_schema={"type": "object", "properties": {}},
        handler=get_battery_status,
        server_name="system"
    )

    # Media
    bridge.register_manual_tool(
        name="media_play_pause",
        description="Toggle Play/Pause on current media player (Spotify, YouTube, etc.)",
        input_schema={"type": "object", "properties": {}},
        handler=media_play_pause,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="media_next_track",
        description="Skip to the next song or media track",
        input_schema={"type": "object", "properties": {}},
        handler=media_next_track,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="media_prev_track",
        description="Go back to previous song or media track",
        input_schema={"type": "object", "properties": {}},
        handler=media_prev_track,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="media_stop",
        description="Stop active media playback",
        input_schema={"type": "object", "properties": {}},
        handler=media_stop,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="get_now_playing",
        description="Detect currently playing song, video, artist, and playback state from active media players (Spotify, YouTube, VLC)",
        input_schema={"type": "object", "properties": {}},
        handler=get_now_playing,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="get_audio_mixer_sessions",
        description="List all running applications with active audio streams and their individual volume levels",
        input_schema={"type": "object", "properties": {}},
        handler=get_audio_mixer_sessions,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="set_app_volume",
        description="Set the audio volume (0-100) of a specific running application (e.g. 'spotify', 'chrome', 'brave')",
        input_schema={
            "type": "object",
            "properties": {
                "app_name": {"type": "string", "description": "Application name (e.g. 'spotify', 'chrome', 'brave')"},
                "level": {"type": "integer", "description": "Volume percentage (0-100)"}
            },
            "required": ["app_name", "level"]
        },
        handler=set_app_volume,
        server_name="system"
    )

    # Screen & Apps
    bridge.register_manual_tool(
        name="take_screenshot",
        description="Capture a desktop screenshot and save to disk",
        input_schema={
            "type": "object",
            "properties": {"save_path": {"type": "string", "description": "Optional file path to save screenshot"}}
        },
        handler=take_screenshot,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="launch_application",
        description="Launch an application, file, or URL on Windows",
        input_schema={
            "type": "object",
            "properties": {"app_name": {"type": "string", "description": "Application executable or URL"}},
            "required": ["app_name"]
        },
        handler=launch_application,
        server_name="system"
    )
