"""
FRIDAY Learned Behavioral Rules Engine
Persists user corrections, preferences, and standing directives in SQLite
and injects active rules into FRIDAY's system prompt dynamically.
"""

import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

from backend.memory.store import memory_store

logger = logging.getLogger(__name__)


def _ensure_table() -> None:
    with memory_store._get_connection() as conn:
        conn.cursor().execute("""
            CREATE TABLE IF NOT EXISTS learned_rules (
                id TEXT PRIMARY KEY,
                rule TEXT NOT NULL,
                category TEXT DEFAULT 'general',
                origin TEXT DEFAULT 'user_correction',
                active INTEGER DEFAULT 1,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.commit()


_ensure_table()


def add_rule(rule_text: str, category: str = "general", origin: str = "user_correction") -> Dict[str, Any]:
    """Add or reactivate a persistent behavioral rule."""
    clean = (rule_text or "").strip()
    if not clean:
        return {"success": False, "error": "Rule text cannot be empty."}

    now = datetime.now(timezone.utc).isoformat()
    with memory_store._get_connection() as conn:
        cur = conn.cursor()
        existing = cur.execute(
            "SELECT id, rule, category, origin, active FROM learned_rules WHERE LOWER(rule) = LOWER(?)",
            (clean,),
        ).fetchone()
        if existing:
            cur.execute(
                "UPDATE learned_rules SET active = 1, updated_at = ? WHERE id = ?",
                (now, existing["id"]),
            )
            conn.commit()
            return {
                "success": True,
                "rule": {"id": existing["id"], "rule": existing["rule"], "category": existing["category"], "active": True},
                "message": f"Rule reactivated: '{existing['rule']}'",
            }

        rule_id = str(uuid.uuid4())[:8]
        cur.execute(
            """
            INSERT INTO learned_rules (id, rule, category, origin, active, created_at, updated_at)
            VALUES (?, ?, ?, ?, 1, ?, ?)
            """,
            (rule_id, clean, category, origin, now, now),
        )
        conn.commit()
        return {
            "success": True,
            "rule": {"id": rule_id, "rule": clean, "category": category, "active": True},
            "message": f"Learned new rule: '{clean}'",
        }


def list_rules(active_only: bool = False) -> List[Dict[str, Any]]:
    """List all learned rules (or only active ones)."""
    with memory_store._get_connection() as conn:
        sql = "SELECT id, rule, category, origin, active, created_at, updated_at FROM learned_rules"
        if active_only:
            sql += " WHERE active = 1"
        sql += " ORDER BY created_at ASC"
        rows = conn.cursor().execute(sql).fetchall()
        return [
            {
                "id": r["id"],
                "rule": r["rule"],
                "category": r["category"],
                "origin": r["origin"],
                "active": bool(r["active"]),
                "created_at": r["created_at"],
                "updated_at": r["updated_at"],
            }
            for r in rows
        ]


def toggle_rule(rule_id: str) -> Dict[str, Any]:
    """Toggle a learned rule active/inactive by ID."""
    now = datetime.now(timezone.utc).isoformat()
    with memory_store._get_connection() as conn:
        cur = conn.cursor()
        row = cur.execute("SELECT id, rule, active FROM learned_rules WHERE id = ?", (rule_id,)).fetchone()
        if not row:
            return {"success": False, "error": f"Rule '{rule_id}' not found."}
        new_active = 0 if row["active"] else 1
        cur.execute("UPDATE learned_rules SET active = ?, updated_at = ? WHERE id = ?", (new_active, now, rule_id))
        conn.commit()
        return {"success": True, "id": rule_id, "active": bool(new_active), "rule": row["rule"]}


def delete_rule(rule_id: str) -> Dict[str, Any]:
    """Delete a learned rule by ID or exact rule text."""
    with memory_store._get_connection() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM learned_rules WHERE id = ? OR LOWER(rule) = LOWER(?)", (rule_id, rule_id))
        conn.commit()
        if cur.rowcount > 0:
            return {"success": True, "deleted": rule_id}
        return {"success": False, "error": f"Rule '{rule_id}' not found."}


def format_rules_for_prompt(limit: int = 20) -> str:
    """Format active learned rules for system prompt injection."""
    active = list_rules(active_only=True)[:limit]
    if not active:
        return ""
    lines = [f"- {r['rule']}" for r in active]
    return "\n".join(lines)
