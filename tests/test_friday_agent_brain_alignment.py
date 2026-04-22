"""Regression tests for production FridayAgent brain alignment."""

from __future__ import annotations
from unittest.mock import MagicMock
from backend.agent.friday_agent import FridayAgent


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
