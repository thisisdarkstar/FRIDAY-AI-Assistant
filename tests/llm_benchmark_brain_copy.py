"""Benchmark-local copy of the hardened brain logic with injected model config."""

from __future__ import annotations

import re

from backend.utils.intent_router import normalize_intent_text, route_simple_intents
from backend.utils.prompts import FEWSHOTS, preamble
from tests.llm_benchmark_support import (
    BenchmarkLLMClient,
    BenchmarkLLMConfig,
    canonicalize_action_line,
    sanitize_target,
)


KNOWN_TYPES = (
    "google search",
    "bing search",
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
    "search result",
    "search more results",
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
    return sanitize_target(cleaned)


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
    
    if normalized.startswith("bing search "):
        query = _normalize_search_query(normalized[len("bing search "):])
        return f"bing search {query}" if query else "general"

    if normalized.startswith("youtube search "):
        query = _normalize_search_query(normalized[len("youtube search "):])
        return f"youtube search {query}" if query else "general"
    
    # search result X
    result_match = re.fullmatch(r"(?:open\s+)?result\s+(\d+)", normalized)
    if result_match:
        return f"search result {result_match.group(1)}"
    
    # open result X (st/nd/rd)
    open_result_match = re.fullmatch(r"open\s+(?:the\s+)?(\d+)(?:st|nd|rd|th)?\s+result", normalized)
    if open_result_match:
        return f"search result {open_result_match.group(1)}"
    
    # more results
    if normalized in {"more results", "show more results", "next results", "more"}:
        return "search more results"

    return canonicalize_action_line(normalized)


def _normalize_responses(responses: list[str]) -> list[str]:
    cleaned: list[str] = []
    seen: set[str] = set()

    for response in responses:
        canonical = _canonicalize_action(response)
        if not canonical or canonical in seen:
            continue
        cleaned.append(canonical)
        seen.add(canonical)

    return cleaned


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


def _classify_general_guard(prompt_text: str) -> list[str]:
    if prompt_text.startswith(GENERAL_PROMPT_PREFIXES):
        return [_default_general_action(prompt_text)]
    return []


def _extract_google_search(text: str) -> str | None:
    match = re.search(r"(?:search\s+in\s+google|google search)\s+(.+)$", text)
    if match:
        query = _normalize_search_query(match.group(1))
        return query or None
    return None


def _extract_bing_search(text: str) -> str | None:
    match = re.search(r"(?:search\s+in\s+bing|bing search)\s+(.+)$", text)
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


def _classify_single_direct_segment(text: str) -> tuple[str, list[str]]:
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


def _classify_multi_segments(text: str) -> list[str]:
    segments = [segment.strip() for segment in ACTION_CONNECTOR_RE.split(text) if segment.strip()]
    if len(segments) <= 1:
        return []

    results: list[str] = []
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

        return []

    return results if len(results) > 1 else []


class BenchmarkBrainCopy:
    """A test-side copy of the hardened backend.Model pipeline."""

    def __init__(self, config: BenchmarkLLMConfig):
        self.config = config
        self.client = BenchmarkLLMClient(config)

    def ping(self) -> tuple[str, ...]:
        return tuple(self.classify_query("how are you"))

    def classify_query(self, prompt: str) -> list[str]:
        if not prompt or not isinstance(prompt, str):
            return ["general"]

        normalized_prompt = _normalize_prompt_text(prompt)
        direct_candidate = _strip_direct_command_prefixes(normalized_prompt)
        matched_guard = _match_conversational_reference(normalized_prompt)

        if matched_guard:
            return [_default_general_action(normalized_prompt)]

        multi_actions = _normalize_responses(_classify_multi_segments(direct_candidate))
        if multi_actions:
            return multi_actions

        _, actions = _classify_single_direct_segment(direct_candidate)
        normalized_actions = _normalize_responses(actions)
        if normalized_actions:
            return normalized_actions

        general_actions = _normalize_responses(_classify_general_guard(normalized_prompt))
        if general_actions:
            return general_actions

        llm_output = self._invoke_llm_classifier(normalized_prompt)
        llm_actions = self._parse_llm_actions(llm_output)
        if llm_actions:
            return llm_actions

        return [_default_general_action(normalized_prompt)]

    def _invoke_llm_classifier(self, prompt_text: str) -> str:
        messages = [
            {"role": "system", "content": preamble},
            *FEWSHOTS,
            {"role": "user", "content": prompt_text},
        ]
        return self.client.complete(messages, temperature=0.0, max_tokens=40)

    def _parse_llm_actions(self, llm_output: str) -> list[str]:
        if not llm_output:
            return []

        parsed: list[str] = []
        for part in llm_output.replace("\n", ",").split(","):
            candidate = _canonicalize_action(part)
            if not candidate:
                continue
            if any(candidate.startswith(intent) for intent in KNOWN_TYPES):
                parsed.append(candidate)
        return _normalize_responses(parsed)
