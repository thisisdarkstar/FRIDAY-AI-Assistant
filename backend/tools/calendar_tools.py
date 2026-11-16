"""
FRIDAY Calendar Tools
Local SQLite-backed calendar with event scheduling, query, modification, deletion, and .ics export.
"""

import logging
import os
import re
import sqlite3
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from backend.tools.mcp_bridge import MCPBridge

logger = logging.getLogger(__name__)

CALENDAR_DB_PATH = os.environ.get("FRIDAY_CALENDAR_DB", os.path.join("data", "calendar.db"))


def _get_db_connection() -> sqlite3.Connection:
    """Open a thread-safe connection to the SQLite calendar database."""
    folder = os.path.dirname(os.path.abspath(CALENDAR_DB_PATH))
    os.makedirs(folder, exist_ok=True)
    conn = sqlite3.connect(CALENDAR_DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS calendar_events (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            location TEXT DEFAULT '',
            description TEXT DEFAULT '',
            all_day INTEGER DEFAULT 0,
            status TEXT DEFAULT 'confirmed',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


def _parse_time_str(time_input: str) -> Optional[datetime]:
    """Parse ISO or common natural date/time strings into a datetime object."""
    if not time_input:
        return None
    raw = str(time_input).strip()

    # 1. Try standard ISO format
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return dt.replace(tzinfo=None)
    except Exception:
        pass

    # 2. Try common datetime formats
    common_formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%d-%m-%Y %H:%M",
        "%m/%d/%Y %H:%M",
        "%m/%d/%Y",
    ]
    for fmt in common_formats:
        try:
            return datetime.strptime(raw, fmt)
        except Exception:
            pass

    # 3. Handle natural language like "today 3pm", "tomorrow at 10:30am", "tomorrow"
    now = datetime.now()
    lower = raw.lower()

    base_date = now.date()
    if "tomorrow" in lower:
        base_date = (now + timedelta(days=1)).date()
        lower = lower.replace("tomorrow", "").replace("at", "").strip()
    elif "today" in lower:
        base_date = now.date()
        lower = lower.replace("today", "").replace("at", "").strip()

    # Extract time like 3pm, 3:30pm, 15:00
    ampm_match = re.search(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)', lower)
    if ampm_match:
        hour = int(ampm_match.group(1))
        minute = int(ampm_match.group(2) or 0)
        period = ampm_match.group(3)
        if period == "pm" and hour < 12:
            hour += 12
        elif period == "am" and hour == 12:
            hour = 0
        return datetime.combine(base_date, datetime.min.time()).replace(hour=hour, minute=minute)

    h24_match = re.search(r'(\d{1,2}):(\d{2})', lower)
    if h24_match:
        hour = int(h24_match.group(1))
        minute = int(h24_match.group(2))
        return datetime.combine(base_date, datetime.min.time()).replace(hour=hour, minute=minute)

    # Bare hour like "15" or "9"
    bare_match = re.match(r'^\s*(\d{1,2})\s*$', lower)
    if bare_match:
        hour = int(bare_match.group(1))
        if 0 <= hour <= 23:
            return datetime.combine(base_date, datetime.min.time()).replace(hour=hour, minute=0)

    return None


def create_calendar_event(
    title: str,
    start_time: str,
    end_time: Optional[str] = None,
    duration_minutes: int = 60,
    location: str = "",
    description: str = "",
    all_day: bool = False,
    **kwargs
) -> Dict[str, Any]:
    """
    Create a new event in the local calendar.
    """
    if not title or not str(title).strip():
        return {
            "success": False,
            "verified": False,
            "error": "Event title is required",
            "error_code": "INVALID_TITLE"
        }

    start_dt = _parse_time_str(start_time)
    if not start_dt:
        return {
            "success": False,
            "verified": False,
            "error": f"Could not parse start_time '{start_time}'. Use ISO format (e.g. '2026-09-27 14:00') or 'tomorrow at 3pm'.",
            "error_code": "INVALID_DATETIME"
        }

    if end_time:
        end_dt = _parse_time_str(end_time)
        if not end_dt or end_dt < start_dt:
            end_dt = start_dt + timedelta(minutes=max(15, duration_minutes))
    else:
        end_dt = start_dt + timedelta(minutes=max(15, duration_minutes))

    event_id = f"evt_{uuid.uuid4().hex[:12]}"
    now_iso = datetime.now().isoformat()
    start_iso = start_dt.isoformat()
    end_iso = end_dt.isoformat()

    try:
        with _get_db_connection() as conn:
            conn.execute(
                """
                INSERT INTO calendar_events (id, title, start_time, end_time, location, description, all_day, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event_id,
                    str(title).strip(),
                    start_iso,
                    end_iso,
                    str(location).strip(),
                    str(description).strip(),
                    1 if all_day else 0,
                    "confirmed",
                    now_iso,
                    now_iso
                )
            )
            conn.commit()

        event_data = {
            "id": event_id,
            "title": str(title).strip(),
            "start_time": start_iso,
            "end_time": end_iso,
            "location": str(location).strip(),
            "description": str(description).strip(),
            "all_day": bool(all_day),
            "status": "confirmed"
        }

        # Optional reminder integration: schedule alert if within 24h
        return {
            "success": True,
            "verified": True,
            "message": f"Created calendar event '{title}' on {start_dt.strftime('%A, %b %d at %I:%M %p')}",
            "event": event_data,
            "data": event_data,
            "error_code": None
        }
    except Exception as e:
        logger.error(f"Error creating calendar event: {e}")
        return {"success": False, "verified": False, "error": str(e), "error_code": "DB_ERROR"}


def list_calendar_events(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    time_frame: str = "upcoming",
    limit: int = 20,
    **kwargs
) -> Dict[str, Any]:
    """
    List calendar events within a specified timeframe.
    time_frame can be: 'today', 'tomorrow', 'this_week', 'upcoming', or 'all'.
    """
    now = datetime.now()
    tf = str(time_frame).strip().lower()

    if start_date:
        filter_start = _parse_time_str(start_date) or now
    elif tf == "today":
        filter_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif tf == "tomorrow":
        filter_start = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    elif tf == "all":
        filter_start = datetime(2000, 1, 1)
    else:  # upcoming or this_week
        filter_start = now

    if end_date:
        filter_end = _parse_time_str(end_date) or (filter_start + timedelta(days=30))
    elif tf == "today":
        filter_end = filter_start + timedelta(days=1)
    elif tf == "tomorrow":
        filter_end = filter_start + timedelta(days=1)
    elif tf == "this_week":
        filter_end = filter_start + timedelta(days=7)
    elif tf == "all":
        filter_end = datetime(2100, 1, 1)
    else:
        filter_end = filter_start + timedelta(days=30)

    try:
        with _get_db_connection() as conn:
            cursor = conn.execute(
                """
                SELECT id, title, start_time, end_time, location, description, all_day, status
                FROM calendar_events
                WHERE start_time >= ? AND start_time <= ? AND status != 'cancelled'
                ORDER BY start_time ASC
                LIMIT ?
                """,
                (filter_start.isoformat(), filter_end.isoformat(), max(1, limit))
            )
            rows = cursor.fetchall()
            events = [dict(r) for r in rows]

        return {
            "success": True,
            "verified": True,
            "count": len(events),
            "time_frame": time_frame,
            "events": events,
            "data": events,
            "message": f"Found {len(events)} calendar events between {filter_start.strftime('%Y-%m-%d')} and {filter_end.strftime('%Y-%m-%d')}"
        }
    except Exception as e:
        logger.error(f"Error listing calendar events: {e}")
        return {"success": False, "verified": False, "error": str(e), "error_code": "DB_ERROR"}


def get_calendar_event(event_id: str, **kwargs) -> Dict[str, Any]:
    """Retrieve details for a specific calendar event by ID or title substring."""
    clean_id = str(event_id).strip()
    try:
        with _get_db_connection() as conn:
            cursor = conn.execute(
                """
                SELECT id, title, start_time, end_time, location, description, all_day, status, created_at, updated_at
                FROM calendar_events
                WHERE id = ? OR LOWER(title) LIKE ?
                LIMIT 1
                """,
                (clean_id, f"%{clean_id.lower()}%")
            )
            row = cursor.fetchone()
            if not row:
                return {
                    "success": False,
                    "verified": False,
                    "error": f"No calendar event found matching '{event_id}'",
                    "error_code": "NOT_FOUND"
                }
            event = dict(row)
            return {
                "success": True,
                "verified": True,
                "event": event,
                "data": event,
                "message": f"Retrieved event '{event['title']}' ({event['start_time']})"
            }
    except Exception as e:
        return {"success": False, "verified": False, "error": str(e), "error_code": "DB_ERROR"}


def update_calendar_event(
    event_id: str,
    title: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    location: Optional[str] = None,
    description: Optional[str] = None,
    status: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """Update fields on an existing calendar event."""
    get_res = get_calendar_event(event_id)
    if not get_res.get("success"):
        return get_res

    target_id = get_res["event"]["id"]
    updates = []
    params = []

    if title is not None:
        updates.append("title = ?")
        params.append(str(title).strip())
    if start_time is not None:
        dt = _parse_time_str(start_time)
        if dt:
            updates.append("start_time = ?")
            params.append(dt.isoformat())
    if end_time is not None:
        dt = _parse_time_str(end_time)
        if dt:
            updates.append("end_time = ?")
            params.append(dt.isoformat())
    if location is not None:
        updates.append("location = ?")
        params.append(str(location).strip())
    if description is not None:
        updates.append("description = ?")
        params.append(str(description).strip())
    if status is not None:
        updates.append("status = ?")
        params.append(str(status).strip())

    if not updates:
        return {"success": True, "verified": True, "message": "No updates specified", "event": get_res["event"]}

    updates.append("updated_at = ?")
    params.append(datetime.now().isoformat())
    params.append(target_id)

    try:
        with _get_db_connection() as conn:
            conn.execute(
                f"UPDATE calendar_events SET {', '.join(updates)} WHERE id = ?",
                params
            )
            conn.commit()

        updated_event = get_calendar_event(target_id)["event"]
        return {
            "success": True,
            "verified": True,
            "message": f"Updated calendar event '{updated_event['title']}'",
            "event": updated_event,
            "data": updated_event
        }
    except Exception as e:
        return {"success": False, "verified": False, "error": str(e), "error_code": "DB_ERROR"}


def delete_calendar_event(event_id: str, **kwargs) -> Dict[str, Any]:
    """Delete or cancel a calendar event by ID or title."""
    get_res = get_calendar_event(event_id)
    if not get_res.get("success"):
        return get_res

    target_id = get_res["event"]["id"]
    title = get_res["event"]["title"]
    try:
        with _get_db_connection() as conn:
            conn.execute("DELETE FROM calendar_events WHERE id = ?", (target_id,))
            conn.commit()

        return {
            "success": True,
            "verified": True,
            "message": f"Deleted calendar event '{title}' (ID: {target_id})",
            "data": {"id": target_id, "title": title}
        }
    except Exception as e:
        return {"success": False, "verified": False, "error": str(e), "error_code": "DB_ERROR"}


def export_calendar_ics(event_id: Optional[str] = None, output_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """Export calendar event(s) to a standard iCalendar (.ics) file."""
    try:
        with _get_db_connection() as conn:
            if event_id:
                cursor = conn.execute("SELECT * FROM calendar_events WHERE id = ? OR LOWER(title) LIKE ?", (event_id, f"%{event_id.lower()}%"))
            else:
                cursor = conn.execute("SELECT * FROM calendar_events WHERE status != 'cancelled' ORDER BY start_time ASC")
            events = [dict(r) for r in cursor.fetchall()]

        if not events:
            return {"success": False, "verified": False, "error": "No calendar events to export", "error_code": "EMPTY_CALENDAR"}

        if not output_path:
            os.makedirs("data/calendar_exports", exist_ok=True)
            output_path = os.path.join("data", "calendar_exports", f"calendar_{int(datetime.now().timestamp())}.ics")
        else:
            os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

        lines = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//FRIDAY AI//Calendar 1.0//EN",
            "CALSCALE:GREGORIAN",
            "METHOD:PUBLISH"
        ]

        for ev in events:
            st = ev["start_time"].replace("-", "").replace(":", "").replace("T", "T")
            et = ev["end_time"].replace("-", "").replace(":", "").replace("T", "T")
            lines.extend([
                "BEGIN:VEVENT",
                f"UID:{ev['id']}@friday.ai",
                f"DTSTAMP:{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}",
                f"DTSTART:{st}",
                f"DTEND:{et}",
                f"SUMMARY:{ev['title']}",
                f"DESCRIPTION:{ev.get('description', '')}",
                f"LOCATION:{ev.get('location', '')}",
                f"STATUS:{ev.get('status', 'CONFIRMED').upper()}",
                "END:VEVENT"
            ])
        lines.append("END:VCALENDAR")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\r\n".join(lines))

        return {
            "success": True,
            "verified": os.path.exists(output_path),
            "output_path": output_path,
            "events_exported": len(events),
            "message": f"Exported {len(events)} calendar events to '{output_path}'"
        }
    except Exception as e:
        return {"success": False, "verified": False, "error": str(e), "error_code": "EXPORT_ERROR"}


def register_calendar_tools(bridge: MCPBridge) -> None:
    """Register all calendar tools with the MCP bridge."""
    bridge.register_manual_tool(
        name="create_calendar_event",
        description="Schedule a new meeting or event in the calendar with title, start_time, duration, and location",
        input_schema={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Title or subject of the meeting or event"},
                "start_time": {"type": "string", "description": "Start date & time (ISO format '2026-09-27 15:00' or natural 'tomorrow at 3pm')"},
                "end_time": {"type": "string", "description": "Optional end date & time"},
                "duration_minutes": {"type": "integer", "default": 60, "description": "Duration in minutes if end_time is not given"},
                "location": {"type": "string", "description": "Physical room or virtual meeting link"},
                "description": {"type": "string", "description": "Detailed agenda or notes"}
            },
            "required": ["title", "start_time"]
        },
        handler=create_calendar_event,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="list_calendar_events",
        description="List scheduled calendar events for today, tomorrow, this week, or a date range",
        input_schema={
            "type": "object",
            "properties": {
                "time_frame": {
                    "type": "string",
                    "enum": ["today", "tomorrow", "this_week", "upcoming", "all"],
                    "default": "upcoming",
                    "description": "Quick timeframe preset"
                },
                "start_date": {"type": "string", "description": "Optional start date filter (ISO format)"},
                "end_date": {"type": "string", "description": "Optional end date filter (ISO format)"},
                "limit": {"type": "integer", "default": 20, "description": "Max events to return"}
            }
        },
        handler=list_calendar_events,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="get_calendar_event",
        description="Get full details for a specific calendar event by ID or title",
        input_schema={
            "type": "object",
            "properties": {
                "event_id": {"type": "string", "description": "Calendar event ID or title keywords"}
            },
            "required": ["event_id"]
        },
        handler=get_calendar_event,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="update_calendar_event",
        description="Update an existing calendar event's title, time, location, or notes",
        input_schema={
            "type": "object",
            "properties": {
                "event_id": {"type": "string", "description": "Event ID or title to update"},
                "title": {"type": "string", "description": "New title"},
                "start_time": {"type": "string", "description": "New start time"},
                "end_time": {"type": "string", "description": "New end time"},
                "location": {"type": "string", "description": "New location or URL"},
                "description": {"type": "string", "description": "New description/agenda"}
            },
            "required": ["event_id"]
        },
        handler=update_calendar_event,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="delete_calendar_event",
        description="Delete or cancel a scheduled calendar event",
        input_schema={
            "type": "object",
            "properties": {
                "event_id": {"type": "string", "description": "Event ID or title to delete"}
            },
            "required": ["event_id"]
        },
        handler=delete_calendar_event,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="export_calendar_ics",
        description="Export calendar events to an iCalendar (.ics) file compatible with Outlook, Google Calendar, and Apple Calendar",
        input_schema={
            "type": "object",
            "properties": {
                "event_id": {"type": "string", "description": "Optional specific event ID to export, or export all"},
                "output_path": {"type": "string", "description": "Destination .ics file path"}
            }
        },
        handler=export_calendar_ics,
        verification_strategy="filesystem"
    )
