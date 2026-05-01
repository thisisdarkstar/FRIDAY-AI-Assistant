from __future__ import annotations

from backend.agent.friday_agent import FridayAgent
from backend.core.session_memory import get_session_memory
from backend.tools.registry import Tool


def test_dispatcher_keeps_full_search_query_and_results(monkeypatch) -> None:
    agent = FridayAgent()
    mem = get_session_memory()
    mem.clear_search()

    search_tool = agent.dispatcher.registry.get("search")
    assert search_tool is not None

    monkeypatch.setattr(
        search_tool,
        "function",
        lambda query, **kwargs: {
            "success": True,
            "query": query,
            "results": [{"title": "Python decorators", "url": "https://example.com/decorators"}],
            "message": "Found 1 result",
        },
    )

    agent.dispatcher.dispatch("search search python decorators tutorial")

    assert mem.last_search_query == "python decorators tutorial"
    assert mem.last_search_results[0]["url"] == "https://example.com/decorators"


def test_dispatcher_keeps_download_candidates_for_followups(monkeypatch) -> None:
    agent = FridayAgent()
    mem = get_session_memory()
    mem.last_download_candidates = []
    mem.last_download_query = None

    download_tool = agent.dispatcher.registry.get("download_from_query")
    assert download_tool is not None

    monkeypatch.setattr(
        download_tool,
        "function",
        lambda query, **kwargs: {
            "success": True,
            "query": query,
            "candidates": [
                {
                    "index": 1,
                    "title": "Python cheatsheet PDF",
                    "url": "https://example.com/python-cheatsheet.pdf",
                    "file_ext": "pdf",
                }
            ],
            "message": "Found 1 candidate",
        },
    )

    agent.dispatcher.dispatch("download download_from_query python cheatsheet pdf")

    assert mem.last_download_query == "python cheatsheet pdf"
    assert mem.last_download_candidates[0]["file_ext"] == "pdf"


def test_tool_execute_supports_varargs_payload() -> None:
    seen: list[tuple[str, ...]] = []

    def fake_hotkey(*keys):
        seen.append(tuple(keys))
        return {"success": True, "keys": list(keys)}

    tool = Tool(
        name="press_hotkey",
        description="Press hotkey",
        function=fake_hotkey,
        parameters={"keys": {"type": "array", "required": True}},
        category="automation",
    )

    result = tool.execute(keys=["ctrl", "shift", "esc"])

    assert result.success is True
    assert seen == [("ctrl", "shift", "esc")]


def test_registry_exposes_tool_schemas() -> None:
    agent = FridayAgent()

    schemas = agent.dispatcher.registry.schemas()

    assert schemas
    for schema in schemas:
        assert {"name", "description", "category", "parameters", "requires_confirmation", "retryable"} <= set(schema)
        assert isinstance(schema["parameters"], dict)

    categories = set(agent.dispatcher.registry.list_categories())
    schema_categories = {schema["category"] for schema in schemas}
    assert schema_categories <= categories
