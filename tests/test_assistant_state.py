from __future__ import annotations

from backend.core.assistant_state import AssistantStateStore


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
    )
    store.record_artifact("search", {"query": "python docs", "count": 3}, label="python docs")

    snapshot = store.snapshot()

    assert snapshot["active_task"] == "work_setup"
    assert snapshot["events"][0]["query"] == "search python docs"
    assert snapshot["last_action"]["intent"] == "search"
    assert snapshot["artifacts"][0]["kind"] == "search"


def test_assistant_state_persists_to_disk(tmp_path) -> None:
    path = tmp_path / "assistant_state.json"
    first = AssistantStateStore(path)
    first.record_artifact("code", {"path": "scripts/example.py"}, label="example.py")

    second = AssistantStateStore(path)

    assert second.snapshot()["artifacts"][0]["data"]["path"] == "scripts/example.py"
