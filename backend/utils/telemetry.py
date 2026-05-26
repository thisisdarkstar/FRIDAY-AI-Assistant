import logging
import threading
import time
from collections import defaultdict, deque
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class PerformanceTelemetry:
    """Lightweight in-memory performance telemetry collector."""

    MAX_POINTS = 500

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._points: deque[Dict[str, Any]] = deque(maxlen=self.MAX_POINTS)
        self._counters: Dict[str, int] = defaultdict(int)
        self._cumulative: Dict[str, float] = defaultdict(float)

    def record(self, category: str, label: str, duration_ms: float, meta: Optional[Dict[str, Any]] = None) -> None:
        with self._lock:
            self._points.append({
                "ts": datetime.now().isoformat(timespec="milliseconds"),
                "category": category,
                "label": label,
                "duration_ms": round(duration_ms, 1),
                **(meta or {}),
            })
            key = f"{category}:{label}"
            self._counters[key] += 1
            self._cumulative[key] += duration_ms

    def recent(self, limit: int = 100) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self._points)[-limit:]

    def summary(self) -> Dict[str, Any]:
        with self._lock:
            agg = {}
            for key in set(list(self._counters.keys())):
                agg[key] = {
                    "count": self._counters[key],
                    "total_ms": round(self._cumulative[key], 1),
                    "avg_ms": round(self._cumulative[key] / max(self._counters[key], 1), 1),
                }
            return agg

    def stats_by_category(self) -> Dict[str, Any]:
        with self._lock:
            cats: Dict[str, Dict[str, Any]] = {}
            for pt in self._points:
                cat = pt["category"]
                if cat not in cats:
                    cats[cat] = {"count": 0, "total_ms": 0.0, "labels": {}}
                cats[cat]["count"] += 1
                cats[cat]["total_ms"] += pt["duration_ms"]
                lbl = pt["label"]
                if lbl not in cats[cat]["labels"]:
                    cats[cat]["labels"][lbl] = {"count": 0, "total_ms": 0.0}
                cats[cat]["labels"][lbl]["count"] += 1
                cats[cat]["labels"][lbl]["total_ms"] += pt["duration_ms"]
            for cat in cats:
                c = cats[cat]
                c["avg_ms"] = round(c["total_ms"] / max(c["count"], 1), 1)
                for lbl in c["labels"]:
                    l = c["labels"][lbl]
                    l["avg_ms"] = round(l["total_ms"] / max(l["count"], 1), 1)
                    l["total_ms"] = round(l["total_ms"], 1)
                c["total_ms"] = round(c["total_ms"], 1)
            return cats

    def clear(self) -> None:
        with self._lock:
            self._points.clear()
            self._counters.clear()
            self._cumulative.clear()


# Module-level singleton
_telemetry = PerformanceTelemetry()


def get_telemetry() -> PerformanceTelemetry:
    return _telemetry


_TELEMETRY_TIMERS: Dict[str, float] = {}
_timer_lock = threading.Lock()


def start_timer(timer_id: str) -> None:
    with _timer_lock:
        _TELEMETRY_TIMERS[timer_id] = time.perf_counter()


def stop_timer(timer_id: str, category: str, label: str, meta: Optional[Dict[str, Any]] = None) -> float:
    with _timer_lock:
        start = _TELEMETRY_TIMERS.pop(timer_id, None)
    if start is None:
        return 0.0
    elapsed = (time.perf_counter() - start) * 1000
    _telemetry.record(category, label, elapsed, meta)
    return elapsed
