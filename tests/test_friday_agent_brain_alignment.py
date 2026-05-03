"""Regression tests for production FridayAgent brain alignment."""

from __future__ import annotations
from unittest.mock import MagicMock
import pytest

from backend.agent.friday_agent import FridayAgent
from backend.core.model import ClassificationDetail, action_matches_prompt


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

    assert result == "Could not write to clipboard: clipboard unavailable"
