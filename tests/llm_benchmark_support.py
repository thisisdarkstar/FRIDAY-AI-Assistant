"""Shared helpers for the LLM brain + agent benchmark suite."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import json
import os
import re
from typing import Any, Literal

from openai import OpenAI


DEFAULT_BENCHMARK_MODELS = (
    "qwen2.5-1.5b-instruct",
)

MONTH_NAMES = (
    "january",
    "february",
    "march",
    "april",
    "may",
    "june",
    "july",
    "august",
    "september",
    "october",
    "november",
    "december",
)

DAY_NAMES = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)

TIME_RESPONSE_RE = re.compile(r"\b\d{1,2}:\d{2}\s?(?:am|pm)\b", re.IGNORECASE)
TARGET_CLEANUP_RE = re.compile(
    r"\b(?:please|for me|right now|now|thanks|thank you|boss)\b",
    re.IGNORECASE,
)
ACTION_CANONICAL_REWRITES = {
    "window minimize": "window minimize_window",
    "window minimize window": "window minimize_window",
    "window maximize": "window maximize_window",
    "window maximize window": "window maximize_window",
    "window close": "window close_window",
    "window close window": "window close_window",
    "screenshot take a screenshot": "screenshot take_screenshot",
    "screenshot capture screen": "screenshot take_screenshot",
    "screenshot screen capture": "screenshot take_screenshot",
}

ResponseShape = Literal[
    "dry_run_action",
    "conversation",
    "capabilities",
    "time",
]


class BenchmarkLLMUnavailable(RuntimeError):
    """Raised when the benchmark cannot reach a requested model."""


@dataclass(frozen=True)
class BenchmarkLLMConfig:
    """OpenAI-compatible connection details for a benchmark model."""

    model_name: str
    endpoint: str
    api_key: str
    timeout: float

    @classmethod
    def from_env(cls, model_name: str) -> "BenchmarkLLMConfig":
        endpoint = os.getenv("LLM_ENDPOINT", os.getenv("OPENAI_API_BASE", "http://localhost:1234/v1"))
        api_key = os.getenv("LLM_API_KEY", os.getenv("OPENAI_API_KEY", "lm-studio"))
        timeout = float(os.getenv("LLM_TIMEOUT", "30.0"))
        return cls(model_name=model_name, endpoint=endpoint, api_key=api_key, timeout=timeout)


class BenchmarkLLMClient:
    """Small injected LLM client so benchmark copies do not touch global state."""

    def __init__(self, config: BenchmarkLLMConfig):
        self.config = config
        self._client = OpenAI(
            base_url=config.endpoint,
            api_key=config.api_key,
            timeout=config.timeout,
        )

    def complete(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.0,
        max_tokens: int = 128,
    ) -> str:
        try:
            response = self._client.chat.completions.create(
                model=self.config.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=False,
            )
        except Exception as exc:
            raise BenchmarkLLMUnavailable(
                f"Unable to reach model '{self.config.model_name}' at {self.config.endpoint}: {exc}"
            ) from exc

        content = response.choices[0].message.content if response.choices else ""
        return (content or "").strip()


@dataclass(frozen=True)
class BenchmarkCase:
    """One benchmark query and its expected behavior."""

    case_id: str
    bucket: str
    query: str
    brain_match_mode: Literal["exact", "prefix"]
    expected_brain: tuple[str, ...]
    expected_agent_actions: tuple[str, ...] = ()
    response_shape: ResponseShape = "dry_run_action"
    description: str = ""

    @property
    def expects_agent_actions(self) -> bool:
        return bool(self.expected_agent_actions)


@dataclass(frozen=True)
class AgentRunResult:
    """Structured output from the benchmark-local agent copy."""

    response: str
    intent_name: str
    action_lines: tuple[str, ...]
    source: str
    used_llm: bool


@dataclass(frozen=True)
class CaseEvaluation:
    """One evaluated benchmark case for a single model."""

    model_name: str
    case_id: str
    bucket: str
    query: str
    brain_passed: bool
    agent_passed: bool
    agreement_passed: bool
    passed: bool
    expected_brain: tuple[str, ...]
    actual_brain: tuple[str, ...]
    expected_agent_actions: tuple[str, ...]
    actual_agent_actions: tuple[str, ...]
    response_shape: ResponseShape
    actual_response: str
    failure_messages: tuple[str, ...]


def get_benchmark_models() -> tuple[str, ...]:
    override = os.getenv("LLM_BENCHMARK_MODELS", "").strip()
    if not override:
        return DEFAULT_BENCHMARK_MODELS
    models = tuple(model.strip() for model in override.split(",") if model.strip())
    return models or DEFAULT_BENCHMARK_MODELS


def sanitize_target(text: str) -> str:
    cleaned = re.sub(r"^[\"'\s]+|[\"'\s]+$", "", text.strip())
    cleaned = re.sub(r"^(?:the|a|an|my|this)\s+", "", cleaned, flags=re.IGNORECASE)
    cleaned = TARGET_CLEANUP_RE.sub("", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .,!?")
    return cleaned.lower()


def canonicalize_action_line(action_line: str) -> str:
    cleaned = re.sub(r"\s+", " ", action_line.strip())
    if not cleaned:
        return ""
    if cleaned == "FRIDAY_SLEEP":
        return cleaned

    lowered = ACTION_CANONICAL_REWRITES.get(cleaned.lower(), cleaned.lower())

    if lowered.startswith("open_app "):
        return f"open_app {sanitize_target(lowered[len('open_app '):])}"

    if lowered.startswith("close_app "):
        return f"close_app {sanitize_target(lowered[len('close_app '):])}"

    if lowered.startswith("window activate_app_by_name "):
        return f"window activate_app_by_name {sanitize_target(lowered[len('window activate_app_by_name '):])}"

    if lowered.startswith("window minimize_app_by_name "):
        return f"window minimize_app_by_name {sanitize_target(lowered[len('window minimize_app_by_name '):])}"

    if lowered.startswith("window maximize_app_by_name "):
        return f"window maximize_app_by_name {sanitize_target(lowered[len('window maximize_app_by_name '):])}"

    if lowered.startswith("realtime "):
        query = lowered[len("realtime "):].replace("_", " ").strip()
        if query.startswith("search for "):
            query = "search " + query[len("search for "):]
        return f"realtime {query}"

    if lowered.startswith("google search "):
        query = lowered[len("google search "):].replace("_", " ").strip()
        return f"google search {query}"

    if lowered.startswith("youtube search "):
        query = lowered[len("youtube search "):].replace("_", " ").strip()
        return f"youtube search {query}"

    if lowered.startswith("screenshot "):
        tail = lowered[len("screenshot "):].strip()
        if tail in {"take a screenshot", "take screenshot", "capture screen", "screen capture", "take_screenshot"}:
            return "screenshot take_screenshot"

    return lowered


def matches_response_shape(shape: ResponseShape, response: str) -> bool:
    cleaned = response.strip()
    lowered = cleaned.lower()
    if not cleaned:
        return False

    if shape == "dry_run_action":
        parts = [part.strip() for part in cleaned.split("|") if part.strip()]
        return all(part.lower().startswith("dry run:") or part == "FRIDAY_SLEEP" for part in parts)

    if shape == "conversation":
        return not lowered.startswith("dry run:") and "error:" not in lowered

    if shape == "capabilities":
        if not matches_response_shape("conversation", cleaned):
            return False
        return any(
            phrase in lowered
            for phrase in ("i can", "open/close", "screenshots", "volume", "brightness")
        )

    if shape == "time":
        return bool(TIME_RESPONSE_RE.search(cleaned)) or any(month in lowered for month in MONTH_NAMES) or any(
            day in lowered for day in DAY_NAMES
        )

    return False


def evaluate_case(
    model_name: str,
    case: BenchmarkCase,
    actual_brain: tuple[str, ...],
    agent_result: AgentRunResult,
) -> CaseEvaluation:
    failures: list[str] = []

    if case.brain_match_mode == "exact":
        brain_passed = actual_brain == case.expected_brain
    else:
        brain_passed = bool(actual_brain) and len(actual_brain) == len(case.expected_brain) and all(
            actual.startswith(expected)
            for actual, expected in zip(actual_brain, case.expected_brain)
        )
    if not brain_passed:
        failures.append(
            f"brain expected {list(case.expected_brain)} but got {list(actual_brain)}"
        )

    actual_agent_actions = tuple(agent_result.action_lines)
    response_passed = matches_response_shape(case.response_shape, agent_result.response)

    if case.expects_agent_actions:
        agent_actions_passed = actual_agent_actions == case.expected_agent_actions
        agreement_passed = actual_brain == actual_agent_actions
    else:
        agent_actions_passed = not actual_agent_actions
        agreement_passed = not actual_agent_actions

    agent_passed = agent_actions_passed and response_passed

    if not agent_actions_passed:
        failures.append(
            f"agent expected actions {list(case.expected_agent_actions)} but got {list(actual_agent_actions)}"
        )
    if not response_passed:
        failures.append(
            f"agent response shape '{case.response_shape}' did not match: {agent_result.response!r}"
        )
    if not agreement_passed:
        failures.append(
            f"brain/agent disagreement: brain={list(actual_brain)} agent={list(actual_agent_actions)}"
        )

    return CaseEvaluation(
        model_name=model_name,
        case_id=case.case_id,
        bucket=case.bucket,
        query=case.query,
        brain_passed=brain_passed,
        agent_passed=agent_passed,
        agreement_passed=agreement_passed,
        passed=brain_passed and agent_passed and agreement_passed,
        expected_brain=case.expected_brain,
        actual_brain=actual_brain,
        expected_agent_actions=case.expected_agent_actions,
        actual_agent_actions=actual_agent_actions,
        response_shape=case.response_shape,
        actual_response=agent_result.response,
        failure_messages=tuple(failures),
    )


def build_skip_summary(model_name: str, reason: str) -> dict[str, Any]:
    return {
        "model_name": model_name,
        "status": "skipped",
        "reason": reason,
    }


def build_model_summary(model_name: str, evaluations: list[CaseEvaluation]) -> dict[str, Any]:
    total_cases = len(evaluations)
    brain_passed = sum(1 for item in evaluations if item.brain_passed)
    agent_passed = sum(1 for item in evaluations if item.agent_passed)
    case_passed = sum(1 for item in evaluations if item.passed)

    actionable = [item for item in evaluations if item.expected_agent_actions]
    actionable_total = len(actionable)
    agreement_passed = sum(1 for item in actionable if item.agreement_passed)

    multi_intent_cases = [item for item in evaluations if item.bucket == "multi_intent"]
    multi_intent_total = len(multi_intent_cases)
    multi_intent_exact = sum(1 for item in multi_intent_cases if item.passed)

    conversational_cases = [
        item for item in evaluations if item.bucket in {"conversation", "ambiguous"}
    ]
    conversational_total = len(conversational_cases)
    false_positives = sum(1 for item in conversational_cases if item.actual_agent_actions)

    breakdown: dict[str, dict[str, Any]] = {}
    ordered_buckets = []
    for item in evaluations:
        if item.bucket not in ordered_buckets:
            ordered_buckets.append(item.bucket)
    for bucket in ordered_buckets:
        bucket_cases = [item for item in evaluations if item.bucket == bucket]
        breakdown[bucket] = {
            "cases": len(bucket_cases),
            "passed": sum(1 for item in bucket_cases if item.passed),
            "brain_passed": sum(1 for item in bucket_cases if item.brain_passed),
            "agent_passed": sum(1 for item in bucket_cases if item.agent_passed),
        }

    failure_entries = [
        {
            "case_id": item.case_id,
            "bucket": item.bucket,
            "query": item.query,
            "messages": list(item.failure_messages),
        }
        for item in evaluations
        if not item.passed
    ]

    return {
        "model_name": model_name,
        "status": "completed",
        "total_cases": total_cases,
        "case_passed": case_passed,
        "brain_passed": brain_passed,
        "agent_passed": agent_passed,
        "actionable_total": actionable_total,
        "agreement_passed": agreement_passed,
        "multi_intent_total": multi_intent_total,
        "multi_intent_exact": multi_intent_exact,
        "conversational_total": conversational_total,
        "false_positives": false_positives,
        "category_breakdown": breakdown,
        "failures": failure_entries,
    }


def format_percent(numerator: int, denominator: int) -> str:
    if denominator == 0:
        return "n/a"
    return f"{(numerator / denominator) * 100:.1f}%"


def _format_table(headers: list[str], rows: list[list[str]]) -> str:
    widths = [len(header) for header in headers]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(cell))

    divider = " | ".join("-" * width for width in widths)
    header_line = " | ".join(header.ljust(widths[index]) for index, header in enumerate(headers))
    lines = [header_line, divider]
    for row in rows:
        lines.append(" | ".join(cell.ljust(widths[index]) for index, cell in enumerate(row)))
    return "\n".join(lines)


def format_overview_table(summaries: list[dict[str, Any]]) -> str:
    headers = ["Model", "Status", "Cases", "Brain", "Agent", "Agree", "Multi", "False+"]
    rows: list[list[str]] = []

    for summary in summaries:
        if summary.get("status") != "completed":
            rows.append(
                [
                    summary["model_name"],
                    summary["status"],
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    summary.get("reason", "")[:40],
                ]
            )
            continue

        rows.append(
            [
                summary["model_name"],
                "ok",
                f"{summary['case_passed']}/{summary['total_cases']}",
                format_percent(summary["brain_passed"], summary["total_cases"]),
                format_percent(summary["agent_passed"], summary["total_cases"]),
                format_percent(summary["agreement_passed"], summary["actionable_total"]),
                format_percent(summary["multi_intent_exact"], summary["multi_intent_total"]),
                format_percent(summary["false_positives"], summary["conversational_total"]),
            ]
        )

    return _format_table(headers, rows)


def format_category_table(summary: dict[str, Any]) -> str:
    headers = ["Bucket", "Cases", "Pass", "Brain", "Agent"]
    rows: list[list[str]] = []
    for bucket, details in summary.get("category_breakdown", {}).items():
        rows.append(
            [
                bucket,
                str(details["cases"]),
                f"{details['passed']}/{details['cases']}",
                format_percent(details["brain_passed"], details["cases"]),
                format_percent(details["agent_passed"], details["cases"]),
            ]
        )
    return _format_table(headers, rows)


def make_machine_summary(summary: dict[str, Any]) -> str:
    if summary.get("status") != "completed":
        payload = {
            "model_name": summary["model_name"],
            "status": summary["status"],
            "reason": summary.get("reason", ""),
        }
    else:
        payload = {
            "model_name": summary["model_name"],
            "status": summary["status"],
            "case_accuracy": format_percent(summary["case_passed"], summary["total_cases"]),
            "brain_accuracy": format_percent(summary["brain_passed"], summary["total_cases"]),
            "agent_accuracy": format_percent(summary["agent_passed"], summary["total_cases"]),
            "agreement_rate": format_percent(summary["agreement_passed"], summary["actionable_total"]),
            "multi_intent_exact_match_rate": format_percent(
                summary["multi_intent_exact"],
                summary["multi_intent_total"],
            ),
            "false_positive_rate": format_percent(
                summary["false_positives"],
                summary["conversational_total"],
            ),
            "category_breakdown": summary["category_breakdown"],
            "failure_count": len(summary["failures"]),
            "failed_case_ids": [failure["case_id"] for failure in summary["failures"]],
        }
    return json.dumps(payload, sort_keys=True)


def summarize_failures(summary: dict[str, Any], *, limit: int = 8) -> str:
    if summary.get("status") != "completed":
        return summary.get("reason", "benchmark skipped")

    header = [
        f"Benchmark failed for model {summary['model_name']}.",
        format_overview_table([summary]),
        "",
    ]
    details = []
    for failure in summary["failures"][:limit]:
        messages = "; ".join(failure["messages"])
        details.append(f"[{failure['bucket']}] {failure['case_id']}: {messages} | query={failure['query']!r}")
    if len(summary["failures"]) > limit:
        details.append(f"... {len(summary['failures']) - limit} more failing case(s)")
    return "\n".join(header + details)


def make_timestamp() -> str:
    return datetime.now().isoformat(timespec="seconds")
