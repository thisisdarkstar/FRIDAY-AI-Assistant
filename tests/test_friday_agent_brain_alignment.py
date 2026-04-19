"""Regression tests for production FridayAgent brain alignment."""

from __future__ import annotations

from backend.agent.friday_agent import FridayAgent


def test_friday_agent_executes_polite_system_command(monkeypatch) -> None:
    agent = FridayAgent()

    monkeypatch.setattr(agent, "_handle_system", lambda action: f"system:{action}")

    response, intent = agent.process("could you increase the volume", return_intent=True)

    assert response == "system:increase volume"
    assert intent == "system increase volume"


def test_friday_agent_respects_general_brain_output(monkeypatch) -> None:
    agent = FridayAgent()

    monkeypatch.setattr(agent, "_handle_chat", lambda query: f"chat:{query}")
    monkeypatch.setattr(
        agent,
        "_handle_with_llm",
        lambda query: (_ for _ in ()).throw(AssertionError("_handle_with_llm should not run")),
    )

    response, intent = agent.process("can you tell me how to open chrome", return_intent=True)

    assert response == "chat:can you tell me how to open chrome"
    assert intent == "conversational_reference"


def test_friday_agent_routes_bing_search(monkeypatch) -> None:
    agent = FridayAgent()

    monkeypatch.setattr(
        agent,
        "_handle_search_request",
        lambda query, provider="auto", kind="web": f"search:{provider}:{kind}:{query}",
    )

    response, intent = agent.process("search in bing python tutorial", return_intent=True)

    assert response == "search:bing:web:python tutorial"
    assert intent == "bing search python tutorial"


def test_friday_agent_routes_download_query(monkeypatch) -> None:
    agent = FridayAgent()

    monkeypatch.setattr(agent, "_handle_download", lambda action: f"download:{action}")

    response, intent = agent.process("download python cheatsheet pdf", return_intent=True)

    assert response == "download:query python cheatsheet pdf"
    assert intent == "download query python cheatsheet pdf"


def test_friday_agent_download_result_uses_saved_candidates(monkeypatch) -> None:
    agent = FridayAgent()
    agent._last_download_candidates = [
        {"index": 1, "title": "One", "url": "https://example.com/one.pdf", "file_ext": "pdf"},
        {"index": 2, "title": "Two", "url": "https://example.com/two.pdf", "file_ext": "pdf"},
    ]

    monkeypatch.setattr(
        "backend.tools.downloader.download_candidate",
        lambda candidate: {
            "success": True,
            "filename": "two.pdf",
            "path": "C:/Downloads/two.pdf",
            "candidate": candidate,
        },
    )

    response = agent._handle_download("result 2")

    assert response == "Downloaded two.pdf to C:/Downloads/two.pdf."


def test_friday_agent_download_result_requires_saved_candidates() -> None:
    agent = FridayAgent()

    response = agent._handle_download("result 2")

    assert response == "I don't have any saved download candidates yet."
