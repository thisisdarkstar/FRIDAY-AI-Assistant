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
    assert intent == "general"
