import unittest
from unittest import mock

import frontend
from backend.agent.friday_agent import FridayAgent
from frontend import create_app


def _write_headers():
    return {"X-Friday-Write-Token": create_app().config["FRIDAY_WRITE_TOKEN"]}


class VoiceApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = create_app().test_client()

    def setUp(self):
        text_agent = getattr(frontend.app, "_friday_agent", None)
        if text_agent is not None and hasattr(text_agent, "clear_pending_interaction"):
            text_agent.clear_pending_interaction()
        if frontend._voice_agent is not None and hasattr(frontend._voice_agent, "clear_pending_interaction"):
            frontend._voice_agent.clear_pending_interaction()

    def post_json(self, path, payload=None):
        return self.client.post(path, json=payload or {}, headers=_write_headers())

    def test_voice_normalize_route(self):
        response = self.post_json("/api/voice/normalize", {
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
        response = self.post_json("/api/voice/normalize", {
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
        response = self.post_json("/api/voice/normalize", {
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

            response = self.post_json("/api/voice/normalize", {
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

            response = self.post_json("/api/voice/normalize", {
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
        response = self.post_json("/api/voice/process", {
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
        response = self.post_json("/api/command", {"query": "quiet"})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["interrupted_tts"])
        self.assertEqual(data["response"], "Stopping speech.")
        mock_stop.assert_called_once()

    @mock.patch("backend.core.tts.get_status", return_value={"playing": False, "barge_in_active": False})
    @mock.patch("backend.core.tts.stop_current")
    def test_voice_process_stop_phrase_is_ignored_when_tts_is_inactive(self, mock_stop, _mock_status):
        response = self.post_json("/api/voice/process", {
            "transcription": "stop",
            "sensitivity": 6,
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["ignored"])
        self.assertEqual(data["reason"], "tts_not_active")
        mock_stop.assert_not_called()

    @mock.patch("backend.core.tts.get_status", return_value={"playing": False, "barge_in_active": False})
    @mock.patch("backend.core.tts.stop_current")
    def test_voice_status_reports_last_ignored_transcript(self, mock_stop, _mock_status):
        response = self.post_json("/api/voice/process", {
            "transcription": "stop",
            "sensitivity": 6,
        })
        self.assertEqual(response.status_code, 200)

        status_response = self.client.get("/api/voice/status")
        self.assertEqual(status_response.status_code, 200)
        status = status_response.get_json()

        self.assertEqual(status["last_ignored"]["raw_text"], "stop")
        self.assertEqual(status["last_ignored"]["normalized_text"], "stop")
        self.assertEqual(status["last_ignored"]["reason"], "tts_not_active")
        self.assertIn("timestamp", status["last_ignored"])
        mock_stop.assert_not_called()

    @mock.patch("backend.core.tts.speak")
    @mock.patch("backend.core.tts.get_status", return_value={"playing": False, "barge_in_active": False})
    @mock.patch("backend.core.tts.stop_current")
    def test_voice_process_pause_routes_to_agent_when_tts_is_inactive(self, mock_stop, _mock_status, _mock_speak):
        old_agent = frontend._voice_agent
        fake_agent = mock.Mock()
        fake_agent.has_pending_confirmation.return_value = False
        fake_agent.has_pending_interaction.return_value = False
        fake_agent.process_envelope.return_value = {
            "text": "Pressed SPACE.",
            "display": "Pressed SPACE.",
            "speech": "Pressed SPACE.",
            "intent": "media",
            "status": "completed",
            "pending": None,
            "requires_reply": False,
            "interaction_type": None,
            "choices": [],
            "artifacts": [],
        }
        try:
            frontend._voice_agent = fake_agent
            response = self.post_json("/api/voice/process", {
                "transcription": "pause",
                "sensitivity": 6,
                "voice": "emma",
            })
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertEqual(data["query"], "pause")
            self.assertEqual(data["response"], "Pressed SPACE.")
            fake_agent.process_envelope.assert_called_once_with("pause", source="voice")
            _mock_speak.assert_called_once_with("Pressed SPACE.", voice="emma", summarize=False)
            mock_stop.assert_not_called()
        finally:
            frontend._voice_agent = old_agent

    @mock.patch("backend.core.tts.speak")
    @mock.patch("backend.core.tts.stop_current")
    def test_voice_process_pending_confirmation_accepts_short_no(self, mock_stop, mock_speak):
        old_agent = frontend._voice_agent
        fake_agent = mock.Mock()
        fake_agent.has_pending_confirmation.return_value = True
        fake_agent.has_pending_interaction.return_value = True
        fake_agent.parse_confirmation_response.side_effect = FridayAgent.parse_confirmation_response
        fake_agent.pending_interaction_snapshot.return_value = {
            "type": "confirmation",
            "choices": [{"id": "yes"}, {"id": "no"}],
        }
        fake_agent.process_envelope.return_value = {
            "text": "Cancelled.",
            "display": "Cancelled.",
            "speech": "Cancelled.",
            "intent": "cancelled",
            "status": "completed",
            "pending": None,
            "requires_reply": False,
            "interaction_type": None,
            "choices": [],
            "artifacts": [],
        }
        try:
            frontend._voice_agent = fake_agent
            response = self.post_json("/api/voice/process", {
                "transcription": "no",
                "sensitivity": 6,
            })

            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertNotIn("ignored", data)
            self.assertEqual(data["query"], "no")
            self.assertEqual(data["response"], "Cancelled.")
            fake_agent.process_envelope.assert_called_once_with("no", source="voice")
            mock_stop.assert_not_called()
            mock_speak.assert_called_once_with("Cancelled.", voice=None, summarize=False)
        finally:
            frontend._voice_agent = old_agent

    @mock.patch("backend.core.tts.speak")
    @mock.patch("backend.core.tts.get_status", return_value={"playing": False, "barge_in_active": False})
    @mock.patch("backend.core.tts.stop_current")
    def test_voice_process_pending_confirmation_routes_stop_to_agent_when_tts_is_inactive(
        self,
        mock_stop,
        _mock_status,
        mock_speak,
    ):
        old_agent = frontend._voice_agent
        fake_agent = mock.Mock()
        fake_agent.has_pending_confirmation.return_value = True
        fake_agent.has_pending_interaction.return_value = True
        fake_agent.parse_confirmation_response.side_effect = FridayAgent.parse_confirmation_response
        fake_agent.pending_interaction_snapshot.return_value = {
            "type": "confirmation",
            "choices": [{"id": "yes"}, {"id": "no"}],
        }
        fake_agent.process_envelope.return_value = {
            "text": "Cancelled.",
            "display": "Cancelled.",
            "speech": "Cancelled.",
            "intent": "cancelled",
            "status": "completed",
            "pending": None,
            "requires_reply": False,
            "interaction_type": None,
            "choices": [],
            "artifacts": [],
        }
        try:
            frontend._voice_agent = fake_agent
            response = self.post_json("/api/voice/process", {
                "transcription": "stop",
                "sensitivity": 6,
            })

            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertNotIn("ignored", data)
            self.assertEqual(data["query"], "stop")
            self.assertEqual(data["response"], "Cancelled.")
            fake_agent.process_envelope.assert_called_once_with("stop", source="voice")
            mock_stop.assert_not_called()
            mock_speak.assert_called_once_with("Cancelled.", voice=None, summarize=False)
        finally:
            frontend._voice_agent = old_agent

    @mock.patch("backend.core.tts.speak")
    def test_voice_process_speaks_full_long_response(self, mock_speak):
        old_agent = frontend._voice_agent
        long_response = (
            "Python was conceived by Guido van Rossum during the late 1980s and early 1990s. "
            "He wanted to create a simple, easy-to-learn language for writing scripts for large projects. "
            "Van Rossum named it after Monty Python's Flying Circus. "
            "Python is still being actively developed and maintained today."
        )
        fake_agent = mock.Mock()
        fake_agent.has_pending_confirmation.return_value = False
        fake_agent.has_pending_interaction.return_value = False
        fake_agent.process_envelope.return_value = {
            "text": long_response,
            "display": long_response,
            "speech": long_response,
            "intent": "chat",
            "status": "completed",
            "pending": None,
            "requires_reply": False,
            "interaction_type": None,
            "choices": [],
            "artifacts": [],
        }
        try:
            frontend._voice_agent = fake_agent
            response = self.post_json("/api/voice/process", {
                "transcription": "tell me about python",
                "sensitivity": 6,
                "voice": "emma",
            })

            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertEqual(data["speech"], long_response)
            mock_speak.assert_called_once_with(long_response, voice="emma", summarize=False)
        finally:
            frontend._voice_agent = old_agent

    @mock.patch("backend.core.tts.speak")
    def test_voice_process_pending_code_file_choice_uses_envelope(self, _mock_speak):
        old_agent = frontend._voice_agent
        try:
            frontend._voice_agent = FridayAgent()
            frontend._voice_agent._code_destination_prompt("write python code to print hello")
            with mock.patch.object(frontend._voice_agent, "_handle_code_file", return_value="saved") as handle_file:
                response = self.post_json("/api/voice/process", {
                    "transcription": "file",
                    "sensitivity": 6,
                })

            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertEqual(data["response"], "saved")
            self.assertFalse(data["requires_reply"])
            handle_file.assert_called_once_with("write python code to print hello")
        finally:
            frontend._voice_agent = old_agent

    @mock.patch("backend.core.tts.get_status", return_value={"playing": False, "barge_in_active": False})
    @mock.patch("backend.core.tts.stop_current")
    @mock.patch("backend.core.tts.speak")
    def test_voice_process_stop_can_cancel_pending_choice(self, _mock_speak, mock_stop, _mock_status):
        old_agent = frontend._voice_agent
        try:
            frontend._voice_agent = FridayAgent()
            frontend._voice_agent._code_destination_prompt("write python code to print hello")

            response = self.post_json("/api/voice/process", {
                "transcription": "stop",
                "sensitivity": 6,
            })

            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertEqual(data["intent"], "code_cancelled")
            self.assertFalse(data["requires_reply"])
            mock_stop.assert_not_called()
        finally:
            frontend._voice_agent = old_agent

    def test_session_state_and_clear_pending_routes(self):
        old_agent = frontend._voice_agent
        try:
            frontend._voice_agent = FridayAgent()
            frontend._voice_agent._code_destination_prompt("write python code to print hello")

            state_response = self.client.get("/api/session/state")
            self.assertEqual(state_response.status_code, 200)
            state = state_response.get_json()
            self.assertTrue(state["success"])
            self.assertTrue(state["requires_reply"])
            self.assertEqual(state["pending"]["type"], "code_destination")

            clear_response = self.post_json("/api/session/clear-pending")
            self.assertEqual(clear_response.status_code, 200)
            cleared = clear_response.get_json()
            self.assertTrue(cleared["success"])
            self.assertTrue(cleared["cleared"])
            self.assertFalse(frontend._voice_agent.has_pending_interaction())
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
        response = self.post_json("/api/client-log", {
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

        response = self.post_json("/api/tts/barge-in", {"hold_ms": 1200})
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

        response = self.post_json("/api/tts/barge-in")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertFalse(data["playing"])
        self.assertFalse(data["barge_in_active"])
        mock_barge_in.assert_called_once_with(hold_ms=1200)


if __name__ == "__main__":
    unittest.main()
