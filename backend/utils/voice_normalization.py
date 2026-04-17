"""
Shared transcript normalization for Python STT and browser voice input.
"""

from __future__ import annotations

from dataclasses import dataclass
import re


WAKE_WORD = "friday"
WAKE_WORD_VARIANTS = (
    "friday",
    "fridai",
    "frieday",
    "fridy",
    "fridae",
    "fridday",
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

ACTION_SINGLE_WORDS = {
    "open",
    "close",
    "stop",
    "delete",
    "screenshot",
    "whatsapp",
    "chrome",
    "edge",
    "camera",
}

TTS_INTERRUPT_EXACT_PHRASES = {
    "stop",
    "stop now",
    "stop right now",
    "stop it",
    "stop talking",
    "stop speaking",
    "quiet",
    "quit",
    "quite",
    "be quiet",
    "shut up",
    "silence",
    "pause",
    "shh",
    "enough",
    "thats enough",
    "that is enough",
    "stop tts",
    "stop voice",
}


@dataclass(frozen=True)
class TranscriptAnalysis:
    raw_text: str
    normalized_text: str
    should_ignore: bool
    ignore_reason: str | None
    wake_word_detected: bool


def _collapse_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _normalize_text(text: str) -> str:
    normalized = _collapse_whitespace(text.lower().strip())
    normalized = normalized.replace("’", "'")
    normalized = normalized.replace("‘", "'")
    normalized = normalized.replace("“", '"')
    normalized = normalized.replace("”", '"')
    return normalized


def _apply_corrections(text: str, corrections: dict[str, str]) -> str:
    normalized = text
    for wrong, correct in corrections.items():
        normalized = re.sub(rf"\b{re.escape(wrong)}\b", correct, normalized)
    return normalized


def normalize_transcript(text: str, source: str = "voice") -> str:
    normalized = _normalize_text(text)
    normalized = _apply_corrections(normalized, SHARED_CORRECTIONS)
    if (source or "voice").lower() == "voice":
        normalized = _apply_corrections(normalized, VOICE_ONLY_CORRECTIONS)

    normalized = normalized.replace("'", "")
    normalized = _collapse_whitespace(normalized)
    return normalized


def normalize_intent_text(text: str, source: str = "voice") -> str:
    return normalize_transcript(text, source=source)


def is_tts_interrupt(text: str, source: str = "voice") -> bool:
    normalized = normalize_transcript(text, source=source)
    if not normalized:
        return False

    normalized = _collapse_whitespace(re.sub(r"[^\w\s]", " ", normalized))
    candidate = re.sub(r"^(?:hey\s+)?friday\s+", "", normalized)
    candidate = re.sub(r"^(?:ok|okay|please)\s+", "", candidate)
    candidate = re.sub(r"\s+(?:please|friday|now|right now)$", "", candidate)
    candidate = _collapse_whitespace(candidate)

    return candidate in TTS_INTERRUPT_EXACT_PHRASES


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
