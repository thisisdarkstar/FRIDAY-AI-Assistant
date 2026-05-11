"""
Disk-based LRU cache for brain classification results.

Only caches queries whose classification came from the LLM (expensive path).
Deterministic, history-dependent, and time-sensitive queries are never cached.

Usage:
    from backend.core.intent_cache import IntentCache
    cache = IntentCache()
    result = cache.get(normalized_query)  # None on miss
    cache.set(normalized_query, serialized_detail)
"""

from __future__ import annotations

import json
import logging
import re
import threading
from collections import OrderedDict
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

_DATA_FILE = Path(__file__).parent.parent.parent / "data" / "intent_cache.json"
_MAX_ENTRIES = 300

# Patterns that indicate a query is too dynamic to cache (contains a variable argument)
_DYNAMIC_PREFIXES = re.compile(
    r"^(?:search\s+for\s+|google\s+|bing\s+|youtube\s+|find\s+|look\s+up\s+|"
    r"open\s+|close\s+|play\s+|download\s+|remind\s+me\s+|set\s+(?:a\s+)?(?:reminder|alarm|timer)\s+)",
    re.IGNORECASE,
)
_TIME_SENSITIVE_RE = re.compile(
    r"\b(?:time|date|day|today|now|weather|temperature|battery|cpu|ram|memory|"
    r"screenshot|screen|clipboard|selected|selection)\b",
    re.IGNORECASE,
)


class IntentCache:
    def __init__(self, path: Path = _DATA_FILE, max_entries: int = _MAX_ENTRIES) -> None:
        self._path = path
        self._max = max_entries
        self._lock = threading.Lock()
        self._cache: OrderedDict[str, dict[str, Any]] = OrderedDict()
        self._load()

    def _load(self) -> None:
        try:
            if self._path.exists():
                raw = json.loads(self._path.read_text(encoding="utf-8"))
                for key, value in raw.items():
                    self._cache[key] = value
        except Exception as exc:
            logger.debug("[IntentCache] Load failed: %s", exc)

    def _save(self) -> None:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(
                json.dumps(dict(self._cache), indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        except Exception as exc:
            logger.debug("[IntentCache] Save failed: %s", exc)

    @staticmethod
    def is_cacheable(normalized_query: str) -> bool:
        """Return True if this query's classification result can be safely cached."""
        if not normalized_query or len(normalized_query) < 3:
            return False
        if _DYNAMIC_PREFIXES.match(normalized_query):
            return False
        if _TIME_SENSITIVE_RE.search(normalized_query):
            return False
        return True

    def get(self, key: str) -> Optional[dict[str, Any]]:
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
                logger.debug("[IntentCache] HIT for %r", key[:60])
                return dict(self._cache[key])
        return None

    def set(self, key: str, value: dict[str, Any]) -> None:
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
            self._cache[key] = dict(value)
            while len(self._cache) > self._max:
                self._cache.popitem(last=False)
        self._save()


_instance: Optional[IntentCache] = None
_init_lock = threading.Lock()


def get_intent_cache() -> IntentCache:
    global _instance
    if _instance is None:
        with _init_lock:
            if _instance is None:
                _instance = IntentCache()
    return _instance
