"""LLM brain and legacy action execution workflow helpers."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Optional

from backend.agent.constants import (
    CAPABILITY_MODES,
    CAPABILITY_QUERY_RE,
    CONVERSATIONAL_MODES,
    NON_EXECUTABLE_PREFIXES,
    SAFE_BRAIN_ACTION_PREFIXES,
    SLEEP_PHRASES,
)
from backend.utils.intent_router import route_simple_intents

logger = logging.getLogger(__name__)


def dispatch_or_legacy(agent: Any, action: str, confirmed: bool = False) -> Optional[str]:
    """Prefer ToolDispatcher, with small legacy fallbacks for agent-only actions."""
    action = (action or "").strip()
    if not action:
        return None

    if action == "FRIDAY_SLEEP":
        return "FRIDAY_SLEEP"

    if action == "READ_FULL_RESPONSE":
        from backend.agent import friday_agent as friday_agent_module

        last_response = getattr(friday_agent_module, "_last_meaningful_response", "")
        if last_response:
            logger.info("[READ_FULL] Speaking full response (%d chars)", len(last_response))
            from backend.core.tts import speak

            speak(last_response, summarize=False)
            return "Reading the full response."
        return "There is no previous response to read."

    if action.startswith("system_info "):
        metric = action.replace("system_info", "", 1).strip() or "summary"
        return agent._format_system_info(metric)

    if action.startswith("realtime "):
        return agent._handle_realtime(action.replace("realtime", "", 1).strip())

    if action.startswith("weather"):
        city = action[len("weather"):].strip()
        return agent._handle_weather(city)

    if action.startswith("memory "):
        return agent._handle_memory_recall(action[len("memory "):].strip())

    if action.startswith("reminder "):
        return agent._handle_reminder(action[len("reminder "):].strip(), confirmed=confirmed)

    if action.startswith("bing search "):
        return agent._handle_search_request(
            action[len("bing search "):].strip(),
            provider="bing",
            kind="web",
        )

    if action.startswith("google search "):
        return agent._handle_search_request(
            action[len("google search "):].strip(),
            provider="auto",
            kind="web",
        )

    if action.startswith("youtube search "):
        return agent._handle_youtube(action[len("youtube search "):].strip())

    if action in {"system get_date", "system get_day"}:
        return agent._handle_system(action.replace("system", "", 1).strip(), confirmed=confirmed)

    if action.startswith("files "):
        file_action = action[len("files "):].strip()
        file_action_lower = file_action.lower()
        if (
            file_action_lower == "list"
            or file_action_lower.startswith(("list ", "create folder", "make folder", "new folder"))
        ):
            return agent._handle_files(file_action)

    if action == "search more_results":
        return agent._show_more_results()

    if action.startswith("code "):
        return agent._handle_code(action[len("code "):].strip())

    try:
        if confirmed:
            result = agent.dispatcher.dispatch(action, confirmed=True)
        else:
            result = agent.dispatcher.dispatch(action)
    except Exception as exc:
        logger.warning("[FridayAgent] Dispatcher failed for %s: %s", action, exc)
        result = None

    if result:
        agent._sync_agent_state_from_memory()
        if result.startswith("CONFIRMATION_REQUIRED:"):
            return agent._handle_confirmation_required(result, action)
        if result == "Success.":
            if action.startswith("search ") and agent._last_search_results:
                for_speech = getattr(agent, "_last_source", "text") == "voice"
                return agent._summarize_search_results(for_speech=for_speech)
            if action.startswith("download download_from_query ") and agent._last_download_candidates:
                for_speech = getattr(agent, "_last_source", "text") == "voice"
                return agent._summarize_download_candidates(
                    agent._last_download_candidates,
                    for_speech=for_speech,
                )
            if action.startswith("download download_from_cache ") and agent._last_downloaded_path:
                return f"Downloaded to: {agent._last_downloaded_path}"
        return agent._polish_action_response(result)

    if action.startswith("download "):
        return agent._handle_download(action[len("download "):].strip())

    if action.startswith("system "):
        legacy_result = agent._handle_system(action.replace("system", "", 1).strip(), confirmed=confirmed)
        if isinstance(legacy_result, str) and legacy_result.startswith("CONFIRMATION_REQUIRED:"):
            return agent._handle_confirmation_required(legacy_result, action)
        return legacy_result

    if action.startswith("clipboard "):
        return agent._handle_clipboard(action[len("clipboard "):].strip())

    if action.startswith("automation "):
        legacy_result = agent._handle_automation(action[len("automation "):].strip(), confirmed=confirmed)
        if isinstance(legacy_result, str) and legacy_result.startswith("CONFIRMATION_REQUIRED:"):
            return agent._handle_confirmation_required(legacy_result, action)
        return legacy_result

    if action.startswith("content "):
        return agent._handle_content(action[len("content "):].strip())

    if action.startswith("screenshot "):
        return agent._handle_screenshot(action, confirmed=confirmed)

    return agent._execute_action(action, confirmed=confirmed)


def handle_brain_actions(agent: Any, action_lines: list[str]) -> str:
    """Execute safe canonical brain actions and join their responses."""
    responses: list[str] = []
    for action in action_lines:
        result = agent._execute_canonical_brain_action(action)
        if result:
            if result.startswith("CONFIRMATION_REQUIRED:"):
                result = agent._handle_confirmation_required(result, action)
            responses.append(result)
    return agent._join_action_responses(responses)


def execute_canonical_brain_action(agent: Any, action: str) -> Optional[str]:
    """Execute one canonical action emitted by brain classification."""
    if action.startswith("google search "):
        action = f"search search {action[len('google search '):].strip()}"

    if action.startswith("bing search "):
        action = f"search bing_search {action[len('bing search '):].strip()}"

    if action.startswith("youtube search "):
        action = f"search youtube_search {action[len('youtube search '):].strip()}"

    if action.startswith("code "):
        return agent._handle_code(action[len("code "):].strip())

    if action.startswith("weather"):
        city = action[len("weather"):].strip()
        return agent._handle_weather(city)

    return agent._dispatch_or_legacy(action)


def action_matches_query(action: str, query: str) -> bool:
    """Return whether a proposed action is compatible with the user query."""
    try:
        from backend.core.model import action_matches_prompt

        return action_matches_prompt(action, query)
    except Exception as exc:
        logger.debug("[FridayAgent] Action safety check failed for %s: %s", action, exc)
        return True


def dispatch_brain_detail(agent: Any, user_input: str, detail: Any, source: str = "text") -> tuple:
    """Route a ClassificationDetail to the correct handler."""
    mode = detail.mode
    plans = list(getattr(detail, "action_plans", ()))
    actions = [plan.canonical_action for plan in plans] or list(detail.actions)

    if mode in CONVERSATIONAL_MODES:
        return agent._handle_chat(user_input), mode

    if mode in CAPABILITY_MODES:
        return agent._get_capabilities_response(), mode

    if detail.confidence == "low" and detail.mode == "semantic":
        return agent._handle_chat(user_input), "chat_low_confidence"

    actionable = [
        action
        for action in actions
        if not any(action.startswith(prefix) for prefix in NON_EXECUTABLE_PREFIXES)
        and action != "general"
    ]
    actionable = [
        action
        for action in actionable
        if agent._action_matches_query(action, user_input)
    ]

    if actionable and all(
        action == "FRIDAY_SLEEP" or action.startswith(SAFE_BRAIN_ACTION_PREFIXES)
        for action in actionable
    ):
        return agent._handle_brain_actions(actionable), ", ".join(actionable)

    if not actionable:
        return agent._handle_chat(user_input), "chat"

    return agent._handle_with_llm(user_input, source=source), "llm_brain"


# Pairs of actions that directly cancel each other out - if both are present,
# the result is a no-op and the user likely said something ambiguous.
_CONTRADICTORY_ACTION_PAIRS: tuple[tuple[str, str], ...] = (
    ("browser_back", "browser_forward"),
    ("window browser_back", "window browser_forward"),
    ("press_key ctrl+z", "press_key ctrl+y"),
    ("mute_audio", "unmute_audio"),
    ("minimize_window", "maximize_window"),
)


def _drop_contradictory_actions(actions: list[str]) -> list[str]:
    """Remove both members of any contradictory pair that appears together."""
    action_lowers = [a.lower() for a in actions]
    blocked: set[int] = set()
    for a_key, b_key in _CONTRADICTORY_ACTION_PAIRS:
        a_idx = next((i for i, al in enumerate(action_lowers) if a_key in al), -1)
        b_idx = next((i for i, al in enumerate(action_lowers) if b_key in al), -1)
        if a_idx >= 0 and b_idx >= 0:
            blocked.add(a_idx)
            blocked.add(b_idx)
            logger.warning(
                "[validate_llm_actions] Dropping contradictory pair: %r and %r",
                actions[a_idx],
                actions[b_idx],
            )
    return [a for i, a in enumerate(actions) if i not in blocked]


def validate_llm_actions(agent: Any, action_lines: list[str], query: str) -> list[str]:
    """Filter LLM-suggested actions that do not match the query intent."""
    if not action_lines:
        return action_lines
    query_lower = query.lower()
    validated = []
    for action in action_lines:
        action_lower = action.lower()
        if not agent._action_matches_query(action, query):
            continue
        if "screenshot" in action_lower or "take_screenshot" in action_lower:
            if "screenshot" not in query_lower:
                continue
        if "friday_sleep" in action_lower:
            if not any(phrase in query_lower for phrase in SLEEP_PHRASES):
                continue
        if "open_app" in action_lower or action_lower.startswith("open "):
            if CAPABILITY_QUERY_RE.search(query_lower):
                continue
        validated.append(action)
    return _drop_contradictory_actions(validated)


def handle_with_llm(agent: Any, query: str, source: str = "text") -> str:
    """Use the LLM brain to process a query with tool context."""
    from backend.core.llm import chat_completion
    from backend.core.user_profile import get_profile
    from backend.utils.prompts import FRIDAY_PERSONA

    now = datetime.now()
    current_date = now.strftime("%A, %B %d, %Y")
    current_time = now.strftime("%I:%M %p")

    profile_snippet = get_profile().context_snippet()
    persona = FRIDAY_PERSONA
    if profile_snippet:
        persona = persona.rstrip() + f"\n\n{profile_snippet}"

    tool_context = f"""
Current Date/Time: {current_date} at {current_time}

You are a smart computer assistant. Understand user intent and output the right action line(s).
For actions, respond with one or more lines in the format: action: <canonical_action>
For questions, greetings, or conversational replies, respond normally without any "action:" line.

IMPORTANT: Only emit action lines when the user EXPLICITLY requests an action. Never emit actions for hypotheticals, questions, or statements.

Available actions:
# Apps & URLs
- open_app NAME - "open chrome", "launch spotify"
- close_app NAME - "close notepad"
- open_url URL - "open github.com", "go to youtube.com"

# System / hardware
- system mute_audio - mute sound
- system unmute_audio - unmute sound
- system increase_volume - "louder", "volume up"
- system decrease_volume - "quieter", "volume down"
- system adjust_volume LEVEL - "set volume to 60"
- system increase_brightness - "brighter"
- system decrease_brightness - "darker"
- system adjust_brightness LEVEL - "set brightness to 80"
- system shutdown_pc - "shut down"
- system restart_pc - "restart"
- system lock_pc - "lock the screen"
- system sleep_pc - "put to sleep"
- system system_info battery|cpu|memory|disk|summary - "check system", "how's my battery"

# Screen & vision
- screenshot take_screenshot - "take a screenshot"
- screenshot take_and_open_screenshot - "screenshot and open it"
- screenshot open_latest_screenshot - "open the screenshot"
- screenshot describe_screen - "what's on my screen", "describe the screen"
- screenshot list_screenshots - "list screenshots"
- screenshot delete_screenshot - "delete the screenshot"
- screenshot delete_all_screenshots - "delete all screenshots"
- find_element_with_vision TARGET - "where is the submit button", "find the search box"

# Search
- realtime search QUERY - "search for X", "look up X"
- google search QUERY - "google X"
- bing search QUERY - "bing search X"
- youtube search QUERY - "youtube X", "find videos about X"
- realtime image search QUERY - "image search X", "find pictures of X"
- realtime file search QUERY - "find a PDF about X"

# Window & tab management
- window close_browser_tab - "close this tab"
- window open_new_browser_tab - "new tab"
- window reload_tab - "reload the page"
- window browser_back - "go back"
- window browser_forward - "go forward"
- window switch_browser_tab next|previous - "next tab", "previous tab"
- window browser_zoom in|out|reset - "zoom in", "zoom out"
- window minimize_window - "minimize"
- window maximize_window - "maximize"
- window activate_app_by_name NAME - "switch to chrome"

# Browser DOM (needs Chrome with remote debugging)
- browser_navigate URL - "navigate to X"
- browser_get_page_info - "what page am I on"
- browser_get_page_text - "read the page"
- browser_click_selector ELEMENT - "click the login button"
- browser_fill_field LABEL field=VALUE - "fill in email with hello@x.com"

# Clipboard
- clipboard read - "what's on my clipboard", "read clipboard"
- clipboard write TEXT - "copy X to clipboard"
- clipboard history - "clipboard history"

# Files
- files list downloads|documents|desktop|pictures - "list my downloads"
- files create folder NAME - "create folder my project"

# Reminders & timers
- reminder set PHRASE - "remind me to call John in 30 minutes", "set a reminder for 9pm"
- reminder list - "show my reminders"
- reminder cancel ID_OR_KEYWORD - "cancel the meeting reminder"

# Automation (keyboard / mouse)
- automation hotkey COMBO - "press ctrl+c", "alt+tab", "press escape"
- automation type_text TEXT - "type hello world"
- automation type_generate PROMPT - "type an email to my boss about the meeting"
- automation mouse_click - "click", "left click"
- automation mouse_double_click - "double click"
- automation mouse_right_click - "right click"
- automation mouse_scroll down|up N - "scroll down", "scroll up 3"
- automation find_click TARGET - "click on OK", "click the submit button"

# Code
- code paste PROMPT - "write python to sort a list and paste it here"
- code PROMPT - "write a bash script to backup files" (shows in FRIDAY, asks where to put it)

# Content writing
- content PROMPT - "write me an email to John", "compose a birthday message"

# Downloads
- download download_from_query QUERY - "download python 3.12"
- download download_from_cache N - "download result 2"

# Memory
- memory recent - "what did we talk about"
- memory search TOPIC - "do you remember when I asked about X"

# Weather
- weather [CITY] - "what's the weather", "weather in London"

# Sleep
- FRIDAY_SLEEP - "go to sleep", "sleep friday", "goodnight"

Rules:
- "screenshot" exact word → screenshot take_screenshot
- "system info" / "check stats" → system system_info summary
- "what time" / "current time" → respond conversationally with the time ({current_time})
- "what can you do" → list capabilities conversationally
- Never take a screenshot unless the user explicitly says "screenshot"
- Never open apps when user asks about capabilities
- If uncertain, respond conversationally without an action line
"""

    # Include recent conversation context so the LLM can resolve pronouns
    # ("search for that", "remind me about this") against prior exchanges.
    try:
        from backend.core.session_memory import get_session_memory as _get_mem
        _ctx = [m for m in _get_mem().context_messages[1:] if m.get("role") in {"user", "assistant"}]
        recent_exchanges = _ctx[-6:]
    except Exception:
        recent_exchanges = []

    messages = [
        {"role": "system", "content": persona + "\n\n" + tool_context},
        *recent_exchanges,
        {"role": "user", "content": query},
    ]

    if getattr(agent, "_client_llm_enabled", lambda: False)():
        return agent._prepare_client_llm_response(query, source=source)

    try:
        response = chat_completion(messages, temperature=0.1)
        if not response:
            return agent._handle_chat(query)

        response = response.strip()

        action_lines = []
        for line in response.split("\n"):
            line = line.strip()
            if line.lower().startswith("action:"):
                action_lines.append(line[7:].strip())

        if action_lines:
            action_lines = agent._validate_llm_actions(action_lines, query)

        if not action_lines:
            fallback_routes = route_simple_intents(query, source=source)
            if fallback_routes:
                return agent._handle_deterministic_routes(fallback_routes)
            return response

        responses = []
        for action_line in action_lines:
            action_result = agent._dispatch_or_legacy(action_line)
            if action_result:
                if action_result.startswith("CONFIRMATION_REQUIRED:"):
                    action_result = agent._handle_confirmation_required(action_result, action_line)
                responses.append(action_result)

        if responses:
            return agent._join_action_responses(responses)
        return "Done."

    except (ConnectionError, TimeoutError, OSError) as conn_err:
        logger.warning("[LLM] Connection failed: %s", conn_err)
        # Offline fallback: try keyword routing before giving up
        try:
            fallback_routes = route_simple_intents(query, source=source)
            if fallback_routes:
                return agent._handle_deterministic_routes(fallback_routes)
        except Exception:
            pass
        return (
            "I'm having trouble reaching my language model right now, Boss. "
            "Direct commands still work - try 'open chrome', 'take a screenshot', "
            "'what’s the time', or 'set a reminder'. "
            "Say 'what can I say' for a full list."
        )

    except Exception as exc:
        err_str = str(exc).lower()
        # Detect model/API quota or auth errors and give actionable guidance
        if any(k in err_str for k in ("quota", "rate limit", "429", "insufficient_quota")):
            logger.warning("[LLM] Quota/rate-limit error: %s", exc)
            return (
                "My language model quota is exhausted right now, Boss. "
                "Direct commands (apps, screenshots, reminders, time) still work."
            )
        if any(k in err_str for k in ("401", "403", "unauthorized", "invalid api key", "api_key")):
            logger.warning("[LLM] Auth error: %s", exc)
            return (
                "I can't reach my language model - the API key may be invalid or missing. "
                "Check the configuration and restart me, Boss."
            )
        logger.exception("[LLM] Unexpected handle error")

    return agent._handle_chat(query)


def execute_action(agent: Any, action_line: str, confirmed: bool = False) -> Optional[str]:
    """Quarantined legacy fallback for action strings not yet in dispatcher."""
    action_line = (action_line or "").strip()
    if not action_line:
        return None

    logger.warning("[FridayAgent] Legacy executor fallback used for action=%r", action_line)
    action_lower = action_line.lower()

    if action_line.startswith("screenshot "):
        action_line = action_line.replace("screenshot", "", 1).strip()
        action_lower = action_line.lower()

    sleep_phrases = [
        "go to sleep",
        "friday go to sleep",
        "friday sleep",
        "you go to sleep",
        "go back to sleep",
        "sleep friday",
        "goodnight",
        "friday goodnight",
    ]
    if any(phrase in action_lower for phrase in sleep_phrases):
        return "FRIDAY_SLEEP"

    if action_line.startswith("realtime "):
        return agent._handle_realtime(action_line[len("realtime "):].strip())

    app_result = agent._dispatch_legacy_app_action(action_line, confirmed=confirmed)
    if app_result is not None:
        return app_result

    window_result = agent._dispatch_legacy_window_action(action_line, confirmed=confirmed)
    if window_result is not None:
        return window_result

    system_result = agent._dispatch_legacy_system_action(action_line, confirmed=confirmed)
    if system_result is not None:
        return system_result

    if action_line.startswith("download "):
        return agent._handle_download(action_line[len("download "):].strip())

    if action_line.startswith("bing search "):
        return agent._handle_search_request(
            action_line[len("bing search "):].strip(),
            provider="bing",
            kind="web",
        )

    if action_line.startswith("google search "):
        return agent._handle_search_request(
            action_line[len("google search "):].strip(),
            provider="auto",
            kind="web",
        )

    if action_line.startswith("youtube search "):
        return agent._handle_youtube(action_line[len("youtube search "):].strip())

    if action_line.startswith("search result "):
        result_num = action_line.replace("search result ", "").strip()
        return agent._open_search_result(result_num)

    if action_line in {"search more results", "more results"}:
        return agent._show_more_results()

    if action_line.startswith("download result "):
        result_num = action_line.replace("download result ", "").strip()
        return agent._download_search_result(result_num)

    if action_line.startswith("web_search ") or action_line.startswith("search "):
        query = action_line.replace("web_search", "", 1).replace("search", "", 1).strip()
        return agent._handle_search_request(query, provider="auto", kind="web")

    screenshot_result = agent._dispatch_legacy_screenshot_action(action_line, confirmed=confirmed)
    if screenshot_result is not None:
        return screenshot_result

    if action_line in {"open that", "open the file", "open downloaded", "open last download"}:
        return agent._open_last_downloaded_file()

    if action_line.startswith("system_info") or "system info" in action_lower:
        metric = action_line.replace("system_info", "", 1).strip() or "summary"
        return agent._format_system_info(metric)

    return None
