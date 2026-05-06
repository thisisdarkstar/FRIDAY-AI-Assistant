from backend.core.action_plan import action_plan_from_canonical
from backend.core.model import ClassificationDetail, _parse_llm_actions, _structured_fewshot_messages
from backend.utils.prompts import preamble
from backend.utils.intent_router import route_simple_intents


def test_action_plan_parses_grouped_system_action() -> None:
    plan = action_plan_from_canonical(
        "system adjust_volume 50",
        confidence="high",
        source="unit",
        reason="volume",
    )

    assert plan.intent == "system"
    assert plan.tool == "adjust_volume"
    assert plan.args == ("50",)
    assert plan.confidence == "high"
    assert plan.source == "unit"
    assert plan.reason == "volume"
    assert not plan.requires_confirmation


def test_action_plan_marks_destructive_actions_for_confirmation() -> None:
    assert action_plan_from_canonical("system shutdown_pc").requires_confirmation
    assert action_plan_from_canonical("screenshot delete_all_screenshots").requires_confirmation
    assert action_plan_from_canonical("screenshot delete_screenshot_index 2").requires_confirmation
    assert action_plan_from_canonical("automation press_key delete").requires_confirmation
    assert not action_plan_from_canonical("automation press_hotkey ctrl+c").requires_confirmation


def test_classification_detail_exposes_action_plans() -> None:
    detail = ClassificationDetail(
        prompt="delete all screenshots",
        normalized_prompt="delete all screenshots",
        mode="direct_command",
        actions=("screenshot delete_all_screenshots",),
        source="deterministic_route",
        confidence="high",
        reason="guarded_direct_match",
    )

    assert len(detail.action_plans) == 1
    plan = detail.action_plans[0]
    assert plan.intent == "screenshot"
    assert plan.tool == "delete_all_screenshots"
    assert plan.requires_confirmation
    assert plan.source == "deterministic_route"


def test_deterministic_route_exposes_action_plan() -> None:
    route = route_simple_intents("press delete", source="voice")[0]

    assert route.canonical_action == "automation press_key delete"
    assert route.action_plan.intent == "automation"
    assert route.action_plan.tool == "press_key"
    assert route.action_plan.args == ("delete",)
    assert route.action_plan.requires_confirmation


def test_llm_action_parser_accepts_structured_json_actions() -> None:
    parsed = _parse_llm_actions(
        '{"actions":[{"action":"open_app chrome","confidence":"high"},'
        '{"action":"screenshot delete_all_screenshots","confidence":"high"}]}'
    )

    assert parsed == ["open_app chrome", "screenshot delete_all_screenshots"]


def test_llm_action_parser_accepts_intent_tool_args_objects() -> None:
    parsed = _parse_llm_actions(
        '{"actions":[{"intent":"system","tool":"adjust_volume","args":{"level":50}},'
        '{"intent":"automation","tool":"press_hotkey","args":{"keys":["ctrl","c"]}}]}'
    )

    assert parsed == ["system adjust_volume 50", "automation press_hotkey ctrl+c"]


def test_llm_action_parser_keeps_legacy_raw_action_output() -> None:
    parsed = _parse_llm_actions("open_app chrome, close_app edge")

    assert parsed == ["open_app chrome", "close_app edge"]


def test_llm_classifier_prompt_and_fewshots_are_structured_json() -> None:
    messages = _structured_fewshot_messages()
    assistant_messages = [item["content"] for item in messages if item["role"] == "assistant"]

    assert "Return ONLY compact JSON" in preamble
    assert assistant_messages
    assert all(content.startswith('{"actions":[') for content in assistant_messages)
