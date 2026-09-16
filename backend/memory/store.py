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
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.row_factory = sqlite3.Row
        # Enable Write-Ahead Logging (WAL) for high concurrency and zero lock contention
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute("PRAGMA busy_timeout=5000;")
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
            # Desktop Workspace Grid Layout Profiles
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS workspace_profiles (
                    name TEXT PRIMARY KEY,
                    description TEXT,
                    config_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            # Custom OpenAI-Compatible Providers
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS custom_providers (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    base_url TEXT NOT NULL,
                    api_key TEXT,
                    model_name TEXT NOT NULL,
                    models_json TEXT DEFAULT '[]',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            try:
                cursor.execute("ALTER TABLE custom_providers ADD COLUMN models_json TEXT DEFAULT '[]'")
            except sqlite3.OperationalError:
                pass

            # Playbooks: Reusable parameterized skills synthesized from successful execution traces
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS playbooks (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    intent_pattern TEXT NOT NULL,
                    description TEXT,
                    parameters_schema TEXT NOT NULL,
                    steps_template TEXT NOT NULL,
                    terminal_predicates TEXT,
                    usage_count INTEGER DEFAULT 0,
                    success_count INTEGER DEFAULT 0,
                    average_duration_ms INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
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

    def clear_conversation_history(self) -> None:
        """Clear all conversation turns from SQLite history."""
        with self._get_connection() as conn:
            conn.cursor().execute("DELETE FROM conversation_history")
            conn.commit()

    # --- Workspace Profiles ---

    def save_workspace_profile(self, name: str, config: Dict[str, Any], description: Optional[str] = None) -> None:
        """Save or update a desktop window workspace grid profile."""
        now = datetime.now(timezone.utc).isoformat()
        cfg_str = json.dumps(config)
        clean_name = str(name).strip().lower()
        desc = str(description).strip() if description else ""
        with self._get_connection() as conn:
            conn.cursor().execute("""
                INSERT INTO workspace_profiles (name, description, config_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    description=excluded.description,
                    config_json=excluded.config_json,
                    updated_at=excluded.updated_at
            """, (clean_name, desc, cfg_str, now, now))
            conn.commit()

    def get_workspace_profile(self, name: str) -> Optional[Dict[str, Any]]:
        """Retrieve a saved workspace profile by name."""
        clean_name = str(name).strip().lower()
        with self._get_connection() as conn:
            row = conn.cursor().execute(
                "SELECT name, description, config_json, created_at, updated_at FROM workspace_profiles WHERE name = ?",
                (clean_name,)
            ).fetchone()
            if row:
                try:
                    cfg = json.loads(row["config_json"])
                except Exception:
                    cfg = {}
                return {
                    "name": row["name"],
                    "description": row["description"],
                    "config": cfg,
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
            return None

    def list_workspace_profiles(self) -> List[Dict[str, Any]]:
        """List all saved custom workspace profiles."""
        with self._get_connection() as conn:
            rows = conn.cursor().execute(
                "SELECT name, description, config_json, created_at, updated_at FROM workspace_profiles ORDER BY name ASC"
            ).fetchall()
            results = []
            for r in rows:
                try:
                    cfg = json.loads(r["config_json"])
                except Exception:
                    cfg = {}
                results.append({
                    "name": r["name"],
                    "description": r["description"],
                    "window_count": len(cfg.get("windows", [])) if isinstance(cfg, dict) else 0,
                    "config": cfg,
                    "created_at": r["created_at"],
                    "updated_at": r["updated_at"]
                })
            return results

    def delete_workspace_profile(self, name: str) -> bool:
        """Delete a workspace profile by name."""
        clean_name = str(name).strip().lower()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM workspace_profiles WHERE name = ?", (clean_name,))
            conn.commit()
            return cursor.rowcount > 0

    # --- Custom OpenAI-Compatible Provider Methods ---

    def save_custom_provider(
        self,
        provider_id: str,
        name: str,
        base_url: str,
        model_name: str,
        api_key: Optional[str] = None,
        models: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Save or update a custom OpenAI-compatible provider."""
        clean_id = str(provider_id).strip().lower()
        if clean_id.startswith("custom:"):
            clean_id = clean_id.split("custom:", 1)[1]
        clean_name = str(name).strip()
        clean_url = str(base_url).strip().rstrip("/")
        clean_model = str(model_name).strip()
        now = datetime.now(timezone.utc).isoformat()

        # Check for existing record to support key preservation on edit
        existing = self.get_custom_provider(clean_id)

        clean_key_input = str(api_key).strip() if api_key is not None else None
        if existing:
            # If user left key blank or unchanged or sentinel, preserve existing key
            if clean_key_input is None or clean_key_input == "" or clean_key_input == "__KEEP_EXISTING__":
                final_key = existing.get("api_key") or ""
            elif clean_key_input == "__CLEAR__":
                final_key = ""
            elif clean_key_input.endswith("...") or "..." in clean_key_input:
                # User did not modify the masked key displayed in the form
                final_key = existing.get("api_key") or ""
            else:
                final_key = clean_key_input
        else:
            final_key = clean_key_input or ""

        # Build clean models list
        if models is not None and isinstance(models, list):
            clean_models = [str(m).strip() for m in models if str(m).strip()]
            # Ensure primary model_name is included in list
            if clean_model and clean_model not in clean_models:
                clean_models.insert(0, clean_model)
        elif existing and existing.get("models"):
            clean_models = list(existing["models"])
            if clean_model and clean_model not in clean_models:
                clean_models.insert(0, clean_model)
        else:
            clean_models = [clean_model] if clean_model else []

        models_json_str = json.dumps(clean_models)

        with self._get_connection() as conn:
            conn.cursor().execute("""
                INSERT INTO custom_providers (id, name, base_url, api_key, model_name, models_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name=excluded.name,
                    base_url=excluded.base_url,
                    api_key=excluded.api_key,
                    model_name=excluded.model_name,
                    models_json=excluded.models_json,
                    updated_at=excluded.updated_at
            """, (clean_id, clean_name, clean_url, final_key, clean_model, models_json_str, now, now))
            conn.commit()

        return {
            "id": clean_id,
            "name": clean_name,
            "base_url": clean_url,
            "model_name": clean_model,
            "models": clean_models,
            "has_api_key": bool(final_key),
            "updated_at": now
        }

    def get_custom_provider(self, provider_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a custom provider by ID or slug."""
        clean_id = str(provider_id).strip().lower()
        if clean_id.startswith("custom:"):
            clean_id = clean_id.split("custom:", 1)[1]

        with self._get_connection() as conn:
            row = conn.cursor().execute(
                "SELECT id, name, base_url, api_key, model_name, models_json, created_at, updated_at FROM custom_providers WHERE id = ? OR LOWER(name) = ?",
                (clean_id, clean_id)
            ).fetchone()
            if row:
                models = []
                try:
                    raw_models = row["models_json"] if "models_json" in row.keys() else None
                    if raw_models:
                        models = json.loads(raw_models)
                except Exception:
                    models = []
                if not models and row["model_name"]:
                    models = [row["model_name"]]

                return {
                    "id": row["id"],
                    "name": row["name"],
                    "base_url": row["base_url"],
                    "api_key": row["api_key"],
                    "model_name": row["model_name"],
                    "models": models,
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
            return None

    def list_custom_providers(self) -> List[Dict[str, Any]]:
        """List all saved custom OpenAI-compatible providers."""
        with self._get_connection() as conn:
            rows = conn.cursor().execute(
                "SELECT id, name, base_url, api_key, model_name, models_json, created_at, updated_at FROM custom_providers ORDER BY name ASC"
            ).fetchall()
            results = []
            for r in rows:
                models = []
                try:
                    raw_models = r["models_json"] if "models_json" in r.keys() else None
                    if raw_models:
                        models = json.loads(raw_models)
                except Exception:
                    models = []
                if not models and r["model_name"]:
                    models = [r["model_name"]]

                results.append({
                    "id": r["id"],
                    "name": r["name"],
                    "base_url": r["base_url"],
                    "api_key": r["api_key"],
                    "has_api_key": bool(r["api_key"]),
                    "model_name": r["model_name"],
                    "models": models,
                    "created_at": r["created_at"],
                    "updated_at": r["updated_at"]
                })
            return results

    def delete_custom_provider(self, provider_id: str) -> bool:
        """Delete a custom provider by ID."""
        clean_id = str(provider_id).strip().lower()
        if clean_id.startswith("custom:"):
            clean_id = clean_id.split("custom:", 1)[1]

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM custom_providers WHERE id = ?", (clean_id,))
            conn.commit()
            return cursor.rowcount > 0

    # --- Playbook & Autonomous Skill Methods ---

    def save_playbook(
        self,
        name: str,
        intent_pattern: str,
        parameters_schema: Dict[str, Any],
        steps_template: List[Dict[str, Any]],
        description: str = "",
        terminal_predicates: Optional[List[Dict[str, Any]]] = None,
        playbook_id: Optional[str] = None
    ) -> str:
        """Store or update a parameterized execution playbook."""
        import uuid
        p_id = playbook_id or f"pb_{uuid.uuid4().hex[:8]}"
        now = datetime.now(timezone.utc).isoformat()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO playbooks (
                    id, name, intent_pattern, description, parameters_schema,
                    steps_template, terminal_predicates, usage_count, success_count,
                    average_duration_ms, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 0, 0, 0, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    intent_pattern = excluded.intent_pattern,
                    description = excluded.description,
                    parameters_schema = excluded.parameters_schema,
                    steps_template = excluded.steps_template,
                    terminal_predicates = excluded.terminal_predicates,
                    updated_at = excluded.updated_at
            """, (
                p_id,
                name,
                intent_pattern,
                description,
                json.dumps(parameters_schema),
                json.dumps(steps_template),
                json.dumps(terminal_predicates or []),
                now,
                now
            ))
            conn.commit()
        return p_id

    def get_playbook(self, playbook_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a playbook by ID."""
        with self._get_connection() as conn:
            row = conn.cursor().execute(
                "SELECT * FROM playbooks WHERE id = ?", (playbook_id,)
            ).fetchone()
            if row:
                return self._row_to_playbook(row)
        return None

    def list_playbooks(self) -> List[Dict[str, Any]]:
        """List all compiled playbooks."""
        with self._get_connection() as conn:
            rows = conn.cursor().execute(
                "SELECT * FROM playbooks ORDER BY usage_count DESC, updated_at DESC"
            ).fetchall()
            return [self._row_to_playbook(r) for r in rows]

    def delete_playbook(self, playbook_id: str) -> bool:
        """Delete a playbook by ID."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM playbooks WHERE id = ?", (playbook_id,))
            conn.commit()
            return cursor.rowcount > 0

    def increment_playbook_stats(self, playbook_id: str, duration_ms: int, success: bool = True) -> None:
        """Increment execution statistics and update rolling average duration."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            row = cursor.execute(
                "SELECT usage_count, success_count, average_duration_ms FROM playbooks WHERE id = ?",
                (playbook_id,)
            ).fetchone()
            if row:
                u_cnt = row["usage_count"] + 1
                s_cnt = row["success_count"] + (1 if success else 0)
                old_avg = row["average_duration_ms"] or duration_ms
                new_avg = int((old_avg * (u_cnt - 1) + duration_ms) / u_cnt)
                now = datetime.now(timezone.utc).isoformat()
                cursor.execute("""
                    UPDATE playbooks
                    SET usage_count = ?, success_count = ?, average_duration_ms = ?, updated_at = ?
                    WHERE id = ?
                """, (u_cnt, s_cnt, new_avg, now, playbook_id))
                conn.commit()

    def _row_to_playbook(self, row: sqlite3.Row) -> Dict[str, Any]:
        return {
            "id": row["id"],
            "name": row["name"],
            "intent_pattern": row["intent_pattern"],
            "description": row["description"] or "",
            "parameters_schema": json.loads(row["parameters_schema"] or "{}"),
            "steps_template": json.loads(row["steps_template"] or "[]"),
            "terminal_predicates": json.loads(row["terminal_predicates"] or "[]"),
            "usage_count": row["usage_count"],
            "success_count": row["success_count"],
            "average_duration_ms": row["average_duration_ms"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"]
        }


# Global instance
memory_store = MemoryStore()

