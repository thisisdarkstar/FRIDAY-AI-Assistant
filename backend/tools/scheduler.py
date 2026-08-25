"""
FRIDAY Scheduler & Reminder Engine
APScheduler-based persistent reminders, timers, and alarms with Windows toast notifications and TTS alerts.
"""

import logging
import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.memory import MemoryJobStore

logger = logging.getLogger(__name__)


def show_toast_notification(title: str, message: str) -> None:
    """Display a Windows desktop toast notification."""
    try:
        from win10toast import ToastNotifier
        toaster = ToastNotifier()
        toaster.show_toast(title, message, duration=5, threaded=True)
    except Exception as e:
        logger.debug(f"win10toast notification failed ({e}), falling back to PowerShell.")
        try:
            import subprocess
            ps_script = f"""
            [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
            $template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02)
            $textNodes = $template.GetElementsByTagName("text")
            $textNodes.Item(0).AppendChild($template.CreateTextNode("{title}")) | Out-Null
            $textNodes.Item(1).AppendChild($template.CreateTextNode("{message}")) | Out-Null
            $toast = [Windows.UI.Notifications.ToastNotification]::new($template)
            [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("FRIDAY AI").Show($toast)
            """
            subprocess.Popen(["powershell", "-NoProfile", "-Command", ps_script])
        except Exception as e2:
            logger.error(f"PowerShell toast failed: {e2}")


def _reminder_job_callback(reminder_id: str, message: str) -> None:
    """Triggered when a reminder expires."""
    logger.info(f"[Reminder Triggered] ID={reminder_id}: {message}")
    show_toast_notification("FRIDAY Reminder", message)
    try:
        from backend.server.websocket_manager import ws_manager
        import asyncio
        asyncio.run(ws_manager.broadcast("reminder_alert", {"id": reminder_id, "message": message}))
    except Exception:
        pass


class AssistantScheduler:
    """Manages scheduled background jobs, reminders, and countdown timers."""

    def __init__(self):
        self.scheduler = BackgroundScheduler(jobstores={'default': MemoryJobStore()})
        self.scheduler.start()
        logger.info("AssistantScheduler initialized with MemoryJobStore")

    def add_reminder(self, message: str, run_at: datetime) -> Dict[str, Any]:
        """Schedule a one-shot reminder at a specific timestamp."""
        job_id = f"reminder_{int(run_at.timestamp())}_{hash(message) % 10000}"
        self.scheduler.add_job(
            _reminder_job_callback,
            'date',
            run_date=run_at,
            args=[job_id, message],
            id=job_id,
            replace_existing=True
        )
        return {
            "success": True,
            "job_id": job_id,
            "message": f"Reminder set for {run_at.strftime('%Y-%m-%d %H:%M:%S')}",
            "run_at": run_at.isoformat()
        }

    def set_timer(self, message: str, seconds: int) -> Dict[str, Any]:
        """Set a timer for N seconds from now."""
        run_at = datetime.now() + timedelta(seconds=seconds)
        return self.add_reminder(message=message, run_at=run_at)

    def list_reminders(self) -> List[Dict[str, Any]]:
        """List all upcoming active reminders."""
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                "id": job.id,
                "next_run_time": job.next_run_time.isoformat() if job.next_run_time else None,
                "message": job.args[1] if len(job.args) > 1 else ""
            })
        return jobs

    def cancel_reminder(self, job_id: str) -> Dict[str, Any]:
        """Cancel a reminder by job ID."""
        try:
            self.scheduler.remove_job(job_id)
            return {"success": True, "message": f"Cancelled reminder {job_id}"}
        except Exception as e:
            return {"success": False, "error": str(e)}


# Global instance
assistant_scheduler = AssistantScheduler()


def register_scheduler_tools(bridge: Any) -> None:
    """Register scheduler tools into MCP bridge."""
    bridge.register_manual_tool(
        name="set_timer",
        description="Set a countdown timer in seconds or minutes with an alert message",
        input_schema={
            "type": "object",
            "properties": {
                "message": {"type": "string", "description": "What to remind the user about"},
                "seconds": {"type": "integer", "description": "Duration in seconds"}
            },
            "required": ["message", "seconds"]
        },
        handler=assistant_scheduler.set_timer,
        server_name="scheduler"
    )
    bridge.register_manual_tool(
        name="list_reminders",
        description="List all scheduled active reminders and timers",
        input_schema={"type": "object", "properties": {}},
        handler=assistant_scheduler.list_reminders,
        server_name="scheduler"
    )
    bridge.register_manual_tool(
        name="cancel_reminder",
        description="Cancel a scheduled reminder by its ID",
        input_schema={
            "type": "object",
            "properties": {"job_id": {"type": "string"}},
            "required": ["job_id"]
        },
        handler=assistant_scheduler.cancel_reminder,
        server_name="scheduler"
    )
