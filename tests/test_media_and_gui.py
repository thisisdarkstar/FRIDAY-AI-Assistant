"""
Tests for Phase 5: Media Controls, Audio Sessions & GUI Grounding Fallback
"""

import unittest
from unittest.mock import MagicMock, patch

from backend.tools.desktop import (
    get_audio_mixer_sessions,
    get_now_playing,
    set_app_volume,
    media_play_pause,
    media_next_track,
    media_prev_track,
    media_stop
)
from backend.tools.uia import click_ui_element_by_name


class TestMediaAndGui(unittest.TestCase):
    def test_audio_mixer_sessions(self):
        res = get_audio_mixer_sessions()
        self.assertTrue(res.get("success"), res.get("error"))
        self.assertIn("sessions", res)
        self.assertIsInstance(res.get("sessions"), list)

    def test_now_playing_detection(self):
        res = get_now_playing()
        self.assertTrue(res.get("success"), res.get("error"))
        self.assertIn("is_playing", res)

    def test_media_key_invocations(self):
        with patch("ctypes.windll.user32.keybd_event") as mock_keybd:
            res_pp = media_play_pause()
            self.assertTrue(res_pp.get("success"))

            res_next = media_next_track()
            self.assertTrue(res_next.get("success"))

            res_prev = media_prev_track()
            self.assertTrue(res_prev.get("success"))

            res_stop = media_stop()
            self.assertTrue(res_stop.get("success"))

    def test_set_app_volume_missing_app(self):
        res = set_app_volume(app_name="nonexistent_fake_app_xyz", level=50)
        self.assertFalse(res.get("success"))
        self.assertIn("No active audio session found", res.get("error", ""))

    @patch("backend.tools.vision.click_text_on_screen")
    @patch("uiautomation.GetForegroundControl")
    def test_uia_click_fallback_to_ocr(self, mock_uia_root, mock_ocr_click):
        # Simulate UIA control not found
        mock_root = MagicMock()
        mock_root.GetChildren.return_value = []
        mock_root.Control.return_value.Exists.return_value = False
        mock_uia_root.return_value = mock_root

        # Simulate OCR text found on screen
        mock_ocr_click.return_value = {
            "success": True,
            "found": True,
            "clicked_x": 450,
            "clicked_y": 300,
            "matched_text": "Submit"
        }

        res = click_ui_element_by_name("Submit")
        self.assertTrue(res.get("success"))
        self.assertEqual(res.get("grounding_strategy"), "ocr_fallback")
        mock_ocr_click.assert_called_once_with(text_query="Submit")


if __name__ == "__main__":
    unittest.main()
