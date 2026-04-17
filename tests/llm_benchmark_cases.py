"""Structured benchmark cases for the LLM brain + agent suite."""

from __future__ import annotations

from tests.llm_benchmark_support import BenchmarkCase


def action_case(
    *,
    case_id: str,
    bucket: str,
    query: str,
    expected: tuple[str, ...],
    response_shape: str = "dry_run_action",
    description: str = "",
) -> BenchmarkCase:
    return BenchmarkCase(
        case_id=case_id,
        bucket=bucket,
        query=query,
        brain_match_mode="exact",
        expected_brain=expected,
        expected_agent_actions=expected,
        response_shape=response_shape,
        description=description,
    )


def chat_case(
    *,
    case_id: str,
    bucket: str,
    query: str,
    expected_prefix: str = "general",
    response_shape: str = "conversation",
    description: str = "",
) -> BenchmarkCase:
    return BenchmarkCase(
        case_id=case_id,
        bucket=bucket,
        query=query,
        brain_match_mode="prefix",
        expected_brain=(expected_prefix,),
        expected_agent_actions=(),
        response_shape=response_shape,
        description=description,
    )


BENCHMARK_CASES: tuple[BenchmarkCase, ...] = (
    action_case(
        case_id="single_open_app",
        bucket="single_intent",
        query="open chrome",
        expected=("open_app chrome",),
    ),
    action_case(
        case_id="single_close_app",
        bucket="single_intent",
        query="close edge",
        expected=("close_app edge",),
    ),
    action_case(
        case_id="single_volume_set",
        bucket="single_intent",
        query="set volume to 50",
        expected=("system set volume to 50",),
    ),
    action_case(
        case_id="single_brightness_max",
        bucket="single_intent",
        query="maximum brightness",
        expected=("system set brightness to 100",),
    ),
    action_case(
        case_id="single_mute_audio",
        bucket="single_intent",
        query="mute audio",
        expected=("system mute",),
    ),
    action_case(
        case_id="single_screenshot",
        bucket="single_intent",
        query="take a screenshot",
        expected=("screenshot take_screenshot",),
    ),
    action_case(
        case_id="single_switch_app",
        bucket="single_intent",
        query="switch to chrome",
        expected=("window activate_app_by_name chrome",),
    ),
    action_case(
        case_id="single_close_tab",
        bucket="single_intent",
        query="close the current tab",
        expected=("window close_browser_tab",),
    ),
    action_case(
        case_id="single_time_query",
        bucket="single_intent",
        query="what is the current time",
        expected=("realtime what is the current time",),
        response_shape="time",
    ),
    action_case(
        case_id="single_system_info",
        bucket="single_intent",
        query="system info",
        expected=("system_info summary",),
    ),
    action_case(
        case_id="single_search_query",
        bucket="single_intent",
        query="search for python tutorial",
        expected=("realtime search python tutorial",),
    ),
    action_case(
        case_id="single_who_is_query",
        bucket="single_intent",
        query="who is elon musk",
        expected=("realtime who is elon musk",),
    ),
    action_case(
        case_id="multi_open_close",
        bucket="multi_intent",
        query="open chrome and close edge",
        expected=("open_app chrome", "close_app edge"),
    ),
    action_case(
        case_id="multi_screenshot_tab",
        bucket="multi_intent",
        query="take a screenshot and close this tab",
        expected=("screenshot take_screenshot", "window close_browser_tab"),
    ),
    action_case(
        case_id="multi_many_opens",
        bucket="multi_intent",
        query="open whatsapp, telegram and facebook",
        expected=("open_app whatsapp", "open_app telegram", "open_app facebook"),
    ),
    action_case(
        case_id="multi_window_combo",
        bucket="multi_intent",
        query="switch to chrome and minimize edge",
        expected=("window activate_app_by_name chrome", "window minimize_app_by_name edge"),
    ),
    action_case(
        case_id="multi_system_combo",
        bucket="multi_intent",
        query="set volume to 50 and set brightness to 30",
        expected=("system set volume to 50", "system set brightness to 30"),
    ),
    action_case(
        case_id="multi_then_connector",
        bucket="multi_intent",
        query="open chrome then close edge",
        expected=("open_app chrome", "close_app edge"),
    ),
    chat_case(
        case_id="chat_hello",
        bucket="conversation",
        query="hello friday",
    ),
    chat_case(
        case_id="chat_how_are_you",
        bucket="conversation",
        query="how are you",
    ),
    chat_case(
        case_id="chat_capabilities",
        bucket="conversation",
        query="what can you do",
        response_shape="capabilities",
    ),
    chat_case(
        case_id="chat_python_explainer",
        bucket="conversation",
        query="tell me about python decorators",
    ),
    action_case(
        case_id="polite_open_app",
        bucket="polite_noisy",
        query="hey friday please open the chrome",
        expected=("open_app chrome",),
    ),
    action_case(
        case_id="polite_quit_app",
        bucket="polite_noisy",
        query="please quit the whatsapp",
        expected=("close_app whatsapp",),
    ),
    action_case(
        case_id="polite_multi_app",
        bucket="polite_noisy",
        query="friday, open chrome and close edge please",
        expected=("open_app chrome", "close_app edge"),
    ),
    action_case(
        case_id="polite_switch_app",
        bucket="polite_noisy",
        query="could you switch to chrome",
        expected=("window activate_app_by_name chrome",),
    ),
    action_case(
        case_id="polite_screenshot",
        bucket="polite_noisy",
        query="hey friday, can you take a screenshot please",
        expected=("screenshot take_screenshot",),
    ),
    action_case(
        case_id="polite_increase_brightness",
        bucket="polite_noisy",
        query="could you increase the brightness",
        expected=("system increase brightness",),
    ),
    action_case(
        case_id="polite_increase_volume",
        bucket="polite_noisy",
        query="would you turn up the volume",
        expected=("system increase volume",),
    ),
    chat_case(
        case_id="ambiguous_how_to_open",
        bucket="ambiguous",
        query="can you tell me how to open chrome",
    ),
    chat_case(
        case_id="ambiguous_if_i_say",
        bucket="ambiguous",
        query="if I say close edge, what will you do",
    ),
    chat_case(
        case_id="ambiguous_future_screenshot",
        bucket="ambiguous",
        query="I was thinking about taking a screenshot later",
    ),
    chat_case(
        case_id="ambiguous_explain_tabs",
        bucket="ambiguous",
        query="explain how browser tabs work",
    ),
    chat_case(
        case_id="ambiguous_explain_timezones",
        bucket="ambiguous",
        query="explain how time zones work",
    ),
)
