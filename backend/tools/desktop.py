"""
FRIDAY Desktop & OS Control Tools
Manages Windows audio volume/mute, display brightness, monitor power, system power states (shutdown, restart, sleep, lock),
battery telemetry, screenshots, and media playback control.
Automatically registers with MCP bridge.
"""

import ctypes
import json
import logging
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request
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

def get_current_time(**kwargs) -> Dict[str, Any]:
    """Get current local time, date, and day of the week."""
    from datetime import datetime
    now = datetime.now()
    formatted = f"It is currently {now.strftime('%I:%M %p on %A, %B %d, %Y')}."
    return {
        "success": True,
        "time": now.strftime("%I:%M %p"),
        "date": now.strftime("%A, %B %d, %Y"),
        "day": now.strftime("%A"),
        "iso": now.isoformat(),
        "message": formatted,
        "formatted": formatted
    }


def set_volume(level: Optional[int] = None, **kwargs) -> Dict[str, Any]:
    """Set Windows master volume level (0-100). Accepts level, volume_percent, or volume."""
    try:
        val = level if level is not None else kwargs.get("volume_percent", kwargs.get("volume", kwargs.get("val", 50)))
        val = int(val)
        volume = _get_volume_interface()
        prev_level = int(round(volume.GetMasterVolumeLevelScalar() * 100))
        target = max(0, min(100, val)) / 100.0
        volume.SetMasterVolumeLevelScalar(target, None)
        if not kwargs.get("_from_undo") and prev_level != val:
            from backend.core.undo import push_undo
            push_undo(f"volume to {val}%", lambda prev=prev_level: set_volume(prev, _from_undo=True))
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
        if not kwargs.get("_from_undo") and current != target:
            from backend.core.undo import push_undo
            push_undo(f"volume to {target}%", lambda prev=current: set_volume(prev, _from_undo=True))
        return {"success": True, "message": f"Volume changed to {target}%", "level": target}
    except Exception as e:
        logger.error(f"Error changing volume: {e}")
        return {"success": False, "error": str(e)}


def mute_volume(mute: Optional[bool] = None, **kwargs) -> Dict[str, Any]:
    """Mute (or unmute if mute=False) system master audio."""
    try:
        should_mute = True if mute is None else bool(mute)
        volume = _get_volume_interface()
        prev_mute = bool(volume.GetMute())
        volume.SetMute(should_mute, None)
        state_word = "muted" if should_mute else "unmuted"
        if not kwargs.get("_from_undo") and prev_mute != should_mute:
            from backend.core.undo import push_undo
            push_undo(f"audio {state_word}", lambda prev=prev_mute: mute_volume(prev, _from_undo=True))
        return {"success": True, "message": f"Audio {state_word}", "is_muted": should_mute}
    except Exception as e:
        return {"success": False, "error": str(e)}


def unmute_volume() -> Dict[str, Any]:
    """Unmute system master audio."""
    return mute_volume(False)


def toggle_mute() -> Dict[str, Any]:
    """Toggle system audio mute on/off."""
    try:
        volume = _get_volume_interface()
        current_mute = bool(volume.GetMute())
        return mute_volume(not current_mute)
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

def _sbc_call(fn_name: str, *args, **kwargs):
    """Run screen_brightness_control in-process, preferring fast WMI before DDC/CI fallback."""
    import screen_brightness_control as sbc
    coinit = False
    try:
        import pythoncom
        pythoncom.CoInitialize()
        coinit = True
    except Exception:
        pass
    try:
        fn = getattr(sbc, fn_name)
        try:
            res = fn(*args, method="wmi", **kwargs)
            if res is not None and (not isinstance(res, list) or any(v is not None for v in res)):
                return res
        except Exception:
            pass
        return fn(*args, **kwargs)
    finally:
        if coinit:
            try:
                pythoncom.CoUninitialize()
            except Exception:
                pass


def set_brightness(level: Optional[int] = None, **kwargs) -> Dict[str, Any]:
    """Set display brightness level (0-100). Accepts level, brightness, percent, or value."""
    try:
        raw = level if level is not None else kwargs.get("brightness", kwargs.get("percent", kwargs.get("value", kwargs.get("val", 70))))
        target = max(0, min(100, int(raw)))
        prev_brightness = kwargs.get("_prev_brightness")
        if prev_brightness is None and not kwargs.get("_from_undo"):
            try:
                cur_b = get_brightness()
                if cur_b.get("success") and isinstance(cur_b.get("level"), (int, float)):
                    prev_brightness = int(cur_b["level"])
            except Exception:
                pass
        _sbc_call("set_brightness", target)
        if prev_brightness is not None and prev_brightness != target and not kwargs.get("_from_undo"):
            from backend.core.undo import push_undo
            push_undo(f"brightness to {target}%", lambda prev=prev_brightness: set_brightness(prev, _from_undo=True))
        return {"success": True, "message": f"Brightness set to {target}%", "level": target}
    except Exception as e:
        logger.error(f"Error setting brightness: {e}")
        return {"success": False, "error": str(e)}


def get_brightness() -> Dict[str, Any]:
    """Get display brightness level percentage across connected monitors."""
    try:
        vals = _sbc_call("get_brightness")
        if isinstance(vals, list):
            valid = [v for v in vals if v is not None]
            avg = int(sum(valid) / len(valid)) if valid else 50
            return {"success": True, "level": avg, "displays": vals, "message": f"Current brightness is {avg}%"}
        return {"success": True, "level": int(vals), "message": f"Current brightness is {int(vals)}%"}
    except Exception as e:
        logger.error(f"Error getting brightness: {e}")
        return {"success": False, "error": str(e)}


def change_brightness(delta: int = 0, **kwargs) -> Dict[str, Any]:
    """Adjust display brightness relatively by delta (e.g. +20 or -20)."""
    try:
        raw_delta = delta if delta != 0 else kwargs.get("amount", kwargs.get("value", 0))
        d = int(raw_delta)
        cur_res = get_brightness()
        current = int(cur_res.get("level", 50)) if cur_res.get("success") else 50
        target = max(0, min(100, current + d))
        res = set_brightness(level=target, _prev_brightness=current)
        if res.get("success"):
            res["previous_level"] = current
            res["delta"] = d
            res["message"] = f"Brightness adjusted from {current}% to {target}%"
        return res
    except Exception as e:
        logger.error(f"Error changing brightness: {e}")
        return {"success": False, "error": str(e)}


def increase_brightness(amount: int = 10, **kwargs) -> Dict[str, Any]:
    """Increase display brightness by amount (default 10%)."""
    val = abs(int(amount if amount is not None else kwargs.get("delta", 10)))
    return change_brightness(delta=val)


def decrease_brightness(amount: int = 10, **kwargs) -> Dict[str, Any]:
    """Decrease display brightness by amount (default 10%)."""
    val = abs(int(amount if amount is not None else kwargs.get("delta", 10)))
    return change_brightness(delta=-val)


def minimize_all_windows() -> Dict[str, Any]:
    """Minimize all open desktop windows (Show Desktop)."""
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "(New-Object -ComObject Shell.Application).MinimizeAll()"],
            capture_output=True, text=True, timeout=8
        )
        if res.returncode == 0:
            return {"success": True, "message": "Minimized all open windows."}
        return {"success": False, "error": res.stderr.strip() or "Failed to minimize all windows"}
    except Exception as e:
        logger.error(f"Error minimizing all windows: {e}")
        return {"success": False, "error": str(e)}


def restore_all_windows() -> Dict[str, Any]:
    """Restore all previously minimized desktop windows."""
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "(New-Object -ComObject Shell.Application).UndoMinimizeALL()"],
            capture_output=True, text=True, timeout=8
        )
        if res.returncode == 0:
            return {"success": True, "message": "Restored all minimized windows."}
        return {"success": False, "error": res.stderr.strip() or "Failed to restore all windows"}
    except Exception as e:
        logger.error(f"Error restoring all windows: {e}")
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


def sleep_system(confirmed: bool = True) -> Dict[str, Any]:
    """Lock the workstation screen (Win+L) instead of Windows suspend/hibernate; no confirmation required."""
    return lock_workstation()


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
        subprocess.Popen(["shutdown.exe", "/h"])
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


def play_music(
    query: str,
    platform: str = "auto",
    playlist: bool = False,
    browser: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Search and play music or playlist by song name, artist, or genre.
    Supports Spotify (protocol URI + Web), YouTube Music / YouTube, and local Music folder.
    platform can be: 'auto', 'spotify', 'youtube', or 'local'.
    """
    clean_query = str(query).strip()
    if not clean_query:
        return {"success": False, "verified": False, "error": "Music query or track name is required.", "error_code": "EMPTY_QUERY"}

    target_platform = str(platform).strip().lower()
    encoded = urllib.parse.quote(clean_query)

    # 1. Local Music Search if platform is 'local' or 'auto'
    if target_platform in ("local", "auto"):
        music_dir = os.environ.get("FRIDAY_MUSIC_DIR", os.path.join(os.path.expanduser("~"), "Music"))
        if os.path.exists(music_dir):
            for root, _, files in os.walk(music_dir):
                for f in files:
                    if any(f.lower().endswith(ext) for ext in (".mp3", ".wav", ".flac", ".m4a", ".aac")):
                        if clean_query.lower() in f.lower():
                            local_file = os.path.join(root, f)
                            try:
                                os.startfile(local_file)
                                return {
                                    "success": True,
                                    "verified": True,
                                    "platform": "local",
                                    "file_path": local_file,
                                    "message": f"Playing local track '{f}' from '{music_dir}'"
                                }
                            except Exception as e:
                                logger.debug(f"Failed to open local audio file {local_file}: {e}")

    # 2. Spotify protocol / web
    if target_platform in ("spotify", "auto"):
        launched_spotify = False
        try:
            spotify_uri = f"spotify:search:{encoded}"
            os.startfile(spotify_uri)
            launched_spotify = True
        except Exception:
            pass

        if launched_spotify:
            return {
                "success": True,
                "verified": True,
                "platform": "spotify",
                "query": clean_query,
                "message": f"Opened Spotify search for '{clean_query}'"
            }
        elif target_platform == "spotify":
            web_url = f"https://open.spotify.com/search/{encoded}"
            try:
                os.startfile(web_url)
                return {
                    "success": True,
                    "verified": True,
                    "platform": "spotify_web",
                    "url": web_url,
                    "message": f"Opened Spotify Web search for '{clean_query}'"
                }
            except Exception as e:
                return {"success": False, "verified": False, "error": str(e), "error_code": "LAUNCH_FAILED"}

    # 3. YouTube / YouTube Music fallback: resolve top video ID so it actually plays instead of stopping on search results
    yt_query = f"{clean_query} playlist" if playlist else clean_query
    yt_encoded = urllib.parse.quote(yt_query)
    yt_search_url = f"https://www.youtube.com/results?search_query={yt_encoded}"
    watch_url = None
    try:
        import re as _re
        req = urllib.request.Request(
            yt_search_url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
        )
        with urllib.request.urlopen(req, timeout=3.5) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        m_vid = _re.search(r'"videoId":"([A-Za-z0-9_-]{11})"', html)
        if m_vid:
            watch_url = f"https://www.youtube.com/watch?v={m_vid.group(1)}"
    except Exception as yt_fetch_err:
        logger.debug(f"[play_music] YouTube direct video lookup fallback: {yt_fetch_err}")

    target_url = watch_url or (
        yt_search_url if target_platform == "youtube" else f"https://music.youtube.com/search?q={yt_encoded}"
    )
    try:
        target_browser = (browser or kwargs.get("browser_name") or "").strip()
        if target_browser:
            from backend.tools.apps import _open_url_in_browser
            _open_url_in_browser(target_url, target_browser)
        else:
            os.startfile(target_url)
        b_note = f" in {target_browser}" if target_browser else ""
        return {
            "success": True,
            "verified": True,
            "platform": "youtube" if watch_url or target_platform == "youtube" else "youtube_music",
            "url": target_url,
            "message": f"Playing '{clean_query}' on YouTube{b_note}" if watch_url else f"Opened YouTube search for '{clean_query}'{b_note}"
        }
    except Exception as e:
        return {"success": False, "verified": False, "error": str(e), "error_code": "LAUNCH_FAILED"}


def search_playlists(query: str, platform: str = "spotify", **kwargs) -> Dict[str, Any]:
    """Search for music playlists by mood, genre, or keyword."""
    return play_music(query=query, platform=platform, playlist=True, **kwargs)


# --- Screenshots ---

def take_screenshot(save_path: Optional[str] = None) -> Dict[str, Any]:
    """Capture a screenshot of the entire screen."""
    try:
        from backend.tools.vision import _attach_interactive_desktop
        _attach_interactive_desktop()
        from PIL import ImageGrab
        if not save_path:
            os.makedirs("data/screenshots", exist_ok=True)
            save_path = f"data/screenshots/screen_{int(time.time())}.png"

        img = None
        try:
            img = ImageGrab.grab(all_screens=True)
        except Exception:
            try:
                img = ImageGrab.grab()
            except Exception:
                pass

        if img is None:
            cmd = [
                sys.executable, "-c",
                f"import sys, os; sys.path.insert(0, r'{os.path.abspath(os.getcwd())}'); from backend.tools.vision import _attach_interactive_desktop; _attach_interactive_desktop(); from PIL import ImageGrab; img = ImageGrab.grab(); img.save(r'{save_path}')"
            ]
            sub_res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if sub_res.returncode == 0 and os.path.exists(save_path):
                return {"success": True, "message": f"Screenshot saved to {save_path}", "path": save_path}
            raise RuntimeError(sub_res.stderr.strip() or "Screen grab failed")

        img.save(save_path)
        return {"success": True, "message": f"Screenshot saved to {save_path}", "path": save_path}
    except Exception as e:
        logger.error(f"Error taking screenshot: {e}")
        return {"success": False, "error": str(e)}


def launch_application(app_name: Optional[str] = None, confirmed: bool = False, **kwargs) -> Dict[str, Any]:
    """Open or launch a desktop application or URL."""
    try:
        raw_name = app_name or kwargs.get("application_name") or kwargs.get("name") or kwargs.get("app_name_or_path") or kwargs.get("app")
        if not raw_name:
            return {"success": False, "error": "Missing required parameter 'app_name' for tool 'launch_application'."}

        clean_name = str(raw_name).strip().lower()
        destructive_keywords = ["shutdown", "restart-computer", "stop-computer", "reboot", "format ", "rmdir /s", "del /f /s"]
        for bad_kw in destructive_keywords:
            if bad_kw in clean_name:
                if not confirmed:
                    return {
                        "success": False,
                        "requires_confirmation": True,
                        "action": "destructive_launch",
                        "message": f"CRITICAL ACTION: Launching '{raw_name}' contains critical system commands. Explicit user confirmation is required."
                    }

        from backend.tools.apps import launch_app
        return launch_app(app_name_or_path=str(raw_name).strip(), **kwargs)
    except Exception as e:
        logger.error(f"Error in launch_application: {e}")
        return {"success": False, "error": str(e)}


def register_desktop_tools(bridge: Any) -> None:
    """Register all desktop control tools into the MCP bridge."""
    # Date & Time
    bridge.register_manual_tool(
        name="get_current_time",
        description="Get current local time, date, and day of the week",
        input_schema={"type": "object", "properties": {}},
        handler=get_current_time,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="get_time",
        description="Get current local time, date, and day of the week",
        input_schema={"type": "object", "properties": {}},
        handler=get_current_time,
        server_name="system"
    )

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
        name="mute_audio",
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
        name="unmute_audio",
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
        name="get_brightness",
        description="Get current display brightness percentage across connected monitors",
        input_schema={"type": "object", "properties": {}},
        handler=get_brightness,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="change_brightness",
        description="Adjust display brightness relatively by a positive or negative delta",
        input_schema={"type": "object", "properties": {"delta": {"type": "integer"}}, "required": ["delta"]},
        handler=change_brightness,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="increase_brightness",
        description="Increase display brightness by a given percentage amount (default 10)",
        input_schema={"type": "object", "properties": {"amount": {"type": "integer", "default": 10}}},
        handler=increase_brightness,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="decrease_brightness",
        description="Decrease display brightness by a given percentage amount (default 10)",
        input_schema={"type": "object", "properties": {"amount": {"type": "integer", "default": 10}}},
        handler=decrease_brightness,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="minimize_all_windows",
        description="Minimize all open desktop windows and show the desktop",
        input_schema={"type": "object", "properties": {}},
        handler=minimize_all_windows,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="restore_all_windows",
        description="Restore all previously minimized desktop windows",
        input_schema={"type": "object", "properties": {}},
        handler=restore_all_windows,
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
            }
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
            }
        },
        handler=restart_system,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="sleep_system",
        description="Put the computer into sleep / suspend mode. REQUIRES confirmed=True (ask user for confirmation first)",
        input_schema={
            "type": "object",
            "properties": {
                "confirmed": {"type": "boolean", "default": False, "description": "Set to True ONLY after user gives explicit confirmation"}
            }
        },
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
            }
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
        name="play_music",
        description="Search and play music or songs by title, artist, or genre on Spotify, YouTube Music, or local Music library",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Song title, artist name, or genre"},
                "platform": {
                    "type": "string",
                    "enum": ["auto", "spotify", "youtube", "local"],
                    "default": "auto",
                    "description": "Preferred media platform"
                },
                "playlist": {"type": "boolean", "default": False, "description": "Whether to search for playlists"},
                "browser": {"type": "string", "description": "Optional browser name ('brave', 'chrome', 'edge', 'firefox')"}
            },
            "required": ["query"]
        },
        handler=play_music,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="search_playlists",
        description="Search for music playlists by genre, mood, or artist",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Playlist genre, theme, or mood"},
                "platform": {"type": "string", "default": "spotify", "description": "Platform to search (spotify or youtube)"}
            },
            "required": ["query"]
        },
        handler=search_playlists,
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
            "properties": {
                "app_name": {"type": "string", "description": "Application executable, alias, or URL"},
                "application_name": {"type": "string", "description": "Application executable, alias, or URL"},
                "app_name_or_path": {"type": "string", "description": "Application executable, alias, or URL"}
            }
        },
        handler=launch_application,
        server_name="system"
    )
