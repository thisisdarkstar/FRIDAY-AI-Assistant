"""
FRIDAY Native Desktop Toast Notification Tools
Sends rich Windows Toast notifications to the desktop Action Center.
"""

import logging
import subprocess
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


def send_desktop_toast(title: str, message: str, **kwargs) -> Dict[str, Any]:
    """
    Send a native Windows Toast notification to the desktop screen using PowerShell WinRT API or win10toast.
    """
    try:
        clean_title = str(title).replace('"', '`"').replace("'", "''")
        clean_msg = str(message).replace('"', '`"').replace("'", "''")

        # Use PowerShell WinRT Toast Notification
        ps_script = f"""
        [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null
        $template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02)
        $toastXml = [xml]$template.GetXml()
        $toastXml.GetElementsByTagName('text')[0].AppendChild($toastXml.CreateTextNode('{clean_title}')) > $null
        $toastXml.GetElementsByTagName('text')[1].AppendChild($toastXml.CreateTextNode('{clean_msg}')) > $null
        $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
        $xml.LoadXml($toastXml.OuterXml)
        $toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
        [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('FRIDAY AI Assistant').Show($toast)
        """

        try:
            subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], timeout=5, capture_output=True)
            return {"success": True, "message": f"Sent desktop toast: '{title}'", "title": title}
        except Exception:
            # Fallback to win10toast
            try:
                from win10toast import ToastNotifier
                toaster = ToastNotifier()
                toaster.show_toast(title, message, duration=5, threaded=True)
                return {"success": True, "message": f"Sent desktop toast via win10toast: '{title}'", "title": title}
            except Exception as e:
                logger.error(f"Error sending toast: {e}")
                return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": str(e)}


def register_notification_tools(bridge: Any) -> None:
    """Register Notification tools into MCP bridge."""
    bridge.register_manual_tool(
        name="send_desktop_toast",
        description="Send a native Windows notification toast banner on the user's desktop screen",
        input_schema={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Notification title"},
                "message": {"type": "string", "description": "Notification body message"}
            },
            "required": ["title", "message"]
        },
        handler=send_desktop_toast,
        server_name="notifications"
    )
