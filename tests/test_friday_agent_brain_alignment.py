"""Regression tests for production FridayAgent brain alignment."""

from __future__ import annotations
from unittest.mock import MagicMock
import pytest

from backend.agent.friday_agent import FridayAgent
from backend.core.assistant_state import AssistantStateStore
from backend.core.model import ClassificationDetail, action_matches_prompt
from backend.utils.friday_logging import request_context


def test_friday_agent_executes_polite_system_command(monkeypatch) -> None:
    agent = FridayAgent()

    # Mock dispatcher to return a predictable string
    monkeypatch.setattr(agent.dispatcher, "dispatch", lambda action: f"dispatch:{action}")

    response, intent = agent.process("could you increase the volume", return_intent=True)

    # Note: canonicalization might result in "system increase_volume"
    assert "dispatch:system increase_volume" in response
    assert intent == "system increase_volume"


def test_friday_agent_respects_general_brain_output(monkeypatch) -> None:
    agent = FridayAgent()

    monkeypatch.setattr(agent, "_handle_chat", lambda query, stream=False: f"chat:{query}")
    
    response, intent = agent.process("can you tell me how to open chrome", return_intent=True)

    assert response == "chat:can you tell me how to open chrome"
    assert intent == "conversational_reference"


def test_friday_agent_routes_bing_search(monkeypatch) -> None:
    agent = FridayAgent()

    # Mock dispatcher
    monkeypatch.setattr(agent.dispatcher, "dispatch", lambda action: f"dispatch:{action}")

    response, intent = agent.process("search in bing python tutorial", return_intent=True)

    assert "dispatch:search bing_search python tutorial" in response
    assert intent == "search bing_search python tutorial"


def test_repeat_last_command_replays_safe_repeatable_action(monkeypatch, tmp_path) -> None:
    agent = FridayAgent()
    agent.assistant_state = AssistantStateStore(tmp_path / "assistant_state.json")
    calls = []

    def fake_dispatch(action, **kwargs):
        calls.append((action, kwargs))
        return f"dispatch:{action}"

    monkeypatch.setattr(agent.dispatcher, "dispatch", fake_dispatch)

    first_response, first_intent = agent.process("open chrome", return_intent=True)
    repeat_response, repeat_intent = agent.process("repeat last command", return_intent=True)

    assert first_response == "dispatch:open_app chrome"
    assert first_intent == "open_app chrome"
    assert repeat_intent == "daily_workflow"
    assert repeat_response == "Repeating: open chrome. dispatch:open_app chrome"
    assert calls == [
        ("open_app chrome", {}),
        ("open_app chrome", {}),
    ]


def test_repeat_last_command_refuses_non_repeatable_action(monkeypatch, tmp_path) -> None:
    agent = FridayAgent()
    agent.assistant_state = AssistantStateStore(tmp_path / "assistant_state.json")
    calls = []

    def fake_dispatch(action, **kwargs):
        calls.append((action, kwargs))
        return "Window closed."

    monkeypatch.setattr(agent.dispatcher, "dispatch", fake_dispatch)

    close_response, close_intent = agent.process("close window", return_intent=True)
    repeat_response, repeat_intent = agent.process("repeat last command", return_intent=True)

    assert close_response == "Window closed."
    assert close_intent == "window close_window"
    assert repeat_intent == "daily_workflow"
    assert repeat_response == "I do not have a safe command to repeat yet."
    assert calls == [("window close_window", {})]


def test_action_plan_preview_waits_for_confirmation(monkeypatch, tmp_path) -> None:
    agent = FridayAgent()
    agent.assistant_state = AssistantStateStore(tmp_path / "assistant_state.json")
    calls = []

    def fake_dispatch(action, **kwargs):
        calls.append((action, kwargs))
        return f"dispatch:{action}"

    monkeypatch.setattr(agent.dispatcher, "dispatch", fake_dispatch)

    response, intent = agent.process("preview open chrome and take a screenshot", return_intent=True)
    pending = agent.pending_interaction_snapshot()

    assert intent == "daily_workflow"
    assert "Plan preview:" in response
    assert "1. open chrome" in response
    assert "2. take screenshot" in response
    assert pending["type"] == "action_plan_confirmation"
    assert pending["payload"]["actions"] == ["open_app chrome", "screenshot take_screenshot"]
    assert calls == []

    response, intent = agent.process("run plan", return_intent=True)

    assert intent == "plan_confirmed"
    assert "dispatch:open_app chrome" in response
    assert "dispatch:screenshot take_screenshot" in response
    assert calls == [
        ("open_app chrome", {}),
        ("screenshot take_screenshot", {}),
    ]


def test_action_plan_preview_does_not_bypass_destructive_confirmation(monkeypatch) -> None:
    import backend.tools.screenshot as screenshot

    agent = FridayAgent()

    def fail_delete(*args, **kwargs):
        raise AssertionError("delete_screenshot should not execute from plan preview confirmation")

    monkeypatch.setattr(screenshot, "delete_screenshot", fail_delete)

    response, intent = agent.process("preview delete screenshot", return_intent=True)

    assert intent == "daily_workflow"
    assert "Plan preview:" in response
    assert agent.pending_interaction_snapshot()["type"] == "action_plan_confirmation"

    response, intent = agent.process("yes", return_intent=True)
    pending = agent.pending_interaction_snapshot()

    assert intent == "plan_confirmed"
    assert "confirmation" in response.lower()
    assert pending["type"] == "confirmation"
    assert pending["payload"]["action"] == "screenshot delete_screenshot"


def test_friday_agent_routes_download_query(monkeypatch) -> None:
    agent = FridayAgent()

    # Mock dispatcher
    monkeypatch.setattr(agent.dispatcher, "dispatch", lambda action: f"dispatch:{action}")

    response, intent = agent.process("download python cheatsheet pdf", return_intent=True)

    assert "dispatch:download download_from_query python cheatsheet pdf" in response
    assert intent == "download download_from_query python cheatsheet pdf"


def test_friday_agent_download_result_uses_saved_candidates(monkeypatch) -> None:
    agent = FridayAgent()
    # Use session memory directly as the agent does now
    from backend.core.session_memory import get_session_memory
    mem = get_session_memory()
    mem.last_download_candidates = [
        {"index": 1, "title": "One", "url": "https://example.com/one.pdf", "file_ext": "pdf"},
        {"index": 2, "title": "Two", "url": "https://example.com/two.pdf", "file_ext": "pdf"},
    ]

    # Mock the tool implementation that the dispatcher will call
    mock_download = MagicMock(return_value={
        "success": True,
        "message": "Downloaded two.pdf",
        "path": "C:/Downloads/two.pdf",
    })
    monkeypatch.setattr("backend.tools.downloader.download_candidate", mock_download)

    # Call through process to verify full routing
    response = agent.process("download the second one")

    assert "Downloaded two.pdf" in response
    # The path might be in the data part of ToolResult, not necessarily in the string output
    # but for now we just want to ensure it succeeded.

def test_friday_agent_download_result_requires_saved_candidates(monkeypatch) -> None:
    agent = FridayAgent()
    from backend.core.session_memory import get_session_memory
    mem = get_session_memory()
    mem.last_download_candidates = []

    response = agent.process("download the second one")

    assert "no recent search results" in response.lower()


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("open", "What would you like me to open?"),
        ("close", "What would you like me to close?"),
        ("delete", "What would you like me to delete?"),
        ("type", "What would you like me to type?"),
        ("write", "What would you like me to write?"),
    ],
)
def test_ambiguous_single_word_commands_ask_for_clarification(monkeypatch, query, expected) -> None:
    agent = FridayAgent()
    monkeypatch.setattr(agent.dispatcher, "dispatch", MagicMock(side_effect=AssertionError("dispatcher should not run")))
    monkeypatch.setattr(agent, "_handle_with_llm", MagicMock(side_effect=AssertionError("LLM fallback should not run")))

    response, intent = agent.process(query, return_intent=True)

    assert response == expected
    assert intent == "daily_workflow"


def test_download_that_without_saved_candidates_asks_for_context(monkeypatch) -> None:
    agent = FridayAgent()
    agent._last_download_candidates = []
    agent._mem.last_download_candidates = []
    monkeypatch.setattr(agent.dispatcher, "dispatch", MagicMock(side_effect=AssertionError("dispatcher should not run")))
    monkeypatch.setattr(agent, "_handle_with_llm", MagicMock(side_effect=AssertionError("LLM fallback should not run")))

    response, intent = agent.process("download that", return_intent=True)

    assert "saved search result" in response
    assert intent == "daily_workflow"


def test_command_discovery_lists_pending_choices(monkeypatch) -> None:
    agent = FridayAgent()
    agent._pending_confirmation = "screenshot delete_screenshot"
    monkeypatch.setattr(agent.dispatcher, "dispatch", MagicMock(side_effect=AssertionError("dispatcher should not run")))
    monkeypatch.setattr(agent, "_handle_with_llm", MagicMock(side_effect=AssertionError("LLM fallback should not run")))

    response, intent = agent.process("what can I say here", return_intent=True)

    assert intent == "daily_workflow"
    assert "You can say:" in response
    assert "Yes" in response
    assert "No" in response


def test_command_discovery_includes_contextual_result_commands(monkeypatch) -> None:
    agent = FridayAgent()
    agent._last_search_results = [{"title": "One", "url": "https://example.com"}]
    agent._last_download_candidates = [{"index": 1, "title": "File", "url": "https://example.com/a.pdf"}]
    monkeypatch.setattr(agent.dispatcher, "dispatch", MagicMock(side_effect=AssertionError("dispatcher should not run")))
    monkeypatch.setattr(agent, "_handle_with_llm", MagicMock(side_effect=AssertionError("LLM fallback should not run")))

    response, intent = agent.process("voice help", return_intent=True)

    assert intent == "daily_workflow"
    assert "open result 1" in response
    assert "download result 1" in response
    assert "take a screenshot" in response


def test_command_discovery_includes_active_window_suggestions(monkeypatch) -> None:
    agent = FridayAgent()
    tool = agent.dispatcher.registry.get("get_active_window")
    assert tool is not None
    monkeypatch.setattr(
        tool,
        "function",
        lambda: {"success": True, "title": "Google Chrome - Docs", "width": 1280, "height": 720},
    )
    monkeypatch.setattr(agent, "_handle_with_llm", MagicMock(side_effect=AssertionError("LLM fallback should not run")))

    response, intent = agent.process("what can I say here", return_intent=True)

    assert intent == "daily_workflow"
    assert "open a new tab" in response
    assert "next tab" in response


def test_voice_speech_text_keeps_full_long_general_response() -> None:
    agent = FridayAgent()
    text = (
        "Python was conceived by Guido van Rossum during the late 1980s and early 1990s. "
        "He wanted to create a simple, easy-to-learn language for writing scripts for large projects. "
        "Van Rossum named it after Monty Python's Flying Circus. "
        "Python is still being actively developed and maintained today."
    )

    speech = agent._voice_speech_text(text)

    assert speech == text
    assert "He wanted to create" in speech
    assert "Python is still being actively developed" in speech


def test_pending_confirmation_negative_does_not_match_do_it(monkeypatch) -> None:
    agent = FridayAgent()
    agent._pending_confirmation = "screenshot delete_screenshot"
    executed = []

    monkeypatch.setattr(
        agent,
        "_dispatch_or_legacy",
        lambda action, confirmed=False: executed.append((action, confirmed)) or "executed",
    )

    response, intent = agent.process("don't do it", return_intent=True)

    assert intent == "cancelled"
    assert "cancelled" in response.lower()
    assert executed == []


def test_pending_confirmation_affirmative_executes_confirmed(monkeypatch) -> None:
    agent = FridayAgent()
    agent._pending_confirmation = "screenshot delete_screenshot"
    executed = []

    def fake_dispatch(action, confirmed=False):
        executed.append((action, confirmed))
        return "Screenshot deleted."

    monkeypatch.setattr(agent, "_dispatch_or_legacy", fake_dispatch)

    response, intent = agent.process("do it", return_intent=True)

    assert intent == "confirmed"
    assert response == "Screenshot deleted."
    assert executed == [("screenshot delete_screenshot", True)]


def test_confirmation_required_response_is_conversational() -> None:
    agent = FridayAgent()

    response = agent.process("delete screenshot")

    assert not response.startswith("CONFIRMATION_REQUIRED:")
    assert "confirmation" in response.lower()
    assert "yes" in response.lower()
    assert agent.has_pending_confirmation()
    pending = agent.pending_interaction_snapshot()
    assert pending is not None
    assert pending["type"] == "confirmation"
    assert [choice["id"] for choice in pending["choices"]] == ["yes", "no"]


def test_write_file_confirmation_prompt_names_file_not_content() -> None:
    agent = FridayAgent()

    response = agent._handle_confirmation_required(
        'CONFIRMATION_REQUIRED:write_file:file_path="C:/Users/demo/Documents/note.txt" content="new text"',
        'files write_file file_path="C:/Users/demo/Documents/note.txt" content="new text"',
    )

    assert "overwrite C:/Users/demo/Documents/note.txt" in response
    assert "new text" not in response


def test_delete_file_confirmation_prompt_includes_preview(monkeypatch, tmp_path) -> None:
    from backend.tools import files

    safe_root = tmp_path / "safe"
    target = safe_root / "folder"
    target.mkdir(parents=True)
    (target / "note.txt").write_text("keep", encoding="utf-8")
    monkeypatch.setattr(files, "_safe_roots", lambda: [safe_root.resolve()])
    monkeypatch.setattr(files, "_BLOCKED_SEGMENTS", ())

    agent = FridayAgent()
    action = f'files delete_file file_path="{target.as_posix()}" recursive=true'

    response = agent._dispatch_or_legacy(action)

    assert response is not None
    assert "confirmation" in response.lower()
    assert "folder with 1 direct item(s) and 1 total item(s)" in response
    assert "note.txt" in response
    assert target.exists()
    pending = agent.pending_interaction_snapshot()
    assert pending is not None
    assert pending["payload"]["action"] == action
    assert pending["payload"]["tool_name"] == "delete_file"
    assert pending["payload"]["preview"]["is_dir"] is True
    assert pending["payload"]["preview"]["child_count"] == 1


def test_confirmed_delete_file_runs_through_dispatcher(monkeypatch, tmp_path) -> None:
    from backend.tools import files

    safe_root = tmp_path / "safe"
    target = safe_root / "note.txt"
    target.parent.mkdir(parents=True)
    target.write_text("delete me", encoding="utf-8")
    monkeypatch.setattr(files, "_safe_roots", lambda: [safe_root.resolve()])
    monkeypatch.setattr(files, "_BLOCKED_SEGMENTS", ())

    agent = FridayAgent()
    action = f'files delete_file file_path="{target.as_posix()}"'
    prompt = agent._dispatch_or_legacy(action)

    assert prompt is not None
    assert agent.has_pending_confirmation()

    response, intent = agent.process("yes", return_intent=True)

    assert intent == "confirmed"
    assert "Could not delete" not in response
    assert not target.exists()
    assert not agent.has_pending_interaction()


def test_what_are_you_waiting_for_repeats_pending_choices() -> None:
    agent = FridayAgent()
    agent._handle_confirmation_required(
        "CONFIRMATION_REQUIRED:delete_screenshot:",
        "screenshot delete_screenshot",
    )

    response, intent = agent.process("what are you waiting for", return_intent=True)

    assert intent == "daily_workflow"
    assert "yes" in response.lower()
    assert "no" in response.lower()


def test_response_envelope_marks_pending_interaction() -> None:
    agent = FridayAgent()

    envelope = agent.process_envelope("delete screenshot")

    assert envelope["status"] == "needs_input"
    assert envelope["requires_reply"] is True
    assert envelope["interaction_type"] == "confirmation"
    assert envelope["choices"][0]["id"] == "yes"


def test_response_envelope_reports_agent_timing(monkeypatch) -> None:
    agent = FridayAgent()
    monkeypatch.setattr(agent.dispatcher, "dispatch", lambda action: f"dispatch:{action}")

    with request_context(request_id="req-agent"):
        envelope = agent.process_envelope("open chrome", source="voice")

    assert envelope["text"] == "dispatch:open_app chrome"
    assert envelope["source"] == "voice"
    assert envelope["request_id"] == "req-agent"
    assert {"process_ms", "envelope_ms", "total_ms"} <= set(envelope["timing"])
    assert envelope["timing"]["total_ms"] >= envelope["timing"]["process_ms"] >= 0


def test_client_llm_enabled_does_not_bypass_deterministic_actions(monkeypatch) -> None:
    agent = FridayAgent()
    monkeypatch.setattr(agent.llm_config, "_client_llm_enabled", True)
    monkeypatch.setattr(agent.llm_config, "_client_llm_provider", "chrome-gemini-nano")
    monkeypatch.setattr(agent.dispatcher, "dispatch", lambda action, **kwargs: f"dispatch:{action}")

    response, intent = agent.process("open chrome", return_intent=True)

    assert response == "dispatch:open_app chrome"
    assert intent == "open_app chrome"
    assert agent._pending_client_llm_context is None


def test_client_llm_enabled_conversation_returns_typed_envelope(monkeypatch) -> None:
    agent = FridayAgent()
    monkeypatch.setattr(agent.llm_config, "_client_llm_enabled", True)
    monkeypatch.setattr(agent.llm_config, "_client_llm_provider", "chrome-gemini-nano")
    detail = ClassificationDetail(
        prompt="tell me something interesting",
        normalized_prompt="tell me something interesting",
        mode="conversational_query",
        actions=(),
        source="test",
        confidence="high",
        reason="test_client_llm_chat",
    )
    monkeypatch.setattr(agent, "_classify_with_brain", lambda _query: detail)

    envelope = agent.process_envelope("tell me something interesting", source="voice")

    assert envelope["status"] == "client_llm_required"
    assert envelope["intent"] == "client_llm_required"
    assert envelope["speech"] == ""
    assert envelope["client_llm"]["provider"] == "chrome-gemini-nano"
    assert envelope["client_llm"]["query"] == "tell me something interesting"


def test_client_llm_result_updates_last_response(monkeypatch) -> None:
    agent = FridayAgent()

    envelope = agent.record_client_llm_result(
        query="tell me something quick",
        response="Done, Boss.",
        provider="chrome-gemini-nano",
        request_id="req-client",
    )

    assert envelope["status"] == "completed"
    assert envelope["text"] == "Done, Boss."
    assert envelope["request_id"] == "req-client"


def test_unified_confirmation_session_executes_confirmed(monkeypatch) -> None:
    agent = FridayAgent()
    agent._handle_confirmation_required(
        "CONFIRMATION_REQUIRED:delete_screenshot:",
        "screenshot delete_screenshot",
    )
    executed = []

    monkeypatch.setattr(
        agent,
        "_dispatch_or_legacy",
        lambda action, confirmed=False: executed.append((action, confirmed)) or "Screenshot deleted.",
    )

    response, intent = agent.process("yes", return_intent=True)

    assert intent == "confirmed"
    assert response == "Screenshot deleted."
    assert executed == [("screenshot delete_screenshot", True)]
    assert not agent.has_pending_interaction()


def test_action_safety_rejects_hallucinated_volume_and_brightness() -> None:
    assert not action_matches_prompt("system adjust_volume 0", "friday yes stop it")
    assert not action_matches_prompt("system adjust_brightness 0", "friday yes stop it")
    assert not action_matches_prompt("system adjust_brightness 0", "set the brightness stop it")
    assert action_matches_prompt("system adjust_volume 100", "set the volume to maximum as well")
    assert not action_matches_prompt("system adjust_brightness 100", "set the volume to maximum as well")


def test_friday_agent_filters_hallucinated_hardware_actions(monkeypatch) -> None:
    agent = FridayAgent()
    dispatched = []

    detail = ClassificationDetail(
        prompt="friday yes stop it",
        normalized_prompt="yes stop it",
        mode="semantic",
        actions=("system adjust_volume 0", "system adjust_brightness 0"),
        source="llm_classifier",
        confidence="medium",
        reason="test_hallucinated_hardware_actions",
    )

    monkeypatch.setattr(agent, "_classify_with_brain", lambda _query: detail)
    monkeypatch.setattr(agent, "_handle_chat", lambda query: f"chat:{query}")
    monkeypatch.setattr(agent.dispatcher, "dispatch", lambda action: dispatched.append(action) or f"dispatch:{action}")

    response, intent = agent.process("friday yes stop it", return_intent=True)

    assert response == "chat:friday yes stop it"
    assert intent == "chat"
    assert dispatched == []


def test_friday_agent_keeps_only_matching_hardware_action(monkeypatch) -> None:
    agent = FridayAgent()
    dispatched = []

    detail = ClassificationDetail(
        prompt="set the volume to maximum as well",
        normalized_prompt="set the volume to maximum as well",
        mode="semantic",
        actions=("system adjust_volume 100", "system adjust_brightness 100"),
        source="llm_classifier",
        confidence="medium",
        reason="test_partial_hallucinated_hardware_actions",
    )

    monkeypatch.setattr(agent, "_classify_with_brain", lambda _query: detail)
    monkeypatch.setattr(agent.dispatcher, "dispatch", lambda action: dispatched.append(action) or f"dispatch:{action}")

    response, intent = agent.process("set the volume to maximum as well", return_intent=True)

    assert response == "dispatch:system adjust_volume 100"
    assert intent == "system adjust_volume 100"
    assert dispatched == ["system adjust_volume 100"]


def test_ambiguous_code_request_asks_destination(monkeypatch) -> None:
    agent = FridayAgent()

    class FakeCodingAgent:
        def detect_mode(self, query):
            return "build"

    monkeypatch.setattr("backend.core.coding_agent.get_coding_agent", lambda: FakeCodingAgent())

    response = agent._handle_code("write a python script to sort files")

    assert "paste" in response.lower()
    assert "create file" in response.lower()
    assert agent.has_pending_code_destination()


def test_explicit_code_paste_destination_skips_prompt(monkeypatch) -> None:
    agent = FridayAgent()
    calls = []

    class FakeCodingAgent:
        def detect_mode(self, query):
            return "build"

    monkeypatch.setattr("backend.core.coding_agent.get_coding_agent", lambda: FakeCodingAgent())
    monkeypatch.setattr(
        agent,
        "_handle_code_paste",
        lambda query, coding_agent=None: calls.append(query) or "pasted",
    )

    response = agent._handle_code("write python code here to print hello")

    assert response == "pasted"
    assert calls == ["write python code here to print hello"]
    assert not agent.has_pending_code_destination()


def test_explicit_code_file_destination_skips_prompt(monkeypatch) -> None:
    agent = FridayAgent()
    calls = []

    class FakeCodingAgent:
        def detect_mode(self, query):
            return "build"

    monkeypatch.setattr("backend.core.coding_agent.get_coding_agent", lambda: FakeCodingAgent())
    monkeypatch.setattr(
        agent,
        "_handle_code_file",
        lambda query, coding_agent=None: calls.append(query) or "saved",
    )

    response = agent._handle_code("create a python script file to rename pdfs")

    assert response == "saved"
    assert calls == ["create a python script file to rename pdfs"]
    assert not agent.has_pending_code_destination()


def test_pending_code_destination_paste(monkeypatch) -> None:
    agent = FridayAgent()
    agent._pending_code_destination = "write python code to print hello"
    calls = []

    monkeypatch.setattr(
        agent,
        "_handle_code_paste",
        lambda query: calls.append(query) or "pasted",
    )

    response, intent = agent.process("paste here", return_intent=True)

    assert response == "pasted"
    assert intent == "code_paste_confirmed"
    assert calls == ["write python code to print hello"]
    assert not agent.has_pending_interaction()


def test_pending_code_destination_file(monkeypatch) -> None:
    agent = FridayAgent()
    agent._pending_code_destination = "write python code to print hello"
    calls = []

    monkeypatch.setattr(
        agent,
        "_handle_code_file",
        lambda query: calls.append(query) or "saved",
    )

    response, intent = agent.process("create file", return_intent=True)

    assert response == "saved"
    assert intent == "code_file_confirmed"
    assert calls == ["write python code to print hello"]
    assert not agent.has_pending_interaction()


def test_pending_code_destination_cancel() -> None:
    agent = FridayAgent()
    agent._pending_code_destination = "write python code to print hello"

    response, intent = agent.process("cancel it", return_intent=True)

    assert intent == "code_cancelled"
    assert "cancelled" in response.lower()
    assert not agent.has_pending_interaction()


def test_pending_compatibility_fields_use_interaction_session():
    agent = FridayAgent()
    agent._pending_code_destination = "write python code to print hello"

    assert "_pending_code_destination" not in agent.__dict__
    assert agent.has_pending_code_destination()
    assert agent.pending_interaction_snapshot()["type"] == "code_destination"

    agent.clear_pending_interaction()
    assert not agent.has_pending_interaction()


def test_response_envelope_records_pending_shape():
    agent = FridayAgent()
    prompt = agent._code_destination_prompt("write a python script")

    envelope = agent.build_response_envelope("write a python script", prompt, "code")

    assert envelope["status"] == "needs_input"
    assert envelope["requires_reply"] is True
    assert envelope["interaction_type"] == "code_destination"
    assert [choice["id"] for choice in envelope["choices"]] == ["paste", "file", "cancel"]


@pytest.mark.parametrize(
    "command",
    [
        "open chrome",
        "press enter",
        "take a screenshot",
        "copy",
    ],
)
def test_normal_deterministic_actions_use_dispatcher_not_legacy(monkeypatch, command):
    agent = FridayAgent()

    monkeypatch.setattr(agent.dispatcher, "dispatch", lambda action, **kwargs: "Dispatched.")

    def fail_legacy(action):
        raise AssertionError(f"legacy executor used for {action}")

    monkeypatch.setattr(agent, "_execute_action", fail_legacy)

    assert agent.process(command) == "Dispatched."


def test_legacy_screenshot_deletes_require_confirmation(monkeypatch):
    import backend.tools.screenshot as screenshot

    agent = FridayAgent()

    def fail_delete():
        raise AssertionError("screenshot deletion should not run before confirmation")

    monkeypatch.setattr(screenshot, "delete_screenshot", fail_delete)
    monkeypatch.setattr(screenshot, "delete_all_screenshots", fail_delete)

    assert agent._handle_screenshot("screenshot delete_screenshot").startswith("CONFIRMATION_REQUIRED:")
    assert agent._handle_screenshot("screenshot delete_all_screenshots").startswith("CONFIRMATION_REQUIRED:")


def test_legacy_screenshot_confirmed_deletes_use_dispatcher(monkeypatch):
    agent = FridayAgent()
    calls = []

    def fake_dispatch(action, **kwargs):
        calls.append((action, kwargs))
        return "Screenshot dispatched."

    monkeypatch.setattr(agent.dispatcher, "dispatch", fake_dispatch)

    assert agent._handle_screenshot("screenshot delete_screenshot", confirmed=True) == "Screenshot dispatched."
    assert agent._handle_screenshot("screenshot delete_all_screenshots", confirmed=True) == "Screenshot dispatched."
    assert calls == [
        ("screenshot delete_screenshot", {"confirmed": True}),
        ("screenshot delete_all_screenshots", {"confirmed": True}),
    ]


@pytest.mark.parametrize(
    ("legacy_action", "dispatcher_action"),
    [
        ("take_screenshot", "screenshot take_screenshot"),
        ("take_screenshot_and_open", "screenshot take_and_open_screenshot"),
        ("open_last_screenshot", "screenshot open_latest_screenshot"),
        ("delete_screenshot", "screenshot delete_screenshot"),
        ("delete_all_screenshots", "screenshot delete_all_screenshots"),
        ("list_screenshots", "screenshot list_screenshots"),
        ("list_screenshot", "screenshot list_screenshots"),
        ("take_picture", "screenshot take_picture"),
        ("open_screenshot screenshot_1.png", "screenshot open_latest_screenshot screenshot_1.png"),
    ],
)
def test_legacy_screenshot_actions_use_dispatcher(monkeypatch, legacy_action, dispatcher_action):
    agent = FridayAgent()
    calls = []

    def fake_dispatch(action, **kwargs):
        calls.append((action, kwargs))
        return "Screenshot dispatched."

    monkeypatch.setattr(agent.dispatcher, "dispatch", fake_dispatch)

    assert agent._execute_action(legacy_action) == "Screenshot dispatched."
    assert calls == [(dispatcher_action, {"confirmed": False})]


@pytest.mark.parametrize(
    ("legacy_action", "dispatcher_action"),
    [
        ("close_current_window", "window close_window"),
        ("minimize_window", "window minimize_window"),
        ("maximize_window", "window maximize_window"),
        ("close_window", "window close_window"),
        ("close_browser_tab", "window close_browser_tab"),
        ("list_windows", "window list_windows"),
        ("get_active_window", "window get_active_window"),
        ("reload_tab", "window reload_tab"),
        ("browser_back", "window browser_back"),
        ("browser_forward", "window browser_forward"),
        ("focus_address_bar", "window focus_address_bar"),
        ("copy_current_url", "window copy_current_url"),
        ("window close_browser_tab", "window close_browser_tab"),
        ("window switch_browser_tab previous", "window switch_browser_tab previous"),
        ("switch_browser_tab next", "window switch_browser_tab next"),
        ("window switch_to_browser_tab 3", "window switch_to_browser_tab 3"),
        ("switch_to_browser_tab 2", "window switch_to_browser_tab 2"),
        ("window browser_find_text cats", "window browser_find_text cats"),
        ("browser_find_text cats", "window browser_find_text cats"),
        ("window browser_zoom reset", "window browser_zoom reset"),
        ("browser_zoom reset", "window browser_zoom reset"),
        ("move_window 10 20", "window move_window 10 20"),
        ("resize_window 800 600", "window resize_window 800 600"),
        ("window open_new_browser_tab", "window open_new_browser_tab"),
        ("open_new_browser_tab https://example.com", "window open_new_browser_tab https://example.com"),
        ("window activate_app_by_name chrome", "window activate_app_by_name chrome"),
        ("activate_app_by_name chrome", "window activate_app_by_name chrome"),
        ("window minimize_app_by_name chrome", "window minimize_app_by_name chrome"),
        ("minimize_app_by_name chrome", "window minimize_app_by_name chrome"),
        ("window maximize_app_by_name chrome", "window maximize_app_by_name chrome"),
        ("maximize_app_by_name chrome", "window maximize_app_by_name chrome"),
        ("window switch_to_app", "window switch_to_app"),
        ("switch_to_previous_app", "window switch_to_previous_app"),
    ],
)
def test_legacy_window_actions_use_dispatcher(monkeypatch, legacy_action, dispatcher_action):
    agent = FridayAgent()
    calls = []

    def fake_dispatch(action, **kwargs):
        calls.append((action, kwargs))
        return "Window dispatched."

    monkeypatch.setattr(agent.dispatcher, "dispatch", fake_dispatch)

    assert agent._execute_action(legacy_action) == "Window dispatched."
    assert calls == [(dispatcher_action, {"confirmed": False})]


def test_active_window_query_routes_and_formats_result(monkeypatch) -> None:
    agent = FridayAgent()
    tool = agent.dispatcher.registry.get("get_active_window")
    assert tool is not None

    monkeypatch.setattr(
        tool,
        "function",
        lambda: {
            "success": True,
            "title": "Notepad",
            "x": 10,
            "y": 20,
            "width": 640,
            "height": 480,
        },
    )

    response, intent = agent.process("what window am I on", return_intent=True)

    assert intent == "window get_active_window"
    assert response == "Active window: Notepad (640 by 480)."


def test_describe_screen_routes_through_dispatcher(monkeypatch) -> None:
    agent = FridayAgent()
    tool = agent.dispatcher.registry.get("describe_screen")
    assert tool is not None

    monkeypatch.setattr(
        tool,
        "function",
        lambda: {
            "success": True,
            "message": "Screen captured (800 by 600). Visible text: Hello Friday",
            "text": "Hello Friday",
            "width": 800,
            "height": 600,
        },
    )

    response, intent = agent.process("what is on my screen", return_intent=True)

    assert intent == "screenshot describe_screen"
    assert response == "Screen captured (800 by 600). Visible text: Hello Friday"


@pytest.mark.parametrize(
    ("legacy_action", "dispatcher_action"),
    [
        ("system increase_volume", "system increase_volume"),
        ("adjust_volume 35", "system adjust_volume 35"),
        ("volume 150", "system adjust_volume 100"),
        ("volume up", "system increase_volume"),
        ("decrease volume", "system decrease_volume"),
        ("adjust_brightness 42", "system adjust_brightness 42"),
        ("brightness max", "system adjust_brightness 100"),
        ("brightness zero", "system adjust_brightness 0"),
        ("increase brightness", "system increase_brightness"),
        ("dim brightness", "system decrease_brightness"),
        ("mute", "system mute_audio"),
        ("unmute", "system unmute_audio"),
        ("lock screen", "system lock_pc"),
        ("sleep mode", "system sleep_pc"),
        ("hibernate now", "system hibernate_pc"),
        ("shutdown", "system shutdown_pc"),
        ("restart", "system restart_pc"),
    ],
)
def test_legacy_system_actions_use_dispatcher(monkeypatch, legacy_action, dispatcher_action):
    agent = FridayAgent()
    calls = []

    def fake_dispatch(action, **kwargs):
        calls.append((action, kwargs))
        return "System dispatched."

    monkeypatch.setattr(agent.dispatcher, "dispatch", fake_dispatch)

    assert agent._execute_action(legacy_action) == "System dispatched."
    assert calls == [(dispatcher_action, {"confirmed": False})]


@pytest.mark.parametrize(
    ("legacy_action", "dispatcher_action"),
    [
        ("open_app chrome", "open_app chrome"),
        ("open chrome", "open_app chrome"),
        ("close_app notepad", "close_app notepad"),
        ("close notepad", "close_app notepad"),
        ("open_url https://example.com", "open_url https://example.com"),
    ],
)
def test_legacy_app_actions_use_dispatcher(monkeypatch, legacy_action, dispatcher_action):
    agent = FridayAgent()
    calls = []

    def fake_dispatch(action, **kwargs):
        calls.append((action, kwargs))
        return "App dispatched."

    monkeypatch.setattr(agent.dispatcher, "dispatch", fake_dispatch)

    assert agent._execute_action(legacy_action) == "App dispatched."
    assert calls == [(dispatcher_action, {"confirmed": False})]


def test_action_response_joiner_reads_naturally_for_multiple_open_actions():
    response = FridayAgent._join_action_responses([
        "Opening chrome.",
        "Opening whatsapp.",
    ])

    assert response == "Opening chrome and whatsapp."


def test_action_response_polish_removes_ocr_coordinates():
    response = FridayAgent._polish_action_response("Clicked on 'submit_button' at (304, 40).")

    assert response == "Clicked on submit button."


def test_action_response_polish_turns_connection_errors_into_user_message():
    response = FridayAgent._polish_action_response(
        "I encountered an error: ConnectionError: Max retries exceeded with url"
    )

    assert response == "There might be a connection issue. Please check your internet connection and try again."


def test_process_polishes_multiple_dispatcher_responses(monkeypatch):
    agent = FridayAgent()
    outputs = {
        "open_app chrome": "Opening chrome.",
        "open_app whatsapp": "Opening whatsapp.",
    }

    monkeypatch.setattr(agent.dispatcher, "dispatch", lambda action, **kwargs: outputs[action])

    assert agent.process("open chrome and open whatsapp") == "Opening chrome and whatsapp."


def test_automation_click_responses_hide_coordinates(monkeypatch):
    agent = FridayAgent()
    click_tool = agent.dispatcher.registry.get("mouse_click")
    find_tool = agent.dispatcher.registry.get("find_and_click")
    assert click_tool is not None
    assert find_tool is not None

    monkeypatch.setattr(
        click_tool,
        "function",
        lambda x=None, y=None: {"success": True, "x": x, "y": y},
    )
    monkeypatch.setattr(
        find_tool,
        "function",
        lambda text, **kwargs: {"success": True, "text": text, "x": 304, "y": 40},
    )

    assert agent._handle_automation("mouse_click 304 40") == "Clicked."
    assert agent._handle_automation("find_click submit_button") == "Clicked on submit button."


def test_automation_blank_find_click_asks_for_target(monkeypatch):
    import backend.tools.automation as automation

    agent = FridayAgent()
    calls = []

    monkeypatch.setattr(
        automation,
        "find_and_click",
        lambda text, **kwargs: calls.append(text) or {"success": True},
    )

    assert agent._handle_automation("find_click ") == "What should I click on?"
    assert calls == []


def test_automation_delete_key_requires_confirmation(monkeypatch):
    agent = FridayAgent()
    press_tool = agent.dispatcher.registry.get("press_key")
    assert press_tool is not None
    calls = []

    monkeypatch.setattr(
        press_tool,
        "function",
        lambda key: calls.append(key) or {"success": True, "key": key},
    )

    response, intent = agent.process("press delete", return_intent=True)

    assert "confirmation" in response.lower()
    assert "press delete" in response.lower()
    assert intent == "automation press_key delete"
    assert agent.has_pending_confirmation()
    assert calls == []

    confirmed_response, confirmed_intent = agent.process("yes", return_intent=True)

    assert confirmed_response == "Pressed delete."
    assert confirmed_intent == "confirmed"
    assert calls == ["delete"]


def test_automation_copy_does_not_require_confirmation(monkeypatch):
    agent = FridayAgent()
    hotkey_tool = agent.dispatcher.registry.get("press_hotkey")
    assert hotkey_tool is not None
    calls = []

    def fake_hotkey(*keys):
        calls.append(tuple(keys))
        return {"success": True, "keys": list(keys)}

    monkeypatch.setattr(hotkey_tool, "function", fake_hotkey)

    response = agent.process("copy")

    assert response == "Pressed the shortcut."
    assert calls == [("ctrl", "c")]
    assert not agent.has_pending_confirmation()


def test_legacy_automation_fallback_confirms_destructive_keys(monkeypatch):
    agent = FridayAgent()
    press_tool = agent.dispatcher.registry.get("press_key")
    assert press_tool is not None
    calls = []

    monkeypatch.setattr(
        press_tool,
        "function",
        lambda key: calls.append(key) or {"success": True, "key": key},
    )

    assert agent._handle_automation("press_key delete").startswith("CONFIRMATION_REQUIRED:press_key:delete")
    assert calls == []
    assert agent._handle_automation("press_key delete", confirmed=True) == "Pressed delete."
    assert calls == ["delete"]


def test_legacy_automation_failures_use_friendly_response(monkeypatch):
    agent = FridayAgent()
    press_tool = agent.dispatcher.registry.get("press_key")
    assert press_tool is not None

    monkeypatch.setattr(
        press_tool,
        "function",
        lambda key: {"success": False, "error": "pyautogui unavailable"},
    )

    assert agent._handle_automation("press_key enter") == (
        "Could not press key: pyautogui unavailable"
    )


def test_legacy_executor_ignores_blank_actions():
    agent = FridayAgent()

    assert agent._execute_action("") is None
    assert agent._execute_action("   ") is None


def test_legacy_executor_trims_actions_before_dispatch(monkeypatch):
    agent = FridayAgent()
    calls = []

    def fake_dispatch(action, **kwargs):
        calls.append((action, kwargs))
        return "App dispatched."

    monkeypatch.setattr(agent.dispatcher, "dispatch", fake_dispatch)

    assert agent._execute_action("  open_app chrome  ") == "App dispatched."
    assert calls == [("open_app chrome", {"confirmed": False})]


def test_legacy_open_downloaded_file_is_not_treated_as_app(monkeypatch):
    agent = FridayAgent()
    calls = []
    agent._last_downloaded_path = None

    def fake_dispatch(action, **kwargs):
        calls.append((action, kwargs))
        return "App dispatched."

    monkeypatch.setattr(agent.dispatcher, "dispatch", fake_dispatch)

    assert agent._execute_action("open downloaded") == "No recently downloaded file to open."
    assert calls == []


def test_legacy_open_downloaded_file_uses_file_uri(monkeypatch, tmp_path):
    agent = FridayAgent()
    downloaded_file = tmp_path / "downloaded report.txt"
    downloaded_file.write_text("done", encoding="utf-8")
    opened_urls = []
    agent._last_downloaded_path = str(downloaded_file)

    monkeypatch.setattr("webbrowser.open", lambda url: opened_urls.append(url) or True)

    assert agent._execute_action("open downloaded") == f"Opened: {downloaded_file}"
    assert opened_urls == [downloaded_file.resolve().as_uri()]


def test_contextual_open_it_uses_last_downloaded_file(monkeypatch, tmp_path):
    agent = FridayAgent()
    downloaded_file = tmp_path / "downloaded report.txt"
    downloaded_file.write_text("done", encoding="utf-8")
    opened_urls = []
    agent._remember_downloaded_path(str(downloaded_file))

    monkeypatch.setattr("webbrowser.open", lambda url: opened_urls.append(url) or True)

    assert agent.process("open it") == f"Opened: {downloaded_file}"
    assert opened_urls == [downloaded_file.resolve().as_uri()]


def test_cancel_all_reminders_requires_confirmation(monkeypatch):
    import backend.tools.reminders as reminders

    agent = FridayAgent()
    cancelled = []
    monkeypatch.setattr(
        reminders,
        "list_reminders",
        lambda: [
            {"id": "aaa111", "message": "drink water", "fire_at": "2099-01-01T09:00:00"},
            {"id": "bbb222", "message": "stand up", "fire_at": "2099-01-01T10:00:00"},
        ],
    )
    monkeypatch.setattr(reminders, "cancel_all_reminders", lambda: cancelled.append("all") or 2)

    response = agent.process("cancel all reminders")

    assert "confirmation" in response.lower()
    assert agent.pending_interaction_snapshot()["type"] == "confirmation"
    assert cancelled == []

    response = agent.process("yes")

    assert response == "Cancelled 2 pending reminders."
    assert cancelled == ["all"]


def test_ambiguous_reminder_cancel_asks_which_one(monkeypatch):
    import backend.tools.reminders as reminders

    agent = FridayAgent()
    cancelled = []
    monkeypatch.setattr(
        reminders,
        "list_reminders",
        lambda: [
            {"id": "aaa111", "message": "team meeting", "fire_at": "2099-01-01T09:00:00"},
            {"id": "bbb222", "message": "project meeting", "fire_at": "2099-01-01T10:00:00"},
        ],
    )
    monkeypatch.setattr(reminders, "cancel_reminder", lambda reminder_id: cancelled.append(reminder_id) or True)

    response = agent.process("cancel reminder meeting")
    pending = agent.pending_interaction_snapshot()

    assert response == "I found 2 reminders matching 'meeting'. Which one should I cancel?"
    assert pending["type"] == "reminder_cancel_choice"
    assert [choice["id"] for choice in pending["choices"][:2]] == ["aaa111", "bbb222"]
    assert cancelled == []

    response = agent.process("2")

    assert response == "Cancelled reminder: project meeting."
    assert cancelled == ["bbb222"]


def test_snooze_reminder_reschedules_matching_pending_reminder(monkeypatch):
    import backend.tools.reminders as reminders

    agent = FridayAgent()
    rescheduled = []
    monkeypatch.setattr(
        reminders,
        "list_reminders",
        lambda: [{"id": "aaa111", "message": "team meeting", "fire_at": "2099-01-01T09:00:00"}],
    )

    def fake_reschedule(reminder_id, fire_at):
        rescheduled.append((reminder_id, fire_at))
        return {"id": reminder_id, "message": "team meeting", "fire_at": fire_at.isoformat()}

    monkeypatch.setattr(reminders, "reschedule_reminder", fake_reschedule)

    response, intent = agent.process("snooze reminder meeting for 10 minutes", return_intent=True)

    assert intent == "reminder snooze reminder meeting for 10 minutes"
    assert response.startswith("Snoozed reminder: team meeting. New time:")
    assert rescheduled[0][0] == "aaa111"


def test_remember_downloaded_path_keeps_session_memory_aligned():
    agent = FridayAgent()
    original_path = agent._mem.last_downloaded_path

    try:
        agent._remember_downloaded_path("C:/Users/example/Downloads/report.pdf")

        assert agent._last_downloaded_path == "C:/Users/example/Downloads/report.pdf"
        assert agent._mem.last_downloaded_path == "C:/Users/example/Downloads/report.pdf"
    finally:
        agent._remember_downloaded_path(original_path)


def test_legacy_open_downloaded_file_handles_stale_path(monkeypatch, tmp_path):
    agent = FridayAgent()
    missing_file = tmp_path / "missing-download.txt"
    opened_urls = []
    agent._last_downloaded_path = str(missing_file)

    monkeypatch.setattr("webbrowser.open", lambda url: opened_urls.append(url) or True)

    assert agent._execute_action("open downloaded") == f"Last downloaded file no longer exists: {missing_file}"
    assert opened_urls == []


def test_legacy_power_actions_require_confirmation(monkeypatch):
    import backend.tools.system as system

    agent = FridayAgent()

    def fail_power_action(*_args, **_kwargs):
        raise AssertionError("power action should not run before confirmation")

    monkeypatch.setattr(system, "shutdown_pc", fail_power_action)
    monkeypatch.setattr(system, "restart_pc", fail_power_action)

    assert agent._execute_action("shutdown").startswith("CONFIRMATION_REQUIRED:shutdown_pc")
    assert agent._execute_action("restart").startswith("CONFIRMATION_REQUIRED:restart_pc")
    assert agent._execute_action("restart chrome") is None


def test_confirmed_legacy_power_actions_use_dispatcher(monkeypatch):
    agent = FridayAgent()
    calls = []

    def fake_dispatch(action, **kwargs):
        calls.append((action, kwargs))
        return "Power dispatched."

    monkeypatch.setattr(agent.dispatcher, "dispatch", fake_dispatch)

    assert agent._execute_action("shutdown", confirmed=True) == "Power dispatched."
    assert agent._execute_action("restart", confirmed=True) == "Power dispatched."
    assert calls == [
        ("system shutdown_pc", {"confirmed": True}),
        ("system restart_pc", {"confirmed": True}),
    ]


def test_legacy_system_confirmed_power_actions_use_dispatcher(monkeypatch):
    agent = FridayAgent()
    calls = []

    def fake_dispatch(action, **kwargs):
        calls.append((action, kwargs))
        return "Power dispatched."

    monkeypatch.setattr(agent.dispatcher, "dispatch", fake_dispatch)

    assert agent._handle_system("shutdown", confirmed=True) == "Power dispatched."
    assert agent._handle_system("restart", confirmed=True) == "Power dispatched."
    assert calls == [
        ("system shutdown_pc", {"confirmed": True}),
        ("system restart_pc", {"confirmed": True}),
    ]


def test_legacy_system_control_failures_use_friendly_response(monkeypatch):
    agent = FridayAgent()
    volume_tool = agent.dispatcher.registry.get("increase_volume")
    assert volume_tool is not None
    monkeypatch.setattr(volume_tool, "function", lambda amount=10: {
        "success": False,
        "error": "audio device unavailable",
    })

    result = agent._handle_system("increase volume")

    assert result == "Could not increase volume: audio device unavailable"


def test_legacy_clipboard_write_accepts_bool_result(monkeypatch):
    import backend.tools.clipboard as clipboard

    monkeypatch.setattr(clipboard, "write_clipboard", lambda text: True)

    agent = FridayAgent.__new__(FridayAgent)
    result = agent._handle_clipboard("write hello")

    assert result == "Copied to clipboard: hello"


def test_legacy_clipboard_write_reports_dict_error(monkeypatch):
    import backend.tools.clipboard as clipboard

    monkeypatch.setattr(
        clipboard,
        "write_clipboard",
        lambda text: {"success": False, "error": "clipboard unavailable"},
    )

    agent = FridayAgent.__new__(FridayAgent)
    result = agent._handle_clipboard("write hello")

    assert result == "I couldn't complete that: clipboard unavailable."


def test_legacy_search_failure_uses_friendly_response(monkeypatch):
    import importlib

    search_tools = importlib.import_module("backend.tools.search")

    agent = FridayAgent()
    monkeypatch.setattr(
        search_tools,
        "search",
        lambda query, **kwargs: {"success": False, "error": "ConnectionError: Max retries exceeded"},
    )

    result = agent._handle_search_request("python docs")

    assert result == "There might be a connection issue. Please check your internet connection and try again."


def test_legacy_download_failure_uses_friendly_response(monkeypatch):
    import backend.tools.downloader as downloader

    agent = FridayAgent()
    monkeypatch.setattr(
        downloader,
        "download_file",
        lambda url: {"success": False, "error": "ConnectionError: Max retries exceeded"},
    )

    result = agent._handle_download("https://example.com/file.pdf")

    assert result == "There might be a connection issue. Please check your internet connection and try again."
