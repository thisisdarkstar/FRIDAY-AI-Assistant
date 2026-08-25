"""
FRIDAY Persistent Memory Engine
SQLite-backed persistent memory, facts storage, and episodic conversation recall.
"""

import json
import logging
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class MemoryStore:
    """Manages persistent memory, user profile preferences, and searchable interaction history."""

    def __init__(self, db_path: str = "data/friday_memory.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        """Initialize SQLite tables for profile, memories, and interaction logs."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # User profile key-values
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_profile (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            # Semantic / episodic memory facts
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS facts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    content TEXT NOT NULL,
                    metadata TEXT,
                    created_at TEXT NOT NULL
                )
            """)
            # Conversation turns
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    intent TEXT,
                    timestamp TEXT NOT NULL
                )
            """)
            # Full-text search virtual table for fast memory retrieval
            cursor.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS facts_fts USING fts5(
                    content,
                    category,
                    content_rowid UNINDEXED
                )
            """)
            conn.commit()

    # --- Profile Methods ---

    def set_preference(self, key: str, value: Any) -> None:
        """Save a user preference (e.g. name, city, favorite IDE)."""
        val_str = json.dumps(value) if not isinstance(value, str) else value
        now = datetime.now(timezone.utc).isoformat()
        with self._get_connection() as conn:
            conn.cursor().execute("""
                INSERT INTO user_profile (key, value, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at
            """, (key.lower().strip(), val_str, now))
            conn.commit()

    def get_preference(self, key: str, default: Any = None) -> Any:
        """Retrieve a specific preference."""
        with self._get_connection() as conn:
            row = conn.cursor().execute(
                "SELECT value FROM user_profile WHERE key = ?", (key.lower().strip(),)
            ).fetchone()
            if row:
                try:
                    return json.loads(row["value"])
                except Exception:
                    return row["value"]
            return default

    def get_all_preferences(self) -> Dict[str, Any]:
        """Get complete user profile dictionary."""
        profile = {}
        with self._get_connection() as conn:
            rows = conn.cursor().execute("SELECT key, value FROM user_profile").fetchall()
            for r in rows:
                try:
                    profile[r["key"]] = json.loads(r["value"])
                except Exception:
                    profile[r["key"]] = r["value"]
        return profile

    def delete_preference(self, key: str) -> bool:
        """Remove a stored preference."""
        with self._get_connection() as conn:
            cur = conn.cursor().execute("DELETE FROM user_profile WHERE key = ?", (key.lower().strip(),))
            conn.commit()
            return cur.rowcount > 0

    # --- Facts & Episodic Memory ---

    def add_fact(self, content: str, category: str = "general", metadata: Optional[Dict[str, Any]] = None) -> int:
        """Store an episodic memory or learned fact with hybrid vector indexing."""
        now = datetime.now(timezone.utc).isoformat()
        meta_str = json.dumps(metadata or {})
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO facts (category, content, metadata, created_at)
                VALUES (?, ?, ?, ?)
            """, (category, content, meta_str, now))
            fact_id = cur.lastrowid
            cur.execute("""
                INSERT INTO facts_fts (content, category, content_rowid)
                VALUES (?, ?, ?)
            """, (content, category, fact_id))
            conn.commit()

        # Also index in LanceDB vector store
        try:
            from backend.memory.vector_store import vector_store
            vector_store.add_memory(str(fact_id), content, category)
        except Exception as e:
            logger.debug(f"LanceDB indexing note: {e}")

        return fact_id

    def search_memories(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search memories using Hybrid Search (SQLite FTS5 + LanceDB Vector Cosine Similarity)."""
        results_map = {}
        
        # 1. Full-Text Search
        with self._get_connection() as conn:
            try:
                rows = conn.cursor().execute("""
                    SELECT f.id, f.category, f.content, f.metadata, f.created_at
                    FROM facts_fts fts
                    JOIN facts f ON fts.content_rowid = f.id
                    WHERE facts_fts MATCH ?
                    ORDER BY rank
                    LIMIT ?
                """, (query, limit)).fetchall()
                for r in rows:
                    item = {
                        "id": r["id"],
                        "category": r["category"],
                        "content": r["content"],
                        "metadata": json.loads(r["metadata"]) if r["metadata"] else {},
                        "created_at": r["created_at"],
                        "source": "fts5"
                    }
                    results_map[r["id"]] = item
            except sqlite3.OperationalError:
                # If MATCH syntax fails, fallback to LIKE
                rows = conn.cursor().execute("""
                    SELECT id, category, content, metadata, created_at
                    FROM facts
                    WHERE content LIKE ?
                    LIMIT ?
                """, (f"%{query}%", limit)).fetchall()
                for r in rows:
                    item = {
                        "id": r["id"],
                        "category": r["category"],
                        "content": r["content"],
                        "metadata": json.loads(r["metadata"]) if r["metadata"] else {},
                        "created_at": r["created_at"],
                        "source": "like"
                    }
                    results_map[r["id"]] = item

        # 2. Dense Vector Semantic Search
        try:
            from backend.memory.vector_store import vector_store
            semantic_results = vector_store.search_semantic(query, limit=limit)
            for s in semantic_results:
                sid = s.get("id")
                if sid and sid not in results_map:
                    results_map[sid] = {
                        "id": sid,
                        "category": s.get("category", "general"),
                        "content": s.get("text", ""),
                        "score": s.get("score"),
                        "source": "vector"
                    }
        except Exception as e:
            logger.debug(f"Vector search note: {e}")

        return list(results_map.values())[:limit]

    # --- Conversation History ---

    def log_interaction(self, role: str, content: str, intent: Optional[str] = None) -> None:
        """Log a turn of user or assistant dialogue."""
        now = datetime.now(timezone.utc).isoformat()
        with self._get_connection() as conn:
            conn.cursor().execute("""
                INSERT INTO conversation_history (role, content, intent, timestamp)
                VALUES (?, ?, ?, ?)
            """, (role, content, intent, now))
            conn.commit()

    def get_recent_history(self, limit: int = 10) -> List[Dict[str, str]]:
        """Get the latest N conversation turns."""
        with self._get_connection() as conn:
            rows = conn.cursor().execute("""
                SELECT role, content, intent, timestamp
                FROM conversation_history
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()
            return [
                {"role": r["role"], "content": r["content"], "intent": r["intent"], "timestamp": r["timestamp"]}
                for r in reversed(rows)
            ]


# Global instance
memory_store = MemoryStore()
