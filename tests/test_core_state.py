from __future__ import annotations

from datetime import datetime, timedelta

from backend.core.assistant_state import AssistantStateStore
from backend.core.interaction_session import InteractionSession


def test_assistant_state_records_events_and_artifacts(tmp_path) -> None:
    path = tmp_path / "assistant_state.json"
    store = AssistantStateStore(path)

    store.set_active_task("work_setup")
    store.record_event(
        "interaction",
        query="search python docs",
        response="Found results",
        intent="search",
        status="completed",
        source="voice",
        request_id="req-test",
    )
    store.record_repeatable_action(
        query="search python docs",
        response="Found results",
        intent="search search python docs",
    )
    store.record_artifact("search", {"query": "python docs", "count": 3}, label="python docs")

    snapshot = store.snapshot()

    assert snapshot["active_task"] == "work_setup"
    assert snapshot["events"][0]["query"] == "search python docs"
    assert snapshot["events"][0]["source"] == "voice"
    assert snapshot["events"][0]["request_id"] == "req-test"
    assert snapshot["last_action"]["intent"] == "search"
    assert snapshot["last_repeatable_action"]["intent"] == "search search python docs"
    assert snapshot["artifacts"][0]["kind"] == "search"


def test_assistant_state_persists_to_disk(tmp_path) -> None:
    path = tmp_path / "assistant_state.json"
    first = AssistantStateStore(path)
    first.record_artifact("code", {"path": "scripts/example.py"}, label="example.py")

    second = AssistantStateStore(path)

    assert second.snapshot()["artifacts"][0]["data"]["path"] == "scripts/example.py"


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
