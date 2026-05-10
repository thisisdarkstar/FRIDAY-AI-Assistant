"""
Voice destructive-command simulation tests.

Verifies that commands that delete, close, or overwrite things flow through
the confirmation gate when issued over voice, and that yes/no replies resolve
correctly.
"""

from __future__ import annotations

import unittest
from unittest import mock

import frontend
from backend.agent.friday_agent import FridayAgent
from frontend import create_app
from tests.fixtures.voice_fixtures import make_agent_envelope, make_confirmation_envelope


def _write_headers(app=None):
    _app = app or create_app()
    return {"X-Friday-Write-Token": _app.config["FRIDAY_WRITE_TOKEN"]}


class VoiceDestructiveConfirmationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.client = cls.app.test_client()
        cls.headers = _write_headers(cls.app)

    def _post(self, path, payload):
        return self.client.post(path, json=payload, headers=self.headers)

    # ------------------------------------------------------------------ #
    # Delete file → confirmation requested                                 #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.speak")
    def test_delete_file_voice_requests_confirmation(self, _mock_speak):
        old_agent = frontend._voice_agent
        fake_agent = mock.Mock()
        fake_agent.has_pending_confirmation.return_value = False
        fake_agent.has_pending_interaction.return_value = False
        fake_agent.process_envelope.return_value = make_confirmation_envelope(
            response_text="Delete notes.txt? Say yes or no.",
            pending_action="file delete_file notes.txt",
        )
        try:
            frontend._voice_agent = fake_agent
            response = self._post("/api/voice/process", {
                "transcription": "delete the file notes.txt",
                "sensitivity": 6,
            })
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertTrue(data["requires_reply"])
            fake_agent.process_envelope.assert_called_once_with(
                "delete the file notes.txt", source="voice"
            )
        finally:
            frontend._voice_agent = old_agent

    # ------------------------------------------------------------------ #
    # Confirmation "yes" → executes                                        #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.speak")
    def test_yes_after_confirmation_proceeds(self, _mock_speak):
        old_agent = frontend._voice_agent
        fake_agent = mock.Mock()
        fake_agent.has_pending_confirmation.return_value = True
        fake_agent.has_pending_interaction.return_value = True
        fake_agent.parse_confirmation_response.return_value = "affirmative"
        fake_agent.pending_interaction_snapshot.return_value = {
            "type": "confirmation",
            "choices": [{"id": "yes"}, {"id": "no"}],
        }
        fake_agent.process_envelope.return_value = make_agent_envelope(
            "Deleted notes.txt.", intent="file"
        )
        try:
            frontend._voice_agent = fake_agent
            response = self._post("/api/voice/process", {
                "transcription": "yes",
                "sensitivity": 6,
            })
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertEqual(data["response"], "Deleted notes.txt.")
            fake_agent.process_envelope.assert_called_once_with("yes", source="voice")
        finally:
            frontend._voice_agent = old_agent

    # ------------------------------------------------------------------ #
    # Confirmation "no" → cancels                                          #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.speak")
    def test_no_after_confirmation_cancels(self, _mock_speak):
        old_agent = frontend._voice_agent
        fake_agent = mock.Mock()
        fake_agent.has_pending_confirmation.return_value = True
        fake_agent.has_pending_interaction.return_value = True
        fake_agent.parse_confirmation_response.return_value = "negative"
        fake_agent.pending_interaction_snapshot.return_value = {
            "type": "confirmation",
            "choices": [{"id": "yes"}, {"id": "no"}],
        }
        fake_agent.process_envelope.return_value = make_agent_envelope(
            "Cancelled.", intent="cancelled"
        )
        try:
            frontend._voice_agent = fake_agent
            response = self._post("/api/voice/process", {
                "transcription": "no",
                "sensitivity": 6,
            })
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertEqual(data["response"], "Cancelled.")
            self.assertFalse(data.get("requires_reply"))
        finally:
            frontend._voice_agent = old_agent

    # ------------------------------------------------------------------ #
    # "Yeah" / "nope" short forms work as confirmation replies            #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.speak")
    def test_yeah_accepted_as_affirmative_confirmation(self, _mock_speak):
        old_agent = frontend._voice_agent
        try:
            frontend._voice_agent = FridayAgent()
            frontend._voice_agent._pending_confirmation = "screenshot delete_screenshot"

            response = self._post("/api/voice/normalize", {
                "text": "yeah",
                "mode": "command",
                "sensitivity": 6,
            })
            data = response.get_json()
            self.assertEqual(data["confirmation_response"], "affirmative")
            self.assertFalse(data["should_ignore"])
        finally:
            frontend._voice_agent = old_agent

    @mock.patch("backend.core.tts.speak")
    def test_nope_accepted_as_negative_confirmation(self, _mock_speak):
        old_agent = frontend._voice_agent
        try:
            frontend._voice_agent = FridayAgent()
            frontend._voice_agent._pending_confirmation = "screenshot delete_screenshot"

            response = self._post("/api/voice/normalize", {
                "text": "nope",
                "mode": "command",
                "sensitivity": 6,
            })
            data = response.get_json()
            self.assertEqual(data["confirmation_response"], "negative")
        finally:
            frontend._voice_agent = old_agent

    # ------------------------------------------------------------------ #
    # Ambiguous target ("delete it") → clarification, not error           #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.speak")
    def test_delete_it_without_target_asks_clarification(self, _mock_speak):
        old_agent = frontend._voice_agent
        fake_agent = mock.Mock()
        fake_agent.has_pending_confirmation.return_value = False
        fake_agent.has_pending_interaction.return_value = False
        fake_agent.process_envelope.return_value = make_agent_envelope(
            response_text="What should I delete?",
            intent="clarification",
            requires_reply=True,
        )
        try:
            frontend._voice_agent = fake_agent
            response = self._post("/api/voice/process", {
                "transcription": "delete it",
                "sensitivity": 6,
            })
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            # Should require a follow-up reply
            self.assertTrue(data.get("requires_reply"))
        finally:
            frontend._voice_agent = old_agent

    # ------------------------------------------------------------------ #
    # Screenshot delete via voice uses existing confirmation path         #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.speak")
    def test_screenshot_delete_all_voice_requests_confirmation(self, _mock_speak):
        old_agent = frontend._voice_agent
        fake_agent = mock.Mock()
        fake_agent.has_pending_confirmation.return_value = False
        fake_agent.has_pending_interaction.return_value = False
        fake_agent.process_envelope.return_value = make_confirmation_envelope(
            response_text="Delete all screenshots? Say yes or no.",
            pending_action="screenshot delete_all_screenshots",
        )
        try:
            frontend._voice_agent = fake_agent
            response = self._post("/api/voice/process", {
                "transcription": "delete all screenshots",
                "sensitivity": 6,
            })
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertTrue(data.get("requires_reply"))
        finally:
            frontend._voice_agent = old_agent

    # ------------------------------------------------------------------ #
    # Close window via voice requests confirmation                         #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.speak")
    def test_close_window_voice_requests_confirmation(self, _mock_speak):
        old_agent = frontend._voice_agent
        fake_agent = mock.Mock()
        fake_agent.has_pending_confirmation.return_value = False
        fake_agent.has_pending_interaction.return_value = False
        fake_agent.process_envelope.return_value = make_confirmation_envelope(
            response_text="Close the current window? Say yes or no.",
            pending_action="window close_window",
        )
        try:
            frontend._voice_agent = fake_agent
            response = self._post("/api/voice/process", {
                "transcription": "close the window",
                "sensitivity": 6,
            })
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertTrue(data.get("requires_reply"))
        finally:
            frontend._voice_agent = old_agent

    # ------------------------------------------------------------------ #
    # Code destination choice via voice                                    #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.speak")
    def test_code_file_choice_via_voice_uses_pending_interaction(self, _mock_speak):
        old_agent = frontend._voice_agent
        try:
            frontend._voice_agent = FridayAgent()
            frontend._voice_agent._code_destination_prompt("write python to say hello")

            with mock.patch.object(
                frontend._voice_agent, "_handle_code_file", return_value="saved to file"
            ) as handle_file:
                response = self._post("/api/voice/process", {
                    "transcription": "file",
                    "sensitivity": 6,
                })

            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            self.assertEqual(data["response"], "saved to file")
            handle_file.assert_called_once_with("write python to say hello")
        finally:
            frontend._voice_agent = old_agent


if __name__ == "__main__":
    unittest.main()
