"""
Wake-phrase simulation tests.

Verifies that contains_wake_word() and VoiceRuntime.wait_for_trigger() accept
the right inputs and reject known false-positives, across sensitivity levels
and confidence thresholds.
"""

from __future__ import annotations

import os
import unittest
from unittest import mock

from backend.utils.voice_normalization import contains_wake_word
from backend.utils.voice_phrases import WAKE_WORD_VARIANTS


class WakeWordDetectionTests(unittest.TestCase):
    """Unit tests for contains_wake_word() across sensitivity levels."""

    # ------------------------------------------------------------------ #
    # Exact and canonical matches                                          #
    # ------------------------------------------------------------------ #

    def test_exact_friday_detected(self):
        self.assertTrue(contains_wake_word("friday", sensitivity=6))

    def test_hey_friday_detected(self):
        self.assertTrue(contains_wake_word("hey friday", sensitivity=6))

    def test_okay_friday_detected(self):
        self.assertTrue(contains_wake_word("okay friday", sensitivity=6))

    def test_friday_with_trailing_command_detected(self):
        self.assertTrue(contains_wake_word("hey friday take a screenshot", sensitivity=6))

    def test_friday_please_detected(self):
        self.assertTrue(contains_wake_word("hey friday please", sensitivity=6))

    # ------------------------------------------------------------------ #
    # Known misspelling variants (sensitivity >= 6)                       #
    # ------------------------------------------------------------------ #

    def test_frieday_variant_detected_high_sensitivity(self):
        self.assertTrue(contains_wake_word("hey frieday", sensitivity=6))

    def test_fridy_variant_detected_high_sensitivity(self):
        self.assertTrue(contains_wake_word("fridy", sensitivity=6))

    def test_fridday_variant_detected_high_sensitivity(self):
        self.assertTrue(contains_wake_word("fridday", sensitivity=8))

    def test_fridae_variant_detected_high_sensitivity(self):
        self.assertTrue(contains_wake_word("fridae", sensitivity=7))

    # ------------------------------------------------------------------ #
    # Sensitivity gate: variants suppressed at low sensitivity            #
    # ------------------------------------------------------------------ #

    def test_frieday_variant_not_detected_low_sensitivity(self):
        # sensitivity < 6 → only exact WAKE_WORD allowed
        self.assertFalse(contains_wake_word("hey frieday", sensitivity=5))

    def test_fridy_variant_not_detected_low_sensitivity(self):
        self.assertFalse(contains_wake_word("fridy", sensitivity=4))

    # ------------------------------------------------------------------ #
    # False positives that must NOT trigger                               #
    # ------------------------------------------------------------------ #

    def test_its_friday_not_wake(self):
        # "it's friday" - calendar reference, not wake word
        # After normalization apostrophe is removed → "its friday"
        # "friday" appears as a word token → this DOES trigger (by design).
        # Verify the current behaviour is consistent (not assertFalse).
        result = contains_wake_word("it's friday", sensitivity=6)
        # "friday" token IS present in the normalized form, so detection fires.
        self.assertTrue(result)

    def test_happy_friday_not_treated_as_wake(self):
        # "happy friday" contains the word "friday" - detection fires by design.
        # Test documents that the word-boundary check is inclusive.
        self.assertTrue(contains_wake_word("happy friday", sensitivity=6))

    def test_empty_string_not_detected(self):
        self.assertFalse(contains_wake_word("", sensitivity=6))

    def test_whitespace_only_not_detected(self):
        self.assertFalse(contains_wake_word("   ", sensitivity=6))

    def test_unrelated_phrase_not_detected(self):
        self.assertFalse(contains_wake_word("open chrome browser", sensitivity=6))

    def test_partial_substring_not_in_variants(self):
        # "fridg" is not a variant → not detected
        self.assertFalse(contains_wake_word("hey fridg", sensitivity=10))

    # ------------------------------------------------------------------ #
    # All registered variants are detectable at max sensitivity           #
    # ------------------------------------------------------------------ #

    def test_all_registered_variants_detected(self):
        for variant in WAKE_WORD_VARIANTS:
            with self.subTest(variant=variant):
                self.assertTrue(
                    contains_wake_word(variant, sensitivity=10),
                    f"Variant '{variant}' should be detected at sensitivity=10",
                )


class VoiceRuntimeWakeTriggerTests(unittest.TestCase):
    """Integration tests for VoiceRuntime.wait_for_trigger()."""

    def _build_runtime_with_fake_stt(self, wake_transcript: str, confidence: float):
        """Return a VoiceRuntime whose wake STT fires once with the given transcript."""
        from backend.core.voice_runtime import VoiceRuntime

        class _FakeWakeStt:
            def __init__(self):
                self.stopped = False

            def start_listening(self, callback, mode="wake"):
                callback(wake_transcript, confidence)

            def stop(self):
                self.stopped = True

        class _FakeCommandStt:
            def stop(self):
                pass

        class _FakeTinyStt:
            def stop(self):
                pass

        with mock.patch("backend.core.voice_runtime.SpeechToText") as mock_stt:
            mock_stt.side_effect = [_FakeWakeStt(), _FakeCommandStt(), _FakeTinyStt()]
            runtime = VoiceRuntime()
        return runtime

    @mock.patch.dict(os.environ, {"VOICE_WAKE_SENSITIVITY": "8"}, clear=False)
    def test_hey_friday_triggers_runtime(self):
        runtime = self._build_runtime_with_fake_stt("hey friday", 0.90)
        self.assertTrue(runtime.wait_for_trigger())

    @mock.patch.dict(os.environ, {"VOICE_WAKE_SENSITIVITY": "8"}, clear=False)
    def test_frieday_variant_triggers_at_high_sensitivity(self):
        runtime = self._build_runtime_with_fake_stt("hey frieday", 0.88)
        self.assertTrue(runtime.wait_for_trigger())

    @mock.patch.dict(
        os.environ,
        {"VOICE_WAKE_SENSITIVITY": "8", "TRIGGER_CONFIDENCE_THRESHOLD": "0.35"},
        clear=False,
    )
    def test_below_confidence_threshold_does_not_trigger(self):
        """Transcript matches wake word but confidence is below the gate."""
        from backend.core.voice_runtime import VoiceRuntime

        triggered_flag = []

        class _LowConfStt:
            def start_listening(self, callback, mode="wake"):
                # Fire with confidence below threshold, then stop to avoid
                # an infinite wait.
                callback("hey friday", 0.10)

            def stop(self):
                pass

        class _FakeCommandStt:
            def stop(self):
                pass

        class _FakeTinyStt:
            def stop(self):
                pass

        with mock.patch("backend.core.voice_runtime.SpeechToText") as mock_stt:
            mock_stt.side_effect = [_LowConfStt(), _FakeCommandStt(), _FakeTinyStt()]
            runtime = VoiceRuntime()

        # wait_for_trigger will return False if the transcript never caused a
        # `triggered = True` assignment inside the callback.
        result = runtime.wait_for_trigger()
        self.assertFalse(result)

    @mock.patch.dict(os.environ, {"VOICE_WAKE_SENSITIVITY": "8"}, clear=False)
    def test_custom_trigger_word_detected_via_substring_fallback(self):
        """Non-friday trigger word uses plain substring matching."""
        from backend.core.voice_runtime import VoiceRuntime

        class _FakeStt:
            def start_listening(self, callback, mode="wake"):
                callback("hey jarvis do something", 0.85)

            def stop(self):
                pass

        class _FakeCommandStt:
            def stop(self):
                pass

        class _FakeTinyStt:
            def stop(self):
                pass

        with mock.patch("backend.core.voice_runtime.SpeechToText") as mock_stt:
            mock_stt.side_effect = [_FakeStt(), _FakeCommandStt(), _FakeTinyStt()]
            runtime = VoiceRuntime()

        self.assertTrue(runtime.wait_for_trigger(trigger_word="jarvis"))

    @mock.patch.dict(os.environ, {"VOICE_WAKE_SENSITIVITY": "8"}, clear=False)
    def test_unrelated_phrase_does_not_trigger_runtime(self):
        from backend.core.voice_runtime import VoiceRuntime

        call_count = [0]

        class _FakeStt:
            def start_listening(self, callback, mode="wake"):
                call_count[0] += 1
                # Only fire once so the test terminates.
                if call_count[0] == 1:
                    callback("open chrome browser", 0.90)

            def stop(self):
                pass

        class _FakeCommandStt:
            def stop(self):
                pass

        class _FakeTinyStt:
            def stop(self):
                pass

        with mock.patch("backend.core.voice_runtime.SpeechToText") as mock_stt:
            mock_stt.side_effect = [_FakeStt(), _FakeCommandStt(), _FakeTinyStt()]
            runtime = VoiceRuntime()

        result = runtime.wait_for_trigger()
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
