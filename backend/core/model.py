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
from typing import Any, List, TypedDict

from dotenv import load_dotenv
from openai import OpenAI

from cachetools import TTLCache
from threading import Lock

from backend.utils.friday_logging import configure_named_logger
from backend.utils.intent_router import normalize_intent_text, route_simple_intents
from backend.utils.prompts import FEWSHOTS, FEWSHOTS_TURBO, preamble
from backend.core.action_plan import ActionPlan, action_plans_from_canonical

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

logger = configure_named_logger(__name__, log_file="model.log", propagate=True)
logger.info("Model classifier logging initialized")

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

    @property
    def action_plans(self) -> tuple[ActionPlan, ...]:
        """Typed action plans derived from the canonical action strings."""
        return action_plans_from_canonical(
            self.actions,
            confidence=self.confidence,
            source=self.source,
            reason=self.reason,
        )


# =============================================================================
# CONFIGURATION
# =============================================================================

def _build_config() -> dict:
    return {
        "model_name": os.getenv("LLM_MODEL", "qwen2.5-1.5b-instruct"),
        "endpoint": os.getenv("LLM_ENDPOINT", os.getenv("OPENAI_API_BASE", "http://localhost:1234/v1")),
        "api_key": os.getenv("LLM_API_KEY", os.getenv("OPENAI_API_KEY", "lm-studio")),
        "chat_log_path": Path(os.getenv("CHAT_LOG_PATH", "backend/logs/ChatLog.json")),
        "log_enabled": True,
        "request_timeout": 30.0,
        "max_retries": 3,
        "retry_delay": 1.0,
    }


CONFIG = _build_config()


# =============================================================================
# OPENAI CLIENT INITIALIZATION
# =============================================================================

def _build_client() -> OpenAI:
    return OpenAI(
        base_url=CONFIG["endpoint"],
        api_key=CONFIG["api_key"],
        timeout=CONFIG["request_timeout"],
    )


client = _build_client()


# =============================================================================
# CLASSIFICATION CACHE
# =============================================================================

_classify_cache: TTLCache = TTLCache(maxsize=256, ttl=300)
_classify_lock = Lock()


def _cached_classify(prompt: str, history_key: str = "") -> str | None:
    key = (prompt.lower().strip(), history_key)
    with _classify_lock:
        return _classify_cache.get(key)


def _store_classify(prompt: str, result: str, history_key: str = "") -> None:
    key = (prompt.lower().strip(), history_key)
    with _classify_lock:
        _classify_cache[key] = result


# =============================================================================
# CLASSIFIER MODE
# =============================================================================

_CLASSIFIER_MODE = os.getenv("FRIDAY_CLASSIFIER_MODE", "turbo")


# =============================================================================
# PRE-BUILT BASE MESSAGES
# =============================================================================

def _build_fewshot_messages(fewshots: list[dict]) -> list[ChatMessage]:
    messages: list[ChatMessage] = []
    for item in fewshots:
        role = item.get("role")
        content = item.get("content", "")
        if role == "assistant":
            content = _actions_to_json_content(content)
        messages.append({"role": role, "content": content})
    return messages


if _CLASSIFIER_MODE == "full":
    _base_fewshots = FEWSHOTS
else:
    _base_fewshots = FEWSHOTS_TURBO

_BASE_MESSAGES_BUILT = False
_BASE_MESSAGES: list[ChatMessage] = []


def _ensure_base_messages() -> list[ChatMessage]:
    global _BASE_MESSAGES_BUILT, _BASE_MESSAGES
    if not _BASE_MESSAGES_BUILT:
        _BASE_MESSAGES = [
            {"role": "system", "content": preamble},
            *_build_fewshot_messages(_base_fewshots),
        ]
        _BASE_MESSAGES_BUILT = True
    return _BASE_MESSAGES


def reload_model_config(env_path: str | Path | None = None) -> None:
    global CONFIG, client, _CLASSIFIER_MODE, _base_fewshots, _BASE_MESSAGES_BUILT, _BASE_MESSAGES
    if env_path:
        load_dotenv(env_path, override=True)
    else:
        load_dotenv(override=True)
    CONFIG = _build_config()
    client = _build_client()
    _CLASSIFIER_MODE = os.getenv("FRIDAY_CLASSIFIER_MODE", "turbo")
    _base_fewshots = FEWSHOTS if _CLASSIFIER_MODE == "full" else FEWSHOTS_TURBO
    _BASE_MESSAGES_BUILT = False
    _BASE_MESSAGES = _ensure_base_messages()
    logger.info(
        "Model classifier config reloaded model=%s endpoint=%s",
        CONFIG["model_name"],
        CONFIG["endpoint"],
    )


# =============================================================================
# CONSTANTS AND MAPPINGS
# =============================================================================

KNOWN_TYPES = (
    "google search",
    "bing search",
    "youtube search",
    "open_app",
    "close_app",
    "system_info",
    "realtime",
    "general",
    "chat",
    "capability_query",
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
    "weather",
    "memory",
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
    ("tell_me_how", re.compile(
        r"\b(?:(?:can|could|would|will)\s+you\s+)?tell\s+me\s+how\s+(?:to|i\s+can|i\s+could|one\s+(?:can|could))\b"
        r"|\b(?:can|could|would|will)\s+you\s+tell\s+me\s+how\s+to\b"
    )),
    ("how_to_action", re.compile(
        r"\b(?:how\s+to|how\s+do\s+i|how\s+can\s+i|how\s+would\s+i|how\s+do\s+you)\s+"
        r"(?:open|close|switch|take|capture|set|change|adjust|search|find|"
        r"install|uninstall|update|upgrade|enable|disable|configure|setup|fix|use|access|get|run)\b"
    )),
    ("how_can_i_procedural", re.compile(
        r"\bhow\s+(?:can|should|would|do)\s+(?:i|you|one|we)\s+"
        r"(?:install|uninstall|update|upgrade|enable|disable|configure|setup|fix|use|access|get|run|"
        r"open|close|switch|change|adjust|find|search|connect|download|remove|delete|add)\b"
    )),
    ("if_i_say", re.compile(r"\bif\s+i\s+say\b")),
    ("what_happens_if", re.compile(r"\bwhat\s+happens\s+if\b")),
    ("thinking_about", re.compile(r"\b(?:i\s+was\s+thinking\s+about|thinking\s+about)\b")),
    ("tell_me_about", re.compile(r"\btell me about\b")),
    ("explain", re.compile(r"\bexplain\b")),
    # Additional hypothetical / reference patterns
    ("wondering_if", re.compile(r"\bi\s+(?:was\s+)?wondering\s+(?:if|about)\b")),
    ("what_if_scenario", re.compile(r"\bwhat\s+if\s+(?:i|you|we|someone)\b")),
    ("just_wondering", re.compile(r"\bjust\s+wondering\b")),
    ("walk_me_through", re.compile(r"\bwalk\s+me\s+through\b")),
    ("curious_about", re.compile(r"\bcurious\s+(?:about|if|whether)\b")),
    ("suppose", re.compile(r"\bsuppose\s+(?:i|you|we)\b")),
    ("imagine_if", re.compile(r"\bimagine\s+if\b")),
    ("show_me_how", re.compile(r"\bshow\s+me\s+how\s+to\b")),
)

DIRECT_COMMAND_PREFIX_PATTERNS = (
    re.compile(r"^(?:please\s+)+"),
    re.compile(r"^ok(?:ay)?\s+"),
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

ORDINAL_WORDS = {
    "first": 1,
    "1st": 1,
    "second": 2,
    "2nd": 2,
    "third": 3,
    "3rd": 3,
    "fourth": 4,
    "4th": 4,
    "fifth": 5,
    "5th": 5,
}

FILE_EXTENSION_KEYWORDS = (
    "pdf",
    "doc",
    "docx",
    "ppt",
    "pptx",
    "xls",
    "xlsx",
    "csv",
    "txt",
    "zip",
)

# Greeting / social openers → routed to chat mode
GREETING_PREFIXES = (
    "hello",
    "hi",
    "hey",
    "howdy",
    "greetings",
    "good morning",
    "good afternoon",
    "good evening",
    "good night",
    "what's up",
    "whats up",
    "sup",
)

# Regex patterns for social / identity questions
SOCIAL_PATTERNS = (
    re.compile(r"^how are you"),
    re.compile(r"^who are you"),
    re.compile(r"^what(?:'s| is) your name"),
    re.compile(r"^are you (?:there|alive|real|ok|okay)"),
)

# Capability questions → return capabilities list directly
CAPABILITY_PREFIXES = (
    "what can you do",
    "what can you help",
    "what are your capabilities",
    "your capabilities",
    "what all can you",
    "everything you can do",
    "show me what you can",
    "what things can you",
)

# General knowledge / factual starters - routes to conversational_query, avoids LLM call
# Note: "explain" and "tell me about" are caught earlier by CONVERSATIONAL_REFERENCE_PATTERNS
GENERAL_PROMPT_PREFIXES = (
    "what is ", "what are ", "what was ", "what were ",
    "why is ", "why are ", "why was ", "why were ", "why do ", "why does ",
    "where is ", "where are ", "where can ",
    "when did ", "when does ", "when is ",
    "who is ", "who was ", "who are ",
    "how does ", "how do ",
    "describe ", "tell me what ", "define ",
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
        logger.warning("Error decoding chat log: %s", exc, exc_info=True)
        return []
    except Exception:
        logger.exception("Unexpected error loading chat log")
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
    except Exception:
        logger.exception("Error saving chat log")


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


def _normalize_download_query(query: str) -> str:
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

    if normalized.startswith("chat "):
        return f"chat {_collapse_whitespace(normalized[len('chat '):])}"

    if normalized.startswith("capability_query "):
        return f"capability_query {_collapse_whitespace(normalized[len('capability_query '):])}"

    if normalized.startswith("system adjust_volume "):
        level = normalized[len("system adjust_volume "):].strip("% ")
        return f"system adjust_volume {level}"

    if normalized.startswith("system set volume "):
        level = normalized[len("system set volume "):].strip("% ")
        return f"system adjust_volume {level}"

    if normalized.startswith("system adjust_brightness "):
        level = normalized[len("system adjust_brightness "):].strip("% ")
        return f"system adjust_brightness {level}"

    if normalized.startswith("system set brightness "):
        level = normalized[len("system set brightness "):].strip("% ")
        return f"system adjust_brightness {level}"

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
        if any(w in query for w in ("weather", "temperature", "forecast", "how is it outside")):
            return f"system get_weather {query}"
        if re.search(r"\b(?:date|month|year)\b", query):
            return "system get_date"
        if re.search(r"\b(?:day|today)\b", query):
            return "system get_day"
        if re.search(r"\b(?:time|clock|hour)\b", query):
            return "system get_time"
        return f"search search {query}" if query else "general"

    if normalized.startswith("google search "):
        query = _normalize_search_query(normalized[len("google search "):])
        return f"search search {query}" if query else "general"

    if normalized.startswith("bing search "):
        query = _normalize_search_query(normalized[len("bing search "):])
        return f"search bing_search {query}" if query else "general"

    if normalized.startswith("youtube search "):
        query = _normalize_search_query(normalized[len("youtube search "):])
        return f"search youtube_search {query}" if query else "general"

    if normalized.startswith("download query "):
        query = _normalize_download_query(normalized[len("download query "):])
        return f"download query {query}" if query else "general"

    if normalized.startswith("download result "):
        tail = _collapse_whitespace(normalized[len("download result "):])
        return f"download download_from_cache {tail}" if tail else "general"

    if normalized.startswith("download "):
        query = _normalize_download_query(normalized[len("download "):])
        return f"download {query}" if query else "general"

    if normalized.startswith("clipboard "):
        tail = _collapse_whitespace(normalized[len("clipboard "):])
        if not tail or tail in {"read", "show", "view", "get", "content", "contents", "paste"}:
            return "clipboard read"
        if tail == "history":
            return "clipboard history"
        if tail.startswith("write "):
            payload = tail[len("write "):].strip()
            return f"clipboard write {payload}" if payload else "clipboard read"
        if tail.startswith("copy "):
            payload = tail[len("copy "):].strip()
            return f"clipboard write {payload}" if payload else "clipboard read"
        return f"clipboard {tail}"

    if normalized.startswith("automation "):
        tail = _collapse_whitespace(normalized[len("automation "):])
        _ALLOWED_COMBOS = frozenset({
            "ctrl+c", "ctrl+v", "ctrl+x", "ctrl+z", "ctrl+y", "ctrl+a",
            "ctrl+f", "ctrl+s", "ctrl+n", "ctrl+t", "ctrl+w",
            "ctrl+shift+t", "ctrl+shift+esc",
            "alt+tab", "win+l", "win+d", "win+shift+s", "space",
        })
        combo = tail[len("hotkey "):].strip() if tail.startswith("hotkey ") else tail
        if combo in _ALLOWED_COMBOS:
            return f"automation press_hotkey {combo}"
        return f"automation {tail}" if tail else "automation"

    if normalized.startswith("files "):
        tail = _collapse_whitespace(normalized[len("files "):])
        _SAFE_DIRS = frozenset({"downloads", "documents", "desktop", "pictures", "music", "videos"})
        if tail.startswith("list "):
            dir_name = tail[len("list "):].strip()
            if dir_name in _SAFE_DIRS:
                return f"files list {dir_name}"
            return "files list downloads"
        if not tail or tail == "list":
            return "files list downloads"
        return f"files {tail}"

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


_LEVEL_WORD_RE = re.compile(
    r"\b(?:\d{1,3}|zero|nothing|minimum|min|lowest|maximum|max|full|hundred|one hundred)\b"
)
_VOLUME_WORD_RE = re.compile(r"\b(?:volume|audio|sound)\b")
_BRIGHTNESS_WORD_RE = re.compile(r"\bbrightness\b")


def _canonicalize_for_safety_check(action: str) -> str:
    canonical = _canonicalize_action(action)
    raw = _collapse_whitespace((canonical or action or "").strip().lower())

    # The older LLM tool prompt sometimes emits bare tool names; normalize those
    # into the same shape used by deterministic routes before applying guards.
    bare_system_aliases = {
        "increase_volume": "system increase_volume",
        "decrease_volume": "system decrease_volume",
        "increase_brightness": "system increase_brightness",
        "decrease_brightness": "system decrease_brightness",
        "mute_audio": "system mute_audio",
        "unmute_audio": "system unmute_audio",
    }
    if raw in bare_system_aliases:
        return bare_system_aliases[raw]
    if raw.startswith("adjust_volume "):
        return f"system {raw}"
    if raw.startswith("adjust_brightness "):
        return f"system {raw}"
    return raw


def _has_absolute_volume_request(prompt_text: str) -> bool:
    return bool(_VOLUME_WORD_RE.search(prompt_text) and _LEVEL_WORD_RE.search(prompt_text))


def _has_relative_volume_request(prompt_text: str, direction: str) -> bool:
    if direction == "up":
        return bool(
            re.search(r"\blouder\b", prompt_text)
            or (
                _VOLUME_WORD_RE.search(prompt_text)
                and re.search(r"\b(?:increase|raise|boost|turn up|up|higher)\b", prompt_text)
            )
        )
    return bool(
        re.search(r"\bquieter\b", prompt_text)
        or (
            _VOLUME_WORD_RE.search(prompt_text)
            and re.search(r"\b(?:decrease|lower|reduce|turn down|down)\b", prompt_text)
        )
    )


def _has_absolute_brightness_request(prompt_text: str) -> bool:
    return bool(_BRIGHTNESS_WORD_RE.search(prompt_text) and _LEVEL_WORD_RE.search(prompt_text))


def _has_relative_brightness_request(prompt_text: str, direction: str) -> bool:
    if direction == "up":
        return bool(
            re.search(r"\bbrighter\b", prompt_text)
            or (
                _BRIGHTNESS_WORD_RE.search(prompt_text)
                and re.search(r"\b(?:increase|raise|brighten|turn up|up|higher)\b", prompt_text)
            )
        )
    return bool(
        re.search(r"\b(?:darker|dimmer|dim screen|dim the screen)\b", prompt_text)
        or (
            _BRIGHTNESS_WORD_RE.search(prompt_text)
            and re.search(r"\b(?:decrease|lower|dim|turn down|down)\b", prompt_text)
        )
    )


def action_matches_prompt(action: str, prompt_text: str) -> bool:
    """
    Return False when a model-proposed system action is not explicitly supported
    by the user's actual text.

    This is intentionally conservative for hardware-changing actions because
    local LLMs can occasionally hallucinate volume/brightness levels from vague
    conversational fragments such as "yes stop it".
    """
    normalized_prompt = _normalize_prompt_text(prompt_text)
    normalized_action = _canonicalize_for_safety_check(action)

    if normalized_action.startswith("system adjust_volume "):
        return _has_absolute_volume_request(normalized_prompt)
    if normalized_action == "system increase_volume":
        return _has_relative_volume_request(normalized_prompt, "up")
    if normalized_action == "system decrease_volume":
        return _has_relative_volume_request(normalized_prompt, "down")
    if normalized_action == "system mute_audio":
        return bool(re.search(r"\b(?:mute|silence)\b", normalized_prompt))
    if normalized_action == "system unmute_audio":
        return bool(re.search(r"\b(?:unmute|unsilence)\b", normalized_prompt))

    if normalized_action.startswith("system adjust_brightness "):
        return _has_absolute_brightness_request(normalized_prompt)
    if normalized_action == "system increase_brightness":
        return _has_relative_brightness_request(normalized_prompt, "up")
    if normalized_action == "system decrease_brightness":
        return _has_relative_brightness_request(normalized_prompt, "down")

    return True


def _filter_llm_actions_by_prompt(actions: List[str], prompt_text: str) -> List[str]:
    safe_actions: List[str] = []
    for action in actions:
        if action_matches_prompt(action, prompt_text):
            safe_actions.append(action)
        else:
            logger.warning(
                "Filtered unsupported LLM action %r for prompt %r",
                action,
                prompt_text,
            )
    return safe_actions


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
    # Greetings and social queries → chat mode
    if prompt_text.startswith(GREETING_PREFIXES):
        return [f"chat {prompt_text}"]
    for pattern in SOCIAL_PATTERNS:
        if pattern.search(prompt_text):
            return [f"chat {prompt_text}"]

    # Capability questions → capability_query mode (avoids LLM call)
    # Guard: "what can you do with files" starts with "what can you do" but is a specific question
    for cap_prefix in CAPABILITY_PREFIXES:
        if prompt_text.startswith(cap_prefix):
            tail = prompt_text[len(cap_prefix):].strip(" ?.")
            tail = re.sub(r"\b(?:boss|friday|please)\b", "", tail).strip()
            if not tail or tail in ("for me", "today", "right now", "now"):
                return [f"capability_query {prompt_text}"]
            break  # matched a prefix but tail was specific - fall through

    # General knowledge/factual starters → conversational_query (general)
    if prompt_text.startswith(GENERAL_PROMPT_PREFIXES):
        return [_default_general_action(prompt_text)]

    return []


def _history_contents(history: List[dict] | None) -> List[str]:
    contents: List[str] = []
    if not history:
        return contents

    for entry in history[-6:]:
        if not isinstance(entry, dict):
            continue

        role = entry.get("role")
        content = entry.get("content")
        if role and content:
            contents.append(_normalize_prompt_text(str(content)))
            continue

        if entry.get("user"):
            contents.append(_normalize_prompt_text(str(entry["user"])))
        if entry.get("assistant"):
            contents.append(_normalize_prompt_text(str(entry["assistant"])))

    return contents


def _extract_recent_opened_app(history: List[dict] | None) -> str | None:
    for content in reversed(_history_contents(history)):
        user_open = re.search(r"\bopen\s+(?P<app>[a-z0-9][a-z0-9\s.\-]+)$", content)
        if user_open:
            app = _normalize_target(user_open.group("app"))
            if app and app not in {"it", "that"}:
                return app

        assistant_open = re.search(r"\b(?P<app>[a-z0-9][a-z0-9\s.\-]+?)\s+is\s+now\s+open\b", content)
        if assistant_open:
            app = _normalize_target(assistant_open.group("app"))
            if app and app not in {"it", "that"}:
                return app

    return None


def _extract_recent_search_query(history: List[dict] | None) -> str | None:
    """Return the most recent search query that FRIDAY executed, or None."""
    for content in reversed(_history_contents(history)):
        # Look for patterns like "search python tutorial" in user turns
        m = re.search(r"\b(?:search(?:ing)?\s+(?:for\s+)?|look(?:ing)?\s+up\s+)(?P<q>[a-z0-9][^\n]{2,40})", content)
        if m:
            q = _normalize_search_query(m.group("q"))
            if q and q not in {"it", "that", "this", "more"}:
                return q
    return None


def _classify_history_reference(prompt_text: str, history: List[dict] | None = None) -> List[str]:
    recent_contents = _history_contents(history)
    if not recent_contents:
        return []

    recent_text = " ".join(recent_contents)

    # "open it" / "open that" after a screenshot
    if prompt_text in {"open it", "show it", "view it", "open that"} and "screenshot" in recent_text:
        return ["screenshot open_latest_screenshot"]

    # "open the first result", "show the second one" after a search
    ordinal_match = re.fullmatch(
        r"(?:open|view|show|display)(?:\s+(?:the\s+))?(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)\s+(?:one|result)",
        prompt_text,
    )
    if ordinal_match and any(token in recent_text for token in ("search", "results", "result")):
        return [f"search open_search_result {ORDINAL_WORDS[ordinal_match.group(1)]}"]

    # "close it" / "close that" → close the most recently opened app
    if prompt_text in {"close it", "close that", "quit it", "exit it"}:
        app_name = _extract_recent_opened_app(history)
        if app_name:
            return [f"close_app {app_name}"]

    # "search for that" / "look that up" / "search it" → re-use last search query
    if re.fullmatch(
        r"(?:search(?:\s+for)?|look\s+up|find)\s+(?:it|that|this|those)(?:\s+(?:again|too|also))?",
        prompt_text,
    ):
        q = _extract_recent_search_query(history)
        if q:
            return [f"realtime search {q}"]

    # "youtube search that" / "search for that on youtube"
    if re.search(r"\byoutube\b", prompt_text) and re.search(r"\b(it|that|this)\b", prompt_text):
        q = _extract_recent_search_query(history)
        if q:
            return [f"youtube search {q}"]

    # "google that" / "google it"
    if re.search(r"\bgoogle\b", prompt_text) and re.search(r"\b(it|that|this)\b", prompt_text):
        q = _extract_recent_search_query(history)
        if q:
            return [f"google search {q}"]

    # "download it" / "download that" → download most recent search result candidate
    if prompt_text in {"download it", "download that", "download this"}:
        if any(token in recent_text for token in ("download", "result", "results", "search")):
            return ["download download_from_cache 1"]

    # "open the result" / "show the result" after a search
    if re.fullmatch(r"(?:open|show|view)\s+the\s+result", prompt_text):
        if any(token in recent_text for token in ("search", "results", "result")):
            return ["search open_search_result 1"]

    return []


def _extract_google_search(text: str) -> str | None:
    match = re.search(r"(?:search\s+in\s+google|google search)\s+(.+)$", text)
    if match:
        query = _normalize_search_query(match.group(1))
        return query or None
    return None


def _extract_bing_search(text: str) -> str | None:
    match = re.search(r"(?:search\s+(?:in\s+)?bing|bing search)\s+(.+)$", text)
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


def _extract_image_search(text: str) -> str | None:
    patterns = (
        r"^(?:image search|search (?:for )?images? of|search images? for)\s+(.+)$",
        r"^(?:find|show me)\s+(.+?)\s+(?:images|image|pictures|picture|photos|photo)$",
        r"^find\s+(?:images|pictures|photos)\s+of\s+(.+)$",
    )
    for pattern in patterns:
        match = re.match(pattern, text)
        if match:
            query = _normalize_search_query(match.group(1))
            if query:
                return re.sub(r"\b(?:images?|pictures?|photos?)\b", "", query).strip() or query
    return None


def _extract_file_search(text: str) -> tuple[str, str | None] | None:
    match = re.match(r"^(?:file search|search for files?|find files?)\s+(.+)$", text)
    if match:
        query = _normalize_search_query(match.group(1))
        file_ext = next((ext for ext in FILE_EXTENSION_KEYWORDS if re.search(rf"\b{ext}\b", query)), None)
        return (query, file_ext) if query else None

    if any(re.search(rf"\b{ext}\b", text) for ext in FILE_EXTENSION_KEYWORDS) and text.startswith(("search", "find", "look up")):
        query = _extract_generic_search(text)
        if query:
            file_ext = next((ext for ext in FILE_EXTENSION_KEYWORDS if re.search(rf"\b{ext}\b", query)), None)
            return query, file_ext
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


def _extract_download_action(text: str) -> str | None:
    direct_result = re.match(r"^download result (\d+)(?:\s+([a-z0-9]+))?$", text)
    if direct_result:
        index = direct_result.group(1)
        suffix = f" {direct_result.group(2)}" if direct_result.group(2) else ""
        return f"download result {index}{suffix}"

    ordinal_result = re.match(
        r"^download(?: the)?\s+(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)(?:\s+([a-z0-9]+))?$",
        text,
    )
    if ordinal_result:
        index = ORDINAL_WORDS[ordinal_result.group(1)]
        suffix = f" {ordinal_result.group(2)}" if ordinal_result.group(2) else ""
        return f"download result {index}{suffix}"

    url_match = re.match(r"^download\s+(https?://\S+)$", text)
    if url_match:
        return f"download {url_match.group(1)}"

    query_match = re.match(r"^download(?: query)?\s+(.+)$", text)
    if query_match:
        query = _normalize_download_query(query_match.group(1))
        return f"download query {query}" if query else None

    return None


def _extract_show_more_results(text: str) -> str | None:
    if text in {"show more results", "more results", "show more"}:
        return "show more results"
    return None


def _classify_single_direct_segment(text: str) -> tuple[str, List[str]]:
    routes = route_simple_intents(text, source="text")
    if routes:
        return "deterministic_route", [route.canonical_action for route in routes]

    google_query = _extract_google_search(text)
    if google_query:
        return "explicit_google_search", [f"google search {google_query}"]

    bing_query = _extract_bing_search(text)
    if bing_query:
        return "explicit_bing_search", [f"bing search {bing_query}"]

    youtube_query = _extract_youtube_search(text)
    if youtube_query:
        return "explicit_youtube_search", [f"youtube search {youtube_query}"]

    image_query = _extract_image_search(text)
    if image_query:
        return "image_search", [f"realtime image search {image_query}"]

    file_search = _extract_file_search(text)
    if file_search:
        query, _file_ext = file_search
        return "file_search", [f"realtime file search {query}"]

    search_query = _extract_generic_search(text)
    if search_query:
        return "generic_search", [f"realtime search {search_query}"]

    download_action = _extract_download_action(text)
    if download_action:
        return "download_action", [download_action]

    show_more = _extract_show_more_results(text)
    if show_more:
        return "search_followup", [f"realtime {show_more}"]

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
            # If any segment looks like a conversation, abort multi-segment tool routing
            # and fall through to the semantic LLM classifier which is smarter about mixed intent.
            return []

        source, actions = _classify_single_direct_segment(cleaned)
        if actions:
            # We only allow single-action segments in this guarded deterministic path
            if len(actions) != 1:
                return []
            action = _canonicalize_action(actions[0])
            results.append(action)
            
            # Identify action prefix for possible continuation (e.g., "open whatsapp and notepad")
            parts = action.split()
            if len(parts) >= 2 and parts[0] in {"open_app", "close_app", "system", "search", "download"}:
                previous_action_prefix = f"{parts[0]} {parts[1]}" if parts[0] == "system" else parts[0]
            else:
                previous_action_prefix = None
            continue

        # If it didn't match a direct action, try treating as a continuation of previous action
        if previous_action_prefix and _is_safe_continuation_target(cleaned):
            target = _normalize_target(cleaned)
            if not target:
                return []
            results.append(f"{previous_action_prefix} {target}")
            continue

        # If we reach here, a segment is neither a direct action nor a valid continuation.
        # Fall back to LLM.
        logger.debug("Rejected multi-intent segment '%s' in guarded path; falling back to LLM.", cleaned)
        return []

    return results if len(results) > 1 else []


def _invoke_llm_classifier(prompt_text: str, history: List[dict] | None = None) -> str:
    history_key = "".join(
        f"{m['role']}:{m['content']}" for m in (history or [])[-5:]
    )
    cached = _cached_classify(prompt_text, history_key)
    if cached is not None:
        logger.info("LLM Classification cache hit: %s", prompt_text[:50])
        return cached

    messages: List[ChatMessage] = list(_ensure_base_messages())

    if history:
        for msg in history[-5:]:
            messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": prompt_text})

    result = client.chat.completions.create(
        model=CONFIG["model_name"],
        messages=messages,
        temperature=0.0,
        max_tokens=40,
        stream=False,
    )

    content = result.choices[0].message.content.strip() if result.choices else ""
    logger.info("LLM Classification Raw: %s", content)
    _store_classify(prompt_text, content, history_key)
    return content


def _strip_json_fence(text: str) -> str:
    cleaned = (text or "").strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def _extract_balanced_json(text: str) -> str | None:
    """Return the first balanced JSON object or array, ignoring trailing junk."""
    for start_char, end_char in [("{", "}"), ("[", "]")]:
        start = text.find(start_char)
        if start < 0:
            continue
        depth = 0
        in_string = False
        escape_next = False
        for i, ch in enumerate(text[start:], start):
            if escape_next:
                escape_next = False
                continue
            if ch == "\\" and in_string:
                escape_next = True
                continue
            if ch == '"':
                in_string = not in_string
                continue
            if in_string:
                continue
            if ch == start_char:
                depth += 1
            elif ch == end_char:
                depth -= 1
                if depth == 0:
                    return text[start : i + 1]
    return None


def _loads_llm_json(text: str) -> Any | None:
    cleaned = _strip_json_fence(text)
    if not cleaned:
        return None

    # Balanced extractor first - handles trailing junk like `}"` or `)"]}` that
    # the 1.5B model sometimes appends after the closing brace.
    balanced = _extract_balanced_json(cleaned)
    candidates = [balanced] if balanced else []
    candidates.append(cleaned)
    object_start = cleaned.find("{")
    object_end = cleaned.rfind("}")
    if object_start >= 0 and object_end > object_start:
        candidates.append(cleaned[object_start:object_end + 1])
    array_start = cleaned.find("[")
    array_end = cleaned.rfind("]")
    if array_start >= 0 and array_end > array_start:
        candidates.append(cleaned[array_start:array_end + 1])

    for candidate in candidates:
        if not candidate:
            continue
        try:
            return json.loads(candidate)
        except (TypeError, json.JSONDecodeError):
            continue
    return None


def _stringify_structured_args(args: Any) -> str:
    if args is None or args == "":
        return ""
    if isinstance(args, str):
        return _collapse_whitespace(args)
    if isinstance(args, (int, float, bool)):
        return str(args).lower() if isinstance(args, bool) else str(args)
    if isinstance(args, (list, tuple)):
        return " ".join(_stringify_structured_args(item) for item in args if item not in (None, ""))
    if isinstance(args, dict):
        if len(args) == 1:
            key, value = next(iter(args.items()))
            if str(key).lower() in {"keys", "hotkey", "combo"} and isinstance(value, (list, tuple)):
                return "+".join(_stringify_structured_args(item) for item in value if item not in (None, ""))
            return _stringify_structured_args(value)
        parts = []
        for key, value in args.items():
            if value in (None, ""):
                continue
            rendered = _stringify_structured_args(value)
            if rendered:
                parts.append(f"{key}={rendered}")
        return " ".join(parts)
    return _collapse_whitespace(str(args))


def _structured_action_to_canonical(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        actions: list[str] = []
        for item in value:
            actions.extend(_structured_action_to_canonical(item))
        return actions
    if not isinstance(value, dict):
        return []

    for key in ("action", "canonical_action", "canonical", "command"):
        raw = value.get(key)
        if isinstance(raw, str) and raw.strip():
            return [raw]

    nested = value.get("actions")
    if nested is not None:
        return _structured_action_to_canonical(nested)

    intent = _collapse_whitespace(str(value.get("intent") or value.get("category") or "").lower())
    tool = _collapse_whitespace(str(value.get("tool") or value.get("name") or "").lower())
    if not intent and tool in {"open_app", "close_app"}:
        intent = tool
        tool = ""
    if not intent:
        return []

    args = _stringify_structured_args(value.get("args", value.get("arguments", value.get("params"))))
    pieces = [intent]
    if tool:
        pieces.append(tool)
    if args:
        pieces.append(args)
    return [" ".join(pieces)]


def _parse_raw_action_lines(llm_output: str) -> List[str]:
    parsed: List[str] = []
    for part in llm_output.replace("\n", ",").split(","):
        candidate = _canonicalize_action(part)
        if not candidate:
            continue
        if any(candidate.startswith(intent) for intent in KNOWN_TYPES):
            parsed.append(candidate)
    return normalize_response(parsed)


def _actions_to_json_content(action_text: str) -> str:
    actions = _parse_raw_action_lines(action_text)
    if not actions:
        actions = [_collapse_whitespace(action_text)]
    return json.dumps(
        {"actions": [{"action": action} for action in actions if action]},
        separators=(",", ":"),
    )


def _structured_fewshot_messages() -> list[ChatMessage]:
    messages: list[ChatMessage] = []
    for item in FEWSHOTS:
        role = item.get("role")
        content = item.get("content", "")
        if role == "assistant":
            content = _actions_to_json_content(content)
        messages.append({"role": role, "content": content})
    return messages


def _parse_llm_actions(llm_output: str) -> List[str]:
    if not llm_output:
        return []

    parsed_json = _loads_llm_json(llm_output)
    if parsed_json is not None:
        structured_actions = _structured_action_to_canonical(parsed_json)
        parsed: list[str] = []
        for action in structured_actions:
            candidate = _canonicalize_action(action)
            if candidate and any(candidate.startswith(intent) for intent in KNOWN_TYPES):
                parsed.append(candidate)
        return normalize_response(parsed)

    return _parse_raw_action_lines(llm_output)


def _log_classification(detail: ClassificationDetail) -> None:
    logger.info(
        "classification_trace prompt=%r normalized=%r mode=%s source=%s guard=%s confidence=%s actions=%s plans=%s llm_output=%r reason=%s",
        detail.prompt,
        detail.normalized_prompt,
        detail.mode,
        detail.source,
        detail.matched_guard,
        detail.confidence,
        list(detail.actions),
        [plan.as_dict() for plan in detail.action_plans],
        detail.llm_output,
        detail.reason,
    )


# =============================================================================
# INTENT CLASSIFICATION ENGINE
# =============================================================================

def classify_query_detailed(prompt: str, history: List[dict] | None = None) -> ClassificationDetail:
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

    history_actions = normalize_response(_classify_history_reference(normalized_prompt, history=history))
    if history_actions:
        detail = ClassificationDetail(
            prompt=prompt,
            normalized_prompt=normalized_prompt,
            mode="semantic",
            actions=tuple(history_actions),
            source="history_reference",
            confidence="high",
            reason="resolved_from_recent_context",
        )
        _log_classification(detail)
        return detail

    if any(normalized_prompt.startswith(prefix) for prefix in GREETING_PREFIXES) and any(
        topic in normalized_prompt for topic in ("weather", "temperature", "forecast")
    ):
        detail = ClassificationDetail(
            prompt=prompt,
            normalized_prompt=normalized_prompt,
            mode="semantic",
            actions=(f"chat {normalized_prompt}", f"system get_weather {normalized_prompt}"),
            source="greeting_weather_guard",
            confidence="medium",
            reason="greeting_plus_realtime_query",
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
        mode = (
            "direct_query"
            if normalized_actions[0].startswith(
                ("realtime ", "google search ", "bing search ", "youtube search ", "system_info ")
            )
            else "direct_command"
        )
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
        first_action = general_actions[0]
        if first_action.startswith("chat "):
            conv_mode, conf = "greeting", "high"
        elif first_action.startswith("capability_query "):
            conv_mode, conf = "capability_query", "high"
        else:
            conv_mode, conf = "conversational_query", "medium"
        detail = ClassificationDetail(
            prompt=prompt,
            normalized_prompt=normalized_prompt,
            mode=conv_mode,
            actions=tuple(general_actions),
            source="general_guard",
            confidence=conf,
            reason="obvious_general_prompt",
        )
        _log_classification(detail)
        return detail

    llm_output = None
    try:
        llm_output = _invoke_llm_classifier(normalized_prompt, history=history)
        llm_actions = _parse_llm_actions(llm_output)
        llm_actions = _filter_llm_actions_by_prompt(llm_actions, normalized_prompt)
    except Exception:
        logger.exception("Error in classify_query LLM stage")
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


def classify_query(prompt: str, history: List[dict] | None = None) -> List[str]:
    """
    Classify a user query using guarded deterministic routing plus an LLM fallback.

    Returns:
        List[str]: Canonical intent/action strings.
    """
    return list(classify_query_detailed(prompt, history=history).actions)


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
