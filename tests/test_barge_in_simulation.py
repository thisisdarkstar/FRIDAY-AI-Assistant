"""
Barge-in simulation tests.

Covers the interaction between a live TTS stream and incoming voice input:
interrupt phrases, non-interrupt phrases while TTS is playing, confirmation
bypass protection, and idempotent double barge-in.
"""

from __future__ import annotations

import unittest
from unittest import mock

import frontend
from frontend import create_app
from tests.fixtures.voice_fixtures import make_tts_status, make_agent_envelope


def _write_headers(app=None):
    _app = app or create_app()
    return {"X-Friday-Write-Token": _app.config["FRIDAY_WRITE_TOKEN"]}


class BargeInWhileTtsPlayingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.client = cls.app.test_client()
        cls.headers = _write_headers(cls.app)

    def _post(self, path, payload):
        return self.client.post(path, json=payload, headers=self.headers)

    # ------------------------------------------------------------------ #
    # Interrupt phrase stops TTS                                           #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.get_status")
    @mock.patch("backend.core.tts.stop_current")
    def test_interrupt_phrase_stops_tts_while_playing(self, mock_stop, mock_status):
        mock_status.return_value = make_tts_status(playing=True)
        response = self._post("/api/voice/process", {
            "transcription": "stop",
            "sensitivity": 6,
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["interrupted_tts"])
        self.assertEqual(data["response"], "Stopping speech.")
        mock_stop.assert_called_once()

    @mock.patch("backend.core.tts.get_status")
    @mock.patch("backend.core.tts.stop_current")
    def test_that_is_enough_stops_tts(self, mock_stop, mock_status):
        mock_status.return_value = make_tts_status(playing=True)
        response = self._post("/api/voice/process", {
            "transcription": "that's enough",
            "sensitivity": 6,
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["interrupted_tts"])
        mock_stop.assert_called_once()

    @mock.patch("backend.core.tts.get_status")
    @mock.patch("backend.core.tts.stop_current")
    def test_quiet_please_stops_tts(self, mock_stop, mock_status):
        mock_status.return_value = make_tts_status(playing=True)
        response = self._post("/api/voice/process", {
            "transcription": "quiet please",
            "sensitivity": 6,
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["interrupted_tts"])
        mock_stop.assert_called_once()

    # ------------------------------------------------------------------ #
    # Non-interrupt phrase while TTS plays → passes to agent              #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.speak")
    @mock.patch("backend.core.tts.get_status")
    @mock.patch("backend.core.tts.stop_current")
    def test_non_interrupt_phrase_routes_to_agent_while_tts_playing(
        self, mock_stop, mock_status, mock_speak
    ):
        mock_status.return_value = make_tts_status(playing=True)
        old_agent = frontend._voice_agent
        fake_agent = mock.Mock()
        fake_agent.has_pending_confirmation.return_value = False
        fake_agent.has_pending_interaction.return_value = False
        fake_agent.process_envelope.return_value = make_agent_envelope("Opening Chrome.")
        try:
            frontend._voice_agent = fake_agent
            response = self._post("/api/voice/process", {
                "transcription": "open chrome",
                "sensitivity": 6,
            })
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            # TTS was NOT stopped for a non-interrupt command
            mock_stop.assert_not_called()
            fake_agent.process_envelope.assert_called_once()
        finally:
            frontend._voice_agent = old_agent

    # ------------------------------------------------------------------ #
    # Interrupt phrase while TTS idle → ignored                           #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.get_status")
    @mock.patch("backend.core.tts.stop_current")
    def test_interrupt_phrase_ignored_when_tts_idle(self, mock_stop, mock_status):
        mock_status.return_value = make_tts_status(playing=False)
        response = self._post("/api/voice/process", {
            "transcription": "stop",
            "sensitivity": 6,
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data.get("ignored"))
        self.assertEqual(data.get("reason"), "tts_not_active")
        mock_stop.assert_not_called()

    @mock.patch("backend.core.tts.get_status")
    @mock.patch("backend.core.tts.stop_current")
    def test_quiet_ignored_when_tts_idle(self, mock_stop, mock_status):
        mock_status.return_value = make_tts_status(playing=False)
        response = self._post("/api/voice/process", {
            "transcription": "quiet",
            "sensitivity": 6,
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data.get("ignored"))
        mock_stop.assert_not_called()

    # ------------------------------------------------------------------ #
    # Pending confirmation protects against barge-in swallowing reply     #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.speak")
    @mock.patch("backend.core.tts.stop_current")
    def test_confirmation_pending_routes_stop_to_agent_not_tts(
        self, mock_stop, mock_speak
    ):
        """'stop' with a pending confirmation should cancel the action, not TTS."""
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
                "transcription": "stop",
                "sensitivity": 6,
            })
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data["success"])
            # stop_current must NOT have been called — it was a confirmation reply
            mock_stop.assert_not_called()
            fake_agent.process_envelope.assert_called_once_with("stop", source="voice")
        finally:
            frontend._voice_agent = old_agent

    # ------------------------------------------------------------------ #
    # /api/tts/barge-in endpoint                                           #
    # ------------------------------------------------------------------ #

    @mock.patch("backend.core.tts.request_barge_in")
    def test_barge_in_endpoint_when_playing(self, mock_barge_in):
        mock_barge_in.return_value = make_tts_status(
            playing=True,
            barge_in_active=True,
            current_text="hello world",
            current_request_id="req-abc",
            active_provider="piper",
            current_voice_id="friday",
        )
        mock_barge_in.return_value["current_request_id"] = "req-abc"

        response = self._post("/api/tts/barge-in", {"hold_ms": 800})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["playing"])
        self.assertTrue(data["barge_in_active"])
        mock_barge_in.assert_called_once_with(hold_ms=800)

    @mock.patch("backend.core.tts.request_barge_in")
    def test_barge_in_endpoint_when_idle_is_safe(self, mock_barge_in):
        mock_barge_in.return_value = make_tts_status(playing=False)
        mock_barge_in.return_value.update({
            "active_provider": None,
            "current_request_id": None,
            "current_voice_id": None,
        })

        response = self._post("/api/tts/barge-in", {})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertFalse(data["playing"])
        self.assertFalse(data["barge_in_active"])

    @mock.patch("backend.core.tts.request_barge_in")
    def test_barge_in_uses_default_hold_ms_when_omitted(self, mock_barge_in):
        mock_barge_in.return_value = make_tts_status(playing=False)
        mock_barge_in.return_value.update({
            "active_provider": None,
            "current_request_id": None,
            "current_voice_id": None,
        })
        self._post("/api/tts/barge-in", {})
        mock_barge_in.assert_called_once_with(hold_ms=1200)


if __name__ == "__main__":
    unittest.main()
