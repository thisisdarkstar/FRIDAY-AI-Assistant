"""Shared response formatting helpers for user-facing assistant output."""

from __future__ import annotations

import re

NETWORK_ERROR_RE = re.compile(
    r"(?:connection(?:\s+error|\s+refused|\s+reset|\s+aborted)?|"
    r"failed\s+to\s+establish|"
    r"max\s+retries\s+exceeded|"
    r"timed?\s*out|timeout|"
    r"name\s+resolution|dns|network|"
    r"remote\s+disconnected|"
    r"ssl)",
    re.IGNORECASE,
)

CLICK_WITH_COORDS_RE = re.compile(
    r"^(Clicked|Double-clicked|Right-clicked)\s+on\s+['\"]?(.+?)['\"]?\s+at\s+\(\d+\s*,\s*\d+\)\.?$",
    re.IGNORECASE,
)

COORD_ACTION_RE = re.compile(
    r"^(Clicked|Double-clicked|Right-clicked|Moved mouse to)\s+\(\d+\s*,\s*\d+\)\.?$",
    re.IGNORECASE,
)


def is_network_error(text: object) -> bool:
    return bool(NETWORK_ERROR_RE.search(str(text or "")))


def clean_action_label(label: object) -> str:
    cleaned = re.sub(r"[_-]+", " ", str(label or "")).strip(" .'\"")
    return re.sub(r"\s+", " ", cleaned).strip()


def friendly_error_response(error: object, *, context: str = "action") -> str:
    details = re.sub(r"\s+", " ", str(error or "")).strip()
    lowered = details.lower()

    if not details:
        return "I couldn't complete that."
    if is_network_error(details):
        return "There might be a connection issue. Please check your internet connection and try again."
    if "not found" in lowered:
        return f"I couldn't find that: {details}."
    if context == "search":
        return f"I couldn't search right now: {details}."
    if context == "download":
        return f"I couldn't download that: {details}."
    return f"I couldn't complete that: {details}."


def ensure_sentence(text: object) -> str:
    cleaned = str(text or "").strip()
    if not cleaned:
        return ""
    return cleaned if cleaned[-1] in ".!?\n" else f"{cleaned}."


def polish_action_response(response: object) -> str:
    text = str(response or "").strip()
    if not text:
        return ""
    if text in {"FRIDAY_SLEEP", "Reading the full response.", "There is no previous response to read."}:
        return text
    if text.startswith("CONFIRMATION_REQUIRED:"):
        return text

    click_match = CLICK_WITH_COORDS_RE.match(text)
    if click_match:
        verb = click_match.group(1)[0].upper() + click_match.group(1)[1:].lower()
        target = clean_action_label(click_match.group(2))
        return f"{verb} on {target}." if target else f"{verb}."

    coord_match = COORD_ACTION_RE.match(text)
    if coord_match:
        verb = coord_match.group(1)
        if verb.lower() == "moved mouse to":
            return "Moved the mouse."
        return f"{verb[0].upper()}{verb[1:].lower()}."

    lowered = text.lower()
    for prefix, context in (
        ("i encountered an error:", "action"),
        ("error:", "action"),
        ("action failed:", "action"),
        ("failed:", "action"),
        ("search failed:", "search"),
        ("download failed:", "download"),
        ("download search failed:", "download"),
    ):
        if lowered.startswith(prefix):
            return friendly_error_response(text[len(prefix):].strip(), context=context)

    if is_network_error(text) and re.match(r"^(?:could not|couldn't|failed|no videos found)", lowered):
        return friendly_error_response(text)

    return text


def join_action_responses(responses: list[str]) -> str:
    polished = [polish_action_response(response) for response in responses if str(response or "").strip()]
    if not polished:
        return "Done."
    if len(polished) == 1:
        return polished[0]

    verb_targets: list[tuple[str, str]] = []
    for response in polished:
        match = re.fullmatch(r"(Opening|Closing)\s+(.+?)\.?", response, flags=re.IGNORECASE)
        if not match:
            verb_targets = []
            break
        verb = match.group(1).capitalize()
        target = clean_action_label(match.group(2))
        if not target:
            verb_targets = []
            break
        verb_targets.append((verb, target))

    if verb_targets:
        verbs = {verb for verb, _target in verb_targets}
        if len(verbs) == 1:
            verb = verb_targets[0][0]
            targets = [target for _verb, target in verb_targets]
            if len(targets) == 2:
                joined_targets = f"{targets[0]} and {targets[1]}"
            else:
                joined_targets = ", ".join(targets[:-1]) + f", and {targets[-1]}"
            return f"{verb} {joined_targets}."

        phrases = []
        for index, (verb, target) in enumerate(verb_targets):
            phrase_verb = verb if index == 0 else verb.lower()
            phrases.append(f"{phrase_verb} {target}")
        if len(phrases) == 2:
            return f"{phrases[0]} and {phrases[1]}."
        return f"{', '.join(phrases[:-1])}, and {phrases[-1]}."

    return " ".join(ensure_sentence(response) for response in polished)
