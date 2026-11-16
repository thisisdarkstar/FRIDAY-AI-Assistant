"""
Tests for contextual anaphora, pronoun reference, and history resolution.
Verifies 'close it', 'open 2nd result', 'view screenshot', and multi-segment pronouns.
"""

import pytest
from backend.utils.intent_router import (
    route_simple_intents,
    extract_recent_opened_app,
    classify_history_reference,
)
from backend.agent.planner import TaskPlanner
from backend.agent.state import WorldState


def test_extract_recent_opened_app():
    # User turn history
    history = [
        {"content": "what is the weather today"},
        {"content": "open notepad"},
    ]
    app = extract_recent_opened_app(history)
    assert app == "notepad"

    # Assistant confirmation history
    history_assistant = [
        {"content": "whatsapp is now open"},
    ]
    assert extract_recent_opened_app(history_assistant) == "whatsapp"

    # Action execution history
    history_actions = [
        {"content": "open_app spotify"},
    ]
    assert extract_recent_opened_app(history_actions) == "spotify"


def test_close_it_with_history():
    history = [{"content": "open notepad"}]
    routes = route_simple_intents("close it", history=history)
    assert len(routes) == 1
    assert routes[0].canonical_action == "close_app notepad"
    assert routes[0].category == "apps"
    assert routes[0].target == "notepad"


def test_close_it_without_history():
    # When no history is available, "close it" safely routes to closing active window
    routes = route_simple_intents("close it", history=[])
    assert len(routes) == 1
    assert routes[0].canonical_action == "window close_window"
    assert routes[0].category == "window"


def test_multi_segment_anaphora():
    # In a compound sentence: "open notepad and close it"
    routes = route_simple_intents("open notepad and close it")
    assert len(routes) == 2
    assert routes[0].canonical_action == "open_app notepad"
    assert routes[1].canonical_action == "close_app notepad"


def test_window_pronoun_resolution():
    routes_max = route_simple_intents("maximize it")
    assert len(routes_max) == 1
    assert routes_max[0].canonical_action == "window maximize_window"

    routes_min = route_simple_intents("minimize it")
    assert len(routes_min) == 1
    assert routes_min[0].canonical_action == "window minimize_window"


def test_screenshot_pronoun_reference():
    history = [{"content": "take a screenshot of this page"}]
    routes = route_simple_intents("open it", history=history)
    assert len(routes) == 1
    assert routes[0].canonical_action == "screenshot open_latest_screenshot"
    assert routes[0].category == "screenshot"


def test_search_ordinal_reference():
    history = [{"content": "search python tutorials on google"}]
    routes = route_simple_intents("open the second result", history=history)
    assert len(routes) == 1
    assert routes[0].canonical_action == "search open_search_result 2"
    assert routes[0].category == "search"
    assert routes[0].target == "2"


@pytest.mark.asyncio
async def test_planner_history_anaphora_plan():
    planner = TaskPlanner()
    world = WorldState()

    history = [{"content": "open whatsapp"}]
    plan = await planner.create_plan("close it", world, history=history)
    assert plan is not None
    assert len(plan.steps) == 1
    assert plan.steps[0].action_name == "close_app"
    assert plan.steps[0].arguments["app_name"] == "whatsapp"
