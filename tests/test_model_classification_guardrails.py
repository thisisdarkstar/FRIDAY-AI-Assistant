"""Regression tests for the hardened production intent classifier."""

from __future__ import annotations

import pytest

from backend.core.model import classify_query, classify_query_detailed


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("could you switch to chrome", ["window activate_app_by_name chrome"]),
        ("hey friday, can you take a screenshot please", ["screenshot take_screenshot"]),
        ("could you increase the brightness", ["system increase brightness"]),
        ("could you increase the volume", ["system increase volume"]),
        ("can you lower the brightness", ["system decrease brightness"]),
        ("would you turn up the volume", ["system increase volume"]),
        ("search for python tutorial", ["realtime search python tutorial"]),
        ("search in bing python tutorial", ["bing search python tutorial"]),
        ("google search python tutorial", ["google search python tutorial"]),
        ("youtube search funny cats", ["youtube search funny cats"]),
        ("image search cat images", ["realtime image search cat images"]),
        ("file search python cheatsheet pdf", ["realtime file search python cheatsheet pdf"]),
        ("find cat images", ["realtime image search cat"]),
        ("find a python cheatsheet pdf", ["realtime file search a python cheatsheet pdf"]),
        ("download python cheatsheet pdf", ["download query python cheatsheet pdf"]),
        ("download result 2", ["download result 2"]),
        ("open result 1", ["search result 1"]),
        ("open result 3", ["search result 3"]),
        ("more results", ["search more results"]),
        ("what is the current time", ["realtime what is the current time"]),
        ("open whatsapp, telegram and facebook", ["open_app whatsapp", "open_app telegram", "open_app facebook"]),
        ("open chrome and close edge", ["open_app chrome", "close_app edge"]),
    ],
)
def test_classify_query_keeps_direct_queries_actionable(query: str, expected: list[str]) -> None:
    assert classify_query(query) == expected


@pytest.mark.parametrize(
    ("query", "expected_prefix"),
    [
        ("can you tell me how to open chrome", "general can you tell me how to open chrome"),
        ("if I say close edge, what will you do", "general if i say close edge, what will you do"),
        ("I was thinking about taking a screenshot later", "general i was thinking about taking a screenshot later"),
        ("explain how time zones work", "general explain how time zones work"),
    ],
)
def test_classify_query_blocks_conversational_false_positives(query: str, expected_prefix: str) -> None:
    result = classify_query(query)
    assert len(result) == 1
    assert result[0].startswith(expected_prefix)


@pytest.mark.parametrize(
    ("query", "mode", "source", "matched_guard"),
    [
        ("can you tell me how to open chrome", "conversational_reference", "guardrail", "tell_me_how"),
        ("if I say close edge, what will you do", "conversational_reference", "guardrail", "if_i_say"),
        ("I was thinking about taking a screenshot later", "conversational_reference", "guardrail", "thinking_about"),
        ("explain how time zones work", "conversational_reference", "guardrail", "explain"),
    ],
)
def test_classify_query_detailed_reports_guardrail_metadata(
    query: str,
    mode: str,
    source: str,
    matched_guard: str,
) -> None:
    detail = classify_query_detailed(query)
    assert detail.mode == mode
    assert detail.source == source
    assert detail.matched_guard == matched_guard
    assert detail.actions[0].startswith("general ")


def test_classify_query_detailed_reports_multi_intent_trace() -> None:
    detail = classify_query_detailed("open chrome and close edge")
    assert detail.mode == "mixed_or_multi"
    assert detail.source == "multi_segment_guarded"
    assert list(detail.actions) == ["open_app chrome", "close_app edge"]


def test_classify_query_detailed_reports_deterministic_direct_trace() -> None:
    detail = classify_query_detailed("could you switch to chrome")
    assert detail.mode == "direct_command"
    assert detail.source == "deterministic_route"
    assert list(detail.actions) == ["window activate_app_by_name chrome"]
