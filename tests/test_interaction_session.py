from __future__ import annotations

from datetime import datetime, timedelta

from backend.core.interaction_session import InteractionSession


def test_confirmation_accepts_voice_yes_and_no_aliases() -> None:
    session = InteractionSession()
    session.set_confirmation("Are you sure?", "system shutdown_pc")

    yes = session.resolve("yeah")
    no = session.resolve("don't do it")

    assert yes.matched is True
    assert yes.choice_id == "yes"
    assert no.matched is True
    assert no.choice_id == "no"
    assert no.cancelled is True


def test_code_destination_choice_aliases() -> None:
    session = InteractionSession()
    session.set_code_destination("Paste or file?", "write a python script")

    resolution = session.resolve("save it")

    assert resolution.matched is True
    assert resolution.choice_id == "file"


def test_invalid_reply_keeps_prompt_available() -> None:
    session = InteractionSession()
    session.set_code_destination("Paste or file?", "write a python script")

    resolution = session.resolve("maybe later")

    assert resolution.matched is False
    assert resolution.prompt == "Paste or file?"
    assert session.snapshot()["type"] == "code_destination"


def test_expired_pending_state_reports_expired_once() -> None:
    session = InteractionSession()
    pending = session.set_confirmation("Are you sure?", "system shutdown_pc")
    pending.expires_at = datetime.now() - timedelta(seconds=1)

    resolution = session.resolve("yes")

    assert resolution.expired is True
    assert session.snapshot() is None


def test_snapshot_hides_expired_pending_state() -> None:
    session = InteractionSession()
    pending = session.set_confirmation("Are you sure?", "system shutdown_pc")
    pending.expires_at = datetime.now() - timedelta(seconds=1)

    assert session.snapshot() is None
