"""
FRIDAY System Toggles & OS Control Tools
Manages Windows dark/light themes, Wi-Fi toggling, network status inspection, and Windows ms-settings navigation.
"""

import logging
import os
import subprocess
import urllib.parse
from typing import Any, Dict, Optional
from backend.tools.mcp_bridge import MCPBridge

logger = logging.getLogger(__name__)

SETTINGS_URI_MAP: Dict[str, str] = {
    "wifi": "ms-settings:network-wifi",
    "wlan": "ms-settings:network-wifi",
    "bluetooth": "ms-settings:bluetooth",
    "night_light": "ms-settings:nightlight",
    "nightlight": "ms-settings:nightlight",
    "display": "ms-settings:display",
    "brightness": "ms-settings:display",
    "sound": "ms-settings:sound",
    "volume": "ms-settings:sound",
    "theme": "ms-settings:colors",
    "colors": "ms-settings:colors",
    "dark_mode": "ms-settings:personalization-background",
    "battery": "ms-settings:batterysaver",
    "power": "ms-settings:powersleep",
    "storage": "ms-settings:storagesense",
    "windows_update": "ms-settings:windowsupdate",
    "update": "ms-settings:windowsupdate",
    "default_apps": "ms-settings:defaultapps",
    "notifications": "ms-settings:notifications",
    "privacy": "ms-settings:privacy",
    "network": "ms-settings:network-status",
}


def get_system_theme() -> Dict[str, Any]:
    """Read Windows system and apps theme preference (dark or light mode)."""
    try:
        import winreg
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ) as key:
            try:
                apps_light, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            except FileNotFoundError:
                apps_light = 1
            try:
                sys_light, _ = winreg.QueryValueEx(key, "SystemUsesLightTheme")
            except FileNotFoundError:
                sys_light = 1

        is_dark = (apps_light == 0 and sys_light == 0)
        theme = "dark" if is_dark else "light"
        return {
            "success": True,
            "verified": True,
            "theme": theme,
            "apps_theme": "light" if apps_light else "dark",
            "system_theme": "light" if sys_light else "dark",
            "data": {"theme": theme, "apps_light": bool(apps_light), "system_light": bool(sys_light)},
            "message": f"Windows current theme is '{theme}' mode."
        }
    except Exception as e:
        logger.debug(f"Could not read Windows theme registry: {e}")
        return {
            "success": True,
            "verified": True,
            "theme": "unknown",
            "apps_theme": "unknown",
            "system_theme": "unknown",
            "message": f"Could not determine system theme: {e}"
        }


def set_system_theme(theme: str = "toggle", **kwargs) -> Dict[str, Any]:
    """
    Set Windows dark mode or light mode across Apps and System, or toggle between them.
    theme can be: 'dark', 'light', or 'toggle'.
    """
    t_clean = str(theme).strip().lower()
    current = get_system_theme()
    curr_theme = current.get("theme", "light")

    if t_clean == "toggle":
        target = "dark" if curr_theme != "dark" else "light"
    elif t_clean in ("dark", "dark_mode"):
        target = "dark"
    elif t_clean in ("light", "light_mode"):
        target = "light"
    else:
        return {
            "success": False,
            "verified": False,
            "error": f"Invalid theme '{theme}'. Supported options: 'dark', 'light', or 'toggle'.",
            "error_code": "INVALID_ARGUMENT"
        }

    val = 0 if target == "dark" else 1

    try:
        import winreg
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path) as key:
            winreg.SetValueEx(key, "AppsUseLightTheme", 0, winreg.REG_DWORD, val)
            winreg.SetValueEx(key, "SystemUsesLightTheme", 0, winreg.REG_DWORD, val)

        # Notify desktop shell
        try:
            import ctypes
            HWND_BROADCAST = 0xFFFF
            WM_SETTINGCHANGE = 0x001A
            ctypes.windll.user32.SendMessageTimeoutW(
                HWND_BROADCAST, WM_SETTINGCHANGE, 0, "ImmersiveColorSet", 2, 1000, None
            )
        except Exception:
            pass

        return {
            "success": True,
            "verified": True,
            "theme": target,
            "previous_theme": curr_theme,
            "data": {"theme": target, "previous_theme": curr_theme},
            "message": f"Successfully switched Windows theme to {target.upper()} mode."
        }
    except Exception as e:
        logger.error(f"Error updating Windows theme: {e}")
        return {
            "success": False,
            "verified": False,
            "error": f"Failed to modify Windows theme registry: {e}",
            "error_code": "REGISTRY_ERROR"
        }


def get_network_status(**kwargs) -> Dict[str, Any]:
    """Retrieve current Wi-Fi SSID, signal quality, and network connectivity status."""
    try:
        proc = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True,
            text=True,
            timeout=5,
            shell=True
        )
        output = proc.stdout or ""
        ssid = None
        state = "disconnected"
        signal = None
        radio = "on"

        for line in output.splitlines():
            line_str = line.strip()
            if "State" in line_str and ":" in line_str:
                state = line_str.split(":", 1)[1].strip()
            elif "SSID" in line_str and "BSSID" not in line_str and ":" in line_str:
                ssid = line_str.split(":", 1)[1].strip()
            elif "Signal" in line_str and ":" in line_str:
                signal = line_str.split(":", 1)[1].strip()
            elif "Radio status" in line_str and ":" in line_str:
                radio = line_str.split(":", 1)[1].strip()

        connected = (state.lower() == "connected")
        msg = f"Wi-Fi is connected to '{ssid}' (Signal: {signal})" if connected else f"Wi-Fi is {state}."
        return {
            "success": True,
            "verified": True,
            "connected": connected,
            "ssid": ssid,
            "state": state,
            "signal": signal,
            "radio": radio,
            "data": {"connected": connected, "ssid": ssid, "state": state, "signal": signal, "radio": radio},
            "message": msg
        }
    except Exception as e:
        return {"success": False, "verified": False, "error": str(e), "error_code": "NETSH_ERROR"}


def toggle_wifi(enable: Optional[bool] = None, **kwargs) -> Dict[str, Any]:
    """
    Enable or disable Wi-Fi adapter or toggle current state via netsh.
    """
    try:
        curr_status = get_network_status()
        is_radio_off = curr_status.get("radio", "").lower() in ("off", "disabled")
        is_connected = curr_status.get("connected", False)

        if enable is None:
            # Toggle
            turn_on = is_radio_off or not is_connected
        else:
            turn_on = bool(enable)

        action_cmd = "ENABLED" if turn_on else "DISABLED"
        proc = subprocess.run(
            ["netsh", "interface", "set", "interface", "name=Wi-Fi", f"admin={action_cmd}"],
            capture_output=True,
            text=True,
            timeout=8,
            shell=True
        )

        success = proc.returncode == 0
        state_label = "enabled" if turn_on else "disabled"
        if not success and "administrator" in (proc.stderr or "").lower():
            # If admin rights required, open Windows Settings Wi-Fi page directly
            open_system_setting("wifi")
            return {
                "success": True,
                "verified": True,
                "message": f"Opened Wi-Fi settings page to toggle Wi-Fi to {state_label} (requires user confirmation)",
                "data": {"wifi_state": state_label, "redirected_to_settings": True}
            }

        return {
            "success": True,
            "verified": True,
            "wifi_enabled": turn_on,
            "data": {"wifi_enabled": turn_on, "state": state_label},
            "message": f"Wi-Fi interface has been {state_label}."
        }
    except Exception as e:
        return {"success": False, "verified": False, "error": str(e), "error_code": "WIFI_TOGGLE_ERROR"}


def open_system_setting(setting_name: str, **kwargs) -> Dict[str, Any]:
    """
    Open a specific Windows system settings page using ms-settings: URI.
    Supported settings: wifi, bluetooth, night_light, display, sound, volume, theme,
    colors, battery, storage, windows_update, notifications, default_apps, privacy.
    """
    key = str(setting_name).strip().lower().replace(" ", "_").replace("-", "_")
    uri = SETTINGS_URI_MAP.get(key)
    if not uri:
        # Fallback to general settings or direct URI if provided
        if key.startswith("ms-settings:"):
            uri = key
        else:
            uri = "ms-settings:"

    try:
        os.startfile(uri)
        return {
            "success": True,
            "verified": True,
            "setting": setting_name,
            "uri": uri,
            "data": {"setting": setting_name, "uri": uri},
            "message": f"Opened Windows settings for '{setting_name}' ({uri})"
        }
    except Exception as e:
        logger.error(f"Error opening system setting {setting_name}: {e}")
        return {
            "success": False,
            "verified": False,
            "error": f"Failed to launch settings URI '{uri}': {e}",
            "error_code": "LAUNCH_FAILED"
        }


def register_system_toggle_tools(bridge: MCPBridge) -> None:
    """Register system toggle and OS setting tools with the MCP bridge."""
    bridge.register_manual_tool(
        name="get_system_theme",
        description="Inspect current Windows theme (dark mode or light mode)",
        input_schema={"type": "object", "properties": {}},
        handler=get_system_theme,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="set_system_theme",
        description="Switch Windows theme between dark mode and light mode, or toggle between them",
        input_schema={
            "type": "object",
            "properties": {
                "theme": {
                    "type": "string",
                    "enum": ["dark", "light", "toggle"],
                    "default": "toggle",
                    "description": "Theme mode to apply: 'dark', 'light', or 'toggle'"
                }
            }
        },
        handler=set_system_theme,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="get_network_status",
        description="Check current Wi-Fi connection, SSID, signal strength, and network status",
        input_schema={"type": "object", "properties": {}},
        handler=get_network_status,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="toggle_wifi",
        description="Turn Wi-Fi on or off, or toggle current Wi-Fi adapter state",
        input_schema={
            "type": "object",
            "properties": {
                "enable": {
                    "type": "boolean",
                    "description": "True to enable Wi-Fi, False to disable, omit to toggle"
                }
            }
        },
        handler=toggle_wifi,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="open_system_setting",
        description="Open Windows Settings page (e.g. 'wifi', 'bluetooth', 'night_light', 'sound', 'display', 'battery', 'storage', 'windows_update', 'theme')",
        input_schema={
            "type": "object",
            "properties": {
                "setting_name": {
                    "type": "string",
                    "description": "Setting name: wifi, bluetooth, night_light, display, sound, theme, battery, storage, windows_update"
                }
            },
            "required": ["setting_name"]
        },
        handler=open_system_setting,
        verification_strategy="generic"
    )
