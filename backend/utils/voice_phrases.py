"""
Central voice phrase policy for FRIDAY.

Keep wake words, interrupt phrases, media toggles, and confirmation replies in
one place so the backend voice pipeline and browser client do not drift apart.
"""

from __future__ import annotations

from typing import Any

WAKE_WORD = "friday"
WAKE_WORD_VARIANTS = (
    "friday",
    "fridai",
    "frieday",
    "fridy",
    "fridae",
    "fridday",
)

ACTION_SINGLE_WORDS = frozenset({
    "open",
    "close",
    "stop",
    "play",
    "pause",
    "resume",
    "unpause",
    "space",
    "spacebar",
    "delete",
    "screenshot",
    "whatsapp",
    "chrome",
    "edge",
    "camera",
    # GUI automation - bare commands that stand alone
    "click",
    "type",
    "scroll",
    "copy",
    "paste",
    "undo",
    "redo",
    "save",
    "find",
    "minimize",
    "maximise",
    "maximize",
})

TTS_INTERRUPT_EXACT_PHRASES = frozenset({
    "stop",
    "stop please",
    "stop now",
    "stop right now",
    "stop it",
    "just stop",
    "stop talking",
    "stop speaking",
    "stop reading",
    "stop reading this",
    "stop reading that",
    "dont read this",
    "dont read that",
    "dont say this",
    "dont say that",
    "quiet",
    "quit",
    "quite",
    "quiet please",
    "be quiet",
    "be quiet please",
    "shut up",
    "silence",
    "pause",
    "shh",
    "enough",
    "thats enough",
    "that is enough",
    "stop tts",
    "stop voice",
    "stop the voice",
    "stop talking please",
    "stop speaking please",
})

INTERRUPT_STOP_OBJECTS = frozenset({
    "reading",
    "reading this",
    "reading that",
    "talking",
    "speaking",
    "voice",
    "the voice",
    "tts",
    "this",
    "that",
})

INTERRUPT_ACTION_PREFIXES = ("stop", "quiet", "pause", "silence", "shh")

PROBABLE_INTERRUPT_STEMS = (
    "sto",
    "stop",
    "qui",
    "quiet",
    "quite",
    "be qui",
    "be quiet",
    "shut",
    "sil",
    "pau",
    "enou",
    "enough",
    "thats en",
    "that is en",
    "shh",
)

MEDIA_TOGGLE_COMMANDS = frozenset({
    "play",
    "pause",
    "resume",
    "unpause",
    "play pause",
    "play or pause",
    "toggle play pause",
    "toggle playback",
    "pause playback",
    "resume playback",
})

CONFIRMATION_AFFIRMATIVE = frozenset({
    "yes",
    "yeah",
    "yep",
    "yup",
    "confirm",
    "confirmed",
    "affirmative",
    "do it",
    "go ahead",
    "go for it",
    "proceed",
    "execute",
    "run it",
    "sure",
    "absolutely",
    "definitely",
})

CONFIRMATION_NEGATIVE = frozenset({
    "no",
    "nope",
    "nah",
    "dont",
    "dont do it",
    "do not",
    "do not do it",
    "dont proceed",
    "do not proceed",
    "dont execute",
    "do not execute",
    "negative",
    "cancel",
    "cancel it",
    "cancel that",
    "cancelled",
    "abort",
    "leave it",
    "leave it be",
    "never mind",
    "nevermind",
    "forget it",
    "skip",
})

FRIDAY_SLEEP_PHRASES = frozenset({
    "go to sleep", "friday go to sleep", "friday sleep", "sleep friday",
    "go back to sleep", "goodnight", "good night", "friday goodnight",
    "goodnight friday", "sleep now", "go to sleep now", "time to sleep",
    "friday go to sleep now", "go back to sleep friday",
    # "go to sleep friday" - user appends friday at the end
    "go to sleep friday", "go to sleep now friday", "goodnight friday now",
    "time to sleep friday", "sleep now friday",
    "stand by", "friday stand by", "stand by friday",
    "stop listening", "stop listening friday",
    "be quiet", "be quiet friday", "friday be quiet",
    "go dormant", "enter sleep mode friday", "sleep mode friday",
    "take a break", "take a break friday", "friday take a break",
    "go quiet", "go quiet friday",
    "you can rest", "rest now", "rest friday",
    "i'm done for now", "im done for now", "done for now",
    "snooze", "snooze friday",
    "thats all", "that's all", "thats all for now", "that's all for now",
    "stop working", "stop working friday", "friday stop working",
    "you can stop", "you can go to sleep", "you can rest now",
    "finish for now", "done for today", "done for the day",
    "go to rest", "go to rest friday", "rest mode",
})


def voice_phrase_policy() -> dict[str, Any]:
    """Return a JSON-friendly phrase catalog for browser clients."""
    return {
        "version": 1,
        "wake_word": WAKE_WORD,
        "wake_word_variants": sorted(WAKE_WORD_VARIANTS),
        "action_single_words": sorted(ACTION_SINGLE_WORDS),
        "tts_interrupt_phrases": sorted(TTS_INTERRUPT_EXACT_PHRASES),
        "interrupt_action_prefixes": list(INTERRUPT_ACTION_PREFIXES),
        "interrupt_stop_objects": sorted(INTERRUPT_STOP_OBJECTS),
        "probable_interrupt_stems": list(PROBABLE_INTERRUPT_STEMS),
        "media_toggle_commands": sorted(MEDIA_TOGGLE_COMMANDS),
        "confirmation_affirmative": sorted(CONFIRMATION_AFFIRMATIVE),
        "confirmation_negative": sorted(CONFIRMATION_NEGATIVE),
        "friday_sleep_phrases": sorted(FRIDAY_SLEEP_PHRASES),
    }
