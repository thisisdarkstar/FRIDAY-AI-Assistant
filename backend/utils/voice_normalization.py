"""
Shared transcript normalization for Python STT and browser voice input.
"""

from __future__ import annotations

from dataclasses import dataclass
import re

from backend.utils.voice_phrases import (
    ACTION_SINGLE_WORDS,
    INTERRUPT_ACTION_PREFIXES as _INTERRUPT_ACTION_PREFIXES,
    INTERRUPT_STOP_OBJECTS as _INTERRUPT_STOP_OBJECTS,
    TTS_INTERRUPT_EXACT_PHRASES,
    WAKE_WORD,
    WAKE_WORD_VARIANTS,
)

SHARED_CORRECTIONS = {
    "screen slot": "screenshot",
    "screen sort": "screenshot",
    "screen shot": "screenshot",
    "screen snap": "screenshot",
    "skreen shot": "screenshot",
    "close the edges": "close edge",
    "close the edge": "close edge",
    "close microsoft edge": "close edge",
    "close ms edge": "close edge",
    "whats app": "whatsapp",
    "face book": "facebook",
    "faces book": "facebook",
    "close the page": "close the tab",
    "close page": "close tab",
}

VOICE_ONLY_CORRECTIONS = {
    "screen saap": "screenshot",
    "screen salt": "screenshot",
    "screen soot": "screenshot",
    "scare shot": "screenshot",
    "screen source": "screenshot",
    "screen source shot": "screenshot",
    "skrip": "screenshot",
    "scrap": "screenshot",
    "tank you": "thank you",
    "tanks you": "thank you",
    "thank u": "thank you",
    "thanks u": "thank you",
    "thanq you": "thank you",
    "thnx": "thanks",
    "thx": "thanks",
    "tq": "thank you",
    "premise": "premium",
    "whats up": "whatsapp",
    "whatsup": "whatsapp",
    "watsapp": "whatsapp",
    "wats up": "whatsapp",
    "open what's up": "open whatsapp",
    "quit whatsapp": "close whatsapp",
    "quit whats app": "close whatsapp",
    "exit whatsapp": "close whatsapp",
    "exit whats app": "close whatsapp",
    "be quite": "be quiet",
    "quite please": "quiet please",
    # Indian English mishears for "type"
    "tipe ": "type ",
    "taipe ": "type ",
    "tipe": "type",
    "taipe": "type",
    # Indian English mishears for "click"
    "kleek": "click",
    "klik": "click",
    "clik": "click",
    "double quick": "double click",
    "double kick": "double click",
    "double clique": "double click",
    # Common homophones for "write" in command/code requests.
    "rite": "write",
    "writ": "write",
    # Indian English mishears for "scroll"
    "scrol ": "scroll ",
    "skrol ": "scroll ",
    # Whisper mishears for "paste here" - "pest hair", "best hair", "pest here"
    "pest hair": "paste here",
    "best hair": "paste here",
    "pest here": "paste here",
    "pest code": "paste code",
    # Whisper mishear for "check log"
    "chicken log": "check log",
    "stop reading this": "stop reading this",
    "dont read this": "dont read this",
    "do not read this": "dont read this",
    "dont say this": "dont say this",
    "do not say this": "dont say this",
}

SHORT_FALSE_POSITIVES = {
    "you",
    "yeah",
    "yep",
    "nope",
    "okay",
    "ok",
    "uh",
    "um",
    "ah",
    "oh",
    "sorry",
    "please",
    "welcome",
    "ya",
    "yup",
    "k",
    "kk",
    "hmm",
    "huh",
    "huhu",
}

ACKNOWLEDGMENT_PHRASES = {
    "thank you",
    "thanks you",
    "thanks",
    "thanks a lot",
    "thank you very much",
    "you're welcome",
    "welcome",
    "no problem",
    "it's okay",
    "sure",
    "ok",
    "okay",
    "alright",
    "got it",
    "understood",
    "i see",
}

_INTERRUPT_PREFIX_RE = re.compile(
    r"^(?:(?:hey\s+)?friday|ok(?:ay)?|please|can\s+you|could\s+you|would\s+you|will\s+you|just)\s+",
    re.IGNORECASE,
)
_INTERRUPT_SUFFIX_RE = re.compile(
    r"\s+(?:please|friday|boss|now|right\s+now|for\s+now|for\s+a\s+second)$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class TranscriptAnalysis:
    raw_text: str
    normalized_text: str
    should_ignore: bool
    ignore_reason: str | None
    wake_word_detected: bool


def _collapse_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _apply_corrections(text: str, corrections: dict[str, str]) -> str:
    normalized = text
    for wrong, correct in corrections.items():
        normalized = re.sub(rf"\b{re.escape(wrong)}\b", correct, normalized)
    return normalized


def normalize_text(
    text: str,
    *,
    source: str = "voice",
    apply_corrections_flag: bool = True,
    remove_apostrophes: bool = False,
    remove_punct: bool = False,
) -> str:
    """Single composable normalization pipeline.

    Args:
        text: Input text to normalize.
        source: ``"voice"`` or ``"text"`` — controls which correction dict is used.
        apply_corrections_flag: Whether to apply the phonetic correction dicts.
        remove_apostrophes: Strip apostrophe characters after corrections.
        remove_punct: Replace non-alphanumeric characters with spaces.
    """
    normalized = _collapse_whitespace(text.lower().strip())
    normalized = normalized.replace("'", "'")
    normalized = normalized.replace("'", "'")
    normalized = normalized.replace("\u201c", '"')
    normalized = normalized.replace("\u201d", '"')

    if apply_corrections_flag:
        normalized = _apply_corrections(normalized, SHARED_CORRECTIONS)
        if (source or "voice").lower() == "voice":
            normalized = _apply_corrections(normalized, VOICE_ONLY_CORRECTIONS)

    if remove_apostrophes:
        normalized = normalized.replace("'", "")

    if remove_punct:
        normalized = re.sub(r"[^\w\s]", " ", normalized)

    return _collapse_whitespace(normalized)


def normalize_transcript(text: str, source: str = "voice") -> str:
    return normalize_text(text, source=source, apply_corrections_flag=True, remove_apostrophes=True)


def normalize_intent_text(text: str, source: str = "voice") -> str:
    return normalize_text(text, source=source, apply_corrections_flag=True, remove_apostrophes=True)


def normalize_tts_echo_text(text: str, source: str = "voice") -> str:
    return normalize_text(text, source=source, apply_corrections_flag=True, remove_apostrophes=True, remove_punct=True)


def is_tts_interrupt(text: str, source: str = "voice") -> bool:
    normalized = normalize_transcript(text, source=source)
    if not normalized:
        return False

    normalized = _collapse_whitespace(re.sub(r"[^\w\s]", " ", normalized))
    candidate = normalized
    while True:
        updated = _INTERRUPT_PREFIX_RE.sub("", candidate, count=1)
        if updated == candidate:
            break
        candidate = updated
    while True:
        updated = _INTERRUPT_SUFFIX_RE.sub("", candidate, count=1)
        if updated == candidate:
            break
        candidate = updated
    candidate = _collapse_whitespace(candidate)

    if candidate in TTS_INTERRUPT_EXACT_PHRASES:
        return True

    for prefix in _INTERRUPT_ACTION_PREFIXES:
        if candidate == prefix:
            return True
        if candidate.startswith(prefix + " "):
            remainder = _collapse_whitespace(candidate[len(prefix):])
            if remainder in _INTERRUPT_STOP_OBJECTS:
                return True

    return False


def is_probable_tts_echo(text: str, tts_reference_text: str, source: str = "voice") -> bool:
    transcript = normalize_tts_echo_text(text, source=source)
    reference = normalize_tts_echo_text(tts_reference_text, source=source)
    if not transcript or not reference:
        return False

    # Interrupt phrases must always win even if the TTS output contained
    # similar wording; otherwise "stop" can get swallowed as self-echo.
    if is_tts_interrupt(text, source=source) or is_tts_interrupt(transcript, source=source):
        return False

    if transcript == reference:
        return True

    transcript_tokens = transcript.split()
    reference_tokens = reference.split()
    if not transcript_tokens or not reference_tokens:
        return False

    if len(transcript) >= 6 and len(transcript_tokens) <= 5:
        bounded_reference = f" {reference} "
        if f" {transcript} " in bounded_reference:
            return True

    reference_token_set = set(reference_tokens)
    shared_count = sum(1 for token in transcript_tokens if token in reference_token_set)
    overlap = shared_count / len(transcript_tokens)

    if len(transcript_tokens) >= 3 and overlap >= 0.8:
        return True

    if len(transcript_tokens) == 2 and overlap == 1.0:
        return True

    return False


def contains_wake_word(text: str, sensitivity: int = 5) -> bool:
    normalized = normalize_transcript(text, source="voice")
    if not normalized:
        return False

    if WAKE_WORD in normalized.split():
        return True

    sensitivity = max(1, min(10, int(sensitivity)))
    allowed_variants = WAKE_WORD_VARIANTS if sensitivity >= 6 else (WAKE_WORD,)
    return any(variant in normalized for variant in allowed_variants)


def analyze_transcript(text: str, mode: str = "command", sensitivity: int = 5) -> TranscriptAnalysis:
    normalized = normalize_transcript(text, source="voice")
    mode = (mode or "command").lower()

    if not normalized:
        return TranscriptAnalysis(text, normalized, True, "empty", False)

    wake_detected = contains_wake_word(normalized, sensitivity=sensitivity)

    if mode == "wake":
        return TranscriptAnalysis(
            raw_text=text,
            normalized_text=normalized,
            should_ignore=not wake_detected,
            ignore_reason=None if wake_detected else "wake_word_not_detected",
            wake_word_detected=wake_detected,
        )

    if normalized in SHORT_FALSE_POSITIVES:
        return TranscriptAnalysis(text, normalized, True, "short_false_positive", wake_detected)

    if normalized in ACKNOWLEDGMENT_PHRASES:
        return TranscriptAnalysis(text, normalized, True, "acknowledgment", wake_detected)

    if normalized.startswith("you ") and len(normalized.split()) < 4:
        return TranscriptAnalysis(text, normalized, True, "leading_you_noise", wake_detected)

    if len(normalized) < 3:
        return TranscriptAnalysis(text, normalized, True, "too_short", wake_detected)

    if len(normalized.split()) == 1 and normalized not in ACTION_SINGLE_WORDS:
        return TranscriptAnalysis(text, normalized, True, "single_word_noise", wake_detected)

    return TranscriptAnalysis(text, normalized, False, None, wake_detected)
