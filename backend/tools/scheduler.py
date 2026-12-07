"""
FRIDAY Scheduler & Reminder Engine
APScheduler-based persistent reminders, timers, and alarms with Windows toast notifications and TTS alerts.
"""

import json
import logging
import os
import re
import threading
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
    # Play audible notification chime on Windows
    try:
        import winsound
        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
    except Exception:
        pass

    show_toast_notification("FRIDAY Alert", message)
    try:
        from backend.server.websocket_manager import broadcast_sync
        broadcast_sync("timer_expired", {"id": reminder_id, "message": message})
        broadcast_sync("reminder_alert", {"id": reminder_id, "message": message})
    except Exception:
        pass

    try:
        if 'assistant_scheduler' in globals():
            assistant_scheduler._on_job_completed(reminder_id)
    except Exception:
        pass


class AssistantScheduler:
    """Manages scheduled background jobs, reminders, and countdown timers with persistent disk storage."""

    def __init__(self, persistence_file: Optional[str] = None):
        self.scheduler = BackgroundScheduler(jobstores={'default': MemoryJobStore()})
        self.scheduler.start()
        self._job_metadata: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()
        self.persistence_file = persistence_file or os.environ.get(
            "FRIDAY_SCHEDULER_STORE",
            os.path.join("data", "scheduler_store.json")
        )
        self._load_persisted_jobs()
        logger.info(f"AssistantScheduler initialized with persistent store at {self.persistence_file}")

    def _save_persisted_jobs(self) -> None:
        """Atomically persist current active and paused jobs to disk."""
        if not self.persistence_file:
            return
        try:
            with self._lock:
                folder = os.path.dirname(os.path.abspath(self.persistence_file))
                os.makedirs(folder, exist_ok=True)
                tmp_file = f"{self.persistence_file}.tmp"
                with open(tmp_file, "w", encoding="utf-8") as f:
                    json.dump(self._job_metadata, f, indent=2)
                if os.path.exists(self.persistence_file):
                    os.replace(tmp_file, self.persistence_file)
                else:
                    os.rename(tmp_file, self.persistence_file)
        except Exception as e:
            logger.error(f"Failed to persist scheduler jobs to {self.persistence_file}: {e}")

    def _load_persisted_jobs(self) -> None:
        """Reload pending jobs from persistent storage on startup."""
        if not self.persistence_file or not os.path.exists(self.persistence_file):
            return
        try:
            with open(self.persistence_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                return

            now = datetime.now()
            rescheduled_count = 0
            for job_id, meta in list(data.items()):
                run_at_str = meta.get("run_at")
                if not run_at_str:
                    continue
                try:
                    run_at = datetime.fromisoformat(run_at_str)
                    if run_at.tzinfo is not None:
                        run_at = run_at.replace(tzinfo=None)
                except Exception:
                    continue

                is_paused = meta.get("is_paused", False)
                if is_paused:
                    # Keep paused state in metadata
                    self._job_metadata[job_id] = meta
                elif run_at > now:
                    # Reschedule unexpired job
                    self.scheduler.add_job(
                        _reminder_job_callback,
                        'date',
                        run_date=run_at,
                        args=[job_id, meta.get("message", "")],
                        id=job_id,
                        replace_existing=True
                    )
                    self._job_metadata[job_id] = meta
                    rescheduled_count += 1
                else:
                    logger.info(f"Purging scheduler job {job_id} that expired while offline: {meta.get('message')}")

            logger.info(f"Reloaded {rescheduled_count} active scheduler jobs from persistent store.")
            self._save_persisted_jobs()
        except Exception as e:
            logger.error(f"Error loading persisted scheduler jobs: {e}")

    def _on_job_completed(self, job_id: str) -> None:
        """Callback to remove expired job from persistent metadata."""
        if job_id in self._job_metadata:
            self._job_metadata.pop(job_id, None)
            self._save_persisted_jobs()

    def add_reminder(
        self,
        message: str,
        run_at: datetime,
        timer_type: str = "reminder",
        total_seconds: Optional[int] = None
    ) -> Dict[str, Any]:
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

        now = datetime.now()
        tot_sec = total_seconds if total_seconds is not None else max(1, int((run_at - now).total_seconds()))
        meta = {
            "id": job_id,
            "message": message,
            "total_seconds": tot_sec,
            "created_at": now.isoformat(),
            "run_at": run_at.isoformat(),
            "timer_type": timer_type
        }
        self._job_metadata[job_id] = meta
        self._save_persisted_jobs()

        # Broadcast live event to HUD
        try:
            from backend.server.websocket_manager import broadcast_sync
            broadcast_sync("timer_created", meta)
        except Exception:
            pass

        return {
            "success": True,
            "job_id": job_id,
            "message": f"Reminder set for {run_at.strftime('%Y-%m-%d %H:%M:%S')}",
            "run_at": run_at.isoformat(),
            "total_seconds": tot_sec,
            "timer_type": timer_type
        }

    def set_timer(self, message: str = "Timer", seconds: Optional[int] = None, **kwargs) -> Dict[str, Any]:
        """Set a timer for N seconds from now."""
        msg = str(message or kwargs.get("label") or kwargs.get("text") or "Timer").strip()
        sec = seconds or kwargs.get("duration_seconds") or kwargs.get("duration")
        if sec is None:
            dur_str = str(kwargs.get("time") or "").strip().lower()
            if "min" in dur_str or "m" in dur_str:
                nums = re.findall(r'\d+', dur_str)
                sec = int(nums[0]) * 60 if nums else 60
            elif "sec" in dur_str or "s" in dur_str:
                nums = re.findall(r'\d+', dur_str)
                sec = int(nums[0]) if nums else 30
            elif "hour" in dur_str or "h" in dur_str:
                nums = re.findall(r'\d+', dur_str)
                sec = int(nums[0]) * 3600 if nums else 3600
            else:
                sec = 60
        else:
            try:
                sec = int(sec)
            except Exception:
                sec = 60

        run_at = datetime.now() + timedelta(seconds=sec)
        res = self.add_reminder(
            message=msg,
            run_at=run_at,
            timer_type="timer",
            total_seconds=sec
        )
        res["message"] = f"Timer set for {sec} seconds ({msg})"
        return res

    @staticmethod
    def _normalize_duration_words(text: str) -> str:
        """Convert spoken number words (e.g. 'two minutes', 'half an hour') to digits."""
        import re
        s = text.strip().lower()
        s = re.sub(r"\bhalf\s+(?:an?\s+)?hour\b", "30 minutes", s)
        s = re.sub(r"\bquarter\s+(?:of\s+an?\s+)?hour\b", "15 minutes", s)
        s = re.sub(r"\b(?:a\s+)?couple\s+(?:of\s+)?", "2 ", s)
        s = re.sub(r"\b(?:a\s+)?few\s+", "3 ", s)
        s = re.sub(r"\b(?:a|an)\s+(?=(?:minute|minutes|min|hour|hours|hr|second|seconds|sec)\b)", "1 ", s)

        tens = {
            "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
            "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
        }
        ones = {
            "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
            "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
            "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
            "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
            "nineteen": 19,
        }
        # Compound tens+ones like "twenty five" or "twenty-five"
        compound_re = re.compile(
            r"\b(" + "|".join(tens.keys()) + r")[\s-]+(" + "|".join(k for k in ones if 1 <= ones[k] <= 9) + r")\b"
        )
        s = compound_re.sub(lambda m: str(tens[m.group(1)] + ones[m.group(2)]), s)
        all_words = {**tens, **ones}
        word_re = re.compile(r"\b(" + "|".join(all_words.keys()) + r")\b")
        s = word_re.sub(lambda m: str(all_words[m.group(1)]), s)
        return s

    def set_reminder(
        self,
        message: str = "Reminder",
        time_str: Optional[str] = None,
        seconds: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Set a reminder for a duration (e.g. 'in 10 minutes', '10m') or clock time (e.g. '5:00 PM')."""
        import re
        msg = str(message or kwargs.get("text") or kwargs.get("label") or "Reminder").strip()
        t_input = str(time_str or kwargs.get("time") or kwargs.get("duration") or kwargs.get("run_at") or "").strip().lower()

        # 1. Direct seconds passed
        sec_val = seconds or kwargs.get("duration_seconds")
        if sec_val is not None:
            try:
                sec_val = int(sec_val)
                run_at = datetime.now() + timedelta(seconds=sec_val)
                res = self.add_reminder(message=msg, run_at=run_at, timer_type="reminder", total_seconds=sec_val)
                res["message"] = f"Reminder set for {sec_val} seconds from now: {msg}"
                return res
            except Exception:
                pass

        # 2. Parse relative duration like "in 10 minutes", "in two minutes", "10m", "half an hour", "30s"
        dur_sec = None
        clean_dur = ""
        if t_input:
            clean_dur = re.sub(r'^(?:in\s+|after\s+)', '', t_input).strip()
            clean_dur_norm = self._normalize_duration_words(clean_dur)
            # minutes
            m_match = re.match(r'^(\d+(?:\.\d+)?)\s*(?:m|min|mins|minute|minutes)$', clean_dur_norm)
            if m_match:
                dur_sec = int(float(m_match.group(1)) * 60)
            else:
                # hours
                h_match = re.match(r'^(\d+(?:\.\d+)?)\s*(?:h|hr|hrs|hour|hours)$', clean_dur_norm)
                if h_match:
                    dur_sec = int(float(h_match.group(1)) * 3600)
                else:
                    # seconds
                    s_match = re.match(r'^(\d+(?:\.\d+)?)\s*(?:s|sec|secs|second|seconds)$', clean_dur_norm)
                    if s_match:
                        dur_sec = int(float(s_match.group(1)))

        if dur_sec is not None and dur_sec > 0:
            run_at = datetime.now() + timedelta(seconds=dur_sec)
            res = self.add_reminder(message=msg, run_at=run_at, timer_type="reminder", total_seconds=dur_sec)
            res["message"] = f"Reminder set for {clean_dur} from now: {msg}"
            return res

        # 3. If relative duration didn't match, try clock time format (e.g. "5:00 PM", "17:00", "5pm")
        if t_input:
            alarm_res = self.set_alarm(time_str=t_input, message=msg)
            if alarm_res.get("success"):
                alarm_res["timer_type"] = "reminder"
                alarm_res["message"] = f"Reminder set: {msg} ({alarm_res.get('message', '')})"
                return alarm_res

        # Fallback default: 10 minutes if no duration recognized
        default_sec = 600
        run_at = datetime.now() + timedelta(seconds=default_sec)
        res = self.add_reminder(message=msg, run_at=run_at, timer_type="reminder", total_seconds=default_sec)
        res["message"] = f"Reminder set for 10 minutes from now: {msg}"
        return res

    def set_alarm(self, time_str: Optional[str] = None, message: str = "Alarm", **kwargs) -> Dict[str, Any]:
        """Set an alarm for a specific clock time (e.g. '7:00 AM', '19:30', '8am')."""
        try:
            import re
            now = datetime.now()
            t_raw = str(time_str or kwargs.get("time") or kwargs.get("target_time") or kwargs.get("clock_time") or "").strip()
            msg = str(message or kwargs.get("label") or kwargs.get("text") or "Alarm").strip()
            clean_time = t_raw.lower()

            target_hour = None
            target_min = 0

            # Match 12-hour format: "7:30 am", "7:30pm", "7am", "7 pm"
            ampm_match = re.match(r'^(\d{1,2})(?::(\d{2}))?\s*(am|pm)$', clean_time)
            if ampm_match:
                hour = int(ampm_match.group(1))
                minute = int(ampm_match.group(2) or 0)
                period = ampm_match.group(3)
                if period == "pm" and hour < 12:
                    hour += 12
                elif period == "am" and hour == 12:
                    hour = 0
                target_hour = hour
                target_min = minute
            else:
                # 24-hour format: "19:30", "07:30", "7:30"
                h24_match = re.match(r'^(\d{1,2}):(\d{2})$', clean_time)
                if h24_match:
                    target_hour = int(h24_match.group(1))
                    target_min = int(h24_match.group(2))
                else:
                    # Bare hour: "7", "19"
                    h_match = re.match(r'^(\d{1,2})$', clean_time)
                    if h_match:
                        target_hour = int(h_match.group(1))
                        target_min = 0

            if target_hour is None or not (0 <= target_hour <= 23) or not (0 <= target_min <= 59):
                return {
                    "success": False,
                    "error": f"Invalid time format '{time_str}'. Supported formats: '7:00 AM', '19:30', '8am'."
                }

            run_at = now.replace(hour=target_hour, minute=target_min, second=0, microsecond=0)
            if run_at <= now:
                # Target time already passed today; schedule for tomorrow
                run_at += timedelta(days=1)

            res = self.add_reminder(message=message, run_at=run_at, timer_type="alarm")
            res["message"] = f"Alarm set for {run_at.strftime('%A, %b %d at %I:%M %p')}"
            return res
        except Exception as e:
            return {"success": False, "error": str(e)}

    def list_reminders(self) -> List[Dict[str, Any]]:
        """List all upcoming active reminders with full countdown telemetry."""
        jobs = []
        now = datetime.now()
        active_job_ids = set()
        for job in self.scheduler.get_jobs():
            active_job_ids.add(job.id)
            meta = self._job_metadata.get(job.id, {})
            is_paused = meta.get("is_paused", False)
            next_run = job.next_run_time

            if is_paused:
                rem = meta.get("remaining_seconds", 0)
            elif next_run:
                next_run_naive = next_run.replace(tzinfo=None) if next_run.tzinfo else next_run
                rem = max(0, int((next_run_naive - now).total_seconds()))
            else:
                rem = 0

            tot = meta.get("total_seconds", rem)
            jobs.append({
                "id": job.id,
                "next_run_time": next_run.isoformat() if next_run else None,
                "run_at": next_run.isoformat() if next_run else None,
                "message": meta.get("message") or (job.args[1] if len(job.args) > 1 else ""),
                "created_at": meta.get("created_at"),
                "total_seconds": max(tot, rem),
                "remaining_seconds": rem,
                "timer_type": meta.get("timer_type", "timer"),
                "is_paused": is_paused
            })

        # Purge stale metadata
        for j_id in list(self._job_metadata.keys()):
            if j_id not in active_job_ids:
                self._job_metadata.pop(j_id, None)

        return jobs

    def _find_job(self, target: Optional[str] = None) -> Optional[Any]:
        """Find an active job by ID, label, or get the most recent active job."""
        jobs = self.scheduler.get_jobs()
        if not jobs:
            return None
        if not target or target.strip().lower() in ("active", "current", "timer", "alarm", "this"):
            # Return latest added job
            return jobs[-1]

        t_clean = target.strip().lower()
        for j in jobs:
            if j.id == target:
                return j
            meta = self._job_metadata.get(j.id, {})
            msg = (meta.get("message") or (j.args[1] if len(j.args) > 1 else "")).lower()
            if t_clean in msg or t_clean in j.id.lower():
                return j
        return jobs[-1]

    def cancel_timer(self, target: Optional[str] = None) -> Dict[str, Any]:
        """Cancel an active timer/alarm by target label, ID, or cancel the active one."""
        jobs = self.scheduler.get_jobs()
        if not jobs:
            return {"success": False, "message": "No active timers or alarms are currently running."}

        t_clean = (target or "").strip().lower()
        if t_clean in ("all", "both", "every", "all timers", "all reminders", "all alarms"):
            count = len(jobs)
            for j in jobs:
                self.cancel_reminder(j.id)
            return {"success": True, "message": f"Cancelled all {count} active timers."}

        job = self._find_job(target)
        if not job:
            return {"success": False, "message": f"Could not find an active timer matching '{target}'."}

        job_id = job.id
        meta = self._job_metadata.get(job_id, {})
        label = meta.get("message") or "Timer"
        return self.cancel_reminder(job_id)

    def cancel_alarm(
        self,
        target: Optional[str] = None,
        alarm_id: Optional[str] = None,
        label: Optional[str] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """Cancel an active alarm (or all alarms if target='all')."""
        jobs = self.scheduler.get_jobs()
        alarm_jobs = [
            j for j in jobs
            if self._job_metadata.get(j.id, {}).get("timer_type") == "alarm"
        ]
        if not alarm_jobs:
            return {"success": False, "message": "No active alarms are currently scheduled."}

        query = (alarm_id or target or label or "").strip().lower()
        if query == "all":
            count = len(alarm_jobs)
            for j in alarm_jobs:
                self.cancel_reminder(j.id)
            return {"success": True, "message": f"Cancelled all {count} active alarms."}

        matched = None
        if query and query not in ("active", "current", "alarm", "this"):
            for j in alarm_jobs:
                msg = (self._job_metadata.get(j.id, {}).get("message") or "").lower()
                if j.id.lower() == query or query in msg:
                    matched = j
                    break
        if matched is None:
            matched = alarm_jobs[-1]

        msg = self._job_metadata.get(matched.id, {}).get("message", "Alarm")
        self.cancel_reminder(matched.id)
        return {"success": True, "message": f"Cancelled alarm: {msg}"}

    def schedule_recurring_task(
        self,
        schedule: str = "",
        message: str = "",
        label: Optional[str] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """Schedule a recurring cron or interval task (e.g. '0 9 * * 1-5', 'every day at 8am', 'every 30 minutes')."""
        from apscheduler.triggers.cron import CronTrigger
        from apscheduler.triggers.interval import IntervalTrigger

        sched_raw = (schedule or kwargs.get("cron") or kwargs.get("cron_expression") or "").strip()
        msg = (message or kwargs.get("command") or label or "Scheduled task").strip()
        if not sched_raw:
            return {"success": False, "error": "Schedule expression is required (e.g. 'every day at 8am' or '0 9 * * *')."}

        trigger = None
        s_low = sched_raw.lower()

        # 1. Standard 5-field cron expression
        fields = sched_raw.split()
        if len(fields) == 5 and all(re.match(r"^[0-9\*/,\-]+$", f) for f in fields):
            try:
                trigger = CronTrigger.from_crontab(sched_raw)
            except Exception as ex:
                return {"success": False, "error": f"Invalid cron expression '{sched_raw}': {ex}"}

        # 2. Interval phrases: "every 30 minutes", "every hour", "every 2 hours"
        if trigger is None:
            m_int = re.search(r"every\s+(\d+)?\s*(minute|min|hour|hr|second|sec)s?", s_low)
            if m_int:
                qty = int(m_int.group(1) or 1)
                unit = m_int.group(2)
                if unit.startswith("sec"):
                    trigger = IntervalTrigger(seconds=max(10, qty))
                elif unit.startswith("min"):
                    trigger = IntervalTrigger(minutes=max(1, qty))
                else:
                    trigger = IntervalTrigger(hours=max(1, qty))

        # 3. Daily / weekday time phrases: "every day at 8am", "every weekday at 9:30 am"
        if trigger is None:
            m_time = re.search(r"(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*(am|pm)?", s_low)
            if m_time:
                hr = int(m_time.group(1))
                mn = int(m_time.group(2) or 0)
                ampm = m_time.group(3)
                if ampm == "pm" and hr < 12:
                    hr += 12
                elif ampm == "am" and hr == 12:
                    hr = 0
                dow = "mon-fri" if ("weekday" in s_low or "workday" in s_low) else "*"
                trigger = CronTrigger(hour=hr % 24, minute=mn % 60, day_of_week=dow)

        if trigger is None:
            return {"success": False, "error": f"Could not parse recurring schedule '{sched_raw}'."}

        job_id = f"cron_{int(datetime.now().timestamp())}_{threading.get_ident() % 10000}"
        self.scheduler.add_job(
            _reminder_job_callback,
            trigger=trigger,
            id=job_id,
            args=[job_id, msg],
            replace_existing=True,
        )
        self._job_metadata[job_id] = {
            "id": job_id,
            "message": msg,
            "schedule": sched_raw,
            "timer_type": "recurring",
            "created_at": datetime.now().isoformat(),
            "is_paused": False,
        }
        return {
            "success": True,
            "job_id": job_id,
            "schedule": sched_raw,
            "message": f"Scheduled recurring task '{msg}' ({sched_raw}).",
        }

    def list_recurring_tasks(self) -> Dict[str, Any]:
        """List all active recurring scheduled tasks."""
        tasks = []
        for j in self.scheduler.get_jobs():
            meta = self._job_metadata.get(j.id, {})
            if meta.get("timer_type") == "recurring":
                tasks.append({
                    "id": j.id,
                    "message": meta.get("message", ""),
                    "schedule": meta.get("schedule", ""),
                    "next_run_time": j.next_run_time.isoformat() if j.next_run_time else None,
                })
        return {
            "success": True,
            "count": len(tasks),
            "tasks": tasks,
            "message": f"You have {len(tasks)} recurring task(s)." if tasks else "No recurring tasks scheduled.",
        }

    def cancel_recurring_task(self, target: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """Cancel a recurring task by label, ID, or 'all'."""
        rec_jobs = [
            j for j in self.scheduler.get_jobs()
            if self._job_metadata.get(j.id, {}).get("timer_type") == "recurring"
        ]
        if not rec_jobs:
            return {"success": False, "message": "No recurring tasks are currently scheduled."}
        q = (target or kwargs.get("job_id") or "").strip().lower()
        if q == "all":
            for j in rec_jobs:
                self.cancel_reminder(j.id)
            return {"success": True, "message": f"Cancelled all {len(rec_jobs)} recurring tasks."}
        matched = next(
            (j for j in rec_jobs if j.id.lower() == q or q in (self._job_metadata.get(j.id, {}).get("message") or "").lower()),
            rec_jobs[-1],
        )
        msg = self._job_metadata.get(matched.id, {}).get("message", "Recurring task")
        self.cancel_reminder(matched.id)
        return {"success": True, "message": f"Cancelled recurring task: {msg}"}

    def pause_timer(self, target: Optional[str] = None) -> Dict[str, Any]:
        """Pause a running timer/alarm countdown."""
        job = self._find_job(target)
        if not job:
            return {"success": False, "message": "No active timers found to pause."}

        meta = self._job_metadata.get(job.id, {})
        if meta.get("is_paused"):
            return {"success": True, "message": f"Timer '{meta.get('message', 'Timer')}' is already paused."}

        now = datetime.now()
        next_run = job.next_run_time
        if next_run:
            next_run_naive = next_run.replace(tzinfo=None) if next_run.tzinfo else next_run
            rem = max(0, int((next_run_naive - now).total_seconds()))
        else:
            rem = meta.get("remaining_seconds", 0)

        try:
            job.pause()
            meta["is_paused"] = True
            meta["remaining_seconds"] = rem
            self._job_metadata[job.id] = meta
            self._save_persisted_jobs()

            try:
                from backend.server.websocket_manager import broadcast_sync
                broadcast_sync("timer_paused", {"id": job.id, "remaining_seconds": rem, "is_paused": True})
            except Exception:
                pass

            return {
                "success": True,
                "job_id": job.id,
                "message": f"Paused timer '{meta.get('message', 'Timer')}' with {rem} seconds remaining.",
                "remaining_seconds": rem,
                "is_paused": True
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def resume_timer(self, target: Optional[str] = None) -> Dict[str, Any]:
        """Resume a paused timer/alarm countdown."""
        job = self._find_job(target)
        if not job:
            return {"success": False, "message": "No active timers found to resume."}

        meta = self._job_metadata.get(job.id, {})
        if not meta.get("is_paused"):
            return {"success": True, "message": f"Timer '{meta.get('message', 'Timer')}' is already running."}

        rem = max(1, meta.get("remaining_seconds", 60))
        new_run_at = datetime.now() + timedelta(seconds=rem)

        try:
            job.modify(next_run_time=new_run_at)
            job.resume()
            meta["is_paused"] = False
            meta["run_at"] = new_run_at.isoformat()
            self._job_metadata[job.id] = meta
            self._save_persisted_jobs()

            try:
                from backend.server.websocket_manager import broadcast_sync
                broadcast_sync("timer_resumed", {
                    "id": job.id,
                    "run_at": new_run_at.isoformat(),
                    "remaining_seconds": rem,
                    "is_paused": False
                })
            except Exception:
                pass

            return {
                "success": True,
                "job_id": job.id,
                "message": f"Resumed timer '{meta.get('message', 'Timer')}'. {rem} seconds remaining.",
                "remaining_seconds": rem,
                "run_at": new_run_at.isoformat(),
                "is_paused": False
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def format_active_timers_summary(self) -> Dict[str, Any]:
        """Return active timers/reminders along with a natural spoken summary."""
        items = self.list_reminders()
        if not items:
            return {
                "success": True,
                "timers": [],
                "count": 0,
                "message": "You have no active timers or reminders.",
            }
        parts = []
        for item in items:
            label = item.get("message") or item.get("timer_type", "Timer").title()
            rem = int(item.get("remaining_seconds", 0))
            mins, secs = divmod(rem, 60)
            hrs, mins = divmod(mins, 60)
            if hrs:
                t_str = f"{hrs}h {mins}m"
            elif mins:
                t_str = f"{mins}m {secs}s" if secs else f"{mins} minute{'s' if mins != 1 else ''}"
            else:
                t_str = f"{secs} seconds"
            paused_tag = " (paused)" if item.get("is_paused") else ""
            parts.append(f"{label} ({t_str} left{paused_tag})")
        return {
            "success": True,
            "timers": items,
            "count": len(items),
            "message": f"You have {len(items)} active timer{'s' if len(items) != 1 else ''}: " + ", ".join(parts) + ".",
        }

    def cancel_reminder(self, job_id: Optional[str] = None, target: Optional[str] = None) -> Dict[str, Any]:
        """Cancel a reminder by job ID, or fall back to label/active/all matching."""
        if not job_id or not self.scheduler.get_job(job_id):
            return self.cancel_timer(target=target or job_id)
        try:
            self.scheduler.remove_job(job_id)
            meta = self._job_metadata.pop(job_id, {})
            self._save_persisted_jobs()
            label = meta.get("message") or "Timer"
            try:
                from backend.server.websocket_manager import broadcast_sync
                broadcast_sync("timer_cancelled", {"id": job_id})
            except Exception:
                pass
            return {"success": True, "message": f"Cancelled {label}."}
        except Exception as e:
            return {"success": False, "error": str(e)}


# Global instance
assistant_scheduler = AssistantScheduler()

# Module-level convenience wrappers
def set_timer(message: str, seconds: int) -> Dict[str, Any]:
    return assistant_scheduler.set_timer(message=message, seconds=seconds)

def set_alarm(time_str: str, message: str = "Alarm") -> Dict[str, Any]:
    return assistant_scheduler.set_alarm(time_str=time_str, message=message)

def set_reminder(message: str = "Reminder", time_str: Optional[str] = None, seconds: Optional[int] = None, **kwargs) -> Dict[str, Any]:
    return assistant_scheduler.set_reminder(message=message, time_str=time_str, seconds=seconds, **kwargs)

def list_reminders() -> List[Dict[str, Any]]:
    return assistant_scheduler.list_reminders()

def list_timers() -> Dict[str, Any]:
    return assistant_scheduler.format_active_timers_summary()

def cancel_reminder(job_id: Optional[str] = None, target: Optional[str] = None) -> Dict[str, Any]:
    return assistant_scheduler.cancel_reminder(job_id=job_id, target=target)

def cancel_timer(target: Optional[str] = None) -> Dict[str, Any]:
    return assistant_scheduler.cancel_timer(target=target)

def pause_timer(target: Optional[str] = None) -> Dict[str, Any]:
    return assistant_scheduler.pause_timer(target=target)

def resume_timer(target: Optional[str] = None) -> Dict[str, Any]:
    return assistant_scheduler.resume_timer(target=target)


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
        name="set_alarm",
        description="Set an alarm for a specific clock time (e.g. '7:00 AM', '18:30') with an alert message",
        input_schema={
            "type": "object",
            "properties": {
                "time_str": {"type": "string", "description": "Target clock time such as '7:00 AM', '19:30', or '8am'"},
                "message": {"type": "string", "description": "Alarm label or reminder message", "default": "Alarm"}
            },
            "required": ["time_str"]
        },
        handler=assistant_scheduler.set_alarm,
        server_name="scheduler"
    )
    bridge.register_manual_tool(
        name="set_reminder",
        description="Set a reminder for a specific duration (e.g. 'in 10 minutes', '10m') or clock time (e.g. '5:00 PM') with a notification message",
        input_schema={
            "type": "object",
            "properties": {
                "message": {"type": "string", "description": "What to remind the user about"},
                "time_str": {"type": "string", "description": "Duration or target clock time (e.g. 'in 10 minutes', '5 PM', '10m')"},
                "seconds": {"type": "integer", "description": "Optional duration in seconds"}
            },
            "required": ["message"]
        },
        handler=assistant_scheduler.set_reminder,
        server_name="scheduler"
    )
    bridge.register_manual_tool(
        name="create_reminder",
        description="Alias for set_reminder",
        input_schema={
            "type": "object",
            "properties": {
                "message": {"type": "string", "description": "What to remind the user about"},
                "time_str": {"type": "string", "description": "Duration or target clock time"},
                "seconds": {"type": "integer", "description": "Optional duration in seconds"}
            },
            "required": ["message"]
        },
        handler=assistant_scheduler.set_reminder,
        server_name="scheduler"
    )
    bridge.register_manual_tool(
        name="cancel_timer",
        description="Cancel or stop a running timer, alarm, or countdown. Optionally pass timer name or omit to cancel active timer.",
        input_schema={
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "Optional name, message, ID of the timer, or 'all'", "default": "active"}
            }
        },
        handler=assistant_scheduler.cancel_timer,
        server_name="scheduler"
    )
    bridge.register_manual_tool(
        name="cancel_alarm",
        description="Cancel a scheduled alarm by label, ID, 'all', or omit to cancel the most recent active alarm.",
        input_schema={
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "Optional alarm label, ID, or 'all'"}
            }
        },
        handler=assistant_scheduler.cancel_alarm,
        server_name="scheduler"
    )
    bridge.register_manual_tool(
        name="pause_timer",
        description="Pause an active running countdown timer.",
        input_schema={
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "Optional name or ID of the timer to pause", "default": "active"}
            }
        },
        handler=assistant_scheduler.pause_timer,
        server_name="scheduler"
    )
    bridge.register_manual_tool(
        name="resume_timer",
        description="Resume a paused countdown timer.",
        input_schema={
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "Optional name or ID of the timer to resume", "default": "active"}
            }
        },
        handler=assistant_scheduler.resume_timer,
        server_name="scheduler"
    )
    bridge.register_manual_tool(
        name="list_timers",
        description="List all active timers, alarms, and reminders with remaining time",
        input_schema={"type": "object", "properties": {}},
        handler=assistant_scheduler.format_active_timers_summary,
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
        description="Cancel a scheduled reminder or timer by its ID, label, 'all', or omit to cancel the active one",
        input_schema={
            "type": "object",
            "properties": {
                "job_id": {"type": "string", "description": "Optional job ID"},
                "target": {"type": "string", "description": "Optional label, 'all', or 'active'"}
            }
        },
        handler=assistant_scheduler.cancel_reminder,
        server_name="scheduler"
    )
    bridge.register_manual_tool(
        name="schedule_recurring_task",
        description="Schedule a recurring cron or interval reminder/task (e.g. 'every day at 8am', 'every 30 minutes', '0 9 * * 1-5')",
        input_schema={
            "type": "object",
            "properties": {
                "schedule": {"type": "string", "description": "Cron expression or natural schedule phrase"},
                "message": {"type": "string", "description": "Task or reminder message"},
                "label": {"type": "string"},
            },
            "required": ["schedule", "message"]
        },
        handler=assistant_scheduler.schedule_recurring_task,
        server_name="scheduler"
    )
    bridge.register_manual_tool(
        name="list_recurring_tasks",
        description="List all active recurring scheduled tasks",
        input_schema={"type": "object", "properties": {}},
        handler=assistant_scheduler.list_recurring_tasks,
        server_name="scheduler"
    )
    bridge.register_manual_tool(
        name="cancel_recurring_task",
        description="Cancel a recurring scheduled task by label, ID, or 'all'",
        input_schema={
            "type": "object",
            "properties": {"target": {"type": "string"}}
        },
        handler=assistant_scheduler.cancel_recurring_task,
        server_name="scheduler"
    )
