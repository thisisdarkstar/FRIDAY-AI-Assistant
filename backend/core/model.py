"""
AI Decision Model Module

This module implements an intelligent query classification system that uses
language models to determine user intent and route commands to appropriate
handlers. It serves as the decision engine for the AI assistant.

Features:
- Intent classification with multiple categories
- Command parsing and normalization
- Few-shot learning for improved accuracy
- Robust error handling and fallbacks
- Persistent logging and chat history
- Support for multi-command queries

Author: AI Assistant
Version: 1.0
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json
import logging
import os
import re
from typing import List, TypedDict

from dotenv import load_dotenv
from openai import OpenAI

from backend.utils.intent_router import normalize_intent_text, route_simple_intents
from backend.utils.prompts import FEWSHOTS, preamble

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

logs_dir = Path("backend") / "logs"
logs_dir.mkdir(exist_ok=True, parents=True)
log_file = logs_dir / "model.log"

for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)

formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

file_handler = logging.FileHandler(log_file, encoding="utf-8")
file_handler.setFormatter(formatter)

root_logger = logging.getLogger()
root_logger.setLevel(logging.INFO)
root_logger.addHandler(file_handler)

logger = logging.getLogger(__name__)
logger.info("Logging to %s", log_file.absolute())

# =============================================================================
# ENVIRONMENT AND TYPE DEFINITIONS
# =============================================================================

load_dotenv()


class ChatMessage(TypedDict):
    """Type definition for OpenAI chat message format."""

    role: str
    content: str


class ChatLogEntry(TypedDict):
    """Type definition for chat history entries."""

    timestamp: str
    user: str
    assistant: str


@dataclass(frozen=True)
class ClassificationDetail:
    """Internal classification trace for observability and testing."""

    prompt: str
    normalized_prompt: str
    mode: str
    actions: tuple[str, ...]
    source: str
    confidence: str
    reason: str | None = None
    matched_guard: str | None = None
    llm_output: str | None = None


# =============================================================================
# CONFIGURATION
# =============================================================================

CONFIG = {
    "model_name": os.getenv("LLM_MODEL", "qwen2.5-1.5b-instruct"),
    "endpoint": os.getenv("LLM_ENDPOINT", "http://localhost:1234/v1"),
    "api_key": os.getenv("LLM_API_KEY", "lm-studio"),
    "chat_log_path": Path(os.getenv("CHAT_LOG_PATH", "backend/logs/ChatLog.json")),
    "log_enabled": True,
    "request_timeout": 30.0,
    "max_retries": 3,
    "retry_delay": 1.0,
}


# =============================================================================
# OPENAI CLIENT INITIALIZATION
# =============================================================================

client = OpenAI(
    base_url=CONFIG["endpoint"],
    api_key=CONFIG["api_key"],
    timeout=CONFIG["request_timeout"],
)


# =============================================================================
# CONSTANTS AND MAPPINGS
# =============================================================================

KNOWN_TYPES = (
    "google search",
    "youtube search",
    "open_app",
    "close_app",
    "system_info",
    "realtime",
    "general",
    "system",
    "window",
    "screenshot",
    "clipboard",
    "files",
    "download",
    "automation",
    "code",
    "content",
    "reminder",
    "play",
    "open",
    "close",
    "click",
    "double click",
)

CANONICAL_MAP = {
    "content python": "general explain python",
    "system mute system volume": "system mute",
    "system exit": "system exit",
    "window minimize": "window minimize_window",
    "window minimize window": "window minimize_window",
    "window maximize": "window maximize_window",
    "window maximize window": "window maximize_window",
    "window restore": "window maximize_window",
    "window close": "window close_window",
    "window close window": "window close_window",
    "screenshot": "screenshot take_screenshot",
    "screenshot take a screenshot": "screenshot take_screenshot",
    "screenshot take screenshot": "screenshot take_screenshot",
    "screenshot capture screen": "screenshot take_screenshot",
    "screenshot screen capture": "screenshot take_screenshot",
    "screenshot screen shot": "screenshot take_screenshot",
}

TARGET_ALIASES = {
    "google chrome": "chrome",
    "chrome browser": "chrome",
    "microsoft edge": "edge",
    "ms edge": "edge",
    "edge browser": "edge",
    "visual studio code": "vscode",
    "vs code": "vscode",
    "whats app": "whatsapp",
}

CONVERSATIONAL_REFERENCE_PATTERNS = (
    ("tell_me_how", re.compile(r"\b(?:can|could|would|will)\s+you\s+tell\s+me\s+how\s+to\b")),
    ("how_to_action", re.compile(r"\b(?:how to|how do i|how can i)\s+(?:open|close|switch|take|capture|set|change|adjust|search|find)\b")),
    ("if_i_say", re.compile(r"\bif\s+i\s+say\b")),
    ("what_happens_if", re.compile(r"\bwhat\s+happens\s+if\b")),
    ("thinking_about", re.compile(r"\b(?:i\s+was\s+thinking\s+about|thinking\s+about)\b")),
    ("tell_me_about", re.compile(r"\btell me about\b")),
    ("explain", re.compile(r"\bexplain\b")),
)

DIRECT_COMMAND_PREFIX_PATTERNS = (
    re.compile(r"^(?:please\s+)+"),
    re.compile(r"^(?:can|could|would|will)\s+you\s+"),
    re.compile(r"^(?:can|could|would|will)\s+u\s+"),
    re.compile(r"^(?:i\s+need\s+you\s+to|i\s+want\s+you\s+to)\s+"),
)

ACTION_CONNECTOR_RE = re.compile(r"\s*(?:,|\band then\b|\bthen\b|\band\b)\s*", re.IGNORECASE)
SAFE_CONTINUATION_RE = re.compile(r"[a-z0-9][a-z0-9\s\-.]*", re.IGNORECASE)

REALTIME_TOPICS = (
    "weather",
    "temperature",
    "forecast",
    "news",
    "latest",
    "stock",
    "price",
    "aqi",
    "current events",
)

GENERAL_PROMPT_PREFIXES = (
    "hello",
    "hi",
    "hey",
    "how are you",
    "who are you",
    "what can you do",
    "your capabilities",
    "tell me about",
    "explain",
    "what is ",
    "define ",
)


# =============================================================================
# CHAT HISTORY MANAGEMENT FUNCTIONS
# =============================================================================

def load_chat_log() -> List[ChatLogEntry]:
    """
    Load chat history from JSON file with comprehensive error handling.

    Returns:
        List[ChatLogEntry]: List of chat entries with timestamp, user, and assistant messages.
    """
    try:
        CONFIG["chat_log_path"].parent.mkdir(parents=True, exist_ok=True)

        if not CONFIG["chat_log_path"].exists():
            return []

        content = CONFIG["chat_log_path"].read_text(encoding="utf-8").strip()
        if not content:
            return []

        return json.loads(content)
    except json.JSONDecodeError as exc:
        logger.error("Error decoding chat log: %s", exc)
        return []
    except Exception as exc:
        logger.error("Unexpected error loading chat log: %s", exc)
        return []


def save_chat_log(log: List[ChatLogEntry]) -> None:
    """
    Save chat history to JSON file with error handling and conditional logging.
    """
    if not CONFIG["log_enabled"]:
        return

    try:
        CONFIG["chat_log_path"].parent.mkdir(parents=True, exist_ok=True)
        with CONFIG["chat_log_path"].open("w", encoding="utf-8") as handle:
            json.dump(log, handle, indent=4, ensure_ascii=False)
    except Exception as exc:
        logger.error("Error saving chat log: %s", exc)


# =============================================================================
# NORMALIZATION HELPERS
# =============================================================================

def _collapse_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _strip_terminal_punctuation(text: str) -> str:
    return _collapse_whitespace(re.sub(r"[?.!]+$", "", text).strip())


def _normalize_prompt_text(prompt: str) -> str:
    normalized = normalize_intent_text(prompt, source="text")
    return _strip_terminal_punctuation(normalized.lower())


def _normalize_target(target: str) -> str:
    cleaned = _collapse_whitespace(target.lower().strip())
    cleaned = re.sub(r"^(?:the|a|an|my|this)\s+", "", cleaned)
    cleaned = re.sub(r"\s+(?:app|application)\s*$", "", cleaned)
    cleaned = _strip_terminal_punctuation(cleaned)
    cleaned = TARGET_ALIASES.get(cleaned, cleaned)
    return cleaned


def _normalize_search_query(query: str) -> str:
    cleaned = _collapse_whitespace(query.lower().strip())
    cleaned = re.sub(r"^(?:for\s+)", "", cleaned)
    cleaned = _strip_terminal_punctuation(cleaned)
    return cleaned


def _default_general_action(normalized_prompt: str) -> str:
    return f"general {normalized_prompt}" if normalized_prompt else "general"


def _canonicalize_action(action: str) -> str:
    normalized = _collapse_whitespace(action.strip().lower())
    if not normalized:
        return ""

    normalized = CANONICAL_MAP.get(normalized, normalized)

    if normalized == "general":
        return normalized

    if normalized.startswith("general "):
        return f"general {_collapse_whitespace(normalized[len('general '):])}"

    if normalized.startswith("open_app "):
        target = _normalize_target(normalized[len("open_app "):])
        return f"open_app {target}" if target else "general"

    if normalized.startswith("open "):
        target = _normalize_target(normalized[len("open "):])
        return f"open_app {target}" if target else "general"

    if normalized.startswith("close_app "):
        target = _normalize_target(normalized[len("close_app "):])
        return f"close_app {target}" if target else "general"

    if normalized.startswith("close "):
        target = _normalize_target(normalized[len("close "):])
        return f"close_app {target}" if target else "general"

    if normalized.startswith("screenshot "):
        tail = normalized[len("screenshot "):].strip()
        if tail in {"take_screenshot", "take a screenshot", "take screenshot", "capture screen", "screen capture", "screen shot"}:
            return "screenshot take_screenshot"
        if tail in {"delete_screenshot", "delete screenshot"}:
            return "screenshot delete_screenshot"
        if tail in {"delete_all_screenshots", "delete all screenshots"}:
            return "screenshot delete_all_screenshots"
        if tail in {"list_screenshots", "list screenshots", "show screenshots"}:
            return "screenshot list_screenshots"

    if normalized.startswith("window activate_app_by_name "):
        target = _normalize_target(normalized[len("window activate_app_by_name "):])
        return f"window activate_app_by_name {target}" if target else "general"

    if normalized.startswith("window minimize_app_by_name "):
        target = _normalize_target(normalized[len("window minimize_app_by_name "):])
        return f"window minimize_app_by_name {target}" if target else "general"

    if normalized.startswith("window maximize_app_by_name "):
        target = _normalize_target(normalized[len("window maximize_app_by_name "):])
        return f"window maximize_app_by_name {target}" if target else "general"

    if normalized.startswith("realtime "):
        query = normalized[len("realtime "):].strip()
        if query.startswith("search for "):
            query = "search " + query[len("search for "):]
        return f"realtime {_collapse_whitespace(query)}" if query else "realtime"

    if normalized.startswith("google search "):
        query = _normalize_search_query(normalized[len("google search "):])
        return f"google search {query}" if query else "general"

    if normalized.startswith("youtube search "):
        query = _normalize_search_query(normalized[len("youtube search "):])
        return f"youtube search {query}" if query else "general"

    return normalized


def normalize_response(responses: List[str]) -> List[str]:
    """
    Normalize and clean up model output so callers get consistent canonical actions.
    """
    cleaned: List[str] = []
    seen: set[str] = set()

    for response in responses:
        if not isinstance(response, str):
            logger.warning("Skipping non-string response: %s", response)
            continue

        canonical = _canonicalize_action(response)
        if not canonical or canonical in seen:
            continue

        cleaned.append(canonical)
        seen.add(canonical)

    return cleaned


# =============================================================================
# CLASSIFICATION PIPELINE HELPERS
# =============================================================================

def _strip_direct_command_prefixes(text: str) -> str:
    cleaned = text
    changed = True
    while changed:
        changed = False
        for pattern in DIRECT_COMMAND_PREFIX_PATTERNS:
            updated = _collapse_whitespace(pattern.sub("", cleaned, count=1))
            if updated != cleaned:
                cleaned = updated
                changed = True
    return _strip_terminal_punctuation(cleaned)


def _match_conversational_reference(text: str) -> str | None:
    for name, pattern in CONVERSATIONAL_REFERENCE_PATTERNS:
        if pattern.search(text):
            return name
    return None


def _classify_general_guard(prompt_text: str) -> List[str]:
    if prompt_text.startswith(GENERAL_PROMPT_PREFIXES):
        return [_default_general_action(prompt_text)]
    return []


def _extract_google_search(text: str) -> str | None:
    match = re.search(r"(?:search\s+in\s+google|google search)\s+(.+)$", text)
    if match:
        query = _normalize_search_query(match.group(1))
        return query or None
    return None


def _extract_youtube_search(text: str) -> str | None:
    match = re.search(r"(?:search|find|play).*(?:on|in)?\s+youtube\s+(.+)$", text)
    if match:
        query = _normalize_search_query(match.group(1))
        return query or None
    return None


def _extract_generic_search(text: str) -> str | None:
    for pattern in (
        r"^search(?:\s+for)?\s+(.+)$",
        r"^find\s+(.+)$",
        r"^look up\s+(.+)$",
    ):
        match = re.match(pattern, text)
        if match:
            query = _normalize_search_query(match.group(1))
            return query or None
    return None


def _extract_realtime_query(text: str) -> str | None:
    if text.startswith(("who is ", "who are ")):
        return _strip_terminal_punctuation(text)

    if any(topic in text for topic in REALTIME_TOPICS):
        return _strip_terminal_punctuation(text)

    return None


def _classify_single_direct_segment(text: str) -> tuple[str, List[str]]:
    routes = route_simple_intents(text, source="text")
    if routes:
        return "deterministic_route", [route.canonical_action for route in routes]

    google_query = _extract_google_search(text)
    if google_query:
        return "explicit_google_search", [f"google search {google_query}"]

    youtube_query = _extract_youtube_search(text)
    if youtube_query:
        return "explicit_youtube_search", [f"youtube search {youtube_query}"]

    search_query = _extract_generic_search(text)
    if search_query:
        return "generic_search", [f"realtime search {search_query}"]

    realtime_query = _extract_realtime_query(text)
    if realtime_query:
        return "realtime_query", [f"realtime {realtime_query}"]

    return "none", []


def _is_safe_continuation_target(text: str) -> bool:
    if not text or _match_conversational_reference(text):
        return False
    if len(text.split()) > 3:
        return False
    return bool(SAFE_CONTINUATION_RE.fullmatch(text))


def _classify_multi_segments(text: str) -> List[str]:
    segments = [segment.strip() for segment in ACTION_CONNECTOR_RE.split(text) if segment.strip()]
    if len(segments) <= 1:
        return []

    results: List[str] = []
    previous_action_prefix: str | None = None

    for segment in segments:
        cleaned = _strip_direct_command_prefixes(segment)
        if not cleaned or _match_conversational_reference(cleaned):
            return []

        source, actions = _classify_single_direct_segment(cleaned)
        if actions:
            if len(actions) != 1:
                return []
            action = _canonicalize_action(actions[0])
            results.append(action)
            if action.startswith("open_app "):
                previous_action_prefix = "open_app"
            elif action.startswith("close_app "):
                previous_action_prefix = "close_app"
            else:
                previous_action_prefix = None
            continue

        if previous_action_prefix and _is_safe_continuation_target(cleaned):
            target = _normalize_target(cleaned)
            if not target:
                return []
            results.append(f"{previous_action_prefix} {target}")
            continue

        logger.debug("Rejected mixed multi-intent segment '%s' after source '%s'", cleaned, source)
        return []

    return results if len(results) > 1 else []


def _invoke_llm_classifier(prompt_text: str) -> str:
    messages: List[ChatMessage] = [
        {"role": "system", "content": preamble},
        *FEWSHOTS,
        {"role": "user", "content": prompt_text},
    ]

    result = client.chat.completions.create(
        model=CONFIG["model_name"],
        messages=messages,
        temperature=0.0,
        max_tokens=40,
        stream=False,
    )

    content = result.choices[0].message.content.strip() if result.choices else ""
    logger.info("LLM Classification Raw: %s", content)
    return content


def _parse_llm_actions(llm_output: str) -> List[str]:
    if not llm_output:
        return []

    parsed: List[str] = []
    for part in llm_output.replace("\n", ",").split(","):
        candidate = _canonicalize_action(part)
        if not candidate:
            continue
        if any(candidate.startswith(intent) for intent in KNOWN_TYPES):
            parsed.append(candidate)
    return normalize_response(parsed)


def _log_classification(detail: ClassificationDetail) -> None:
    logger.info(
        "classification_trace prompt=%r normalized=%r mode=%s source=%s guard=%s confidence=%s actions=%s llm_output=%r reason=%s",
        detail.prompt,
        detail.normalized_prompt,
        detail.mode,
        detail.source,
        detail.matched_guard,
        detail.confidence,
        list(detail.actions),
        detail.llm_output,
        detail.reason,
    )


# =============================================================================
# INTENT CLASSIFICATION ENGINE
# =============================================================================

def classify_query_detailed(prompt: str) -> ClassificationDetail:
    """
    Classify a user query and return structured trace information.
    """
    if not prompt or not isinstance(prompt, str):
        detail = ClassificationDetail(
            prompt=prompt if isinstance(prompt, str) else "",
            normalized_prompt="",
            mode="invalid",
            actions=("general",),
            source="validation",
            confidence="high",
            reason="empty_or_invalid_prompt",
        )
        _log_classification(detail)
        return detail

    normalized_prompt = _normalize_prompt_text(prompt)
    direct_candidate = _strip_direct_command_prefixes(normalized_prompt)
    matched_guard = _match_conversational_reference(normalized_prompt)

    if matched_guard:
        detail = ClassificationDetail(
            prompt=prompt,
            normalized_prompt=normalized_prompt,
            mode="conversational_reference",
            actions=(_default_general_action(normalized_prompt),),
            source="guardrail",
            confidence="high",
            reason="matched_conversational_reference",
            matched_guard=matched_guard,
        )
        _log_classification(detail)
        return detail

    multi_actions = normalize_response(_classify_multi_segments(direct_candidate))
    if multi_actions:
        detail = ClassificationDetail(
            prompt=prompt,
            normalized_prompt=normalized_prompt,
            mode="mixed_or_multi",
            actions=tuple(multi_actions),
            source="multi_segment_guarded",
            confidence="high",
            reason="all_segments_actionable",
        )
        _log_classification(detail)
        return detail

    source, actions = _classify_single_direct_segment(direct_candidate)
    normalized_actions = normalize_response(actions)
    if normalized_actions:
        mode = "direct_query" if normalized_actions[0].startswith(("realtime ", "google search ", "youtube search ", "system_info ")) else "direct_command"
        detail = ClassificationDetail(
            prompt=prompt,
            normalized_prompt=normalized_prompt,
            mode=mode,
            actions=tuple(normalized_actions),
            source=source,
            confidence="high",
            reason="guarded_direct_match",
        )
        _log_classification(detail)
        return detail

    general_actions = normalize_response(_classify_general_guard(normalized_prompt))
    if general_actions:
        detail = ClassificationDetail(
            prompt=prompt,
            normalized_prompt=normalized_prompt,
            mode="conversational_query",
            actions=tuple(general_actions),
            source="general_guard",
            confidence="medium",
            reason="obvious_general_prompt",
        )
        _log_classification(detail)
        return detail

    llm_output = None
    try:
        llm_output = _invoke_llm_classifier(normalized_prompt)
        llm_actions = _parse_llm_actions(llm_output)
    except Exception as exc:
        logger.error("Error in classify_query LLM stage: %s", exc)
        llm_actions = []

    if not llm_actions:
        llm_actions = [_default_general_action(normalized_prompt)]

    detail = ClassificationDetail(
        prompt=prompt,
        normalized_prompt=normalized_prompt,
        mode="semantic",
        actions=tuple(llm_actions),
        source="llm_classifier",
        confidence="medium" if llm_output else "low",
        reason="llm_semantic_fallback",
        llm_output=llm_output,
    )
    _log_classification(detail)
    return detail


def classify_query(prompt: str) -> List[str]:
    """
    Classify a user query using guarded deterministic routing plus an LLM fallback.

    Returns:
        List[str]: Canonical intent/action strings.
    """
    return list(classify_query_detailed(prompt).actions)


# =============================================================================
# CLI/TEST MODE
# =============================================================================

if __name__ == "__main__":
    print("Decision Model CLI (Ctrl+C to exit)")
    while True:
        try:
            user_input = input(">>> ")
            if not user_input.strip():
                print("[!] Please enter a non-empty query.")
                continue
            try:
                result = classify_query(user_input)
                print(result)
            except Exception as exc:
                print(f"[!] Error: {exc}")
        except KeyboardInterrupt:
            print("\n[!] Exiting Decision Model.")
            break
        except Exception as exc:
            print(f"[!] Unexpected error: {exc}")
