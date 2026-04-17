import os
import unittest
from unittest import mock

from backend.core.tts import clean_for_tts, resolve_provider_order


class TTSUtilityTests(unittest.TestCase):
    def test_clean_for_tts_strips_markdown_and_urls(self):
        raw = "# Title\nVisit https://example.com\n- item\n`code`\nNormal text"
        cleaned = clean_for_tts(raw)
        self.assertNotIn("https://", cleaned)
        self.assertNotIn("`code`", cleaned)
        self.assertIn("Title", cleaned)
        self.assertIn("Normal text", cleaned)

    @mock.patch("backend.core.tts.PiperProvider.is_available", return_value=True)
    @mock.patch.dict(os.environ, {"TTS_PROVIDER": "piper", "TTS_ENABLE_EDGE_FALLBACK": "0"}, clear=False)
    def test_provider_order_defaults_to_local_only(self, _mock_piper):
        self.assertEqual(resolve_provider_order(), ["piper"])

    @mock.patch("backend.core.tts.PiperProvider.is_available", return_value=True)
    @mock.patch.dict(os.environ, {"TTS_PROVIDER": "piper", "TTS_ENABLE_EDGE_FALLBACK": "1"}, clear=False)
    def test_provider_order_can_enable_edge_fallback(self, _mock_piper):
        self.assertEqual(resolve_provider_order(), ["piper", "edge_fallback"])

    @mock.patch.dict(os.environ, {"TTS_PROVIDER": "edge_fallback"}, clear=False)
    def test_provider_order_can_force_edge(self):
        self.assertEqual(resolve_provider_order(), ["edge_fallback"])

    @mock.patch("backend.core.tts.PiperProvider.is_available", return_value=False)
    @mock.patch.dict(os.environ, {"TTS_PROVIDER": "piper", "TTS_ENABLE_EDGE_FALLBACK": "0"}, clear=False)
    def test_provider_order_auto_falls_back_when_piper_missing(self, _mock_piper):
        self.assertEqual(resolve_provider_order(), ["piper", "edge_fallback"])


if __name__ == "__main__":
    unittest.main()
