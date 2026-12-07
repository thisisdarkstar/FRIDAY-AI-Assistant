"""
FRIDAY Proactive Calendar Alerts Watcher
Checks local calendar_events every 60s for 1h, 15m, and NOW windows (deduped),
then notifies via Windows Toast, HUD WebSocket, and optional TTS without LLM cost.
"""

import asyncio
import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

ALERTS_STATE_PATH = Path("data/calendar_alerts_state.json")


class ProactiveEventsWatcher:
    def __init__(self, state_path: Path = ALERTS_STATE_PATH) -> None:
        self.state_path = state_path
        self.state: Dict[str, List[str]] = self._load_state()

    def _load_state(self) -> Dict[str, List[str]]:
        if self.state_path.is_file():
            try:
                data = json.loads(self.state_path.read_text(encoding="utf-8"))
                return {
                    "alerted_1h": list(data.get("alerted_1h", []))[-200:],
                    "alerted_15m": list(data.get("alerted_15m", []))[-200:],
                    "alerted_now": list(data.get("alerted_now", []))[-200:],
                }
            except Exception:
                pass
        return {"alerted_1h": [], "alerted_15m": [], "alerted_now": []}

    def _save_state(self) -> None:
        try:
            self.state_path.parent.mkdir(parents=True, exist_ok=True)
            trimmed = {k: v[-200:] for k, v in self.state.items()}
            self.state_path.write_text(json.dumps(trimmed), encoding="utf-8")
        except Exception as e:
            logger.debug(f"[ProactiveEvents] Could not save state: {e}")

    def check_due_alerts(self, now: datetime | None = None) -> List[Dict[str, Any]]:
        """Inspect calendar_events synchronously and return any newly-due alerts."""
        from backend.tools.calendar_tools import _get_db_connection

        now_dt = now or datetime.now()
        alerts: List[Dict[str, Any]] = []
        changed = False

        try:
            with _get_db_connection() as conn:
                rows = conn.execute(
                    "SELECT id, title, start_time, location FROM calendar_events WHERE COALESCE(status, 'confirmed') != 'cancelled'"
                ).fetchall()
        except Exception as e:
            logger.debug(f"[ProactiveEvents] DB read note: {e}")
            return []

        for row in rows:
            ev_id = str(row["id"])
            title = str(row["title"] or "Calendar event").strip()
            location = str(row["location"] or "").strip()
            raw_start = str(row["start_time"] or "").strip()
            if not raw_start:
                continue
            try:
                start_dt = datetime.fromisoformat(raw_start.replace("Z", "+00:00"))
                if start_dt.tzinfo is not None:
                    start_dt = start_dt.astimezone().replace(tzinfo=None)
            except Exception:
                continue

            mins_until = (start_dt - now_dt).total_seconds() / 60.0
            loc_suffix = f" at {location}" if location else ""

            if 45 <= mins_until <= 65 and ev_id not in self.state["alerted_1h"]:
                self.state["alerted_1h"].append(ev_id)
                changed = True
                alerts.append({
                    "id": ev_id,
                    "urgency": "1h",
                    "title": title,
                    "message": f"Heads up: '{title}' starts in about {int(round(mins_until))} minutes{loc_suffix}.",
                })
            elif 10 <= mins_until <= 20 and ev_id not in self.state["alerted_15m"]:
                self.state["alerted_15m"].append(ev_id)
                changed = True
                alerts.append({
                    "id": ev_id,
                    "urgency": "15m",
                    "title": title,
                    "message": f"Reminder: '{title}' starts in {int(round(mins_until))} minutes{loc_suffix}.",
                })
            elif -2 <= mins_until <= 2 and ev_id not in self.state["alerted_now"]:
                self.state["alerted_now"].append(ev_id)
                changed = True
                alerts.append({
                    "id": ev_id,
                    "urgency": "now",
                    "title": title,
                    "message": f"Starting now: '{title}'{loc_suffix}.",
                })

        if changed:
            self._save_state()
        return alerts

    async def dispatch_alerts(self) -> int:
        """Check due calendar alerts and notify HUD, Windows Toast, and TTS."""
        alerts = await asyncio.to_thread(self.check_due_alerts)
        if not alerts:
            return 0

        from backend.server.websocket_manager import ws_manager
        from backend.tools.scheduler import show_toast_notification
        from backend.voice.kokoro_tts import kokoro_tts

        for a in alerts:
            msg = a["message"]
            logger.info(f"[ProactiveEvents] Dispatching {a['urgency']} alert: {msg}")
            try:
                await asyncio.to_thread(show_toast_notification, f"FRIDAY Calendar ({a['urgency']})", msg)
            except Exception:
                pass
            try:
                await ws_manager.broadcast("reminder_alert", {"title": a["title"], "message": msg, "urgency": a["urgency"]})
                await ws_manager.broadcast("agent_response", {"text": msg, "source": "proactive_calendar"})
            except Exception:
                pass
            try:
                if not kokoro_tts.is_speaking:
                    asyncio.create_task(kokoro_tts.speak_stream_async(msg))
            except Exception:
                pass
        return len(alerts)


proactive_events_watcher = ProactiveEventsWatcher()


async def proactive_calendar_loop(interval_seconds: int = 60) -> None:
    """Background loop checking for upcoming calendar events."""
    while True:
        try:
            await proactive_events_watcher.dispatch_alerts()
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.debug(f"[ProactiveEvents] Loop error: {e}")
        await asyncio.sleep(interval_seconds)
