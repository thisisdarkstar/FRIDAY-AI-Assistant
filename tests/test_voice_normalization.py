import unittest

from backend.utils.voice_normalization import (
    analyze_transcript,
    contains_wake_word,
    is_tts_interrupt,
    normalize_transcript,
)


class VoiceNormalizationTests(unittest.TestCase):
    def test_normalize_common_command_variants(self):
        self.assertEqual(normalize_transcript("Open what's up"), "open whatsapp")
        self.assertEqual(normalize_transcript("close the edge"), "close edge")
        self.assertEqual(normalize_transcript("screen sort"), "screenshot")

    def test_filters_acknowledgments_in_command_mode(self):
        analysis = analyze_transcript("thank you", mode="command")
        self.assertTrue(analysis.should_ignore)
        self.assertEqual(analysis.ignore_reason, "acknowledgment")

    def test_accepts_action_single_word(self):
        analysis = analyze_transcript("screenshot", mode="command")
        self.assertFalse(analysis.should_ignore)
        self.assertEqual(analysis.normalized_text, "screenshot")

    def test_detects_wake_word(self):
        self.assertTrue(contains_wake_word("hey friday"))
        self.assertTrue(contains_wake_word("hey frieday", sensitivity=8))
        self.assertFalse(contains_wake_word("hey frieday", sensitivity=3))

    def test_wake_mode_only_accepts_wake_word(self):
        analysis = analyze_transcript("open chrome", mode="wake")
        self.assertTrue(analysis.should_ignore)
        self.assertEqual(analysis.ignore_reason, "wake_word_not_detected")

        wake = analyze_transcript("friday", mode="wake")
        self.assertFalse(wake.should_ignore)
        self.assertTrue(wake.wake_word_detected)

    def test_detects_tts_interrupt_phrases(self):
        self.assertTrue(is_tts_interrupt("stop"))
        self.assertTrue(is_tts_interrupt("Friday, be quiet"))
        self.assertTrue(is_tts_interrupt("that's enough"))
        self.assertTrue(is_tts_interrupt("okay stop"))
        self.assertTrue(is_tts_interrupt("quite"))

    def test_tts_interrupt_does_not_steal_normal_commands(self):
        self.assertFalse(is_tts_interrupt("stop chrome"))
        self.assertFalse(is_tts_interrupt("quit whatsapp"))
        self.assertFalse(is_tts_interrupt("can you stop the music"))


if __name__ == "__main__":
    unittest.main()
