"""
Reminder lifecycle tests.

Uses unittest.mock to freeze time and intercept TTS/toast calls so no real
timers fire during the test suite.  Covers: create, list, cancel, cancel-all,
snooze, reschedule, past-due on restore, and natural-language time parsing.
"""

from __future__ import annotations

import json
import threading
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_NOW = datetime(2026, 5, 6, 10, 0, 0)  # frozen "now" for all time tests


def _patch_now(target: datetime = _NOW):
    """Patch datetime.now() inside the reminders module."""
    return mock.patch(
        "backend.tools.reminders.datetime",
        wraps=datetime,
    )


class ReminderTestBase(unittest.TestCase):
    """Base class that isolates the reminder store to a temp file."""

    def setUp(self):
        import backend.tools.reminders as rem_mod

        # Use a temp file so tests don't touch the real data/reminders.json
        self._tmp = Path(self.id().replace(".", "_") + ".json")
        self._orig_path = rem_mod._DATA_FILE
        rem_mod._DATA_FILE = self._tmp

        # Cancel any stray timers and clear the global timer dict
        for t in list(rem_mod._active_timers.values()):
            t.cancel()
        rem_mod._active_timers.clear()

    def tearDown(self):
        import backend.tools.reminders as rem_mod

        for t in list(rem_mod._active_timers.values()):
            t.cancel()
        rem_mod._active_timers.clear()

        rem_mod._DATA_FILE = self._orig_path
        self._tmp.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# Natural-language time parsing
# ---------------------------------------------------------------------------

class ReminderTimeParsingTests(unittest.TestCase):
    def _parse(self, text: str, now: datetime = _NOW) -> datetime | None:
        from backend.tools.reminders import parse_reminder_time

        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = now
            # Allow fromisoformat to still work
            mock_dt.fromisoformat = datetime.fromisoformat
            return parse_reminder_time(text)

    def test_relative_minutes(self):
        result = self._parse("in 5 minutes")
        self.assertIsNotNone(result)
        self.assertAlmostEqual(
            (result - _NOW).total_seconds(), 300, delta=2
        )

    def test_relative_hours(self):
        result = self._parse("in 2 hours")
        self.assertIsNotNone(result)
        self.assertAlmostEqual(
            (result - _NOW).total_seconds(), 7200, delta=2
        )

    def test_relative_seconds(self):
        result = self._parse("in 30 seconds")
        self.assertIsNotNone(result)
        self.assertAlmostEqual(
            (result - _NOW).total_seconds(), 30, delta=2
        )

    def test_absolute_am_time(self):
        result = self._parse("at 9am")
        self.assertIsNotNone(result)
        self.assertEqual(result.hour, 9)
        self.assertEqual(result.minute, 0)

    def test_absolute_pm_time(self):
        result = self._parse("at 3pm")
        self.assertIsNotNone(result)
        self.assertEqual(result.hour, 15)

    def test_absolute_24h_time(self):
        result = self._parse("at 14:30")
        self.assertIsNotNone(result)
        self.assertEqual(result.hour, 14)
        self.assertEqual(result.minute, 30)

    def test_past_time_advances_to_next_day(self):
        # 10:00 AM now; "at 9am" is in the past → should be tomorrow 9:00
        result = self._parse("at 9am", now=_NOW)
        self.assertIsNotNone(result)
        self.assertGreater(result, _NOW)

    def test_unrecognised_text_returns_none(self):
        result = self._parse("someday maybe")
        self.assertIsNone(result)


# ---------------------------------------------------------------------------
# CRUD lifecycle
# ---------------------------------------------------------------------------

class ReminderCrudTests(ReminderTestBase):
    @mock.patch("backend.tools.reminders.threading.Timer")
    def test_add_reminder_creates_entry(self, mock_timer_cls):
        mock_timer_cls.return_value = mock.MagicMock()
        from backend.tools.reminders import add_reminder, list_reminders

        fire_at = _NOW + timedelta(minutes=5)
        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = _NOW
            mock_dt.fromisoformat = datetime.fromisoformat
            reminder = add_reminder("call Sarah", fire_at)

        self.assertIn("id", reminder)
        self.assertEqual(reminder["message"], "call Sarah")
        self.assertFalse(reminder["fired"])

        reminders = list_reminders()
        self.assertEqual(len(reminders), 1)
        self.assertEqual(reminders[0]["message"], "call Sarah")

    @mock.patch("backend.tools.reminders.threading.Timer")
    def test_list_reminders_excludes_fired(self, mock_timer_cls):
        mock_timer_cls.return_value = mock.MagicMock()
        from backend.tools.reminders import add_reminder, list_reminders

        fire_at = _NOW + timedelta(minutes=1)
        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = _NOW
            mock_dt.fromisoformat = datetime.fromisoformat
            r = add_reminder("ping", fire_at)

        # Simulate the reminder having fired by writing fired=True to the file
        import backend.tools.reminders as rem_mod
        data = json.loads(self._tmp.read_text())
        for item in data:
            if item["id"] == r["id"]:
                item["fired"] = True
        self._tmp.write_text(json.dumps(data))

        self.assertEqual(len(list_reminders(include_fired=False)), 0)
        self.assertEqual(len(list_reminders(include_fired=True)), 1)

    @mock.patch("backend.tools.reminders.threading.Timer")
    def test_cancel_reminder_removes_entry(self, mock_timer_cls):
        mock_timer_cls.return_value = mock.MagicMock()
        from backend.tools.reminders import add_reminder, cancel_reminder, list_reminders

        fire_at = _NOW + timedelta(minutes=10)
        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = _NOW
            mock_dt.fromisoformat = datetime.fromisoformat
            r = add_reminder("stand-up meeting", fire_at)

        result = cancel_reminder(r["id"])
        self.assertTrue(result)
        self.assertEqual(len(list_reminders()), 0)

    @mock.patch("backend.tools.reminders.threading.Timer")
    def test_cancel_nonexistent_reminder_returns_false(self, mock_timer_cls):
        mock_timer_cls.return_value = mock.MagicMock()
        from backend.tools.reminders import cancel_reminder

        result = cancel_reminder("does-not-exist")
        self.assertFalse(result)

    @mock.patch("backend.tools.reminders.threading.Timer")
    def test_cancel_all_clears_pending_reminders(self, mock_timer_cls):
        mock_timer_cls.return_value = mock.MagicMock()
        from backend.tools.reminders import add_reminder, cancel_all_reminders, list_reminders

        fire_at = _NOW + timedelta(minutes=2)
        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = _NOW
            mock_dt.fromisoformat = datetime.fromisoformat
            add_reminder("first", fire_at)
            add_reminder("second", fire_at)

        removed = cancel_all_reminders()
        self.assertEqual(removed, 2)
        self.assertEqual(len(list_reminders()), 0)


# ---------------------------------------------------------------------------
# Snooze and reschedule
# ---------------------------------------------------------------------------

class ReminderSnoozeRescheduleTests(ReminderTestBase):
    @mock.patch("backend.tools.reminders.threading.Timer")
    def test_snooze_moves_fire_time_forward(self, mock_timer_cls):
        mock_timer_cls.return_value = mock.MagicMock()
        from backend.tools.reminders import add_reminder, snooze_reminder, list_reminders

        fire_at = _NOW + timedelta(minutes=1)
        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = _NOW
            mock_dt.fromisoformat = datetime.fromisoformat
            r = add_reminder("gym", fire_at)

        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = _NOW
            mock_dt.fromisoformat = datetime.fromisoformat
            updated = snooze_reminder(r["id"], minutes=10)

        self.assertIsNotNone(updated)
        new_fire = datetime.fromisoformat(updated["fire_at"])
        expected = _NOW + timedelta(minutes=10)
        self.assertAlmostEqual(
            abs((new_fire - expected).total_seconds()), 0, delta=2
        )

    @mock.patch("backend.tools.reminders.threading.Timer")
    def test_reschedule_updates_fire_time(self, mock_timer_cls):
        mock_timer_cls.return_value = mock.MagicMock()
        from backend.tools.reminders import add_reminder, reschedule_reminder

        fire_at = _NOW + timedelta(minutes=5)
        new_fire = _NOW + timedelta(hours=1)

        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = _NOW
            mock_dt.fromisoformat = datetime.fromisoformat
            r = add_reminder("check mail", fire_at)

        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = _NOW
            mock_dt.fromisoformat = datetime.fromisoformat
            updated = reschedule_reminder(r["id"], new_fire)

        self.assertIsNotNone(updated)
        saved_fire = datetime.fromisoformat(updated["fire_at"])
        self.assertAlmostEqual(
            abs((saved_fire - new_fire).total_seconds()), 0, delta=2
        )


# ---------------------------------------------------------------------------
# Startup restore / missed reminders
# ---------------------------------------------------------------------------

class ReminderRestoreTests(ReminderTestBase):
    @mock.patch("backend.tools.reminders.threading.Timer")
    def test_restore_on_startup_rearms_future_reminders(self, mock_timer_cls):
        mock_timer_cls.return_value = mock.MagicMock()
        from backend.tools.reminders import add_reminder, restore_on_startup
        import backend.tools.reminders as rem_mod

        fire_at = _NOW + timedelta(minutes=30)
        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = _NOW
            mock_dt.fromisoformat = datetime.fromisoformat
            add_reminder("future task", fire_at)

        # Simulate restart: clear in-memory timers
        rem_mod._active_timers.clear()

        # restore_on_startup should re-arm the timer
        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = _NOW
            mock_dt.fromisoformat = datetime.fromisoformat
            count = restore_on_startup()

        self.assertEqual(count, 1)

    @mock.patch("backend.tools.reminders.threading.Timer")
    def test_restore_fires_missed_reminder_immediately(self, mock_timer_cls):
        mock_timer_cls.return_value = mock.MagicMock()
        from backend.tools.reminders import restore_on_startup
        import backend.tools.reminders as rem_mod

        # Write a reminder whose fire_at is in the past
        past_fire = _NOW - timedelta(minutes=5)
        data = [{
            "id": "past001",
            "message": "missed meeting",
            "fire_at": past_fire.isoformat(),
            "fired": False,
            "created_at": (_NOW - timedelta(hours=1)).isoformat(),
        }]
        self._tmp.write_text(json.dumps(data))

        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = _NOW
            mock_dt.fromisoformat = datetime.fromisoformat
            count = restore_on_startup()

        self.assertEqual(count, 1)
        # The timer for a missed reminder uses a 2-second delay
        call_kwargs = mock_timer_cls.call_args
        delay_arg = call_kwargs[0][0]
        self.assertEqual(delay_arg, 2)

    @mock.patch("backend.tools.reminders.threading.Timer")
    def test_restore_skips_already_fired_reminders(self, mock_timer_cls):
        mock_timer_cls.return_value = mock.MagicMock()
        from backend.tools.reminders import restore_on_startup

        data = [{
            "id": "fired001",
            "message": "old task",
            "fire_at": (_NOW - timedelta(hours=2)).isoformat(),
            "fired": True,
            "created_at": (_NOW - timedelta(hours=3)).isoformat(),
        }]
        self._tmp.write_text(json.dumps(data))

        with mock.patch("backend.tools.reminders.datetime") as mock_dt:
            mock_dt.now.return_value = _NOW
            mock_dt.fromisoformat = datetime.fromisoformat
            count = restore_on_startup()

        self.assertEqual(count, 0)
        mock_timer_cls.assert_not_called()


if __name__ == "__main__":
    unittest.main()
