"""
FRIDAY Persistent Memory Engine
SQLite-backed persistent memory, facts storage, and episodic conversation recall.
"""

import json
import logging
import os
import re
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# --- API Key Encryption at Rest (Step 5) ---
# Custom-provider API keys were previously stored as plaintext in SQLite. We now encrypt
# them with Fernet (AES-128-CBC + HMAC) using a machine-local key. Existing plaintext keys
# remain readable (transparent migration) and are re-encrypted on next save.
_ENC_PREFIX = "enc::v1::"


def _get_key_cipher():
    """Return a Fernet cipher backed by a machine-local key file, or None if unavailable."""
    try:
        from cryptography.fernet import Fernet
    except Exception:
        return None
    try:
        key_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
        key_dir = os.path.abspath(key_dir)
        os.makedirs(key_dir, exist_ok=True)
        key_path = os.path.join(key_dir, ".friday_key")
        if os.path.exists(key_path):
            with open(key_path, "rb") as f:
                key = f.read().strip()
        else:
            key = Fernet.generate_key()
            with open(key_path, "wb") as f:
                f.write(key)
            try:
                os.chmod(key_path, 0o600)
            except Exception:
                pass
        return Fernet(key)
    except Exception as e:
        logger.warning(f"[MemoryStore] Could not initialize key cipher: {e}")
        return None


def _encrypt_secret(plaintext: str) -> str:
    """Encrypt a secret for storage. Falls back to plaintext if crypto is unavailable."""
    if not plaintext:
        return ""
    if plaintext.startswith(_ENC_PREFIX):
        return plaintext  # already encrypted
    cipher = _get_key_cipher()
    if cipher is None:
        return plaintext
    try:
        token = cipher.encrypt(plaintext.encode("utf-8")).decode("utf-8")
        return _ENC_PREFIX + token
    except Exception as e:
        logger.warning(f"[MemoryStore] Secret encryption failed, storing as-is: {e}")
        return plaintext


def _decrypt_secret(stored: Optional[str]) -> str:
    """Decrypt a stored secret. Transparently returns legacy plaintext values."""
    if not stored:
        return ""
    if not stored.startswith(_ENC_PREFIX):
        return stored  # legacy plaintext
    cipher = _get_key_cipher()
    if cipher is None:
        return ""
    try:
        return cipher.decrypt(stored[len(_ENC_PREFIX):].encode("utf-8")).decode("utf-8")
    except Exception as e:
        logger.warning(f"[MemoryStore] Secret decryption failed: {e}")
        return ""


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
            # Backward-compatible migration: add session_id to existing DBs that predate it.
            try:
                cursor.execute("ALTER TABLE conversation_history ADD COLUMN session_id TEXT DEFAULT 'default'")
            except sqlite3.OperationalError:
                pass  # column already exists
            try:
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_conv_session ON conversation_history(session_id, id)")
            except sqlite3.OperationalError:
                pass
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
            # Verified Command Replay Cache (0ms LLM bypass for repeated deterministic commands)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS command_cache (
                    normalized_query TEXT PRIMARY KEY,
                    raw_query TEXT NOT NULL,
                    tool_calls_json TEXT NOT NULL,
                    hit_count INTEGER DEFAULT 1,
                    created_at TEXT NOT NULL,
                    last_used TEXT NOT NULL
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
        """Store an episodic memory or learned fact with hybrid vector indexing (deduped case-insensitively)."""
        clean_content = (content or "").strip()
        if not clean_content:
            return 0
        now = datetime.now(timezone.utc).isoformat()
        meta_str = json.dumps(metadata or {})
        with self._get_connection() as conn:
            cur = conn.cursor()
            existing = cur.execute(
                "SELECT id FROM facts WHERE LOWER(TRIM(content)) = LOWER(?) LIMIT 1",
                (clean_content,),
            ).fetchone()
            if existing:
                return int(existing["id"])
            cur.execute("""
                INSERT INTO facts (category, content, metadata, created_at)
                VALUES (?, ?, ?, ?)
            """, (category, clean_content, meta_str, now))
            fact_id = cur.lastrowid
            cur.execute("""
                INSERT INTO facts_fts (content, category, content_rowid)
                VALUES (?, ?, ?)
            """, (clean_content, category, fact_id))
            conn.commit()

        # Also index in LanceDB vector store
        try:
            from backend.memory.vector_store import vector_store
            vector_store.add_memory(str(fact_id), clean_content, category)
        except Exception as e:
            logger.debug(f"LanceDB indexing note: {e}")

        return fact_id

    @staticmethod
    def _extract_memory_search_terms(query: str) -> List[str]:
        """Extract clean search terms without punctuation/stopwords for FTS5 and LIKE queries."""
        import re
        stop = {
            "a", "an", "and", "are", "about", "did", "do", "does", "for", "from", "have",
            "how", "i", "in", "is", "it", "me", "my", "of", "on", "or", "remember", "say",
            "tell", "that", "the", "this", "to", "told", "what", "when", "where", "which",
            "who", "why", "with", "you", "your",
        }
        tokens = re.findall(r"[a-z0-9_]+", (query or "").lower())
        meaningful = [t for t in tokens if len(t) >= 2 and t not in stop]
        return meaningful[:8] if meaningful else [t for t in tokens if len(t) >= 2][:6]

    def search_memories(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search memories using Hybrid Search (SQLite FTS5 + LanceDB Vector Cosine Similarity)."""
        results_map: Dict[str, Dict[str, Any]] = {}
        clean_q = (query or "").strip()
        if not clean_q:
            return self.list_facts(limit=limit)

        terms = self._extract_memory_search_terms(clean_q)
        fts_query = " OR ".join(terms) if terms else ""

        # 1. Full-Text Search / Safe LIKE Fallback
        with self._get_connection() as conn:
            matched_sqlite = False
            if fts_query:
                try:
                    rows = conn.cursor().execute("""
                        SELECT f.id, f.category, f.content, f.metadata, f.created_at
                        FROM facts_fts fts
                        JOIN facts f ON fts.content_rowid = f.id
                        WHERE facts_fts MATCH ?
                        ORDER BY rank
                        LIMIT ?
                    """, (fts_query, limit)).fetchall()
                    for r in rows:
                        matched_sqlite = True
                        results_map[str(r["id"])] = {
                            "id": r["id"],
                            "category": r["category"],
                            "content": r["content"],
                            "metadata": json.loads(r["metadata"]) if r["metadata"] else {},
                            "created_at": r["created_at"],
                            "source": "fts5",
                        }
                except sqlite3.OperationalError:
                    pass

            if not matched_sqlite:
                like_terms = terms[:5] if terms else [clean_q.lower()]
                where_sql = " OR ".join(["LOWER(content) LIKE ?"] * len(like_terms))
                params: List[Any] = [f"%{t}%" for t in like_terms] + [limit]
                rows = conn.cursor().execute(f"""
                    SELECT id, category, content, metadata, created_at
                    FROM facts
                    WHERE {where_sql}
                    ORDER BY id DESC
                    LIMIT ?
                """, params).fetchall()
                for r in rows:
                    results_map[str(r["id"])] = {
                        "id": r["id"],
                        "category": r["category"],
                        "content": r["content"],
                        "metadata": json.loads(r["metadata"]) if r["metadata"] else {},
                        "created_at": r["created_at"],
                        "source": "like",
                    }

        # 2. Dense Vector Semantic Search (only if term check or semantic match needed)
        try:
            from backend.memory.vector_store import vector_store
            semantic_results = vector_store.search_semantic(clean_q, limit=limit)
            for s in semantic_results:
                sid = str(s.get("id") or "").strip()
                # Skip very distant vector hits unless they match at least one term
                dist = s.get("score")
                text_val = str(s.get("text") or "")
                has_term_hit = any(t in text_val.lower() for t in terms) if terms else False
                if dist is not None and dist > 0.75 and not has_term_hit:
                    continue
                if sid and sid not in results_map:
                    results_map[sid] = {
                        "id": sid,
                        "category": s.get("category", "general"),
                        "content": text_val,
                        "score": dist,
                        "source": "vector",
                    }
        except Exception as e:
            logger.debug(f"Vector search note: {e}")

        return list(results_map.values())[:limit]

    def list_facts(self, limit: int = 10, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """List the most recently stored long-term memory facts."""
        with self._get_connection() as conn:
            cur = conn.cursor()
            if category:
                rows = cur.execute(
                    "SELECT id, category, content, metadata, created_at FROM facts WHERE category = ? ORDER BY id DESC LIMIT ?",
                    (category.strip(), limit),
                ).fetchall()
            else:
                rows = cur.execute(
                    "SELECT id, category, content, metadata, created_at FROM facts ORDER BY id DESC LIMIT ?",
                    (limit,),
                ).fetchall()
        return [
            {
                "id": r["id"],
                "category": r["category"],
                "content": r["content"],
                "metadata": json.loads(r["metadata"]) if r["metadata"] else {},
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def delete_facts_matching(self, query: str) -> int:
        """Delete stored facts matching an exact ID or search phrase/terms from SQLite & FTS."""
        clean_q = (query or "").strip()
        if not clean_q:
            return 0
        matched_ids: List[int] = []
        with self._get_connection() as conn:
            cur = conn.cursor()
            if clean_q.isdigit():
                row = cur.execute("SELECT id FROM facts WHERE id = ?", (int(clean_q),)).fetchone()
                if row:
                    matched_ids.append(int(row["id"]))
            else:
                terms = self._extract_memory_search_terms(clean_q)
                rows = cur.execute(
                    "SELECT id, content FROM facts WHERE LOWER(content) LIKE ? ORDER BY id DESC LIMIT 10",
                    (f"%{clean_q.lower()}%",),
                ).fetchall()
                if not rows and terms:
                    and_sql = " AND ".join(["LOWER(content) LIKE ?"] * len(terms[:4]))
                    params = [f"%{t}%" for t in terms[:4]]
                    rows = cur.execute(
                        f"SELECT id, content FROM facts WHERE {and_sql} ORDER BY id DESC LIMIT 10",
                        params,
                    ).fetchall()
                matched_ids = [int(r["id"]) for r in rows]

            if not matched_ids:
                return 0
            placeholders = ",".join(["?"] * len(matched_ids))
            cur.execute(f"DELETE FROM facts_fts WHERE content_rowid IN ({placeholders})", matched_ids)
            cur.execute(f"DELETE FROM facts WHERE id IN ({placeholders})", matched_ids)
            conn.commit()

        try:
            from backend.memory.vector_store import vector_store
            if vector_store.table is not None:
                id_list = ", ".join(f"'{fid}'" for fid in matched_ids)
                vector_store.table.delete(f"id IN ({id_list})")
        except Exception as e:
            logger.debug(f"Vector delete note: {e}")

        return len(matched_ids)

    def search_conversation_history(
        self,
        query: str,
        limit: int = 5,
        session_id: Optional[str] = None,
    ) -> List[Dict[str, str]]:
        """Search episodic conversation turns matching terms (or recent turns when broad)."""
        terms = self._extract_memory_search_terms(query)
        with self._get_connection() as conn:
            cur = conn.cursor()
            if terms:
                like_clauses = " OR ".join(["LOWER(content) LIKE ?"] * len(terms[:6]))
                params: List[Any] = [f"%{t}%" for t in terms[:6]]
                session_clause = " AND session_id = ?" if session_id else ""
                if session_id:
                    params.append(session_id)
                params.append(max(limit * 3, 15))
                rows = cur.execute(
                    f"""
                    SELECT role, content, intent, timestamp
                    FROM conversation_history
                    WHERE ({like_clauses}){session_clause}
                    ORDER BY id DESC
                    LIMIT ?
                    """,
                    params,
                ).fetchall()
            else:
                if session_id:
                    rows = cur.execute(
                        """
                        SELECT role, content, intent, timestamp
                        FROM conversation_history
                        WHERE session_id = ?
                        ORDER BY id DESC
                        LIMIT ?
                        """,
                        (session_id, max(limit * 3, 15)),
                    ).fetchall()
                else:
                    rows = cur.execute(
                        """
                        SELECT role, content, intent, timestamp
                        FROM conversation_history
                        ORDER BY id DESC
                        LIMIT ?
                        """,
                        (max(limit * 3, 15),),
                    ).fetchall()

        cleaned: List[Dict[str, str]] = []
        for r in rows:
            c = (r["content"] or "").strip()
            if not c or c.startswith("<") or (c.startswith("{") and "arguments" in c):
                continue
            cleaned.append({
                "role": r["role"],
                "content": c,
                "intent": r["intent"],
                "timestamp": r["timestamp"],
            })
            if len(cleaned) >= limit:
                break
        return list(reversed(cleaned))

    # --- Conversation History ---

    def log_interaction(self, role: str, content: str, intent: Optional[str] = None, session_id: str = "default") -> None:
        """Log a turn of user or assistant dialogue, scoped to a session."""
        now = datetime.now(timezone.utc).isoformat()
        with self._get_connection() as conn:
            conn.cursor().execute("""
                INSERT INTO conversation_history (role, content, intent, timestamp, session_id)
                VALUES (?, ?, ?, ?, ?)
            """, (role, content, intent, now, session_id or "default"))
            conn.commit()

    def get_recent_history(self, limit: int = 10, session_id: Optional[str] = None) -> List[Dict[str, str]]:
        """Get the latest N conversation turns, optionally scoped to a single session."""
        with self._get_connection() as conn:
            if session_id:
                rows = conn.cursor().execute("""
                    SELECT role, content, intent, timestamp
                    FROM conversation_history
                    WHERE session_id = ?
                    ORDER BY id DESC
                    LIMIT ?
                """, (session_id, limit)).fetchall()
            else:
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

    def get_relevant_context(
        self,
        query: str,
        session_id: str = "default",
        recent_limit: int = 6,
        relevant_limit: int = 3,
    ) -> List[Dict[str, str]]:
        """
        Build conversation context that combines RECENCY and RELEVANCE instead of blindly
        injecting the last N global turns (which caused cross-task contamination).

        - Recency: the most recent turns from THIS session (short-term working memory).
        - Relevance: older turns from this session whose content best matches the query
          (via FTS-style LIKE scan), so pertinent earlier facts are recalled without dragging
          in unrelated topics.
        Returns turns in chronological order, de-duplicated.
        """
        recent = self.get_recent_history(limit=recent_limit, session_id=session_id)

        relevant: List[Dict[str, str]] = []
        q = (query or "").strip()
        if q:
            # Simple keyword relevance within the session (avoids cross-session bleed).
            terms = [t for t in q.lower().split() if len(t) > 3][:6]
            if terms:
                with self._get_connection() as conn:
                    like_clauses = " OR ".join(["LOWER(content) LIKE ?"] * len(terms))
                    params: List[Any] = [f"%{t}%" for t in terms]
                    params.extend([session_id, relevant_limit])
                    try:
                        rows = conn.cursor().execute(f"""
                            SELECT role, content, intent, timestamp
                            FROM conversation_history
                            WHERE ({like_clauses}) AND session_id = ?
                            ORDER BY id DESC
                            LIMIT ?
                        """, params).fetchall()
                        relevant = [
                            {"role": r["role"], "content": r["content"], "intent": r["intent"], "timestamp": r["timestamp"]}
                            for r in reversed(rows)
                        ]
                    except sqlite3.OperationalError:
                        relevant = []

        # Merge relevance (older, pertinent) before recency (latest), de-duplicated by (role, content).
        seen = set()
        merged: List[Dict[str, str]] = []
        for turn in relevant + recent:
            key = (turn["role"], turn["content"])
            if key in seen:
                continue
            seen.add(key)
            merged.append(turn)
        return merged

    def prune_expired_history(self, max_age_hours: float = 72.0, session_id: Optional[str] = None) -> int:
        """Delete conversation turns older than max_age_hours. Returns rows deleted."""
        cutoff = datetime.now(timezone.utc).timestamp() - (max_age_hours * 3600)
        cutoff_iso = datetime.fromtimestamp(cutoff, tz=timezone.utc).isoformat()
        with self._get_connection() as conn:
            cur = conn.cursor()
            if session_id:
                cur.execute("DELETE FROM conversation_history WHERE timestamp < ? AND session_id = ?", (cutoff_iso, session_id))
            else:
                cur.execute("DELETE FROM conversation_history WHERE timestamp < ?", (cutoff_iso,))
            conn.commit()
            return cur.rowcount

    def compact_old_history(self, session_id: str = "default", keep_recent: int = 40) -> int:
        """
        Compaction: when a session accumulates many turns, delete the oldest ones beyond
        keep_recent so context/DB growth stays bounded during long-running daily use.
        Returns rows deleted. (Recent turns and long-term facts are preserved.)
        """
        with self._get_connection() as conn:
            cur = conn.cursor()
            row = cur.execute(
                "SELECT COUNT(*) AS c FROM conversation_history WHERE session_id = ?",
                (session_id,)
            ).fetchone()
            total = row["c"] if row else 0
            if total <= keep_recent:
                return 0
            # Find the id cutoff: keep the newest keep_recent rows.
            cutoff_row = cur.execute("""
                SELECT id FROM conversation_history
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT 1 OFFSET ?
            """, (session_id, keep_recent)).fetchone()
            if not cutoff_row:
                return 0
            cutoff_id = cutoff_row["id"]
            cur.execute(
                "DELETE FROM conversation_history WHERE session_id = ? AND id <= ?",
                (session_id, cutoff_id)
            )
            conn.commit()
            return cur.rowcount

    def run_maintenance(
        self,
        max_age_hours: float = 72.0,
        keep_recent: int = 40,
    ) -> Dict[str, int]:
        """
        Bounded-growth maintenance for the conversation log.

        `prune_expired_history` and `compact_old_history` existed but had no production caller,
        so `conversation_history` grew without limit for the lifetime of the install. This is the
        single entrypoint that is actually invoked (at startup and on a periodic server task).

        Returns a summary of rows removed.
        """
        summary = {"expired_deleted": 0, "compacted_deleted": 0, "sessions_compacted": 0}
        try:
            summary["expired_deleted"] = self.prune_expired_history(max_age_hours=max_age_hours)
        except Exception as e:
            logger.warning(f"[MemoryStore] History prune failed: {e}")

        try:
            with self._get_connection() as conn:
                rows = conn.cursor().execute(
                    "SELECT DISTINCT session_id FROM conversation_history"
                ).fetchall()
            session_ids = [r["session_id"] for r in rows if r and r["session_id"]]
        except Exception as e:
            logger.warning(f"[MemoryStore] Could not enumerate sessions for compaction: {e}")
            session_ids = []

        for sid in session_ids:
            try:
                deleted = self.compact_old_history(session_id=sid, keep_recent=keep_recent)
                if deleted:
                    summary["compacted_deleted"] += deleted
                    summary["sessions_compacted"] += 1
            except Exception as e:
                logger.warning(f"[MemoryStore] Compaction failed for session '{sid}': {e}")

        total = summary["expired_deleted"] + summary["compacted_deleted"]
        if total:
            logger.info(
                f"[MemoryStore] Maintenance removed {total} conversation rows "
                f"({summary['expired_deleted']} expired, {summary['compacted_deleted']} compacted "
                f"across {summary['sessions_compacted']} session(s))."
            )
        else:
            logger.debug("[MemoryStore] Maintenance: nothing to prune.")
        return summary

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

        stored_key = _encrypt_secret(final_key)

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
            """, (clean_id, clean_name, clean_url, stored_key, clean_model, models_json_str, now, now))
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
                    "api_key": _decrypt_secret(row["api_key"]),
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

                dec_key = _decrypt_secret(r["api_key"])
                results.append({
                    "id": r["id"],
                    "name": r["name"],
                    "base_url": r["base_url"],
                    "api_key": dec_key,
                    "has_api_key": bool(dec_key),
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

    # --- Verified Command Replay Cache ---

    @staticmethod
    def normalize_command_query(query: str) -> str:
        """Normalize a user command for deterministic cache lookup (case/filler/punctuation insensitive)."""
        q = (query or "").strip().lower()
        q = re.sub(r"\s+", " ", q)
        q = q.strip(" .,!?;:\"'")
        # Strip leading wake-words and polite filler prefixes repeatedly
        prefix_pattern = re.compile(
            r"^(?:hey\s+friday|ok\s+friday|okay\s+friday|friday|please|can\s+you|could\s+you|would\s+you|will\s+you|just|so|well|now|alright|ok|okay|um|uh)\b[\s,:-]*"
        )
        while True:
            updated = prefix_pattern.sub("", q).strip(" .,!?;:\"'")
            if updated == q:
                break
            q = updated
        return q

    def get_cached_command(self, query: str) -> Optional[List[Dict[str, Any]]]:
        """Return cached verified tool calls for a repeated command, or None on miss."""
        norm = self.normalize_command_query(query)
        if not norm:
            return None
        now = datetime.now(timezone.utc).isoformat()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            row = cursor.execute(
                "SELECT tool_calls_json FROM command_cache WHERE normalized_query = ?",
                (norm,),
            ).fetchone()
            if not row:
                return None
            try:
                calls = json.loads(row["tool_calls_json"])
                if not isinstance(calls, list) or not calls:
                    return None
            except Exception:
                return None
            cursor.execute(
                "UPDATE command_cache SET hit_count = hit_count + 1, last_used = ? WHERE normalized_query = ?",
                (now, norm),
            )
            conn.commit()
            return calls

    def save_cached_command(self, query: str, tool_calls: List[Dict[str, Any]]) -> bool:
        """Store verified tool calls for a deterministic command so future repeats bypass LLM inference."""
        norm = self.normalize_command_query(query)
        if not norm or not tool_calls:
            return False
        now = datetime.now(timezone.utc).isoformat()
        payload = json.dumps(tool_calls, sort_keys=True, default=str)
        with self._get_connection() as conn:
            conn.cursor().execute(
                """
                INSERT INTO command_cache (normalized_query, raw_query, tool_calls_json, hit_count, created_at, last_used)
                VALUES (?, ?, ?, 1, ?, ?)
                ON CONFLICT(normalized_query) DO UPDATE SET
                    raw_query = excluded.raw_query,
                    tool_calls_json = excluded.tool_calls_json,
                    last_used = excluded.last_used
                """,
                (norm, query.strip(), payload, now, now),
            )
            conn.commit()
        return True

    def invalidate_cached_command(self, query: str) -> bool:
        """Remove a cached command (e.g. if environment changed and replay failed)."""
        norm = self.normalize_command_query(query)
        if not norm:
            return False
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM command_cache WHERE normalized_query = ?", (norm,))
            conn.commit()
            return cursor.rowcount > 0

    def get_command_cache_stats(self) -> Dict[str, int]:
        """Return count and total replay hits for the verified command cache."""
        with self._get_connection() as conn:
            row = conn.cursor().execute(
                "SELECT COUNT(*) AS cnt, COALESCE(SUM(hit_count), 0) AS hits FROM command_cache"
            ).fetchone()
            return {"count": int(row["cnt"]), "total_hits": int(row["hits"])}

    def clear_command_cache(self) -> int:
        """Clear all cached command replay entries and return deleted row count."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM command_cache")
            conn.commit()
            return int(cursor.rowcount)


# Global instance
memory_store = MemoryStore()
