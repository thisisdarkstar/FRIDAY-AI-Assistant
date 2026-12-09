---
name: reminders_and_timers
description: List, inspect, and cancel reminders, alarms, timers, or recurring tasks by looking up IDs/labels first.
triggers:
  - cancel the reminder
  - cancel reminder
  - delete reminder
  - remove reminder
  - cancel the timer
  - cancel timers
  - stop the timer
  - list reminders
  - list timers
  - recurring task
tools:
  - list_reminders
  - list_timers
  - cancel_reminder
  - cancel_timer
  - cancel_alarm
  - list_recurring_tasks
  - cancel_recurring_task
escalate: false
---

1. When asked to cancel or delete a **specific** reminder, timer, or alarm by name/topic:
   - First call `list_reminders()` or `list_timers()` to find its exact `job_id` or label.
   - Then call `cancel_reminder(job_id=...)` / `cancel_timer(target=...)` / `cancel_alarm(target=...)` using the matched ID or label.
2. When asked to cancel **all** reminders or timers, pass `target="all"`.
3. When asked to list active timers/reminders, call `list_timers()` or `list_reminders()` and summarize the remaining time and labels clearly.
