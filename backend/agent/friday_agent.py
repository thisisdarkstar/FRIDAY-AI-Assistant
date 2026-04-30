"""
Unified Agent for FRIDAY AI

This module provides the main agent that orchestrates all capabilities:
- Intent classification
- Tool execution
- smolagents integration for complex tasks
- Simple chatbot for general conversation
"""

import os
import logging
import json
import re
from typing import Dict, Any, Optional, List, Union

from backend.utils.intent_router import (
    SimpleIntentRoute,
    route_simple_intents,
    FRIDAY_SLEEP_PHRASES,
    is_negated_command,
)
from backend.utils.voice_phrases import (
    CONFIRMATION_AFFIRMATIVE as _CONFIRMATION_AFFIRMATIVE,
    CONFIRMATION_NEGATIVE as _CONFIRMATION_NEGATIVE,
)

logger = logging.getLogger(__name__)

# Module-level store so both the voice agent and text agent share state.
# Updated by process() for every meaningful response; used by READ_FULL_RESPONSE.
_last_meaningful_response: str = ""

# Responses that should never be stored as "last meaningful response"
# or recorded as an interaction (used in both process() and _remember_interaction()).
_META_RESPONSES = frozenset({
    "Reading the full response.",
    "There is no previous response to read.",
    "FRIDAY_SLEEP",
})

SAFE_BRAIN_ACTION_PREFIXES = (
    "open_app ",
    "close_app ",
    "system ",
    "system_info ",
    "realtime ",
    "google search ",
    "bing search ",
    "youtube search ",
    "download ",
    "window ",
    "screenshot ",
    "code ",
    "clipboard ",
    "automation ",
    "files ",
    "FRIDAY_SLEEP",
)

# Action prefixes that are conversational — never passed to tool handlers
NON_EXECUTABLE_PREFIXES = (
    "general ",
    "chat ",
    "capability_query ",
)

# Brain modes that are purely conversational (no action to execute)
_CONVERSATIONAL_MODES = frozenset({
    "greeting",
    "conversational_query",
    "conversational_reference",
})

# Brain modes that should return the capabilities list directly
_CAPABILITY_MODES = frozenset({"capability_query"})

# Regex for detecting capability questions in LLM validation
_CAPABILITY_QUERY_RE = re.compile(
    r"\b(?:what\s+can\s+you|list\s+your|your\s+capabilities|what\s+do\s+you\s+do)\b"
)

# Single source of truth — imported from intent_router
_SLEEP_PHRASES = FRIDAY_SLEEP_PHRASES
_ORDINAL_INDEX = {
    "first": 1,
    "1st": 1,
    "second": 2,
    "2nd": 2,
    "third": 3,
    "3rd": 3,
    "fourth": 4,
    "4th": 4,
    "fifth": 5,
    "5th": 5,
}

_CONFIRMATION_TOOL_LABELS = {
    "shutdown_pc": "shut down this computer",
    "restart_pc": "restart this computer",
    "delete_file": "delete {target}",
    "delete_screenshot": "delete the latest screenshot",
    "delete_all_screenshots": "delete all screenshots",
}


def _tool_error_suffix(result: Optional[Dict[str, Any]]) -> str:
    if not result:
        return ""
    error = result.get("error")
    return f" Error: {error}" if error else ""




class FridayAgent:
    """
    Main unified agent for FRIDAY AI.
    
    Orchestrates all capabilities:
    - Intent classification
    - Direct tool execution
    - smolagents for complex tasks
    - Simple chatbot for general conversation
    """
    
    def __init__(self, config: Optional[Dict] = None):
        # Merge provided config with LLM config
        from backend.config import get_llm_config
        from backend.agent.tool_dispatcher import ToolDispatcher
        from backend.core.session_memory import get_session_memory
        
        self.llm_config = get_llm_config()
        self._mem = get_session_memory()
        
        # Use provided config as override, but prefer LLM config values
        self.config = {
            "model_name": self.llm_config.model,
            "endpoint": self.llm_config.endpoint,
            "api_key": self.llm_config.api_key,
            "temperature": self.llm_config.temperature,
            "max_tokens": self.llm_config.max_tokens,
            "timeout": self.llm_config.timeout,
        }
        
        # Store last screenshot path for "open screenshot" command
        self.last_screenshot_path = self._mem.last_screenshot_path
        self._last_search_results: List[Dict[str, Any]] = list(self._mem.last_search_results or [])
        self._last_search_query: Optional[str] = self._mem.last_search_query
        self._last_search_cursor = self._mem.last_search_cursor
        self._last_download_candidates: List[Dict[str, Any]] = list(self._mem.last_download_candidates or [])
        self._last_download_query: Optional[str] = self._mem.last_download_query
        self._last_downloaded_path: Optional[str] = self._mem.last_downloaded_path  # Store path for "open that"
        self._last_source: str = self._mem.last_source  # Track source (text/voice) for speech optimization
        
        if config:
            self.config.update(config)
        
        self._init_components()
        self.dispatcher = ToolDispatcher(self)
        
        # Pending confirmation for voice confirmation
        self._pending_confirmation = None
    
    def _init_components(self):
        """Initialize all components lazily."""
        # Don't initialize LLM client here - lazy load
        self._llm_client = None
        self._chatbot = None
        self._agent = None  # reserved for future complex-task agent
        self._tools = {}
        
    @staticmethod
    def _normalize_confirmation_text(text: str) -> str:
        normalized = (text or "").lower().strip()
        normalized = normalized.replace("don't", "dont")
        normalized = normalized.replace("do n't", "dont")
        normalized = normalized.replace("’", "'")
        normalized = re.sub(r"^(?:hey\s+)?friday[\s,]+\s*", "", normalized)
        normalized = re.sub(r"^(?:okay|ok|please)\s+", "", normalized)
        normalized = re.sub(r"\s+(?:please|friday|boss)$", "", normalized)
        normalized = re.sub(r"[^a-z0-9\s]", " ", normalized)
        return re.sub(r"\s+", " ", normalized).strip()

    @classmethod
    def parse_confirmation_response(cls, text: str) -> Optional[bool]:
        """Return True/False for strict confirmation replies, None otherwise."""
        normalized = cls._normalize_confirmation_text(text)
        if not normalized:
            return None

        # Negative must win.  This prevents "don't do it" from matching "do it".
        if normalized in _CONFIRMATION_NEGATIVE:
            return False
        if normalized in _CONFIRMATION_AFFIRMATIVE:
            return True
        return None

    def has_pending_confirmation(self) -> bool:
        return bool(self._pending_confirmation)

    def _describe_confirmation_action(self, tool_name: str, args: str = "") -> str:
        target = (args or "").strip()
        label_template = _CONFIRMATION_TOOL_LABELS.get(tool_name, tool_name.replace("_", " "))
        if "{target}" in label_template:
            target = target or "that"
            return label_template.format(target=target)
        return label_template

    def _confirmation_prompt(self, tool_name: str, args: str = "") -> str:
        action_label = self._describe_confirmation_action(tool_name, args)
        return (
            f"I can {action_label}, but I need your confirmation first. "
            "Say yes to continue, or no to cancel."
        )

    def _confirmation_cancelled_response(self) -> str:
        return "Cancelled. I won't do that."

    def _handle_confirmation_required(self, raw_result: str, pending_action: str) -> str:
        payload = raw_result[len("CONFIRMATION_REQUIRED:"):].strip()
        tool_name, _, args = payload.partition(":")
        tool_name = tool_name.strip()
        self._pending_confirmation = pending_action
        return self._confirmation_prompt(tool_name, args)

    def _is_chat_intent(self, intent_name: str) -> bool:
        if not intent_name:
            return False
        return intent_name in _CONVERSATIONAL_MODES or intent_name in {
            "chat",
            "chat_low_confidence",
            "llm_brain",
            "negated_command",
        }

    def _remember_interaction(self, user_input: str, response: str, intent_name: str) -> None:
        if not user_input or not response or self._is_chat_intent(intent_name):
            return
        if response in _META_RESPONSES:
            return
        try:
            self._mem.commit_interaction(user_input, response)
        except Exception as exc:
            logger.debug("[FridayAgent] Could not commit interaction to memory: %s", exc)

    
    @property
    def llm_client(self):
        """Lazy load LLM client."""
        if self._llm_client is None:
            try:
                from openai import OpenAI
                client_config = self.llm_config.get_openai_client_config()
                self._llm_client = OpenAI(**client_config)
            except Exception as e:
                logger.warning("Could not initialize LLM client: %s", e, exc_info=True)
        return self._llm_client
    
    @property
    def chatbot(self):
        """Lazy load chatbot."""
        if self._chatbot is None:
            from backend.core.chatbot import FridayBot
            self._chatbot = FridayBot(self.config)
        return self._chatbot
    
    def process(self, user_input: str, source: str = "text", return_intent: bool = False, stream: bool = False):
        """
        Process user input and return a response.

        Pipeline:
          1. Deterministic regex routing — fast, no LLM, handles the majority of commands.
          2. Brain classification (model.py) — guarded deterministic + LLM semantic fallback.
             Routes by mode: greeting→chat, capability_query→capabilities list,
             conversational→chat, direct_command/multi→tool execution.
          3. LLM handler — only for genuinely ambiguous queries that slipped through.

        Args:
            user_input: Raw user input string.
            source: Input source, "text" or "voice" — affects normalization.
            return_intent: If True, returns (response, intent_name) tuple.
            stream: If True, returns a generator of speakable chunks.
        """
        if stream:
            response, intent_name = self.process(
                user_input,
                source=source,
                return_intent=True,
                stream=False,
            )
            generator = self._stream_response_chunks(response)
            if return_intent:
                return generator, intent_name
            return generator

        # Store source for speech optimization
        self._last_source = source
        self._mem.last_source = source
        
        # Check for pending confirmation (voice confirmation)
        if hasattr(self, '_pending_confirmation') and self._pending_confirmation:
            confirmation = self.parse_confirmation_response(user_input)

            if confirmation is True:
                pending_action = self._pending_confirmation
                self._pending_confirmation = None
                response = self._dispatch_or_legacy(pending_action, confirmed=True)
                if response is None:
                    response = self._execute_action(pending_action)
                self._remember_interaction(user_input, response, "confirmed")
                if return_intent:
                    return response, "confirmed"
                return response
            
            if confirmation is False:
                self._pending_confirmation = None
                response = self._confirmation_cancelled_response()
                self._remember_interaction(user_input, response, "cancelled")
                if return_intent:
                    return response, "cancelled"
                return response

            response = "I still need a clear yes or no before I do that."
            if return_intent:
                return response, "confirmation_pending"
            return response
        
        try:
            # Guard: "don't open Chrome", "never close that" — send to chat, don't execute
            if is_negated_command(user_input):
                response = self._handle_chat(user_input)
                if return_intent:
                    return response, "negated_command"
                return response

            # 1. Deterministic routing — no LLM needed for well-formed commands
            routes = route_simple_intents(user_input, source=source)
            if routes:
                response = self._handle_deterministic_routes(routes, confirmed=False)
                intent_name = ", ".join(route.canonical_action for route in routes)
            else:
                # 2. Brain classification — returns ClassificationDetail with mode + actions
                detail = self._classify_with_brain(user_input)
                if detail is not None:
                    response, intent_name = self._dispatch_brain_detail(user_input, detail, source=source)
                else:
                    # 3. Brain unavailable — fall back to LLM handler directly
                    response = self._handle_with_llm(user_input, source=source)
                    intent_name = "llm_fallback"

            # Track the last meaningful response so "read the full response"
            # works from both voice and text command paths.
            global _last_meaningful_response
            if response and response not in _META_RESPONSES:
                _last_meaningful_response = response
                logger.debug("[process] Stored last_meaningful_response (%d chars)", len(response))

            self._remember_interaction(user_input, response, intent_name)

            if return_intent:
                return response, intent_name
            return response
        except Exception as e:
            logger.exception("Error processing intent")
            err_msg = f"I encountered an error: {str(e)}"
            if return_intent:
                return err_msg, "error"
            return err_msg

    def _handle_deterministic_routes(self, routes: List[SimpleIntentRoute], confirmed: bool = False) -> str:
        responses: List[str] = []
        for route in routes:
            result = self._execute_deterministic_route(route, confirmed=confirmed)
            if result:
                # Check for confirmation required
                if result.startswith("CONFIRMATION_REQUIRED:"):
                    result = self._handle_confirmation_required(result, route.canonical_action)
                responses.append(result)
        return " | ".join(responses) if responses else "Done."

    def _stream_response_chunks(self, response: str):
        """Yield response chunks suitable for low-latency TTS."""
        if response == "FRIDAY_SLEEP":
            yield response
            return

        text = str(response or "").strip()
        if not text:
            return

        chunks = re.split(r"(?<=[.!?])\s+", text)
        for chunk in chunks:
            chunk = chunk.strip()
            if chunk:
                yield chunk

    def _sync_agent_state_from_memory(self) -> None:
        self.last_screenshot_path = self._mem.last_screenshot_path
        self._last_search_query = self._mem.last_search_query
        self._last_search_results = list(self._mem.last_search_results or [])
        self._last_search_cursor = self._mem.last_search_cursor
        self._last_download_query = self._mem.last_download_query
        self._last_download_candidates = list(self._mem.last_download_candidates or [])
        self._last_downloaded_path = self._mem.last_downloaded_path

    def _dispatch_or_legacy(self, action: str, confirmed: bool = False) -> Optional[str]:
        """Prefer ToolDispatcher, with small legacy fallbacks for agent-only actions."""
        action = (action or "").strip()
        if not action:
            return None

        if action == "FRIDAY_SLEEP":
            return "FRIDAY_SLEEP"

        if action == "READ_FULL_RESPONSE":
            global _last_meaningful_response
            if _last_meaningful_response:
                logger.info("[READ_FULL] Speaking full response (%d chars)", len(_last_meaningful_response))
                from backend.core.tts import speak
                speak(_last_meaningful_response, summarize=False)
                return "Reading the full response."
            return "There is no previous response to read."

        if action.startswith("system_info "):
            metric = action.replace("system_info", "", 1).strip() or "summary"
            return self._format_system_info(metric)

        if action.startswith("realtime "):
            return self._handle_realtime(action.replace("realtime", "", 1).strip())

        if action.startswith("weather"):
            city = action[len("weather"):].strip()
            return self._handle_weather(city)

        if action.startswith("memory "):
            return self._handle_memory_recall(action[len("memory "):].strip())

        if action.startswith("reminder "):
            return self._handle_reminder(action[len("reminder "):].strip())

        if action in {"system get_date", "system get_day"}:
            return self._handle_system(action.replace("system", "", 1).strip(), confirmed=confirmed)

        if action.startswith("files "):
            return self._handle_files(action[len("files "):].strip())

        if action == "search more_results":
            return self._show_more_results()

        try:
            if confirmed:
                result = self.dispatcher.dispatch(action, confirmed=True)
            else:
                result = self.dispatcher.dispatch(action)
        except Exception as exc:
            logger.warning("[FridayAgent] Dispatcher failed for %s: %s", action, exc)
            result = None

        if result:
            self._sync_agent_state_from_memory()
            if result.startswith("CONFIRMATION_REQUIRED:"):
                return self._handle_confirmation_required(result, action)
            if result == "Success.":
                if action.startswith("search ") and self._last_search_results:
                    for_speech = getattr(self, '_last_source', 'text') == 'voice'
                    return self._summarize_search_results(for_speech=for_speech)
                if action.startswith("download download_from_query ") and self._last_download_candidates:
                    for_speech = getattr(self, '_last_source', 'text') == 'voice'
                    return self._summarize_download_candidates(self._last_download_candidates, for_speech=for_speech)
                if action.startswith("download download_from_cache ") and self._last_downloaded_path:
                    return f"Downloaded to: {self._last_downloaded_path}"
            return result

        if action.startswith("download "):
            return self._handle_download(action[len("download "):].strip())

        if action.startswith("system "):
            legacy_result = self._handle_system(action.replace("system", "", 1).strip(), confirmed=confirmed)
            if isinstance(legacy_result, str) and legacy_result.startswith("CONFIRMATION_REQUIRED:"):
                return self._handle_confirmation_required(legacy_result, action)
            return legacy_result

        if action.startswith("clipboard "):
            return self._handle_clipboard(action[len("clipboard "):].strip())

        if action.startswith("automation "):
            return self._handle_automation(action[len("automation "):].strip())

        if action.startswith("screenshot "):
            return self._handle_screenshot(action)

        return self._execute_action(action)

    def _classify_with_brain(self, user_input: str):
        """Classify using the brain (model.py). Returns ClassificationDetail or None on failure."""
        try:
            from backend.core.model import classify_query_detailed
            return classify_query_detailed(user_input)
        except Exception as exc:
            logger.warning("Brain classification failed: %s", exc, exc_info=True)
            return None

    def _handle_brain_actions(self, action_lines: List[str]) -> str:
        responses: List[str] = []
        for action in action_lines:
            result = self._execute_canonical_brain_action(action)
            if result:
                if result.startswith("CONFIRMATION_REQUIRED:"):
                    result = self._handle_confirmation_required(result, action)
                responses.append(result)
        return " | ".join(responses) if responses else "Action executed."

    def _execute_canonical_brain_action(self, action: str) -> Optional[str]:
        if action.startswith("google search "):
            action = f"search search {action[len('google search '):].strip()}"

        if action.startswith("bing search "):
            action = f"search bing_search {action[len('bing search '):].strip()}"

        if action.startswith("youtube search "):
            action = f"search youtube_search {action[len('youtube search '):].strip()}"

        if action.startswith("code "):
            return self._handle_code(action[len("code "):].strip())

        if action.startswith("weather"):
            city = action[len("weather"):].strip()
            return self._handle_weather(city)

        return self._dispatch_or_legacy(action)

    def _action_matches_query(self, action: str, query: str) -> bool:
        try:
            from backend.core.model import action_matches_prompt
            return action_matches_prompt(action, query)
        except Exception as exc:
            logger.debug("[FridayAgent] Action safety check failed for %s: %s", action, exc)
            return True

    def _dispatch_brain_detail(self, user_input: str, detail, source: str = "text") -> tuple:
        """Route a ClassificationDetail to the correct handler."""
        mode = detail.mode
        actions = list(detail.actions)

        # Pure conversational — send straight to chatbot, no action execution
        if mode in _CONVERSATIONAL_MODES:
            return self._handle_chat(user_input), mode

        # Capability question — return capabilities list without LLM call
        if mode in _CAPABILITY_MODES:
            return self._get_capabilities_response(), mode

        # Low-confidence semantic result → chat is safer than a blind execution attempt
        if detail.confidence == "low" and detail.mode == "semantic":
            return self._handle_chat(user_input), "chat_low_confidence"

        # Executable modes: direct_command, direct_query, mixed_or_multi, semantic
        actionable = [
            a for a in actions
            if not any(a.startswith(pfx) for pfx in NON_EXECUTABLE_PREFIXES)
            and a != "general"
        ]
        actionable = [
            a for a in actionable
            if self._action_matches_query(a, user_input)
        ]

        if actionable and all(
            a == "FRIDAY_SLEEP" or a.startswith(SAFE_BRAIN_ACTION_PREFIXES)
            for a in actionable
        ):
            return self._handle_brain_actions(actionable), ", ".join(actionable)

        # All actions were conversational / general — go to chatbot
        if not actionable:
            return self._handle_chat(user_input), "chat"

        # Mixed or unrecognized — let the full LLM handler decide
        return self._handle_with_llm(user_input, source=source), "llm_brain"

    def _validate_llm_actions(self, action_lines: List[str], query: str) -> List[str]:
        """Filter LLM-suggested actions that don't match the query intent."""
        if not action_lines:
            return action_lines
        query_lower = query.lower()
        validated = []
        for action in action_lines:
            action_lower = action.lower()
            if not self._action_matches_query(action, query):
                continue
            # Screenshot: query must contain the word "screenshot"
            if "screenshot" in action_lower or "take_screenshot" in action_lower:
                if "screenshot" not in query_lower:
                    continue
            # Sleep: require an explicit sleep phrase
            if "friday_sleep" in action_lower:
                if not any(phrase in query_lower for phrase in _SLEEP_PHRASES):
                    continue
            # open_app: block if the query is clearly a capability question
            if "open_app" in action_lower or action_lower.startswith("open "):
                if _CAPABILITY_QUERY_RE.search(query_lower):
                    continue
            validated.append(action)
        return validated

    def _execute_deterministic_route(self, route: SimpleIntentRoute, confirmed: bool = False) -> Optional[str]:
        action = route.canonical_action

        # Capability queries detected by the deterministic router
        if route.matched_rule == "capabilities":
            return self._get_capabilities_response()
        return self._dispatch_or_legacy(action, confirmed=confirmed)

    def _format_system_info(self, metric: str = "summary") -> str:
        from backend.tools.system import system_info

        info = system_info()
        if not info.get("success"):
            return "System information is unavailable right now."

        metric = (metric or "summary").lower()
        if metric == "cpu":
            return f"CPU usage is {info.get('cpu_percent', 'N/A')}%."
        if metric in {"memory", "ram"}:
            return f"RAM usage is {info.get('memory_percent', 'N/A')}%."
        if metric == "battery":
            return f"Battery is at {info.get('battery', 'N/A')}%."
        return (
            f"CPU: {info.get('cpu_percent', 'N/A')}%, "
            f"RAM: {info.get('memory_percent', 'N/A')}%, "
            f"Battery: {info.get('battery', 'N/A')}%"
        )
    
    def _get_capabilities_response(self) -> str:
        """Return FRIDAY's capabilities as a list."""
        return """I can help you with:

**Apps & Windows**
- Open apps: "open chrome", "open notepad", "open whatsapp"
- Close apps: "close chrome", "quit spotify"
- Switch apps: "switch to chrome", "focus on edge"
- Browser tabs: "next tab", "close tab", "go to tab 3"

**System Controls**
- Volume: "set volume to 50", "louder", "mute/unmute"
- Brightness: "set brightness to 80", "dim screen"
- Power: "shutdown", "restart", "lock", "sleep"

**Screenshots**
- Take: "screenshot", "take a screenshot"
- Open: "open the latest screenshot"
- Delete: "delete screenshot", "delete all screenshots"
- List: "list screenshots"

**Info & Search**
- Time/Date: "what's the time?", "what day is it?"
- System: "system info", "cpu usage", "battery status"
- Web: "search for python tutorial", "who is Elon Musk"
- Media: "find cat images", "find python cheatsheet pdf", "download result 2"

**Clipboard**
- Read: "read my clipboard", "what's on my clipboard", "show clipboard"
- Copy: "copy hello world to clipboard"
- History: "show clipboard history"

**Files** (user folders only)
- List: "list my downloads", "show files in documents", "list desktop"
- Create: "create folder my project"

**Keyboard Shortcuts**
- "press ctrl c", "press ctrl v", "press ctrl z", "alt tab", "lock screen", "show desktop", "open task manager"

**Code Generation**
- "write a python script to rename files", "create a REST API in node.js", "plan a web scraper" """
    
    
    def _handle_time(self, query: str) -> str:
        """Handle time queries - completely free!"""
        from datetime import datetime
        
        query_lower = query.lower()
        now = datetime.now()
        time_str = now.strftime("%I:%M %p")
        date_str = now.strftime("%B %d, %Y")
        day_str = now.strftime("%A")
        
        if "date" in query_lower or "month" in query_lower or "year" in query_lower:
            return f"Today's date is {date_str}."
        if "day" in query_lower or "today" in query_lower:
            return f"Today is {day_str}."
        return f"The current time is {time_str}."
    
    def _handle_reminder(self, action: str) -> str:
        """Handle reminder/timer set, list, and cancel commands."""
        from backend.tools.reminders import (
            add_reminder, list_reminders, cancel_reminder, parse_reminder_time,
        )
        from datetime import datetime

        al = action.lower().strip()

        # --- list ---
        if al == "list":
            pending = list_reminders()
            if not pending:
                return "No pending reminders, Boss."
            lines = []
            for r in pending:
                try:
                    fire_at = datetime.fromisoformat(r["fire_at"])
                    time_str = fire_at.strftime("%I:%M %p, %b %d")
                except Exception:
                    time_str = r.get("fire_at", "?")
                lines.append(f"• {r['message']} — {time_str}")
            return "Pending reminders:\n" + "\n".join(lines)

        # --- cancel ---
        if al.startswith("cancel "):
            ref = action[len("cancel "):].strip()
            pending = list_reminders()
            # Try matching by id prefix or message keyword
            target = next(
                (r for r in pending if r["id"].startswith(ref) or ref.lower() in r["message"].lower()),
                None,
            )
            if not target:
                return f"No reminder matching '{ref}' found, Boss."
            cancel_reminder(target["id"])
            return f"Cancelled reminder: {target['message']}."

        # --- set / set_timer: parse the full original text for time ---
        raw = action
        if raw.lower().startswith("set_timer "):
            raw = raw[len("set_timer "):]
        elif raw.lower().startswith("set "):
            raw = raw[len("set "):]

        fire_at = parse_reminder_time(raw)
        if not fire_at:
            return (
                "I couldn't figure out the time for that reminder, Boss. "
                "Try: 'remind me to call John in 30 minutes' or 'set alarm at 9am'."
            )

        # Extract the message — strip time/trigger words
        message = re.sub(
            r"\s*(in\s+\d+\s+(?:second|minute|hour|day)s?|at\s+\d{1,2}(?::\d{2})?\s*(?:am|pm)?)\s*",
            " ", raw, flags=re.IGNORECASE,
        ).strip()
        message = re.sub(
            r"^(?:set\s+(?:a\s+)?(?:reminder|alarm|timer)\s+(?:to\s+|that\s+|about\s+)?|"
            r"remind\s+me\s+(?:to\s+)?|timer\s+for\s+)",
            "", message, flags=re.IGNORECASE,
        ).strip() or raw.strip()

        reminder = add_reminder(message, fire_at)
        time_str = fire_at.strftime("%I:%M %p")
        delta_s = (fire_at - datetime.now()).total_seconds()
        if delta_s < 3600:
            delta_str = f"in {int(delta_s // 60)} minute(s)"
        else:
            delta_str = f"at {time_str}"
        return f"Reminder set {delta_str}: '{message}'. ID: {reminder['id']}."

    def _handle_memory_recall(self, action: str) -> str:
        """Handle memory recall commands — recent history or keyword search."""
        if action.startswith("search "):
            topic = action[len("search "):].strip()
            matches = self._mem.find_past_conversation(topic, limit=5)
            if not matches:
                return f"I don't have any record of us discussing '{topic}', Boss."
            lines = []
            for entry in matches:
                role = entry.get("role", "")
                content = str(entry.get("content", ""))[:120].replace("\n", " ")
                if role == "user":
                    lines.append(f"You asked: {content}")
                elif role == "assistant":
                    lines.append(f"I said: {content}")
            return "Here's what I found:\n" + "\n".join(lines)

        # Default: return recent exchanges
        recent = self._mem.recent_interactions(limit=6)
        if not recent:
            return "No conversation history yet this session, Boss."
        lines = []
        for entry in recent:
            role = entry.get("role", "")
            content = str(entry.get("content", ""))[:100].replace("\n", " ")
            if role == "user":
                lines.append(f"You: {content}")
            elif role == "assistant":
                lines.append(f"Me: {content}")
        return "Here's what we talked about recently:\n" + "\n".join(lines)

    def _handle_weather(self, query: str) -> str:
        """Handle weather queries - free using wttr.in"""
        import requests
        
        # Extract city from query
        query_lower = query.lower()
        city = ""
        
        # Common patterns: "weather in London", "weather London", "temperature in Mumbai"
        for word in ["in", "at", "for"]:
            if word in query_lower:
                parts = query_lower.split(word)
                if len(parts) > 1:
                    city = parts[1].strip()
                    break
        
        # Clean city name
        city = city.replace("weather", "").replace("temperature", "").replace("how is", "").replace("what is", "").strip()
        
        # Default to empty for current location
        location = city if city else ""
        
        try:
            url = f"https://wttr.in/{location}?format=j1"
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                current = data.get("current_condition", [{}])[0]
                
                temp_c = current.get("temp_C", "N/A")
                temp_f = current.get("temp_F", "N/A")
                weather = current.get("weatherDesc", [{}])[0].get("value", "Unknown")
                humidity = current.get("humidity", "N/A")
                location_name = data.get("nearest_area", [{}])[0].get("areaName", [{}])[0].get("value", location or "Your location")
                
                return f"Weather in {location_name}: {weather}. Temperature: {temp_c}°C ({temp_f}°F). Humidity: {humidity}%."
            else:
                return "Could not fetch weather data."
        except Exception:
            logger.exception("Weather error")
            return "Weather service is currently unavailable."
    
    def _handle_system(self, action: str, confirmed: bool = False) -> str:
        """Handle system control commands."""
        from backend.tools.system import (
            adjust_volume, adjust_brightness, mute_audio,
            shutdown_pc, restart_pc, lock_pc, sleep_pc, system_info
        )
        
        action_lower = action.lower()
        
        if any(w in action_lower for w in ["volume", "mute", "sound"]):
            if "unmute" in action_lower:
                result = mute_audio(False)
                return "Audio unmuted." if result.get("success") else "Couldn't unmute the audio."

            if "mute" in action_lower:
                result = mute_audio(True)
                return "Audio muted." if result.get("success") else "Couldn't mute the audio."
            
            # Parse volume level
            match = re.search(r'(\d+)', action)
            if match:
                level = int(match.group(1))
                result = adjust_volume(level)
                return f"Volume set to {level}%." if result.get("success") else "Failed to adjust volume."
            
            # Check for increase/decrease (relative adjustment)
            if "increase" in action_lower or "up" in action_lower or "louder" in action_lower or "raise" in action_lower:
                from backend.tools.system import get_volume_level
                current = get_volume_level()
                new_level = min(100, current + 10)
                result = adjust_volume(new_level)
                return (
                    f"Volume increased to {new_level}%."
                    if result.get("success")
                    else "Couldn't increase the volume."
                )

            if "decrease" in action_lower or "down" in action_lower or "quieter" in action_lower or "lower" in action_lower:
                from backend.tools.system import get_volume_level
                current = get_volume_level()
                new_level = max(0, current - 10)
                result = adjust_volume(new_level)
                return (
                    f"Volume decreased to {new_level}%."
                    if result.get("success")
                    else "Couldn't decrease the volume."
                )
        
        if "brightness" in action_lower or "brighten" in action_lower or "dim" in action_lower:
            match = re.search(r'(\d+)', action)
            if match:
                level = int(match.group(1))
                result = adjust_brightness(level)
                return f"Brightness set to {level}%." if result.get("success") else "Failed to adjust brightness."
            
            if "increase" in action_lower or "up" in action_lower or "brighten" in action_lower or "brighter" in action_lower:
                from backend.tools.system import get_brightness_level
                current = get_brightness_level()
                new_level = min(100, current + 10)
                result = adjust_brightness(new_level)
                return (
                    f"Brightness increased to {new_level}%."
                    if result.get("success")
                    else "Couldn't increase the brightness."
                )

            if "decrease" in action_lower or "down" in action_lower or "dim" in action_lower or "darker" in action_lower:
                from backend.tools.system import get_brightness_level
                current = get_brightness_level()
                new_level = max(0, current - 10)
                result = adjust_brightness(new_level)
                return (
                    f"Brightness decreased to {new_level}%."
                    if result.get("success")
                    else "Couldn't decrease the brightness."
)
        
        # Check for confirmation-required actions
        if "shutdown" in action_lower or "shut down" in action_lower:
            if not confirmed:
                return "CONFIRMATION_REQUIRED:shutdown_pc"
            result = shutdown_pc()
            return "Shutting down." if result.get("success") else "Failed to shutdown."
        
        if "restart" in action_lower or "reboot" in action_lower:
            if not confirmed:
                return "CONFIRMATION_REQUIRED:restart_pc"
            result = restart_pc()
            return "Restarting." if result.get("success") else "Failed to restart."
        
        if "lock" in action_lower:
            result = lock_pc()
            return "Screen locked." if result.get("success") else "Failed to lock screen."
        
        if "sleep" in action_lower:
            sleep_phrases = ["go to sleep", "friday go to sleep", "friday sleep", "you go to sleep", "go back to sleep", "sleep friday", "goodnight", "good night"]
            if any(phrase in action_lower for phrase in sleep_phrases):
                return "FRIDAY_SLEEP"
            result = sleep_pc()
            return "Putting the PC to sleep." if result.get("success") else "Couldn't put the PC to sleep."
        
        if "info" in action_lower or "system" in action_lower:
            info = system_info()
            if info.get("success"):
                battery = info.get("battery")
                battery_str = f", battery at {battery}%" if battery not in (None, "N/A") else ""
                return (
                    f"Running {info['platform']}. "
                    f"CPU is at {info['cpu_percent']}%, "
                    f"RAM at {info['memory_percent']}%{battery_str}."
                )
        
        if action_lower == "get_time" or action_lower in ["time", "what time", "tell me the time"]:
            from datetime import datetime
            now = datetime.now()
            return f"The current time is {now.strftime('%I:%M %p')}."
        
        if action_lower == "get_date" or "date" in action_lower:
            from datetime import datetime
            now = datetime.now()
            return f"Today's date is {now.strftime('%B %d, %Y')}."

        if action_lower == "get_day" or "day" in action_lower:
            from datetime import datetime
            now = datetime.now()
            return f"Today is {now.strftime('%A')}."
        
        return "System command not recognized."
    
    def _handle_open(self, target: str) -> str:
        """Handle open app/URL commands."""
        from backend.tools.apps import open_app, open_url
        
        target = target.strip()
        
        # Clean up common filler phrases from voice transcription
        filler_patterns = [
            r"^i can\s+", r"^i said\s+", r"^please\s+", r"^can you\s+",
            r"^open\s+", r"^start\s+", r"^launch\s+", r"^check\s+",
            r"^right now\s+", r"^now\s+", r"^can i\s+"
        ]
        cleaned = target.lower()
        for pattern in filler_patterns:
            cleaned = re.sub(pattern, "", cleaned)
        target_clean = cleaned.strip()
        
        # Check if it's a URL
        if target.startswith(("http://", "https://", "www.")):
            result = open_url(target)
            return f"Opening {target}" if result.get("success") else f"Failed: {result.get('error', '')}"
        
        # Try cleaned target first, then original
        for try_target in [target_clean, target]:
            result = open_app(try_target)
            if result.get("success"):
                return f"Opening {try_target}."
        
        return f"Could not find {target}."
    
    def _handle_close(self, target: str) -> str:
        """Handle close/exit/quit app commands."""
        from backend.tools.apps import close_app
        
        # Handle "close app", "exit app", "quit app"
        target_clean = target.strip().lower()
        if target_clean.startswith("exit "):
            target = target_clean[5:].strip()
        elif target_clean.startswith("quit "):
            target = target_clean[5:].strip()
        elif target_clean.startswith("close "):
            target = target_clean[6:].strip()
        
        result = close_app(target.strip())
        return f"Closing {target}." if result.get("success") else f"Could not close: {target}"

    def _remember_search_results(self, query: str, results: List[Dict[str, Any]]) -> None:
        self._last_search_query = query
        self._last_search_results = list(results or [])
        self._last_search_cursor = 0
        self._mem.remember_search_results(query, results or [])
        self._mem.remember_download_candidates(query, results or [])
    
    def _open_search_result(self, result_num: str) -> str:
        """Open cached search result in browser."""
        try:
            index = int(result_num) - 1  # 0-based
        except ValueError:
            return f"Invalid result number: {result_num}"
        
        if not self._last_search_results:
            return "No active search results. Search first."
        
        if index < 0 or index >= len(self._last_search_results):
            return f"Result {result_num} not found. Available: 1-{len(self._last_search_results)}"
        
        result = self._last_search_results[index]
        url = result.get("href") or result.get("url")
        title = result.get("title", "Result")
        
        if not url:
            return f"Result {result_num} has no URL."
        
        # Open in browser
        import webbrowser
        webbrowser.open(url)
        return f"Opened: {title}"
    
    def _show_more_results(self) -> str:
        """Show more search results (pagination)."""
        if not self._last_search_results:
            return "No active search results."
        
        self._last_search_cursor += 5
        if self._last_search_cursor >= len(self._last_search_results):
            self._last_search_cursor = len(self._last_search_results) - 5
            return "No more results."
        
        return self._summarize_search_results()
    
    def _download_search_result(self, result_num: str) -> str:
        """Download specific search result from cache."""
        from backend.tools.downloader import download_from_cache
        
        try:
            index = int(result_num)
        except ValueError:
            return f"Invalid result number: {result_num}"
        
        result = download_from_cache(index)
        
        if result.get("success"):
            path = result.get("path", "file")
            self._last_downloaded_path = result.get("path")
            self._mem.last_downloaded_path = self._last_downloaded_path
            return f"Downloaded to: {path}"
        
        # Need clarification
        if result.get("needs_clarification"):
            options = result.get("options", [])
            options_text = "\n".join(options)
            return f"Which result?\n{options_text}"
        
        return f"Download failed: {result.get('error', 'Unknown error')}"

    def _remember_download_candidates(self, query: str, candidates: List[Dict[str, Any]]) -> None:
        self._last_download_query = query
        self._last_download_candidates = list(candidates or [])
        self._mem.remember_download_candidates(query, candidates or [])

    def _format_result_snippet(self, item: Dict[str, Any]) -> str:
        title = item.get("title") or item.get("url") or "Untitled"
        domain = item.get("domain") or ""
        snippet = (item.get("snippet") or item.get("body") or "").strip()
        summary = f"{title} ({domain})" if domain else title
        if snippet:
            summary += f" - {snippet[:90]}"
        return summary

    def _summarize_search_results(self, *, show_more: bool = False, limit: int = 3, for_speech: bool = False) -> str:
        if not self._last_search_results:
            return "I don't have an active search result list yet."

        start = self._last_search_cursor if show_more else 0
        items = self._last_search_results[start:start + limit]
        if not items:
            return "There are no more saved search results."

        self._last_search_cursor = start + len(items)
        
        # Short response for TTS - just say count
        if for_speech:
            total = len(self._last_search_results)
            remaining = total - self._last_search_cursor
            if remaining > 0:
                return f"Found {total} results. {remaining} more available. Check the screen to view them."
            return f"Found {total} results. Check the screen to view them."
        
        # Full response for text display
        joined = " | ".join(
            f"{start + index}. {self._format_result_snippet(item)}"
            for index, item in enumerate(items, start=1)
        )
        if self._last_search_cursor < len(self._last_search_results):
            return f"I found these results: {joined}. Say show more results if you want the next set."
        return f"I found these results: {joined}."

    def _extract_requested_extension(self, query: str) -> Optional[str]:
        lowered = query.lower()
        for extension in (
            "pdf",
            "docx",
            "doc",
            "pptx",
            "ppt",
            "xlsx",
            "xls",
            "csv",
            "txt",
            "zip",
            "png",
            "jpg",
            "jpeg",
            "gif",
            "webp",
        ):
            if re.search(rf"\b{re.escape(extension)}\b", lowered):
                return extension
        return None

    def _infer_download_kind(self, query: str) -> str:
        lowered = query.lower()
        if any(word in lowered for word in ("image", "images", "picture", "pictures", "photo", "photos", "wallpaper", "icon", "logo")):
            return "image"
        requested_extension = self._extract_requested_extension(lowered)
        if requested_extension in {"png", "jpg", "jpeg", "gif", "webp"}:
            return "image"
        return "file"

    def _summarize_download_candidates(self, candidates: List[Dict[str, Any]], for_speech: bool = False) -> str:
        if not candidates:
            return "I couldn't find any download candidates."

        # Short speech response
        if for_speech:
            count = len(candidates)
            total = len(candidates)
            return f"Found {count} download options. Say download result 1, 2, or 3 to choose one."
        
        # Full response for text display
        top_candidates = candidates[:3]
        joined = " | ".join(
            f"{candidate['index']}. {candidate.get('title') or candidate.get('url')} ({candidate.get('domain') or 'unknown source'})"
            for candidate in top_candidates
        )
        return (
            f"I found these download options: {joined}. "
            "Say download result 2 to fetch one."
        )

    def _resolve_download_candidate_reference(self, action: str) -> tuple[Optional[Dict[str, Any]], Optional[str]]:
        if not self._last_download_candidates and self._mem.last_download_candidates:
            self._sync_agent_state_from_memory()

        if not self._last_download_candidates:
            return None, "I don't have any saved download candidates yet."

        lowered = action.lower()
        requested_ext = self._extract_requested_extension(lowered)

        result_match = re.search(r"\bresult\s+(\d+)\b", lowered)
        if result_match:
            requested_index = int(result_match.group(1))
            candidate = next(
                (item for item in self._last_download_candidates if item.get("index") == requested_index),
                None,
            )
            if not candidate:
                return None, f"I couldn't find saved result {requested_index}."
            if requested_ext and candidate.get("file_ext") != requested_ext:
                return None, f"Saved result {requested_index} is not a {requested_ext} file."
            return candidate, None

        ordinal_match = re.search(r"\b(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)\b", lowered)
        if not ordinal_match:
            return None, "Please tell me which saved result to download."

        filtered_candidates = [
            item for item in self._last_download_candidates
            if not requested_ext or item.get("file_ext") == requested_ext
        ]
        requested_index = _ORDINAL_INDEX.get(ordinal_match.group(1), 1)
        if requested_index > len(filtered_candidates):
            return None, "I couldn't find that saved download option."
        return filtered_candidates[requested_index - 1], None

    def _handle_search_request(self, query: str, *, provider: str = "auto", kind: str = "web") -> str:
        from backend.tools.search import file_search, image_search, search

        cleaned_query = query.strip()
        if not cleaned_query:
            return "Search query is missing."

        if kind == "image":
            result = image_search(cleaned_query, provider=provider, max_results=5)
        elif kind == "file":
            result = file_search(
                cleaned_query,
                provider=provider,
                max_results=5,
                file_ext=self._extract_requested_extension(cleaned_query),
            )
        else:
            result = search(cleaned_query, kind="web", provider=provider, max_results=5)

        if not result.get("success"):
            return f"Search failed: {result.get('error', 'No results found.')}"

        self._remember_search_results(cleaned_query, result.get("results", []))
        # Use short speech response for voice, full for text
        for_speech = getattr(self, '_last_source', 'text') == 'voice'
        return self._summarize_search_results(for_speech=for_speech)
    
    def _handle_realtime(self, query: str) -> str:
        """Handle realtime/search queries."""
        from backend.tools.search import news_search, wikipedia_search
        
        query_lower = query.strip().lower()

        if query_lower in {"show more results", "more results", "show more"}:
            return self._summarize_search_results(show_more=True)

        if query_lower.startswith("image search "):
            return self._handle_search_request(query[len("image search "):].strip(), kind="image")

        if query_lower.startswith("file search "):
            return self._handle_search_request(query[len("file search "):].strip(), kind="file")
        
        # Catch time queries (misclassified as realtime)
        if any(kw in query_lower for kw in ["time", "clock", "what time"]):
            return self._handle_time(query)

        if any(kw in query_lower for kw in ["date", "what day", "today"]):
            return self._handle_time(query)
        
        # Catch weather queries (misclassified as realtime)
        if any(kw in query_lower for kw in ["weather", "temperature", "forecast", "sunny", "rainy"]):
            return self._handle_weather(query)
        
        # Check for Wikipedia — fall back to web search if Wikipedia has no article
        if "who is" in query_lower or "what is" in query_lower or "explain" in query_lower:
            topic = query_lower.replace("who is", "").replace("what is", "").replace("explain", "").strip()
            result = wikipedia_search(topic)
            if result.get("success"):
                return result["summary"]
            # Wikipedia had nothing — do a web search on the topic instead
            return self._handle_search_request(topic, provider="auto", kind="web")
        
        # Check for news
        if "news" in query_lower:
            result = news_search(query_lower.replace("news", "").strip())
            if result.get("success"):
                if result["results"]:
                    return f"Top news: {result['results'][0]['title']}"
        
        normalized_query = query.strip()
        if query_lower.startswith("search for "):
            normalized_query = query[11:].strip()
        elif query_lower.startswith("search "):
            normalized_query = query[7:].strip()

        return self._handle_search_request(normalized_query, provider="auto", kind="web")
    
    def _handle_youtube(self, query: str) -> str:
        """Handle YouTube search - opens in browser."""
        from backend.tools.search import youtube_search_and_open
        
        query = query.strip()
        result = youtube_search_and_open(query)
        
        if result.get("success"):
            return f"Opened YouTube search for '{query}' in browser."
        
        return f"No videos found. {result.get('error', '')}"
    
    def _handle_window(self, action: str) -> str:
        """Handle window management commands."""
        from backend.tools.window import (
            minimize_window, maximize_window, close_window,
            move_window, resize_window, list_windows, get_active_window,
            close_browser_tab, switch_browser_tab, switch_to_browser_tab,
            open_new_browser_tab, close_app_by_name, minimize_app_by_name, maximize_app_by_name,
            switch_to_app, switch_to_previous_app, activate_app_by_name
        )
        
        action_lower = action.lower()
        
        # Browser tab operations
        if "close" in action_lower and ("tab" in action_lower or "browser" in action_lower):
            result = close_browser_tab()
            return "Tab closed." if result.get("success") else "That didn't work."
        
        if "next tab" in action_lower or ("switch" in action_lower and "next" in action_lower):
            result = switch_browser_tab("next")
            return "Switched to next tab." if result.get("success") else "That didn't work."
        
        if "previous tab" in action_lower or "prev tab" in action_lower or ("switch" in action_lower and "previous" in action_lower):
            result = switch_browser_tab("previous")
            return "Switched to previous tab." if result.get("success") else "That didn't work."
        
        # "switch to tab 3" or "go to tab 3"
        import re
        tab_match = re.search(r'tab\s+(\d+)', action_lower)
        if tab_match:
            tab_num = int(tab_match.group(1))
            result = switch_to_browser_tab(tab_num)
            return f"Switched to tab {tab_num}." if result.get("success") else "That didn't work."
        
        if "new tab" in action_lower or "open new tab" in action_lower:
            # Check if there's a URL in the action
            url_match = re.search(r'(https?://[^\s]+)', action)
            url = url_match.group(1) if url_match else ""
            result = open_new_browser_tab(url)
            return "New tab opened." if result.get("success") else "That didn't work."
        
        # App-specific operations (minimize/maximize/close app by name)
        if "close" in action_lower and not "tab" in action_lower:
            # Extract app name from "close edge" or "close the edge"
            app_match = re.search(r'close\s+(?:the\s+)?(.+?)(?:\s|$)', action_lower)
            if app_match:
                app_name = app_match.group(1).strip()
                if app_name and app_name not in ["window", "tab", "browser"]:
                    result = close_app_by_name(app_name)
                    return f"Closed {app_name}." if result.get("success") else "That didn't work."
        
        if "minimize" in action_lower:
            app_match = re.search(r'minimize\s+(?:the\s+)?(.+?)(?:\s|$)', action_lower)
            if app_match:
                app_name = app_match.group(1).strip()
                if app_name and app_name not in ["window"]:
                    result = minimize_app_by_name(app_name)
                    return f"Minimized {app_name}." if result.get("success") else "That didn't work."
        
        if "maximize" in action_lower or "expand" in action_lower:
            app_match = re.search(r'(?:maximize|expand)\s+(?:the\s+)?(.+?)(?:\s|$)', action_lower)
            if app_match:
                app_name = app_match.group(1).strip()
                if app_name and app_name not in ["window"]:
                    result = maximize_app_by_name(app_name)
                    return f"Maximized {app_name}." if result.get("success") else "That didn't work."
        
        # General window operations
        if "minimize" in action_lower or "minimise" in action_lower:
            result = minimize_window()
            return "Window minimized." if result.get("success") else "That didn't work."
        
        if "maximize" in action_lower or "maximise" in action_lower or "expand" in action_lower:
            result = maximize_window()
            return "Window maximized." if result.get("success") else "That didn't work."
        
        if "close" in action_lower:
            result = close_window()
            return "Window closed." if result.get("success") else "That didn't work."
        
        if "list" in action_lower or "show windows" in action_lower:
            windows = list_windows()
            if windows and "error" not in windows[0]:
                titles = [w.get("title", "Unknown")[:30] for w in windows[:5]]
                return f"Open windows: {', '.join(titles)}"
            return "No windows found."
        
        if "active" in action_lower or "current" in action_lower:
            win = get_active_window()
            if win.get("success"):
                return f"Active window: {win.get('title', 'Unknown')}"
            return "No active window."
        
        # Switch to app by name or switch apps
        if "switch to" in action_lower or ("switch" in action_lower and "app" in action_lower):
            # Check for "switch to [app name]"
            app_match = re.search(r'switch to\s+(?:the\s+)?(.+?)(?:\s|$)', action_lower)
            if app_match:
                app_name = app_match.group(1).strip()
                if app_name:
                    result = activate_app_by_name(app_name)
                    return f"Switched to {app_name}." if result.get("success") else "That didn't work."
            else:
                # Just "switch app" or "switch to next app"
                result = switch_to_app()
                return "Switched to next app." if result.get("success") else "That didn't work."
        
        if "previous" in action_lower and ("app" in action_lower or "window" in action_lower):
            result = switch_to_previous_app()
            return "Switched to previous app." if result.get("success") else "That didn't work."
        
        return "Window command not recognized. Try: minimize, maximize, close, or list windows."
    
    def _handle_screenshot(self, action: str) -> str:
        """Handle screenshot commands."""
        from backend.tools.screenshot import take_screenshot, take_region_screenshot, delete_screenshot, delete_all_screenshots, list_screenshots, open_screenshot
        
        action_lower = action.lower()
        
        # Handle canonical actions from intent router
        if "list_screenshots" in action:
            return self._handle_list_screenshots()
        
        if "take_and_open" in action:
            result = take_screenshot()
            if result.get("success"):
                self.last_screenshot_path = result.get("path")
                open_screenshot()
                return "Screenshot taken and opening."
            return "Couldn't take the screenshot."
        
        if "open_last" in action or (action == "screenshot open_last_screenshot"):
            result = open_screenshot()
            if result.get("success"):
                return "Opening latest screenshot."
            return "No screenshots found."
        
        if "close_viewer" in action:
            from backend.tools.apps import close_window
            result = close_window()
            if result.get("success"):
                return "Closed screenshot viewer."
            return "No screenshot viewer to close."
        
        # Delete all screenshots
        if "delete_all" in action:
            result = delete_all_screenshots()
            if result.get("success"):
                count = result.get("deleted", 0)
                noun = "screenshot" if count == 1 else "screenshots"
                return f"Deleted {count} {noun}."
            return result.get("error", "Couldn't delete the screenshots.")
        
        # Delete screenshot - requires explicit "delete" + "screenshot"
        if "delete" in action_lower and "screenshot" in action_lower:
            result = delete_screenshot()
            return "Screenshot deleted." if result.get("success") else "Couldn't delete the screenshot."
        
        # Open screenshot - requires explicit "open" + "screenshot"
        if "open" in action_lower and "screenshot" in action_lower:
            result = open_screenshot()
            if result.get("success"):
                return "Opening screenshot."
            return "No screenshot to open."
        
        # Only take screenshot if explicitly requested
        if "take" in action_lower or "capture" in action_lower or action_lower.strip() == "screenshot":
            result = take_screenshot()
            if result.get("success"):
                return "Screenshot taken."
            return "Couldn't take the screenshot."
        
        # Default - don't take screenshot for ambiguous commands
        return "Did not take screenshot. Use 'take a screenshot' to capture."
    
    def _handle_list_screenshots(self) -> str:
        """Handle listing all screenshots with details."""
        from backend.tools.screenshot import list_screenshots
        result = list_screenshots()
        if result.get("success"):
            files = result.get("files", [])
            count = result.get("count", 0)
            if count == 0:
                return "No screenshots found."
            
            noun = "screenshot" if count == 1 else "screenshots"
            lines = [f"Found {count} {noun}:"]
            for f in files:
                idx = f.get("index", "?")
                name = f.get("name", "unknown")
                lines.append(f"{idx}. {name}")
            return "\n".join(lines)
        return "Couldn't retrieve the screenshot list."
    
    def _handle_image(self, prompt: str) -> str:
        """Handle image generation - now also handles screenshots."""
        from backend.tools.screenshot import take_screenshot
        
        prompt_lower = prompt.lower()
        
        # Check if it's actually a screenshot request
        if any(kw in prompt_lower for kw in ["screenshot", "capture screen", "screen shot", "take photo"]):
            result = take_screenshot()
            if result.get("success"):
                return "Screenshot taken."
            return "Couldn't take the screenshot."
        
        return "Image generation feature coming soon."
    
    def _handle_clipboard(self, action: str) -> str:
        """Handle clipboard commands."""
        from backend.tools.clipboard import read_clipboard, write_clipboard, get_clipboard_history

        action_lower = action.lower().strip()

        if action_lower in {"history", "log", "past"}:
            history = get_clipboard_history()
            if history:
                entries = list(history)[-5:]
                lines = "\n".join(f"  {i+1}. {e[:80]}" for i, e in enumerate(entries))
                return f"Recent clipboard items:\n{lines}"
            return "No clipboard history available."

        if action_lower.startswith(("write ", "copy ", "write_clipboard ")):
            payload = re.sub(r"^(?:write_clipboard|write|copy)\s+", "", action, flags=re.IGNORECASE).strip()
            if not payload:
                return "No text provided to copy."
            result = write_clipboard(payload)
            if isinstance(result, dict):
                if result.get("success"):
                    return f"Copied to clipboard: {payload[:80]}"
                return f"Could not write to clipboard: {result.get('error')}"
            if result:
                return f"Copied to clipboard: {payload[:80]}"
            return "Could not write to clipboard."

        # Default: read clipboard
        content = read_clipboard()
        if content:
            preview = content[:300]
            suffix = "…" if len(content) > 300 else ""
            return f"Clipboard contains: {preview}{suffix}"
        return "Clipboard is empty."
    
    def _handle_files(self, action: str) -> str:
        """Handle file operations (user-safe directories only)."""
        import os
        from pathlib import Path
        from backend.tools.files import list_directory, create_directory

        action_lower = action.lower().strip()

        _DIR_MAP = {
            "downloads": Path.home() / "Downloads",
            "documents": Path.home() / "Documents",
            "desktop":   Path.home() / "Desktop",
            "pictures":  Path.home() / "Pictures",
            "music":     Path.home() / "Music",
            "videos":    Path.home() / "Videos",
        }

        # list <dir>
        if action_lower.startswith("list"):
            tail = action_lower[4:].strip()
            target_path = _DIR_MAP.get(tail, _DIR_MAP["downloads"])
            result = list_directory(str(target_path))
            if result.get("success"):
                items = result.get("items", [])
                if not items:
                    return f"No files found in {target_path.name}."
                names = [i["name"] for i in items[:15]]
                total = len(result["items"])
                suffix = f" (showing 15 of {total})" if total > 15 else ""
                return f"Files in {target_path.name}{suffix}: {', '.join(names)}"
            return f"Could not list directory: {result.get('error')}"

        # create folder <name> — only inside Downloads by default
        if action_lower.startswith(("create folder", "make folder", "new folder")):
            folder_name = re.sub(
                r"^(?:create|make|new)\s+folder\s*", "", action, flags=re.IGNORECASE
            ).strip()
            # Defense-in-depth: reject folder names with path separators
            if not folder_name or any(c in folder_name for c in (os.sep, "/", "\\", "..")):
                return "Invalid folder name."
            target = str(Path.home() / "Downloads" / folder_name)
            result = create_directory(target)
            if result.get("success"):
                return f"Created folder '{folder_name}' in Downloads."
            return f"Could not create folder: {result.get('error')}"

        return "File command not recognised. Try: 'list downloads', 'list desktop', 'create folder my project'."
    
    def _handle_download(self, action: str) -> str:
        """Handle download commands."""
        from backend.tools.downloader import (
            download_candidate,
            download_file,
            download_youtube,
            find_download_candidates,
        )
        
        action = action.strip()
        action_lower = action.lower()

        if not action:
            return "Download query is missing."

        if action_lower.startswith("download_from_query "):
            action = action[len("download_from_query "):].strip()
            action_lower = action.lower()

        if action_lower.startswith("download_from_cache "):
            raw_index = action[len("download_from_cache "):].strip()
            from backend.tools.downloader import download_from_cache
            result = download_from_cache(raw_index)
            if result.get("success"):
                self._last_downloaded_path = result.get("path")
                self._mem.last_downloaded_path = self._last_downloaded_path
                if result.get("message"):
                    return result["message"]
                filename = result.get("filename") or result.get("title") or "file"
                path = result.get("path") or "Downloads"
                return f"Downloaded {filename} to {path}."
            return f"Download failed: {result.get('error', 'Unknown error')}"

        if action_lower.startswith("query "):
            action = action[6:].strip()
            action_lower = action.lower()

        if "result " in action_lower or re.search(r"\b(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)\b", action_lower):
            candidate, error = self._resolve_download_candidate_reference(action_lower)
            if error:
                return error
            result = download_candidate(candidate)
            if result.get("success"):
                self._last_downloaded_path = result.get("path")
                self._mem.last_downloaded_path = self._last_downloaded_path
                if result.get("message"):
                    return result["message"]
                return f"Downloaded {result.get('filename')} to {result.get('path')}."
            return f"Download failed: {result.get('error')}"
        
        # URL-based download — detect YouTube by the URL itself, not the surrounding text
        if "http://" in action_lower or "https://" in action_lower:
            urls = re.findall(r'https?://[^\s]+', action)
            if urls:
                url = urls[0]
                if "youtube.com" in url or "youtu.be" in url:
                    result = download_youtube(url)
                    if result.get("success"):
                        self._last_downloaded_path = result.get("path")
                        self._mem.last_downloaded_path = self._last_downloaded_path
                        return f"Downloaded {result.get('title')}."
                    return f"Download failed: {result.get('error')}"
                result = download_file(url)
                if result.get("success"):
                    self._last_downloaded_path = result.get("path")
                    self._mem.last_downloaded_path = self._last_downloaded_path
                    return f"Downloaded {result.get('filename')} to {result.get('path')}."
                return f"Download failed: {result.get('error')}"
        
        content_kind = self._infer_download_kind(action)
        requested_ext = self._extract_requested_extension(action)
        result = find_download_candidates(
            action,
            content_kind=content_kind,
            file_ext=requested_ext,
            provider="auto",
            max_results=5,
        )
        if not result.get("success"):
            return f"Download search failed: {result.get('error', 'No candidates found.')}"

        self._remember_download_candidates(action, result.get("candidates", []))
        for_speech = getattr(self, '_last_source', 'text') == 'voice'
        return self._summarize_download_candidates(result.get("candidates", []), for_speech=for_speech)
    
    def _generate_for_typing(self, prompt: str) -> str:
        """Generate text to be typed: augment with wiki context when the prompt is research-based."""
        from backend.core.llm import chat_completion
        from backend.tools.search import wikipedia_search

        p = prompt.lower()
        context = ""

        # Research-heavy prompts: try to get wiki context first.
        # "about X", "history of X", "overview of X", "summary of X", "explanation of X"
        research_triggers = ("about ", "history of ", "overview of ", "summary of ",
                             "explanation of ", "explain ", "what is ", "who is ")
        is_research = any(p.startswith(t) or f" {t}" in p for t in research_triggers)

        if is_research:
            # Extract the core topic by stripping common lead-ins
            topic = p
            for lead in ("about the ", "about ", "the history of ", "history of ",
                         "summary of ", "overview of ", "explanation of ",
                         "explain ", "what is ", "who is "):
                if topic.startswith(lead):
                    topic = topic[len(lead):]
                    break
            # Strip trailing qualifiers like "in detail", "briefly", etc.
            topic = re.sub(r"\s+(?:briefly|in detail|in short|in brief)\s*$", "", topic.strip())
            wiki = wikipedia_search(topic)
            if wiki.get("success"):
                context = f"Reference information: {wiki['summary']}\n\n"

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a writing assistant. The user wants you to generate text they will type "
                    "into their computer. Return ONLY the final text — no preamble, no explanation, "
                    "no 'Here is your email:' prefix. No markdown unless the user explicitly asks for it. "
                    "Be concise and natural."
                ),
            },
            {
                "role": "user",
                "content": f"{context}Write the following for me to type: {prompt}",
            },
        ]
        result = chat_completion(messages=messages, temperature=0.7, max_tokens=1500, stream=False)
        return (result or "").strip()

    def _handle_automation(self, action: str) -> str:
        """Handle keyboard hotkeys and GUI automation (click, type, scroll, find-click)."""
        from backend.tools.automation import (
            press_hotkey, press_key,
            mouse_click, mouse_double_click, mouse_right_click, mouse_move,
            type_text, type_via_clipboard, mouse_scroll, find_and_click,
        )

        _SAFE_HOTKEYS: dict[str, tuple] = {
            "ctrl+c": ("ctrl", "c"),
            "ctrl+v": ("ctrl", "v"),
            "ctrl+x": ("ctrl", "x"),
            "ctrl+z": ("ctrl", "z"),
            "ctrl+y": ("ctrl", "y"),
            "ctrl+a": ("ctrl", "a"),
            "ctrl+f": ("ctrl", "f"),
            "ctrl+s": ("ctrl", "s"),
            "ctrl+n": ("ctrl", "n"),
            "ctrl+t": ("ctrl", "t"),
            "ctrl+w": ("ctrl", "w"),
            "ctrl+shift+t": ("ctrl", "shift", "t"),
            "ctrl+shift+esc": ("ctrl", "shift", "esc"),
            "alt+tab": ("alt", "tab"),
            "win+l": ("win", "l"),
            "win+d": ("win", "d"),
            "win+shift+s": ("win", "shift", "s"),
            "space": ("space",),
        }

        a = action.strip()
        al = a.lower()

        # type text — literal
        if al.startswith("type_text "):
            text = a[len("type_text "):].strip()
            result = type_text(text, interval=0.02)
            return f"Typed: {text}" if result.get("success") else f"Type failed: {result.get('error')}"

        # type generate — LLM/wiki-backed content, pasted via clipboard for speed
        if al.startswith("type_generate "):
            prompt = a[len("type_generate "):].strip()
            generated = self._generate_for_typing(prompt)
            if not generated:
                return "Could not generate text — LLM returned an empty response."
            result = type_via_clipboard(generated)
            if result.get("success"):
                preview = generated[:60].replace("\n", " ")
                return f"Generated and typed ({len(generated)} chars): {preview}{'...' if len(generated) > 60 else ''}"
            return f"Generated text but paste failed: {result.get('error')}"

        # mouse click / double-click / right-click / move — with optional x y coords
        for prefix, fn, label in [
            ("mouse_double_click", mouse_double_click, "Double-clicked"),
            ("mouse_right_click",  mouse_right_click,  "Right-clicked"),
            ("mouse_click",        mouse_click,         "Clicked"),
            ("mouse_move",         mouse_move,          "Moved mouse to"),
        ]:
            if al.startswith(prefix):
                rest = a[len(prefix):].strip()
                parts = rest.split()
                try:
                    x, y = int(parts[0]), int(parts[1])
                    result = fn(x, y)
                    return f"{label}." if result.get("success") else "That didn't work."
                except (IndexError, ValueError):
                    result = fn()
                    return f"{label}." if result.get("success") else "That didn't work."

        # scroll
        if al.startswith("mouse_scroll "):
            parts = al[len("mouse_scroll "):].split()
            direction = parts[0] if parts else "down"
            try:
                clicks = int(parts[1]) * 500 if len(parts) > 1 else 500
            except ValueError:
                clicks = 500
            result = mouse_scroll(direction, clicks)
            return f"Scrolled {direction}." if result.get("success") else "Couldn't scroll."

        # OCR find-and-click
        for prefix, kwargs, label in [
            ("find_double_click ", {"double_click": True}, "Double-clicked on"),
            ("find_right_click ",  {"right_click": True},  "Right-clicked on"),
            ("find_click ",        {},                      "Clicked on"),
        ]:
            if al.startswith(prefix):
                target = a[len(prefix):].strip()
                result = find_and_click(target, **kwargs)
                if result.get("success"):
                    return f"{label} '{target}'."
                return f"Couldn't find '{target}' on screen."

        # press single key
        if al.startswith("press_key "):
            key = al[len("press_key "):].strip()
            result = press_key(key)
            return f"Pressed {key}." if result.get("success") else f"Couldn't press {key}."

        # hotkeys (safe list)
        combo = al
        for pfx in ("hotkey ", "press_hotkey "):
            if combo.startswith(pfx):
                combo = combo[len(pfx):].strip()
                break
        keys = _SAFE_HOTKEYS.get(combo)
        if keys:
            result = press_hotkey(*keys)
            return f"Pressed {combo.upper()}." if result.get("success") else f"Couldn't press {combo.upper()}."

        return (
            f"Automation command '{action}' not recognised. "
            "Supported: type <text>, click, double click, right click, "
            "click on <element>, scroll up/down, press ctrl+c, etc."
        )
    
    # Matches "type [me/out/a/the] ..." at the start of a code request
    _CODE_TYPE_RE = re.compile(
        r"^type(?:\s+(?:me|out|up|a|an|the|this|some))?\s+",
        re.IGNORECASE,
    )

    def _handle_code(self, query: str) -> str:
        """Generate code, execute it, auto-fix, then type at cursor or save to file."""
        type_mode = bool(self._CODE_TYPE_RE.match(query))
        try:
            from backend.core.coding_agent import get_coding_agent
            result = get_coding_agent().build(query)
            if result.success:
                if type_mode:
                    from backend.tools.automation import type_via_clipboard
                    type_via_clipboard(result.code)
                    suffix = f" ({result.attempts} attempts)" if result.attempts > 1 else ""
                    return f"Done — typed the code at your cursor{suffix}."
                # file mode
                parts = [f"Done — saved to `{result.file_path}`."]
                if result.attempts > 1:
                    parts.append(f"(Fixed on attempt {result.attempts}.)")
                if result.output:
                    parts.append(f"\nOutput:\n```\n{result.output.strip()}\n```")
                lines = result.code.splitlines()
                preview = "\n".join(lines[:12])
                if len(lines) > 12:
                    preview += f"\n... ({len(lines) - 12} more lines)"
                parts.append(f"\n```{result.language}\n{preview}\n```")
                return "\n".join(parts)
            return f"Build failed: {result.error}"
        except Exception:
            logger.exception("_handle_code error")
            return self._handle_chat(query)
    
    def _handle_with_llm(self, query: str, source: str = "text") -> str:
        """
        Use LLM brain to process query with tool context.
        This allows the LLM to better understand user intent.
        """
        from backend.core.llm import chat_completion
        from backend.utils.prompts import FRIDAY_PERSONA
        from backend.core.user_profile import get_profile
        from datetime import datetime

        now = datetime.now()
        current_date = now.strftime("%A, %B %d, %Y")
        current_time = now.strftime("%I:%M %p")

        profile_snippet = get_profile().context_snippet()
        persona = FRIDAY_PERSONA
        if profile_snippet:
            persona = persona.rstrip() + f"\n\n{profile_snippet}"

        tool_context = f"""
Current Date/Time: {current_date} at {current_time}

You are a smart computer assistant. Your job is to understand user intent and execute the right action.

IMPORTANT: Only use actions when the user explicitly requests a specific action. For questions, answers, or general statements, respond conversationally.

Available actions (ONLY use when user EXPLICITLY requests):
- open_app NAME: Only when user says "open X" or "launch X"
- close_app NAME: Only when user says "close X" 
- adjust_volume LEVEL: Only when user says "set volume to X"
- adjust_brightness LEVEL: Only when user says "set brightness to X"
- increase_volume: Only when user says "volume up", "louder", "increase volume"
- decrease_volume: Only when user says "volume down", "quieter", "decrease volume"
- increase_brightness: Only when user says "brightness up", "brighter"
- decrease_brightness: Only when user says "brightness down", "darker"
- take_screenshot: ONLY when user EXPLICITLY says "screenshot", "take a screenshot", "capture screen"
- take_picture: Only when user says "take a photo", "selfie", "take a pic"
- delete_screenshot: Only when user says "delete the screenshot"
- delete_all_screenshots: Only when user says "delete all screenshots", "delete all", "clear screenshots"
- list_screenshots: Only when user says "list screenshots"
- get_system_info: Only when user says "system info", "check stats", "check system"
- FRIDAY_SLEEP: Only when user says "go to sleep", "sleep friday"

NEVER take screenshot when:
- User says "screen" without "screenshot" (e.g., "delete the screen", "screen sort")
- User is asking a question (e.g., "what is X", "how do I")
- User is making a statement (e.g., "let's go", "I'm just going to")
- User asks about capabilities (e.g., "what can you do")
- User asks about time ("what time is it")

NEVER open apps when:
- User is asking a question about what you can do
- User is having a casual conversation

EXAMPLES OF WHAT NOT TO DO:
- "delete the screen sort" -> DON'T take screenshot
- "let's go" -> DON'T take screenshot  
- "what can you do" -> DON'T open chrome
- "what is the current time" -> DON'T take screenshot, return time
- "delete the screens or" -> DON'T take screenshot (no "screenshot" word)

EXPLICIT RULES:
1. "screenshot" (exact word) -> take_screenshot
2. "delete the screenshot" -> delete_screenshot
3. "system info", "check stats" -> get_system_info
4. "what time", "current time" -> return current time
5. "what can you do", "your capabilities" -> list capabilities
6. "open" + app name -> open_app
7. "close" + app name -> close_app
8. "volume X", "set volume" -> adjust_volume
9. "louder", "volume up" -> increase_volume
10. "quieter", "volume down" -> decrease_volume

If uncertain what to do, ask for clarification or respond conversationally.
"""
        
        messages = [
            {"role": "system", "content": persona + "\n\n" + tool_context},
            {"role": "user", "content": query}
        ]
        
        try:
            response = chat_completion(messages, temperature=0.1)  # Lower temp for more predictable responses
            if not response:
                return self._handle_chat(query)
            
            response = response.strip()
            response_lower = response.lower()
            
            # Parse ACTION lines first
            action_lines = []
            for line in response.split('\n'):
                line = line.strip()
                if line.lower().startswith("action:"):
                    action_lines.append(line[7:].strip())
            
            # Validate that LLM-suggested actions match the query's actual intent
            if action_lines:
                action_lines = self._validate_llm_actions(action_lines, query)
            
            # If LLM returned no action lines, try the deterministic router one more time
            if not action_lines:
                fallback_routes = route_simple_intents(query, source=source)
                if fallback_routes:
                    return self._handle_deterministic_routes(fallback_routes)
                # Nothing matched — return the LLM's conversational reply as-is
                return response
            
            # Execute each action
            responses = []
            for action_line in action_lines:
                action_result = self._dispatch_or_legacy(action_line)
                if action_result:
                    if action_result.startswith("CONFIRMATION_REQUIRED:"):
                        action_result = self._handle_confirmation_required(action_result, action_line)
                    responses.append(action_result)
            
            if responses:
                return " | ".join(responses)
            return "Done."
            
        except Exception:
            logger.exception("LLM handle error")
        
        # Fallback to chatbot
        return self._handle_chat(query)
    
    def _execute_action(self, action_line: str) -> str:
        """Execute a single action and return result."""
        action_lower = action_line.lower()

        if action_line.startswith("screenshot "):
            action_line = action_line.replace("screenshot", "", 1).strip()
            action_lower = action_line.lower()
        
        # Check for FRIDAY_SLEEP - explicit sleep commands only
        sleep_phrases = ["go to sleep", "friday go to sleep", "friday sleep", "you go to sleep", "go back to sleep", "sleep friday", "goodnight", "friday goodnight"]
        if any(phrase in action_lower for phrase in sleep_phrases):
            return "FRIDAY_SLEEP"

        if action_line.startswith("realtime "):
            return self._handle_realtime(action_line[len("realtime "):].strip())
        
        # Open app
        
        # Open app
        if action_line.startswith("open_app ") or action_line.startswith("open "):
            if action_line.startswith("open_app "):
                app = action_line[len("open_app "):].strip()
            else:
                app = action_line[len("open "):].strip()
            from backend.tools.apps import open_app
            result = open_app(app)
            return f"Opening {app}." if result.get("success") else f"Could not open {app}."

        if action_line.startswith("close_app ") or action_line.startswith("close "):
            if action_line.startswith("close_app "):
                app = action_line[len("close_app "):].strip()
            else:
                app = action_line[len("close "):].strip()
            from backend.tools.apps import close_app
            result = close_app(app)
            return f"Closing {app}." if result.get("success") else f"Could not close {app}."

        if action_line == "close_current_window":
            from backend.tools.apps import close_window
            result = close_window()
            return f"Closed window." if result.get("success") else f"Could not close window."

        if any(x in action_line.lower() for x in ["volume", "adjust_volume"]):
            match = re.search(r'(\d+)', action_line)
            if match:
                from backend.tools.system import adjust_volume
                level = int(match.group(1))
                result = adjust_volume(level)
                return f"Volume set to {level}%." if result.get("success") else "Couldn't adjust the volume."

            # Check for increase/decrease
            if "increase" in action_line.lower() or "up" in action_line.lower() or "louder" in action_line.lower():
                from backend.tools.system import get_volume_level, adjust_volume
                current = get_volume_level()
                result = adjust_volume(min(100, current + 10))
                return f"Volume increased to {min(100, current + 10)}%." if result.get("success") else "Couldn't increase the volume."

            if "decrease" in action_line.lower() or "down" in action_line.lower() or "quieter" in action_line.lower():
                from backend.tools.system import get_volume_level, adjust_volume
                current = get_volume_level()
                result = adjust_volume(max(0, current - 10))
                return f"Volume decreased to {max(0, current - 10)}%." if result.get("success") else "Couldn't decrease the volume."
        
        if any(x in action_line.lower() for x in ["brightness", "adjust_brightness"]):
            if "maximum" in action_line.lower() or "max" in action_line.lower() or "full" in action_line.lower():
                from backend.tools.system import adjust_brightness
                result = adjust_brightness(100)
                return f"Brightness set to 100%." if result.get("success") else "Couldn't adjust the brightness."
            if "minimum" in action_line.lower() or "min" in action_line.lower() or "zero" in action_line.lower():
                from backend.tools.system import adjust_brightness
                result = adjust_brightness(0)
                return f"Brightness set to 0%." if result.get("success") else "Couldn't adjust the brightness."
            match = re.search(r'(\d+)', action_line)
            if match:
                from backend.tools.system import adjust_brightness
                level = int(match.group(1))
                result = adjust_brightness(level)
                return f"Brightness set to {level}%." if result.get("success") else "Couldn't adjust the brightness."

            # Increase/decrease
            if "increase" in action_line.lower() or "up" in action_line.lower() or "brighter" in action_line.lower():
                from backend.tools.system import get_brightness_level, adjust_brightness
                current = get_brightness_level()
                result = adjust_brightness(min(100, current + 10))
                return f"Brightness increased to {min(100, current + 10)}%." if result.get("success") else "Couldn't increase the brightness."

            if "decrease" in action_line.lower() or "down" in action_line.lower() or "dim" in action_line.lower() or "darker" in action_line.lower():
                from backend.tools.system import get_brightness_level, adjust_brightness
                current = get_brightness_level()
                result = adjust_brightness(max(0, current - 10))
                return f"Brightness decreased to {max(0, current - 10)}%." if result.get("success") else "Couldn't decrease the brightness."
        
        # Mute/unmute
        if re.search(r"\bunmute\b", action_lower):
            from backend.tools.system import mute_audio
            result = mute_audio(False)
            return "Audio unmuted." if result.get("success") else "Couldn't unmute the audio."

        if re.search(r"\bmute\b", action_lower):
            from backend.tools.system import mute_audio
            result = mute_audio(True)
            return "Audio muted." if result.get("success") else "Couldn't mute the audio."
        
        if action_line.startswith("download "):
            return self._handle_download(action_line[len("download "):].strip())

        if action_line.startswith("bing search "):
            return self._handle_search_request(
                action_line[len("bing search "):].strip(),
                provider="bing",
                kind="web",
            )

        if action_line.startswith("google search "):
            return self._handle_search_request(
                action_line[len("google search "):].strip(),
                provider="auto",
                kind="web",
            )

        if action_line.startswith("youtube search "):
            return self._handle_youtube(action_line[len("youtube search "):].strip())

        # Search result X - open cached result in browser
        if action_line.startswith("search result "):
            result_num = action_line.replace("search result ", "").strip()
            return self._open_search_result(result_num)
        
        # Search more results - pagination
        if action_line in {"search more results", "more results"}:
            return self._show_more_results()
        
        # Download result X - download cached file
        if action_line.startswith("download result "):
            result_num = action_line.replace("download result ", "").strip()
            return self._download_search_result(result_num)

        # Web search
        if action_line.startswith("web_search ") or action_line.startswith("search "):
            query = action_line.replace("web_search", "", 1).replace("search", "", 1).strip()
            return self._handle_search_request(query, provider="auto", kind="web")
        
        # Screenshot (only take, don't open)
        if action_line == "take_screenshot":
            from backend.tools.screenshot import take_screenshot
            result = take_screenshot()
            if result.get("success"):
                return "Screenshot taken."
            return "Couldn't take the screenshot."
        
        # Open that / open downloaded file
        if action_line in {"open that", "open the file", "open downloaded", "open last download"}:
            if self._last_downloaded_path:
                import webbrowser
                webbrowser.open(f"file://{self._last_downloaded_path}")
                return f"Opened: {self._last_downloaded_path}"
            return "No recently downloaded file to open."
        
        # Take a picture (using camera app)
        if action_line == "take_picture":
            from backend.tools.screenshot import take_picture
            result = take_picture()
            if result.get("success"):
                return "Camera opened."
            return result.get("error", "Failed to open camera.")
        
        # Screenshot and open
        if action_line == "take_screenshot_and_open":
            from backend.tools.screenshot import take_screenshot, list_screenshots
            from backend.tools.apps import open_app
            
            # First try to open last screenshot if exists
            if self.last_screenshot_path:
                try:
                    open_app(self.last_screenshot_path)
                    return "Opened last screenshot."
                except Exception:
                    pass
            
            # Otherwise take new screenshot and open
            result = take_screenshot()
            if result.get("success"):
                path = result.get("path", "")
                if path:
                    self.last_screenshot_path = path
                    open_app(path)
                    return f"Screenshot saved and opened."
            return "Couldn't take the screenshot."
        
        # Just open last screenshot
        if action_line == "open_last_screenshot":
            import os as _os
            from backend.tools.screenshot import list_screenshots
            from backend.tools.apps import open_app
            
            # Check if we have a stored path
            if self.last_screenshot_path:
                try:
                    open_app(self.last_screenshot_path)
                    return "Opened last screenshot."
                except Exception:
                    pass
            
            # Otherwise get latest from list
            result = list_screenshots()
            if result.get("success") and result.get("files"):
                latest = result["files"][0]
                path = _os.path.join(result["dir"], latest)
                self.last_screenshot_path = path
                open_app(path)
                return f"Opened: {latest}"
            return "No screenshots found."
        
        # Take screenshot (just capture, store path)
        if action_line == "take_screenshot":
            from backend.tools.screenshot import take_screenshot
            result = take_screenshot()
            if result.get("success"):
                path = result.get("path", "")
                if path:
                    self.last_screenshot_path = path
                    return "Screenshot taken."
            return "Couldn't take the screenshot."
        
        # Delete screenshot (most recent)
        if action_line == "delete_screenshot":
            from backend.tools.screenshot import delete_screenshot
            result = delete_screenshot()
            if result.get("success"):
                return "Screenshot deleted."
            return "Couldn't delete the screenshot."
        
        # Delete all screenshots
        if action_line == "delete_all_screenshots":
            from backend.tools.screenshot import delete_all_screenshots
            result = delete_all_screenshots()
            if result.get("success"):
                count = result.get("deleted", 0)
                noun = "screenshot" if count == 1 else "screenshots"
                return f"Deleted {count} {noun}."
            return "Failed to delete screenshots."
        
        # List screenshots
        if action_line == "list_screenshots" or action_line == "list_screenshot":
            from backend.tools.screenshot import list_screenshots
            result = list_screenshots()
            if result.get("success"):
                files = result.get("files", [])
                count = result.get("count", 0)
                if count == 0:
                    return "No screenshots found."
                noun = "screenshot" if count == 1 else "screenshots"
                return f"Found {count} {noun}."
            return "Couldn't retrieve the screenshot list."
        
        # Open screenshot by name
        if action_line.startswith("open_screenshot ") or action_line.startswith("open "):
            filename = action_line.replace("open_screenshot", "").replace("open", "").strip()
            if filename:
                from backend.tools.screenshot import list_screenshots
                result = list_screenshots()
                if result.get("success"):
                    files = result.get("files", [])
                    # Try exact match or partial match
                    matched = [f for f in files if f == filename or filename in f]
                    if matched:
                        from backend.tools.apps import open_app
                        import os
                        path = os.path.join(result.get("dir", ""), matched[0])
                        open_app(path)
                        return f"Opened {matched[0]}."
                return f"Could not find screenshot: {filename}"
        
        # Window operations - browser tabs
        if action_line.startswith("window close_browser_tab"):
            from backend.tools.window import close_browser_tab
            result = close_browser_tab()
            return "Tab closed." if result.get("success") else "That didn't work."
        
        if "window switch_browser_tab" in action_line:
            from backend.tools.window import switch_browser_tab
            direction = "next" if "next" in action_line else "previous"
            result = switch_browser_tab(direction)
            return f"Switched to {direction} tab." if result.get("success") else "That didn't work."
        
        if action_line.startswith("window open_new_browser_tab"):
            from backend.tools.window import open_new_browser_tab
            result = open_new_browser_tab()
            return "New tab opened." if result.get("success") else "That didn't work."

        if action_line.startswith("window switch_to_browser_tab "):
            tab_number = action_line.replace("window switch_to_browser_tab", "").strip()
            if tab_number.isdigit():
                from backend.tools.window import switch_to_browser_tab
                result = switch_to_browser_tab(int(tab_number))
                return f"Switched to tab {tab_number}." if result.get("success") else "That didn't work."
        
        # Window operations - app control
        if action_line.startswith("window activate_app_by_name "):
            app_name = action_line.replace("window activate_app_by_name", "").strip()
            if app_name:
                from backend.tools.window import activate_app_by_name
                result = activate_app_by_name(app_name)
                return f"Switched to {app_name}." if result.get("success") else "That didn't work."
        
        if action_line.startswith("window minimize_app_by_name "):
            app_name = action_line.replace("window minimize_app_by_name", "").strip()
            if app_name:
                from backend.tools.window import minimize_app_by_name
                result = minimize_app_by_name(app_name)
                return f"Minimized {app_name}." if result.get("success") else "That didn't work."
        
        if action_line.startswith("window maximize_app_by_name "):
            app_name = action_line.replace("window maximize_app_by_name", "").strip()
            if app_name:
                from backend.tools.window import maximize_app_by_name
                result = maximize_app_by_name(app_name)
                return f"Maximized {app_name}." if result.get("success") else "That didn't work."
        
        if action_line.startswith("window switch_to_app"):
            from backend.tools.window import switch_to_app
            result = switch_to_app()
            return "Switched to next app." if result.get("success") else "That didn't work."
        
        if action_line.startswith("window switch_to_previous_app"):
            from backend.tools.window import switch_to_previous_app
            result = switch_to_previous_app()
            return "Switched to previous app." if result.get("success") else "That didn't work."

        if action_line == "window minimize_window":
            from backend.tools.window import minimize_window
            result = minimize_window()
            return "Window minimized." if result.get("success") else "That didn't work."

        if action_line == "window maximize_window":
            from backend.tools.window import maximize_window
            result = maximize_window()
            return "Window maximized." if result.get("success") else "That didn't work."

        if action_line == "window close_window":
            from backend.tools.window import close_window
            result = close_window()
            return "Window closed." if result.get("success") else "That didn't work."

        # System info
        if action_line.startswith("system_info") or "system info" in action_lower:
            metric = action_line.replace("system_info", "", 1).strip() or "summary"
            return self._format_system_info(metric)
        
        # Power commands
        if "shutdown" in action_lower:
            from backend.tools.system import shutdown_pc
            shutdown_pc()
            return "Shutting down."
        
        if "restart" in action_lower:
            from backend.tools.system import restart_pc
            restart_pc()
            return "Restarting."
        
        if "lock" in action_lower:
            from backend.tools.system import lock_pc
            lock_pc()
            return "Screen locked."

        if re.search(r"\bsleep\b", action_lower):
            from backend.tools.system import sleep_pc
            result = sleep_pc()
            return "Putting the PC to sleep." if result.get("success") else "Couldn't put the PC to sleep."
        
        # Unknown action
        return None
    
    def _handle_remember(self, text: str) -> str | None:
        """Check for explicit remember/forget commands and act on them. Returns response or None."""
        from backend.core.user_profile import get_profile, try_extract_remember, try_extract_forget
        profile = get_profile()

        result = try_extract_remember(text)
        if result:
            key, value = result
            profile.set(key, value)
            label = key.replace("_", " ")
            return f"Got it, Boss. I'll remember your {label} is {value}."

        key = try_extract_forget(text)
        if key:
            if profile.forget(key):
                return f"Done — I've forgotten your {key.replace('_', ' ')}, Boss."
            return f"I don't have anything stored for '{key.replace('_', ' ')}', Boss."

        # "what do you know about me" / "show my profile"
        tl = text.lower().strip()
        if any(p in tl for p in ("what do you know about me", "show my profile", "my profile", "what have you remembered")):
            prefs = profile.all()
            if not prefs:
                return "I don't have any preferences saved for you yet, Boss."
            lines = [f"  - {k.replace('_', ' ')}: {v}" for k, v in prefs.items()]
            return "Here's what I know about you, Boss:\n" + "\n".join(lines)

        return None

    def _handle_chat(self, query: str) -> str:
        """Handle general conversation."""
        # Check for remember/forget before passing to chatbot
        remember_response = self._handle_remember(query)
        if remember_response is not None:
            return remember_response
        try:
            response = self.chatbot.chat(query, stream=False)
            return response if response else "I didn't get a response. Please try again."
        except Exception as e:
            logger.exception("Chatbot error")
            return "Something went wrong. Please try again."


# Factory function
def create_agent(config: Optional[Dict] = None) -> FridayAgent:
    """Create and return a FridayAgent instance."""
    return FridayAgent(config)
