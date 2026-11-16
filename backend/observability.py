"""
FRIDAY AI - Observability, Request Correlation & Operational Metrics

Provides:
1. Request/task-scoped correlation id that automatically propagates through
   async ``await`` chains and ``asyncio.to_thread`` worker threads.
2. Production metrics tracking:
   - Per-tool invocations, successes, failures, success rates, p50/p95 latency.
   - Per-model LLM calls, latency percentiles, error rates.
   - Global failure-type histogram.
3. Lightweight execution tracing spans (sync & async context managers and decorators)
   for profiling latency across LLM, tool, and planner operations.
"""

import collections
import contextlib
import contextvars
import functools
import logging
import math
import threading
import time
import uuid
from typing import Any, Callable, Dict, List, Optional

# The current correlation id for the active request/task context.
_request_id_var: contextvars.ContextVar[str] = contextvars.ContextVar("friday_request_id", default="-")


def new_request_id(prefix: str = "req") -> str:
    """Generate a new correlation id and bind it to the current context."""
    rid = f"{prefix}_{uuid.uuid4().hex[:10]}"
    _request_id_var.set(rid)
    return rid


def set_request_id(request_id: str) -> None:
    """Bind an existing correlation id to the current context."""
    _request_id_var.set(request_id or "-")


def get_request_id() -> str:
    """Return the correlation id bound to the current context (or '-')."""
    return _request_id_var.get()


@contextlib.contextmanager
def request_scope(prefix: str = "req", request_id: Optional[str] = None):
    """
    Context manager that binds a correlation id for its block and restores the
    previous id on exit (so nested/sequential requests don't leak into each other).
    """
    token = _request_id_var.set(request_id or f"{prefix}_{uuid.uuid4().hex[:10]}")
    try:
        yield _request_id_var.get()
    finally:
        _request_id_var.reset(token)


class RequestIdLogFilter(logging.Filter):
    """Injects the current correlation id onto every LogRecord as ``request_id``."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = _request_id_var.get()
        return True


request_id_filter = RequestIdLogFilter()


# =========================================================================
# Operational Metrics & Failure Histograms (Phase 5 Item 5.4)
# =========================================================================

def _percentile(values: List[float], p: float) -> float:
    """Compute percentile from sample list."""
    if not values:
        return 0.0
    s = sorted(values)
    k = (len(s) - 1) * p
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return float(s[int(k)])
    return float(s[f] * (c - k) + s[c] * (k - f))


class MetricsCollector:
    """
    Thread-safe operational telemetry collector tracking:
    - Per-tool calls, success rate, and p50/p95 latency.
    - Per-model LLM calls, latency percentiles, and errors.
    - System-wide failure-type histogram.
    - Recent execution spans.
    """

    def __init__(self, max_samples_per_entity: int = 500, max_recent_spans: int = 100):
        self._lock = threading.Lock()
        self._max_samples = max_samples_per_entity
        self._tool_metrics: Dict[str, Dict[str, Any]] = collections.defaultdict(
            lambda: {
                "calls": 0,
                "successes": 0,
                "failures": 0,
                "durations": collections.deque(maxlen=self._max_samples),
                "failure_types": collections.defaultdict(int),
            }
        )
        self._llm_metrics: Dict[str, Dict[str, Any]] = collections.defaultdict(
            lambda: {
                "calls": 0,
                "successes": 0,
                "failures": 0,
                "durations": collections.deque(maxlen=self._max_samples),
                "errors": collections.defaultdict(int),
            }
        )
        self._failure_histogram: Dict[str, int] = collections.defaultdict(int)
        self._recent_spans: collections.deque = collections.deque(maxlen=max_recent_spans)

    def record_tool_call(
        self,
        tool_name: str,
        duration_ms: float,
        success: bool = True,
        failure_type: Optional[str] = None,
    ) -> None:
        """Record execution outcome and latency for an MCP tool."""
        with self._lock:
            entry = self._tool_metrics[tool_name]
            entry["calls"] += 1
            if success:
                entry["successes"] += 1
            else:
                entry["failures"] += 1
                if failure_type:
                    entry["failure_types"][failure_type] += 1
                    self._failure_histogram[failure_type] += 1
            entry["durations"].append(max(0.0, float(duration_ms)))

    def record_llm_call(
        self,
        model: str,
        provider: str,
        duration_ms: float,
        success: bool = True,
        error: Optional[str] = None,
    ) -> None:
        """Record execution outcome and latency for an LLM completion."""
        key = f"{provider}:{model}" if provider else model
        with self._lock:
            entry = self._llm_metrics[key]
            entry["calls"] += 1
            if success:
                entry["successes"] += 1
            else:
                entry["failures"] += 1
                if error:
                    entry["errors"][error[:60]] += 1
            entry["durations"].append(max(0.0, float(duration_ms)))

    def record_failure(self, failure_type: str, context: Optional[str] = None) -> None:
        """Directly record an occurrence of a classified FailureType."""
        with self._lock:
            self._failure_histogram[failure_type] += 1

    def record_span(self, span_data: Dict[str, Any]) -> None:
        """Append an execution span to the recent spans ring buffer."""
        with self._lock:
            self._recent_spans.append(span_data)

    def get_summary(self) -> Dict[str, Any]:
        """Generate structured metrics summary suitable for HUD /api/metrics consumption."""
        with self._lock:
            tools_summary = {}
            for t_name, data in self._tool_metrics.items():
                durations = list(data["durations"])
                calls = data["calls"]
                successes = data["successes"]
                failures = data["failures"]
                tools_summary[t_name] = {
                    "calls": calls,
                    "successes": successes,
                    "failures": failures,
                    "success_rate": round(successes / calls, 4) if calls > 0 else 1.0,
                    "avg_ms": round(sum(durations) / len(durations), 2) if durations else 0.0,
                    "p50_ms": round(_percentile(durations, 0.50), 2),
                    "p95_ms": round(_percentile(durations, 0.95), 2),
                    "failure_types": dict(data["failure_types"]),
                }

            llm_summary = {}
            for m_key, data in self._llm_metrics.items():
                durations = list(data["durations"])
                calls = data["calls"]
                successes = data["successes"]
                failures = data["failures"]
                llm_summary[m_key] = {
                    "calls": calls,
                    "successes": successes,
                    "failures": failures,
                    "success_rate": round(successes / calls, 4) if calls > 0 else 1.0,
                    "avg_ms": round(sum(durations) / len(durations), 2) if durations else 0.0,
                    "p50_ms": round(_percentile(durations, 0.50), 2),
                    "p95_ms": round(_percentile(durations, 0.95), 2),
                }

            return {
                "tools": tools_summary,
                "failure_histogram": dict(self._failure_histogram),
                "llm": llm_summary,
                "recent_spans": list(self._recent_spans),
                "total_tool_calls": sum(t["calls"] for t in self._tool_metrics.values()),
                "total_failures": sum(self._failure_histogram.values()),
            }

    def reset(self) -> None:
        """Reset all metrics (primarily for test isolation)."""
        with self._lock:
            self._tool_metrics.clear()
            self._llm_metrics.clear()
            self._failure_histogram.clear()
            self._recent_spans.clear()


# Global Singleton
metrics_collector = MetricsCollector()


def record_tool_call(
    tool_name: str,
    duration_ms: float,
    success: bool = True,
    failure_type: Optional[str] = None,
) -> None:
    metrics_collector.record_tool_call(tool_name, duration_ms, success, failure_type)


def record_llm_call(
    model: str,
    provider: str,
    duration_ms: float,
    success: bool = True,
    error: Optional[str] = None,
) -> None:
    metrics_collector.record_llm_call(model, provider, duration_ms, success, error)


def record_failure(failure_type: str, context: Optional[str] = None) -> None:
    metrics_collector.record_failure(failure_type, context)


def get_metrics_summary() -> Dict[str, Any]:
    return metrics_collector.get_summary()


def reset_metrics() -> None:
    metrics_collector.reset()


# =========================================================================
# Execution Tracing Spans
# =========================================================================

@contextlib.contextmanager
def span(name: str, attributes: Optional[Dict[str, Any]] = None):
    """
    Synchronous context manager that measures latency and logs a span.
    """
    t0 = time.perf_counter()
    rid = get_request_id()
    span_info: Dict[str, Any] = {
        "name": name,
        "request_id": rid,
        "started_at": time.time(),
        "attributes": dict(attributes or {}),
        "status": "ok",
        "error": None,
    }
    try:
        yield span_info
    except Exception as ex:
        span_info["status"] = "error"
        span_info["error"] = str(ex)
        raise
    finally:
        span_info["duration_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        metrics_collector.record_span(span_info)


@contextlib.asynccontextmanager
async def async_span(name: str, attributes: Optional[Dict[str, Any]] = None):
    """
    Asynchronous context manager that measures latency and logs a span.
    """
    t0 = time.perf_counter()
    rid = get_request_id()
    span_info: Dict[str, Any] = {
        "name": name,
        "request_id": rid,
        "started_at": time.time(),
        "attributes": dict(attributes or {}),
        "status": "ok",
        "error": None,
    }
    try:
        yield span_info
    except Exception as ex:
        span_info["status"] = "error"
        span_info["error"] = str(ex)
        raise
    finally:
        span_info["duration_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        metrics_collector.record_span(span_info)


def trace_span(name: Optional[str] = None, attributes: Optional[Dict[str, Any]] = None) -> Callable:
    """Decorator to measure and record execution span on sync or async functions."""
    def decorator(fn: Callable) -> Callable:
        span_name = name or fn.__name__
        if asyncio_iscoroutinefunction(fn):
            @functools.wraps(fn)
            async def async_wrapper(*args, **kwargs):
                async with async_span(span_name, attributes):
                    return await fn(*args, **kwargs)
            return async_wrapper
        else:
            @functools.wraps(fn)
            def sync_wrapper(*args, **kwargs):
                with span(span_name, attributes):
                    return fn(*args, **kwargs)
            return sync_wrapper
    return decorator


def asyncio_iscoroutinefunction(fn: Any) -> bool:
    import asyncio
    return asyncio.iscoroutinefunction(fn)
