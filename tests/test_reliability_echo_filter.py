"""
Acoustic echo filter tests (live-log fix).

The live session showed genuine follow-up commands being wrongly suppressed as "echo"
because they coincidentally shared a few words with the assistant's earlier speech, and
because the echo window stayed hot for 35s. These tests lock in the corrected behavior:
genuine commands pass through, true verbatim echo is still caught, and old speech expires.
"""

import time

from backend.voice.echo_filter import AcousticEchoFilter


def test_genuine_command_not_suppressed_by_coincidental_overlap():
    f = AcousticEchoFilter()
    # Assistant said this a moment ago.
    f.record_speech("I'm doing well, thank you for asking! I'm ready to help you with anything you need.")
    # User asks a genuine, different question that shares a few common words (help, you, ai...).
    assert f.is_echo("Can you help me research about AI security and cybersecurity") is False


def test_true_verbatim_echo_is_caught():
    f = AcousticEchoFilter()
    f.record_speech("WhatsApp has been successfully launched. What else can I help you with?")
    # Speaker bleed: the mic picks up the assistant's own sentence almost verbatim.
    assert f.is_echo("WhatsApp has been successfully launched what else can I help you with") is True


def test_echo_window_expires():
    f = AcousticEchoFilter(echo_window_seconds=0.3)
    f.record_speech("the quick brown fox jumps over the lazy dog every morning")
    # Immediately after: near-verbatim repeat is echo.
    assert f.is_echo("the quick brown fox jumps over the lazy dog every morning") is True
    time.sleep(0.4)
    # After the short window, the same words are treated as a genuine (if odd) user utterance.
    assert f.is_echo("the quick brown fox jumps over the lazy dog every morning") is False


def test_short_command_not_suppressed():
    f = AcousticEchoFilter()
    f.record_speech("Opening YouTube for you now, enjoy the video.")
    # A short deliberate command must never be eaten.
    assert f.is_echo("open youtube") is False
    assert f.is_echo("stop") is False
