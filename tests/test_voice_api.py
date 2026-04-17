import unittest
from unittest import mock

from frontend import create_app


class VoiceApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = create_app().test_client()

    def test_voice_normalize_route(self):
        response = self.client.post("/api/voice/normalize", json={
            "text": "Open what's up",
            "mode": "command",
            "sensitivity": 6,
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["normalized_text"], "open whatsapp")
        self.assertFalse(data["should_ignore"])
        self.assertFalse(data["interrupt_detected"])

    def test_voice_normalize_marks_interrupt_phrase(self):
        response = self.client.post("/api/voice/normalize", json={
            "text": "that's enough",
            "mode": "command",
            "sensitivity": 6,
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["normalized_text"], "thats enough")
        self.assertTrue(data["interrupt_detected"])

    @mock.patch("backend.core.tts.stop_current")
    def test_voice_process_interrupts_tts_without_agent(self, mock_stop):
        response = self.client.post("/api/voice/process", json={
            "transcription": "that's enough",
            "sensitivity": 6,
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["interrupted_tts"])
        self.assertEqual(data["response"], "Stopping speech.")
        mock_stop.assert_called_once()

    @mock.patch("backend.core.tts.stop_current")
    def test_command_route_interrupts_tts(self, mock_stop):
        response = self.client.post("/api/command", json={"query": "quiet"})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["interrupted_tts"])
        self.assertEqual(data["response"], "Stopping speech.")
        mock_stop.assert_called_once()

    def test_voices_route_returns_catalog(self):
        response = self.client.get("/api/voices")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertIn("voices", data)
        self.assertGreaterEqual(len(data["voices"]), 1)

    def test_tts_status_route_returns_snapshot(self):
        response = self.client.get("/api/tts/status")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertIn("playing", data)
        self.assertIn("queued", data)


if __name__ == "__main__":
    unittest.main()
