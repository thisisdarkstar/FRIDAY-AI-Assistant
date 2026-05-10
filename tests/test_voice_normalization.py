import unittest

from backend.utils.voice_normalization import (
    analyze_transcript,
    ACTION_SINGLE_WORDS,
    contains_wake_word,
    is_probable_tts_echo,
    is_tts_interrupt,
    normalize_transcript,
    TTS_INTERRUPT_EXACT_PHRASES,
)
from backend.utils.voice_phrases import voice_phrase_policy


class VoiceNormalizationTests(unittest.TestCase):
    def test_normalize_common_command_variants(self):
        self.assertEqual(normalize_transcript("Open what's up"), "open whatsapp")
        self.assertEqual(normalize_transcript("close the edge"), "close edge")
        self.assertEqual(normalize_transcript("screen sort"), "screenshot")
        self.assertEqual(normalize_transcript("double quick on file"), "double click on file")
        self.assertEqual(normalize_transcript("rite a note"), "write a note")
        self.assertEqual(normalize_transcript("right click on file"), "right click on file")

    def test_filters_acknowledgments_in_command_mode(self):
        analysis = analyze_transcript("thank you", mode="command")
        self.assertTrue(analysis.should_ignore)
        self.assertEqual(analysis.ignore_reason, "acknowledgment")

    def test_accepts_action_single_word(self):
        for text in ("screenshot", "click", "type"):
            analysis = analyze_transcript(text, mode="command")
            self.assertFalse(analysis.should_ignore)
            self.assertEqual(analysis.normalized_text, text)

    def test_accepts_media_toggle_single_words(self):
        for text in ("play", "pause", "resume", "space", "spacebar"):
            analysis = analyze_transcript(text, mode="command")
            self.assertFalse(analysis.should_ignore)
            self.assertEqual(analysis.normalized_text, text)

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
        self.assertTrue(is_tts_interrupt("friday stop"))
        self.assertTrue(is_tts_interrupt("Friday, be quiet"))
        self.assertTrue(is_tts_interrupt("that's enough"))
        self.assertTrue(is_tts_interrupt("quiet"))
        self.assertTrue(is_tts_interrupt("okay stop"))
        self.assertTrue(is_tts_interrupt("quite"))
        self.assertTrue(is_tts_interrupt("can you stop please"))
        self.assertTrue(is_tts_interrupt("please stop reading this"))
        self.assertTrue(is_tts_interrupt("Friday stop talking please"))
        self.assertTrue(is_tts_interrupt("be quite"))

    def test_tts_interrupt_does_not_steal_normal_commands(self):
        self.assertFalse(is_tts_interrupt("stop chrome"))
        self.assertFalse(is_tts_interrupt("quit whatsapp"))
        self.assertFalse(is_tts_interrupt("can you stop the music"))

    def test_detects_probable_tts_echo_from_current_reference_window(self):
        reference = "I found the answer for you. Check the screen for the full response."
        self.assertTrue(is_probable_tts_echo("check the screen for the full response", reference))
        self.assertTrue(is_probable_tts_echo("the answer for you", reference))

    def test_interrupt_phrases_are_never_misclassified_as_tts_echo(self):
        reference = "Please stop reading after the next paragraph if you want me to."
        self.assertFalse(is_probable_tts_echo("stop", reference))
        self.assertFalse(is_probable_tts_echo("quiet", reference))
        self.assertFalse(is_probable_tts_echo("quite", reference))
        self.assertFalse(is_probable_tts_echo("that's enough", reference))

    def test_voice_phrase_policy_drives_normalization_constants(self):
        policy = voice_phrase_policy()
        self.assertEqual(set(policy["tts_interrupt_phrases"]), set(TTS_INTERRUPT_EXACT_PHRASES))
        self.assertEqual(set(policy["action_single_words"]), set(ACTION_SINGLE_WORDS))
        self.assertIn("pause", policy["media_toggle_commands"])
        self.assertNotIn("pause friday", policy["friday_sleep_phrases"])


if __name__ == "__main__":
    unittest.main()
