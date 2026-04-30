import unittest
from unittest import mock

import frontend
from backend.agent.friday_agent import FridayAgent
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

    def test_voice_normalize_marks_probable_tts_echo(self):
        response = self.client.post("/api/voice/normalize", json={
            "text": "check the screen for the full response",
            "mode": "command",
            "sensitivity": 6,
            "tts_reference_text": "I found the answer. Check the screen for the full response.",
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["probable_tts_echo"])

    def test_voice_normalize_allows_short_affirmation_when_confirmation_pending(self):
        old_agent = frontend._voice_agent
        try:
            frontend._voice_agent = FridayAgent()
            frontend._voice_agent._pending_confirmation = "screenshot delete_screenshot"

            response = self.client.post("/api/voice/normalize", json={
                "text": "yeah",
                "mode": "command",
                "sensitivity": 6,
            })

            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertFalse(data["should_ignore"])
            self.assertEqual(data["confirmation_response"], "affirmative")
        finally:
            frontend._voice_agent = old_agent

    def test_voice_normalize_allows_short_negative_when_confirmation_pending(self):
        old_agent = frontend._voice_agent
        try:
            frontend._voice_agent = FridayAgent()
            frontend._voice_agent._pending_confirmation = "screenshot delete_screenshot"

            response = self.client.post("/api/voice/normalize", json={
                "text": "no",
                "mode": "command",
                "sensitivity": 6,
            })

            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertFalse(data["should_ignore"])
            self.assertEqual(data["confirmation_response"], "negative")
        finally:
            frontend._voice_agent = old_agent

    @mock.patch("backend.core.tts.get_status", return_value={"playing": True, "barge_in_active": False})
    @mock.patch("backend.core.tts.stop_current")
    def test_voice_process_interrupts_tts_without_agent(self, mock_stop, _mock_status):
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

    @mock.patch("backend.core.tts.get_status", return_value={"playing": True, "barge_in_active": False})
    @mock.patch("backend.core.tts.stop_current")
    def test_command_route_interrupts_tts(self, mock_stop, _mock_status):
        response = self.client.post("/api/command", json={"query": "quiet"})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["interrupted_tts"])
        self.assertEqual(data["response"], "Stopping speech.")
        mock_stop.assert_called_once()

    @mock.patch("backend.core.tts.get_status", return_value={"playing": False, "barge_in_active": False})
    @mock.patch("backend.core.tts.stop_current")
    def test_voice_process_stop_phrase_is_ignored_when_tts_is_inactive(self, mock_stop, _mock_status):
        response = self.client.post("/api/voice/process", json={
            "transcription": "stop",
            "sensitivity": 6,
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["ignored"])
        self.assertEqual(data["reason"], "tts_not_active")
        mock_stop.assert_not_called()

    @mock.patch("backend.core.tts.speak")
    @mock.patch("backend.core.tts.get_status", return_value={"playing": False, "barge_in_active": False})
    @mock.patch("backend.core.tts.stop_current")
    def test_voice_process_pause_routes_to_agent_when_tts_is_inactive(self, mock_stop, _mock_status, _mock_speak):
        old_agent = frontend._voice_agent
        fake_agent = mock.Mock()
        fake_agent.has_pending_confirmation.return_value = False
        fake_agent.process.return_value = "Pressed SPACE."
        try:
            frontend._voice_agent = fake_agent
            response = self.client.post("/api/voice/process", json={
                "transcription": "pause",
                "sensitivity": 6,
            })
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertEqual(data["query"], "pause")
            self.assertEqual(data["response"], "Pressed SPACE.")
            fake_agent.process.assert_called_once_with("pause")
            mock_stop.assert_not_called()
        finally:
            frontend._voice_agent = old_agent

    def test_voices_route_returns_catalog(self):
        response = self.client.get("/api/voices")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertIn("voices", data)
        self.assertGreaterEqual(len(data["voices"]), 1)
        self.assertIn("voice_phrase_policy", data)
        self.assertIn("pause", data["voice_phrase_policy"]["media_toggle_commands"])
        self.assertIn("pause", data["voice_phrase_policy"]["tts_interrupt_phrases"])
        self.assertNotIn("pause friday", data["voice_phrase_policy"]["friday_sleep_phrases"])

    def test_tts_status_route_returns_snapshot(self):
        response = self.client.get("/api/tts/status")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertIn("playing", data)
        self.assertIn("queued", data)
        self.assertIn("current_text", data)
        self.assertIn("echo_reference_text", data)
        self.assertIn("barge_in_active", data)

    def test_client_log_accepts_browser_event(self):
        response = self.client.post("/api/client-log", json={
            "level": "warning",
            "event": "stt_error",
            "details": {"error": "network"},
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])

    @mock.patch("backend.core.tts.request_barge_in")
    def test_tts_barge_in_route_returns_playing_snapshot(self, mock_barge_in):
        mock_barge_in.return_value = {
            "playing": True,
            "queued": 1,
            "active_provider": "piper",
            "current_request_id": "req-123",
            "current_text": "hello there",
            "echo_reference_text": "hello there",
            "barge_in_active": True,
            "current_voice_id": "friday",
        }

        response = self.client.post("/api/tts/barge-in", json={"hold_ms": 1200})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["playing"])
        self.assertEqual(data["current_request_id"], "req-123")
        self.assertTrue(data["barge_in_active"])
        mock_barge_in.assert_called_once_with(hold_ms=1200)

    @mock.patch("backend.core.tts.request_barge_in")
    def test_tts_barge_in_route_is_safe_when_idle(self, mock_barge_in):
        mock_barge_in.return_value = {
            "playing": False,
            "queued": 0,
            "active_provider": None,
            "current_request_id": None,
            "current_text": None,
            "echo_reference_text": "",
            "barge_in_active": False,
            "current_voice_id": None,
        }

        response = self.client.post("/api/tts/barge-in", json={})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertFalse(data["playing"])
        self.assertFalse(data["barge_in_active"])
        mock_barge_in.assert_called_once_with(hold_ms=1200)


if __name__ == "__main__":
    unittest.main()
