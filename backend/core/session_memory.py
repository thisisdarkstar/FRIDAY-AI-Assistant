"""
SessionMemory - unified in-session state manager for FRIDAY AI.

Problem it solves:
    Previously, chatbot.py maintained a rolling LLM context window (persisted to
    JSON) and friday_agent.py maintained separate ephemeral state variables
    (_last_search_results, _last_download_candidates, etc.).  These two stores
    were invisible to each other: the LLM never knew about previous search results,
    and the agent's state was lost if the chatbot was re-instantiated.

Solution:
    SessionMemory is a single, thread-safe object that:
      • holds the LLM conversation context window (replaces chatbot._refresh_context)
      • holds agent-level ephemeral data (replaces friday_agent._last_search_results etc.)
      • persists the conversation log to disk on every commit (same JSON format as before)
      • is imported by both FridayBot and FridayAgent so they always share the same state
"""

from __future__ import annotations

import json
import logging
import re
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Default paths & limits
# ---------------------------------------------------------------------------
_DEFAULT_HISTORY_FILE = Path(__file__).parent / "logs" / "Chatbot_history.json"
_DEFAULT_MEMORY_WINDOW = 20   # number of exchange pairs kept in the LLM context

# ---------------------------------------------------------------------------
# Persona (imported lazily to avoid circular imports at module load time)
# ---------------------------------------------------------------------------


def _load_persona() -> str:
    try:
        from backend.utils.prompts import FRIDAY_PERSONA  # type: ignore
        return FRIDAY_PERSONA
    except ImportError:
        return "You are Friday, a highly intelligent and helpful AI assistant."


# ---------------------------------------------------------------------------
# SessionMemory
# ---------------------------------------------------------------------------

class SessionMemory:
    """
    Thread-safe, singleton-per-process session state.

    Attributes
    ----------
    Conversational state (shared with FridayBot):
        context_messages  - the sliding-window message list sent to the LLM
        history           - full persistent conversation log

    Agent ephemeral state (shared with FridayAgent):
        last_search_results        - most recent web-search result list
        last_search_query          - query that produced the results
        last_search_cursor         - pagination index into last_search_results
        last_download_candidates   - most recent download candidate list
        last_download_query        - query that produced the candidates
        last_downloaded_path       - path of the most recently downloaded file
        last_screenshot_path       - path of the most recently taken screenshot
        last_source                - "text" | "voice" - how the last input arrived
    """

    _instance: Optional["SessionMemory"] = None
    _init_lock = threading.Lock()

    def __new__(cls) -> "SessionMemory":
        if cls._instance is None:
            with cls._init_lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._initialised = False
                    cls._instance = instance
        return cls._instance

    def __init__(
        self,
        history_file: Optional[Path] = None,
        memory_window: int = _DEFAULT_MEMORY_WINDOW,
    ):
        if self._initialised:
            return

        self._lock = threading.Lock()
        self._history_file: Path = Path(history_file or _DEFAULT_HISTORY_FILE)
        self._memory_window: int = memory_window

        # --- Conversational state ---
        self.history: List[Dict[str, str]] = self._load_history()
        self.context_messages: List[Dict[str, str]] = []
        self._refresh_context()

        # --- Agent ephemeral state ---
        self.last_search_results: List[Dict[str, Any]] = []
        self.last_search_query: Optional[str] = None
        self.last_search_cursor: int = 0
        self.last_download_candidates: List[Dict[str, Any]] = []
        self.last_download_query: Optional[str] = None
        self.last_downloaded_path: Optional[str] = None
        self.last_screenshot_path: Optional[str] = None
        self.last_source: str = "text"

        # --- Search index for finding past conversations ---
        self._search_index: Dict[str, List[int]] = {}
        self._rebuild_search_index()

        # --- Tagged facts (persistent key-value store with TTL) ---
        self._facts: Dict[str, Dict[str, Any]] = {}
        self._load_facts()

        self._initialised = True
        logger.info("[SessionMemory] Initialised (window=%d)", memory_window)

    # ------------------------------------------------------------------
    # Conversation context helpers
    # ------------------------------------------------------------------

    def _refresh_context(self) -> None:
        """Rebuild the sliding-window context from the persona + recent history."""
        persona = _load_persona()
        with self._lock:
            self.context_messages = [{"role": "system", "content": persona}]
            recent = self.history[-self._memory_window:] if self._memory_window > 0 else []
            for entry in recent:
                if "user" in entry and "assistant" in entry:
                    self.context_messages.append({"role": "user", "content": entry["user"]})
                    self.context_messages.append({"role": "assistant", "content": entry["assistant"]})

    def get_context_for_llm(self, user_input: str) -> List[Dict[str, str]]:
        """Return a copy of the context window with *user_input* appended."""
        with self._lock:
            messages = list(self.context_messages)
        messages.append({"role": "user", "content": user_input})
        return messages

    def commit_interaction(self, user_input: str, assistant_output: str) -> None:
        """
        Record a completed exchange:
          1. Append to persistent history and save to disk.
          2. Append to the in-memory context window, trimming to window size.
          3. Index for search.
        """
        entry = {
            "timestamp": datetime.now().isoformat(),
            "user": user_input,
            "assistant": assistant_output,
        }
        with self._lock:
            self.history.append(entry)
            self.context_messages.append({"role": "user", "content": user_input})
            self.context_messages.append({"role": "assistant", "content": assistant_output})

            # Trim: keep system prompt (index 0) + last N*2 exchange messages
            max_len = 1 + self._memory_window * 2
            if len(self.context_messages) > max_len:
                self.context_messages = (
                    [self.context_messages[0]]
                    + self.context_messages[-(max_len - 1):]
                )

            # Update search index for both sides of the exchange.
            idx = len(self.history) - 1
            self._index_text(user_input, idx)
            self._index_text(assistant_output, idx)

        self._save_history()

    def _index_text(self, text: str, idx: int) -> None:
        words = set(re.findall(r"[a-z0-9]{3,}", (text or "").lower()))
        for word in words:
            if word not in self._search_index:
                self._search_index[word] = []
            if idx not in self._search_index[word]:
                self._search_index[word].append(idx)

    def _rebuild_search_index(self) -> None:
        """Build keyword search index from persisted history."""
        with self._lock:
            self._search_index = {}
            for idx, entry in enumerate(self.history):
                self._index_text(entry.get("user", ""), idx)
                self._index_text(entry.get("assistant", ""), idx)

    def _index_for_search(self, user_input: str) -> None:
        """Compatibility wrapper for older callers."""
        self._index_text(user_input, len(self.history) - 1)

    def find_past_conversation(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Find past conversations matching query keywords."""
        words = query.lower().split()
        indices: Dict[int, int] = {}
        with self._lock:
            for word in words:
                if word in self._search_index:
                    for idx in self._search_index[word]:
                        indices[idx] = indices.get(idx, 0) + 1
        if not indices:
            return []
        ranked = sorted(indices.items(), key=lambda x: x[1], reverse=True)[:limit]
        with self._lock:
            return [dict(self.history[idx]) for idx, _ in ranked]

    def recent_interactions(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Return the most recent interactions for memory-oriented questions."""
        limit = max(1, int(limit or 5))
        with self._lock:
            return [dict(entry) for entry in self.history[-limit:]]

    # ------------------------------------------------------------------
    # Agent ephemeral-state helpers
    # ------------------------------------------------------------------

    def remember_search_results(self, query: str, results: List[Dict[str, Any]]) -> None:
        """Store the latest web-search results and reset pagination."""
        with self._lock:
            self.last_search_query = query
            self.last_search_results = list(results or [])
            self.last_search_cursor = 0

    def remember_download_candidates(
        self, query: str, candidates: List[Dict[str, Any]]
    ) -> None:
        with self._lock:
            self.last_download_query = query
            self.last_download_candidates = list(candidates or [])

    def clear_search(self) -> None:
        with self._lock:
            self.last_search_results = []
            self.last_search_query = None
            self.last_search_cursor = 0

    # ------------------------------------------------------------------
    # Persistence helpers
    # ------------------------------------------------------------------

    def _load_history(self) -> List[Dict[str, str]]:
        try:
            self._history_file.parent.mkdir(parents=True, exist_ok=True)
            if not self._history_file.exists():
                return []
            content = self._history_file.read_text(encoding="utf-8").strip()
            return json.loads(content) if content else []
        except (json.JSONDecodeError, OSError) as exc:
            logger.error("[SessionMemory] Could not load history: %s", exc)
            return []

    # ------------------------------------------------------------------
    # Tagged facts API
    # ------------------------------------------------------------------

    def remember_fact(self, key: str, value: str, ttl_seconds: int = 86400) -> None:
        """Store a persistent fact with TTL (default 24h)."""
        expires_at = (datetime.now() + timedelta(seconds=ttl_seconds)).isoformat() if ttl_seconds else None
        with self._lock:
            self._facts[key.lower().strip()] = {
                "value": value,
                "created_at": datetime.now().isoformat(),
                "expires_at": expires_at,
            }
        self._save_facts()

    def recall_fact(self, key: str) -> Optional[str]:
        """Retrieve a fact by key. Returns None if not found or expired."""
        with self._lock:
            entry = self._facts.get(key.lower().strip())
            if entry is None:
                return None
            if entry.get("expires_at") and datetime.now() > datetime.fromisoformat(entry["expires_at"]):
                del self._facts[key.lower().strip()]
                return None
            return entry["value"]

    def search_facts(self, query: str) -> List[Dict[str, Any]]:
        """Search stored facts by keyword in key or value."""
        q = query.lower()
        results = []
        with self._lock:
            now = datetime.now()
            for key, entry in list(self._facts.items()):
                if entry.get("expires_at") and now > datetime.fromisoformat(entry["expires_at"]):
                    del self._facts[key]
                    continue
                if q in key or q in entry["value"].lower():
                    results.append({"key": key, "value": entry["value"], "created_at": entry["created_at"]})
        return sorted(results, key=lambda x: x["created_at"], reverse=True)

    def forget_fact(self, key: str) -> bool:
        """Remove a stored fact. Returns True if it existed."""
        with self._lock:
            existed = key.lower().strip() in self._facts
            self._facts.pop(key.lower().strip(), None)
        if existed:
            self._save_facts()
        return existed

    def all_facts(self) -> Dict[str, str]:
        """Return all non-expired facts as key-value pairs."""
        result = {}
        now = datetime.now()
        with self._lock:
            for key, entry in list(self._facts.items()):
                if entry.get("expires_at") and now > datetime.fromisoformat(entry["expires_at"]):
                    del self._facts[key]
                    continue
                result[key] = entry["value"]
        return result

    def _facts_path(self) -> Path:
        return self._history_file.parent / "facts.json"

    def _save_facts(self) -> None:
        try:
            path = self._facts_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            with self._lock:
                snapshot = dict(self._facts)
            threading.Thread(
                target=self._write_facts_snapshot,
                args=(snapshot,),
                daemon=True,
            ).start()
        except OSError as exc:
            logger.error("[SessionMemory] Could not save facts: %s", exc)

    def _write_facts_snapshot(self, snapshot: Dict[str, Any]) -> None:
        try:
            with self._facts_path().open("w", encoding="utf-8") as fh:
                json.dump(snapshot, fh, indent=2, ensure_ascii=False)
        except OSError as exc:
            logger.error("[SessionMemory] Could not persist facts: %s", exc)

    def _load_facts(self) -> None:
        path = self._facts_path()
        try:
            if path.exists():
                content = path.read_text(encoding="utf-8").strip()
                if content:
                    self._facts = json.loads(content)
        except (json.JSONDecodeError, OSError) as exc:
            logger.error("[SessionMemory] Could not load facts: %s", exc)

    def _save_history(self) -> None:
        try:
            self._history_file.parent.mkdir(parents=True, exist_ok=True)
            with self._lock:
                snapshot = list(self.history)
            threading.Thread(
                target=self._write_history_snapshot,
                args=(snapshot,),
                daemon=True,
            ).start()
        except OSError as exc:
            logger.error("[SessionMemory] Could not prepare history save: %s", exc)

    def _write_history_snapshot(self, snapshot: List[Dict[str, str]]) -> None:
        try:
            with self._history_file.open("w", encoding="utf-8") as fh:
                json.dump(snapshot, fh, indent=4, ensure_ascii=False)
        except OSError as exc:
            logger.error("[SessionMemory] Could not save history: %s", exc)

    # ------------------------------------------------------------------
    # Convenience
    # ------------------------------------------------------------------

    def reset(self) -> None:
        """Clear in-memory state (does NOT delete disk history)."""
        with self._lock:
            self.last_search_results = []
            self.last_search_query = None
            self.last_search_cursor = 0
            self.last_download_candidates = []
            self.last_download_query = None
            self.last_downloaded_path = None
            self.last_screenshot_path = None
        self._refresh_context()

    def __repr__(self) -> str:
        return (
            f"<SessionMemory history={len(self.history)} "
            f"ctx={len(self.context_messages)} "
            f"search_results={len(self.last_search_results)}>"
        )


# ---------------------------------------------------------------------------
# Module-level singleton accessor
# ---------------------------------------------------------------------------

def get_session_memory() -> SessionMemory:
    """Return the process-wide SessionMemory singleton."""
    return SessionMemory()
