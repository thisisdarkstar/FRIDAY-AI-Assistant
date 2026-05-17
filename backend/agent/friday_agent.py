"""
Unified Agent for FRIDAY AI

This module provides the main agent that orchestrates all capabilities:
- Intent classification
- Tool execution
- Guarded local tool orchestration
- Simple chatbot for general conversation
"""

import os
import logging
import re
import shlex
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any, Optional, List, Generator, Iterator

from backend.utils.intent_router import (
    SimpleIntentRoute,
    route_simple_intents,
    is_negated_command,
)
from backend.utils.voice_phrases import (
    CONFIRMATION_AFFIRMATIVE as _CONFIRMATION_AFFIRMATIVE,
    CONFIRMATION_NEGATIVE as _CONFIRMATION_NEGATIVE,
)
from backend.utils.response_formatting import (
    clean_action_label as _format_clean_action_label,
    ensure_sentence as _format_ensure_sentence,
    friendly_error_response as _format_friendly_error_response,
    join_action_responses as _format_join_action_responses,
    polish_action_response as _format_polish_action_response,
)
from backend.utils.friday_logging import get_request_id
from backend.agent.constants import (
    CONFIRMATION_TOOL_LABELS as _CONFIRMATION_TOOL_LABELS,
    CONVERSATIONAL_MODES as _CONVERSATIONAL_MODES,
    ORDINAL_INDEX as _ORDINAL_INDEX,
)
from backend.agent.workflows.screenshots import (
    dispatch_legacy_screenshot_action as _workflow_dispatch_legacy_screenshot_action,
    handle_screenshot as _workflow_handle_screenshot,
    list_screenshots_summary as _workflow_list_screenshots_summary,
)
from backend.agent.workflows.local_io import (
    handle_clipboard as _workflow_handle_clipboard,
    handle_download as _workflow_handle_download,
    handle_files as _workflow_handle_files,
)
from backend.agent.workflows.search import (
    handle_realtime as _workflow_handle_realtime,
    handle_search_request as _workflow_handle_search_request,
    handle_youtube as _workflow_handle_youtube,
)
from backend.agent.workflows.code import (
    clean_code_paste_prompt as _workflow_clean_code_paste_prompt,
    code_preview as _workflow_code_preview,
    code_request_prefers_file as _workflow_code_request_prefers_file,
    code_request_prefers_paste as _workflow_code_request_prefers_paste,
    handle_code as _workflow_handle_code,
    handle_code_file as _workflow_handle_code_file,
    handle_code_paste as _workflow_handle_code_paste,
)
from backend.agent.workflows.daily import (
    handle_memory_recall as _workflow_handle_memory_recall,
    handle_reminder as _workflow_handle_reminder,
    handle_time as _workflow_handle_time,
    handle_weather as _workflow_handle_weather,
)
from backend.agent.workflows.system import (
    dispatch_legacy_system_action as _workflow_dispatch_legacy_system_action,
    handle_system as _workflow_handle_system,
)
from backend.agent.workflows.automation import (
    dispatch_legacy_automation_action as _workflow_dispatch_legacy_automation_action,
    handle_automation as _workflow_handle_automation,
)
from backend.agent.workflows.app_control import (
    dispatch_legacy_app_action as _workflow_dispatch_legacy_app_action,
    dispatch_legacy_window_action as _workflow_dispatch_legacy_window_action,
)
from backend.agent.workflows.writing import (
    generate_for_typing as _workflow_generate_for_typing,
    handle_content as _workflow_handle_content,
)
from backend.agent.workflows.brain import (
    action_matches_query as _workflow_action_matches_query,
    dispatch_brain_detail as _workflow_dispatch_brain_detail,
    dispatch_or_legacy as _workflow_dispatch_or_legacy,
    execute_action as _workflow_execute_action,
    execute_canonical_brain_action as _workflow_execute_canonical_brain_action,
    handle_brain_actions as _workflow_handle_brain_actions,
    handle_with_llm as _workflow_handle_with_llm,
    validate_llm_actions as _workflow_validate_llm_actions,
)

logger = logging.getLogger(__name__)

_PARALLEL_SAFE_ACTIONS = frozenset({
    "open_app", "close_app", "open_url",
    "system_mute", "system_unmute", "system_increase_volume",
    "system_decrease_volume", "system_adjust_volume",
    "system_increase_brightness", "system_decrease_brightness", "system_adjust_brightness",
})

# Module-level store so both the voice agent and text agent share state.
# Updated by process() for every meaningful response; used by READ_FULL_RESPONSE.
_last_meaningful_response: str = ""

# Short-term action context - tracks the last executed canonical action so that
# follow-up phrases like "here also" / "this too" can repeat the right action.
# Schema: {"action": str, "at": float (epoch seconds)} or {}
_last_action_context: dict = {}
_LAST_ACTION_TTL_S: float = 60.0

# Follow-up phrases that mean "repeat last action at cursor / here"
_REPEAT_HERE_PHRASES: frozenset = frozenset({
    "here also", "here too", "this too", "same here", "here as well",
    "do it here", "do the same here", "do it here too", "paste it here",
    "type it here", "put it here", "write it here",
})

class FridayAgent:
    """
    Main unified agent for FRIDAY AI.
    
    Orchestrates all capabilities:
    - Intent classification
    - Direct tool execution
    - Guarded local tool orchestration
    - Simple chatbot for general conversation
    """
    
    def __init__(self, config: Optional[Dict] = None):
        # Merge provided config with LLM config
        from backend.config import get_llm_config
        from backend.agent.tool_dispatcher import ToolDispatcher
        from backend.core.assistant_state import get_assistant_state
        from backend.core.interaction_session import InteractionSession
        from backend.core.session_memory import get_session_memory
        
        self.llm_config = get_llm_config()
        self._mem = get_session_memory()
        self.interactions = InteractionSession()
        self.assistant_state = get_assistant_state()
        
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
        self._pending_client_llm_context: Optional[Dict[str, Any]] = None
        
        if config:
            self.config.update(config)
        
        self._init_components()
        self.dispatcher = ToolDispatcher(self)
        self._briefing_delivered: bool = False

        # Pending follow-up questions live in InteractionSession.  Compatibility
        # properties named _pending_* are kept below for older tests/callers.
    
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

    @staticmethod
    def _clean_action_label(label: str) -> str:
        return _format_clean_action_label(label)

    @staticmethod
    def _ensure_sentence(text: str) -> str:
        return _format_ensure_sentence(text)

    @classmethod
    def _friendly_error_response(cls, error: object, *, context: str = "action") -> str:
        return _format_friendly_error_response(error, context=context)

    @classmethod
    def _polish_action_response(cls, response: object) -> str:
        return _format_polish_action_response(response)

    @classmethod
    def _join_action_responses(cls, responses: List[str]) -> str:
        return _format_join_action_responses(responses)

    def has_pending_confirmation(self) -> bool:
        return self.interactions.has_pending("confirmation")

    def has_pending_code_destination(self) -> bool:
        return self.interactions.has_pending("code_destination")

    def has_pending_interaction(self) -> bool:
        return self.interactions.has_pending()

    @property
    def _pending_confirmation(self) -> Optional[str]:
        """Compatibility shim; InteractionSession is the runtime state."""
        pending = self.interactions.get()
        if pending and pending.interaction_type == "confirmation":
            return str(pending.payload.get("action") or "").strip() or None
        return None

    @_pending_confirmation.setter
    def _pending_confirmation(self, action: Optional[str]) -> None:
        if not action:
            pending = self.interactions.get()
            if pending and pending.interaction_type == "confirmation":
                self.interactions.clear()
            return
        action_text = str(action).strip()
        parts = action_text.split(" ", 2)
        category_prefixes = {"system", "screenshot", "files", "download", "window", "clipboard", "automation"}
        if len(parts) >= 2 and parts[0] in category_prefixes:
            tool_name = parts[1]
            args = parts[2] if len(parts) >= 3 else ""
        else:
            tool_name = parts[0] if parts else "that action"
            args = " ".join(parts[1:])
        prompt = self._confirmation_prompt(tool_name or "that action", args)
        self.interactions.set_confirmation(prompt, action_text, tool_name=tool_name, args=args)

    @property
    def _pending_code_destination(self) -> Optional[str]:
        """Compatibility shim; InteractionSession is the runtime state."""
        pending = self.interactions.get()
        if pending and pending.interaction_type == "code_destination":
            return str(pending.payload.get("query") or "").strip() or None
        return None

    @_pending_code_destination.setter
    def _pending_code_destination(self, query: Optional[str]) -> None:
        if not query:
            pending = self.interactions.get()
            if pending and pending.interaction_type == "code_destination":
                self.interactions.clear()
            return
        query_text = str(query).strip()
        prompt = (
            "Should I paste the code here, or create a script file? "
            'Say "paste here" or "create file".'
        )
        self.interactions.set_code_destination(prompt, query_text)

    @classmethod
    def parse_code_destination_response(cls, text: str) -> Optional[str]:
        """Return paste/file/cancel for a pending code destination choice."""
        normalized = cls._normalize_confirmation_text(text)
        if not normalized:
            return None

        if normalized in _CONFIRMATION_NEGATIVE or normalized in {
            "cancel", "cancel it", "stop", "stop it", "nevermind", "never mind",
        }:
            return "cancel"

        if normalized in {"save", "save it", "save file", "create", "create it", "write file"}:
            return "file"

        if re.search(
            r"\b(?:create|make|write|save|put|store)\s+(?:it\s+|the\s+code\s+)?"
            r"(?:in|into|to|as)?\s*(?:a\s+|an\s+|the\s+)?(?:new\s+)?(?:script\s+)?file\b|"
            r"\b(?:create|make|write|save)\s+(?:a\s+|an\s+|the\s+)?(?:new\s+)?file\b|"
            r"\b(?:file|script file|code file|save file|create file|write file)\b",
            normalized,
        ):
            return "file"

        if re.search(
            r"\b(?:paste|type|insert|write|put)\s+(?:it\s+|the\s+code\s+)?"
            r"(?:here|at\s+(?:the\s+)?cursor|in\s+(?:this\s+)?editor|into\s+(?:this\s+)?editor)\b|"
            r"\b(?:paste here|type here|insert here|write here|here|cursor|editor|current editor|"
            r"at cursor|at the cursor|in editor|into editor|this window|current window)\b",
            normalized,
        ):
            return "paste"

        return None

    def _describe_confirmation_action(self, tool_name: str, args: str = "") -> str:
        target = self._confirmation_target(tool_name, args)
        label_template = _CONFIRMATION_TOOL_LABELS.get(tool_name, tool_name.replace("_", " "))
        if "{target}" in label_template:
            target = target or "that"
            return label_template.format(target=target)
        return label_template

    @staticmethod
    def _confirmation_target(tool_name: str, args: str = "") -> str:
        target = (args or "").strip()
        if tool_name in {"delete_file", "write_file"} and target:
            try:
                for part in shlex.split(target):
                    if "=" not in part:
                        continue
                    key, value = part.split("=", 1)
                    if key in {"file_path", "path"} and value.strip():
                        return value.strip().strip("'\"")
            except Exception:
                logger.debug("Could not parse confirmation args for %s: %s", tool_name, args)

            content_marker = re.search(r"\s+content=", target)
            if content_marker:
                target = target[:content_marker.start()].strip()
            for prefix in ("file_path=", "path="):
                if target.startswith(prefix):
                    target = target[len(prefix):].strip()
                    break
        return target.strip().strip("'\"")

    def _confirmation_preview_data(self, tool_name: str, args: str = "") -> Optional[Dict[str, Any]]:
        if tool_name != "delete_file":
            return None

        target = self._confirmation_target(tool_name, args)
        if not target:
            return None

        try:
            from backend.tools.files import preview_delete_file

            return preview_delete_file(target)
        except Exception:
            logger.debug("Could not build confirmation preview for %s", tool_name, exc_info=True)
            return None

    @staticmethod
    def _format_confirmation_preview(preview: Optional[Dict[str, Any]]) -> str:
        if not preview:
            return ""

        if not preview.get("success"):
            error = str(preview.get("error") or "").strip()
            return f" Preview failed: {error}." if error else ""

        if preview.get("is_dir"):
            direct_count = int(preview.get("child_count") or 0)
            total_entries = int(preview.get("total_entries") or 0)
            sample_children = [
                str(name).strip()
                for name in (preview.get("sample_children") or [])
                if str(name).strip()
            ][:3]
            detail = (
                f" Preview: folder with {direct_count} direct item(s) "
                f"and {total_entries} total item(s)"
            )
            if sample_children:
                detail += f", including {', '.join(sample_children)}"
            return f"{detail}."

        size = preview.get("size")
        if isinstance(size, int):
            return f" Preview: file size is {size} byte(s)."
        return ""

    def _confirmation_prompt(
        self,
        tool_name: str,
        args: str = "",
        *,
        preview: Optional[Dict[str, Any]] = None,
    ) -> str:
        action_label = self._describe_confirmation_action(tool_name, args)
        preview_text = self._format_confirmation_preview(preview)
        return (
            f"I can {action_label}, but I need your confirmation first."
            f"{preview_text} "
            "Say yes to continue, or no to cancel."
        )

    def _confirmation_cancelled_response(self) -> str:
        return "Cancelled. I won't do that."

    def _code_destination_prompt(self, query: str) -> str:
        prompt = (
            "Should I paste the code here, or create a script file? "
            'Say "paste here" or "create file".'
        )
        self.interactions.set_code_destination(prompt, query.strip())
        return prompt

    def _code_destination_cancelled_response(self) -> str:
        return "Cancelled. I won't write that code."

    def _handle_confirmation_required(self, raw_result: str, pending_action: str) -> str:
        payload = raw_result[len("CONFIRMATION_REQUIRED:"):].strip()
        tool_name, _, args = payload.partition(":")
        tool_name = tool_name.strip()
        preview = self._confirmation_preview_data(tool_name, args)
        prompt = self._confirmation_prompt(tool_name, args, preview=preview)
        self.interactions.set_confirmation(
            prompt,
            pending_action,
            tool_name=tool_name,
            args=args,
            preview=preview,
        )
        return prompt

    def _is_chat_intent(self, intent_name: str) -> bool:
        if not intent_name:
            return False
        return intent_name in _CONVERSATIONAL_MODES or intent_name in {
            "chat",
            "chat_low_confidence",
            "negated_command",
        }

    def _remember_interaction(self, user_input: str, response: str, intent_name: str) -> None:
        if not user_input or not response or self._is_chat_intent(intent_name):
            return
        if response in {"FRIDAY_SLEEP", "Reading the full response.", "There is no previous response to read."}:
            return
        try:
            self._mem.commit_interaction(user_input, response)
        except Exception as exc:
            logger.debug("[FridayAgent] Could not commit interaction to memory: %s", exc)

    def _remember_repeatable_action(self, user_input: str, response: str, intent_name: str) -> None:
        if not self._is_repeatable_intent(intent_name):
            return
        if self.pending_interaction_snapshot():
            return
        try:
            self.assistant_state.record_repeatable_action(
                query=user_input,
                response=response,
                intent=intent_name,
            )
        except Exception as exc:
            logger.debug("[FridayAgent] Could not record repeatable action: %s", exc)
        # Update short-term action context for follow-up phrase resolution.
        _SKIP_CONTEXT_INTENTS = frozenset({"FRIDAY_SLEEP", "READ_FULL_RESPONSE", "negated_command"})
        if intent_name and intent_name not in _SKIP_CONTEXT_INTENTS:
            import time as _time
            global _last_action_context
            _last_action_context = {"action": intent_name, "at": _time.monotonic()}

    def _resolve_followup_phrase(self, user_input: str) -> Optional[str]:
        """Detect follow-up phrases and replay the last cached action if still fresh."""
        import time as _time
        normalized = user_input.strip().lower()
        if normalized not in _REPEAT_HERE_PHRASES:
            return None
        ctx = _last_action_context
        if not ctx:
            return None
        age = _time.monotonic() - ctx.get("at", 0.0)
        if age > _LAST_ACTION_TTL_S:
            return None
        last_action = ctx["action"]
        logger.info("[followup] Repeating last action %r for %r (age %.1fs)", last_action, user_input, age)
        result = self._dispatch_or_legacy(last_action)
        if result is None:
            result = self._execute_action(last_action)
        return result

    def _is_repeatable_intent(self, intent_name: str) -> bool:
        if not intent_name or self._is_chat_intent(intent_name) or intent_name == "daily_workflow":
            return False

        allowed_exact = {
            "screenshot take_screenshot",
            "screenshot take_and_open_screenshot",
            "screenshot describe_screen",
            "screenshot open_latest_screenshot",
            "screenshot list_screenshots",
            "system get_time",
            "system system_info summary",
            "system system_info cpu",
            "system system_info memory",
            "system system_info battery",
            "window get_active_window",
            "window focus_address_bar",
            "window copy_current_url",
            "clipboard read_clipboard",
            "clipboard clipboard_history",
        }
        allowed_prefixes = (
            "open_app ",
            "open_url ",
            "search ",
            "download download_from_query ",
            "download find_download_candidates ",
            "screenshot open_screenshot_index ",
            "system adjust_volume ",
            "system increase_volume",
            "system decrease_volume",
            "system adjust_brightness ",
            "system increase_brightness",
            "system decrease_brightness",
            "system get_weather ",
            "window switch_browser_tab ",
            "window switch_to_browser_tab ",
            "window open_new_browser_tab",
            "window get_active_window",
            "window reload_tab",
            "window browser_back",
            "window browser_forward",
            "window browser_find_text ",
            "window browser_zoom ",
        )

        actions = [part.strip() for part in intent_name.split(",") if part.strip()]
        if not actions:
            return False
        return all(action in allowed_exact or action.startswith(allowed_prefixes) for action in actions)

    def _client_llm_enabled(self) -> bool:
        """Return True when optional browser-side chat fallback is enabled."""
        return bool(getattr(self.llm_config, "use_chrome_gemini_nano", False))

    def _prepare_client_llm_response(self, query: str, *, source: str = "text") -> str:
        """Queue a safe client-side LLM chat request for process_envelope()."""
        from datetime import datetime

        now = datetime.now()
        try:
            recent_messages = [
                dict(message)
                for message in self._mem.context_messages[1:]
                if message.get("role") in {"user", "assistant"}
            ][-2:]
        except Exception:
            recent_messages = []

        self._pending_client_llm_context = {
            "provider": "chrome-gemini-nano",
            "mode": "chat",
            "system": (
                "You are FRIDAY, a concise Windows assistant. "
                "Call the user Boss when it feels natural. "
                "Do not claim you performed computer actions. "
                "Keep answers to two short paragraphs unless asked otherwise."
            ),
            "messages": recent_messages,
            "query": query,
            "source": source,
            "metadata": {
                "date": now.strftime("%A, %B %d, %Y"),
                "time": now.strftime("%I:%M %p"),
            },
        }
        return "I'll answer that in the browser."

    def record_client_llm_result(
        self,
        *,
        query: str,
        response: str,
        provider: str = "chrome-gemini-nano",
        status: str = "completed",
        source: str = "client_llm",
        request_id: str = "",
    ) -> Dict[str, Any]:
        """Persist a browser-side LLM response back into normal FRIDAY state."""
        intent_name = f"client_llm {provider}".strip()
        response_text = self._polish_action_response(response)

        global _last_meaningful_response
        if status == "completed" and response_text:
            _last_meaningful_response = response_text
            self._remember_interaction(query, response_text, intent_name)

        envelope = self.build_response_envelope(
            query,
            response_text,
            intent_name if status == "completed" else "client_llm_error",
            source=source,
            request_id=request_id,
        )
        if status != "completed":
            envelope["status"] = "failed"
        envelope["client_llm_provider"] = provider
        return envelope

    def clear_pending_interaction(self) -> None:
        self.interactions.clear()

    def pending_interaction_snapshot(self) -> Optional[Dict[str, Any]]:
        pending = self.interactions.get(include_expired=True)
        if pending and pending.is_expired():
            self.clear_pending_interaction()
            return None
        return self.interactions.snapshot()

    def _try_app_context_override(self, user_input: str) -> str | None:
        """Return a response if user_input is a known app-context command, else None."""
        try:
            from backend.agent.workflows.app_context import (
                resolve_app_command,
                dispatch_app_context_command,
            )
            result = resolve_app_command(user_input)
            if result is not None:
                return dispatch_app_context_command(result)
        except Exception:
            pass
        return None

    def _handle_pending_session(self, user_input: str, return_intent: bool):
        pending = self.interactions.get(include_expired=True)
        if not pending:
            return None

        if self._normalize_confirmation_text(user_input) in {
            "what can i say",
            "what can i say here",
            "what should i say",
            "what are my options",
            "show voice commands",
            "voice commands",
            "voice help",
            "command help",
        }:
            response = self._command_discovery_response()
            if return_intent:
                return response, "daily_workflow"
            return response

        if self._normalize_confirmation_text(user_input) in {
            "what are you waiting for",
            "what are you waiting on",
            "repeat the question",
            "repeat pending",
            "what do you need",
        }:
            response = self._handle_daily_workflow("what are you waiting for") or self._pending_retry_prompt(pending)
            if return_intent:
                return response, "daily_workflow"
            return response

        resolution = self.interactions.resolve(user_input)
        if resolution.expired:
            response = "That pending request expired. Please ask again."
            if return_intent:
                return response, "interaction_expired"
            return response

        if not resolution.matched:
            response = self._pending_retry_prompt(pending)
            if return_intent:
                return response, f"{pending.interaction_type}_pending"
            return response

        if pending.interaction_type == "confirmation":
            action = str(pending.payload.get("action") or "").strip()
            self.clear_pending_interaction()

            if resolution.choice_id == "yes":
                response = self._dispatch_or_legacy(action, confirmed=True)
                if response is None:
                    response = self._execute_action(action, confirmed=True)
                response = self._polish_action_response(response)
                self._remember_interaction(user_input, response, "confirmed")
                if return_intent:
                    return response, "confirmed"
                return response

            response = self._confirmation_cancelled_response()
            self._remember_interaction(user_input, response, "cancelled")
            if return_intent:
                return response, "cancelled"
            return response

        if pending.interaction_type == "action_plan_confirmation":
            actions = [
                str(action).strip()
                for action in (pending.payload.get("actions") or [])
                if str(action).strip()
            ]
            self.clear_pending_interaction()

            if resolution.cancelled:
                response = "Cancelled. I won't run that plan."
                self._remember_interaction(user_input, response, "plan_cancelled")
                if return_intent:
                    return response, "plan_cancelled"
                return response

            response = self._execute_action_plan(actions)
            response = self._polish_action_response(response)
            self._remember_interaction(user_input, response, "plan_confirmed")
            if return_intent:
                return response, "plan_confirmed"
            return response

        if pending.interaction_type == "code_destination":
            query = str(pending.payload.get("query") or "").strip()
            self.clear_pending_interaction()

            if resolution.choice_id == "paste":
                response = self._handle_code_paste(query)
                response = self._polish_action_response(response)
                self._remember_interaction(user_input, response, "code_paste_confirmed")
                if return_intent:
                    return response, "code_paste_confirmed"
                return response

            if resolution.choice_id == "file":
                response = self._handle_code_file(query)
                response = self._polish_action_response(response)
                self._remember_interaction(user_input, response, "code_file_confirmed")
                if return_intent:
                    return response, "code_file_confirmed"
                return response

            response = self._code_destination_cancelled_response()
            self._remember_interaction(user_input, response, "code_cancelled")
            if return_intent:
                return response, "code_cancelled"
            return response

        if pending.interaction_type == "reminder_cancel_choice":
            reminder_id = str(resolution.choice_id or "").strip()
            matches = list(pending.payload.get("matches") or [])
            self.clear_pending_interaction()

            if reminder_id == "cancel":
                response = "Cancelled. I won't change your reminders."
                self._remember_interaction(user_input, response, "reminder_cancelled")
                if return_intent:
                    return response, "reminder_cancelled"
                return response

            target = next((item for item in matches if str(item.get("id")) == reminder_id), None)
            if not target:
                response = "That reminder is no longer available."
                if return_intent:
                    return response, "reminder_cancel_failed"
                return response

            from backend.tools.reminders import cancel_reminder

            if cancel_reminder(reminder_id):
                response = f"Cancelled reminder: {target.get('message', 'reminder')}."
                self._remember_interaction(user_input, response, "reminder_cancelled")
            else:
                response = "That reminder is no longer available."
            if return_intent:
                return response, "reminder_cancelled"
            return response

        if pending.interaction_type in {"folder_location_choice", "folder_name_and_location"}:
            folder_name = str(pending.payload.get("folder_name") or "").strip()
            self.clear_pending_interaction()

            if resolution.cancelled:
                response = "Cancelled. I won't create any folder."
                self._remember_interaction(user_input, response, "folder_cancelled")
                if return_intent:
                    return response, "folder_cancelled"
                return response

            from backend.agent.workflows.local_io import _NAMED_DIRS, _resolve_location
            from backend.tools.files import create_directory

            location_id = str(resolution.choice_id or "").strip().lower()

            # If no name was provided at all, parse it from user_input
            if not folder_name:
                loc_match = re.search(
                    r"\s+(?:in|on|at|inside|under)\s+(.+)$",
                    user_input.strip(),
                    re.IGNORECASE,
                )
                if loc_match:
                    folder_name = user_input[: loc_match.start()].strip()
                    location_id = loc_match.group(1).strip().lower()
                else:
                    folder_name = user_input.strip()
                    location_id = "downloads"

            if not folder_name:
                response = "I still need a folder name. Please say: 'create folder MyName in Downloads'."
                if return_intent:
                    return response, "folder_name_missing"
                return response

            parent = _NAMED_DIRS.get(location_id) or _resolve_location(location_id)
            if parent is None:
                parent = _NAMED_DIRS["downloads"]

            target = str(parent / folder_name)
            result = create_directory(target)
            if result.get("success"):
                response = f"Created folder '{folder_name}' in {parent.name}."
            else:
                response = self._friendly_error_response(result.get("error"))
            self._remember_interaction(user_input, response, "folder_created")
            if return_intent:
                return response, "folder_created"
            return response

        return None

    def _pending_retry_prompt(self, pending) -> str:
        labels = [choice.label for choice in getattr(pending, "choices", [])]
        if labels:
            return f"Please choose: {', '.join(labels)}."
        return pending.prompt or "Please answer the pending question."

    def build_response_envelope(
        self,
        user_input: str,
        response: str,
        intent_name: str,
        *,
        source: str = "text",
        request_id: str = "",
        client_llm: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        pending = self.pending_interaction_snapshot()
        response_text = str(response or "")
        status = "completed"
        if client_llm:
            status = "client_llm_required"
        elif pending:
            status = "needs_input"
        elif intent_name in {"cancelled", "code_cancelled"}:
            status = "cancelled"
        elif intent_name == "error" or response_text.lower().startswith(("error:", "i encountered an error")):
            status = "failed"

        choices = list(pending.get("choices", [])) if pending else []
        speech = "" if client_llm else self._voice_speech_text(response_text, status=status)
        artifacts = self._current_artifacts_for_response(intent_name)
        current_request_id = request_id or get_request_id()
        if current_request_id == "-":
            current_request_id = ""

        envelope = {
            "text": response_text,
            "display": "Thinking..." if client_llm else response_text,
            "speech": speech,
            "intent": intent_name,
            "status": status,
            "source": source,
            "request_id": current_request_id,
            "pending": pending,
            "requires_reply": status == "needs_input",
            "interaction_type": pending.get("type") if pending else None,
            "choices": choices,
            "artifacts": artifacts,
        }
        if client_llm:
            envelope["client_llm"] = client_llm
        self.assistant_state.record_event(
            "client_llm_requested" if client_llm else "interaction",
            query=user_input,
            response=response_text,
            intent=intent_name,
            status=status,
            source=source,
            request_id=current_request_id,
        )
        for artifact in artifacts:
            if artifact.get("source") == "state":
                continue
            self.assistant_state.record_artifact(
                artifact.get("kind", "artifact"),
                artifact.get("data", {}),
                label=artifact.get("label", ""),
            )
        return envelope

    def process_envelope(self, user_input: str, source: str = "text") -> Dict[str, Any]:
        request_id = get_request_id()
        self._pending_client_llm_context = None
        started_at = time.perf_counter()
        response, intent_name = self.process(user_input, source=source, return_intent=True)
        processed_at = time.perf_counter()
        client_llm = self._pending_client_llm_context
        self._pending_client_llm_context = None
        if client_llm:
            intent_name = "client_llm_required"
            response = ""

        envelope = self.build_response_envelope(
            user_input,
            response,
            intent_name,
            source=source,
            request_id=request_id,
            client_llm=client_llm,
        )

        finished_at = time.perf_counter()
        envelope["timing"] = {
            "process_ms": round((processed_at - started_at) * 1000, 2),
            "envelope_ms": round((finished_at - processed_at) * 1000, 2),
            "total_ms": round((finished_at - started_at) * 1000, 2),
        }
        return envelope

    def _voice_speech_text(self, text: str, *, status: str = "completed") -> str:
        cleaned = re.sub(r"\s+", " ", str(text or "")).strip()
        if not cleaned:
            return ""
        if status == "needs_input":
            return cleaned

        # Voice responses are already a curated speech channel.  Do not clip
        # normal long answers to the first sentence here; that made playback
        # appear to stop after one line even though TTS was working correctly.
        if "```" in cleaned or re.search(
            r"\b(?:def|class|function|const|let|var|import|return)\b",
            cleaned,
        ):
            try:
                from backend.core.tts import prepare_text_for_tts

                return prepare_text_for_tts(cleaned, summarize=True)
            except Exception:
                return "The code is ready. Say 'read the full response' if you'd like to hear the details."

        try:
            from backend.core.tts import clean_for_tts

            return clean_for_tts(cleaned)
        except Exception:
            return cleaned

    def _current_artifacts_for_response(self, intent_name: str) -> List[Dict[str, Any]]:
        artifacts: List[Dict[str, Any]] = []
        if intent_name.startswith("search") and self._last_search_results:
            artifacts.append({
                "kind": "search",
                "label": self._last_search_query or "Search results",
                "data": {
                    "query": self._last_search_query,
                    "count": len(self._last_search_results),
                    "results": self._last_search_results[:5],
                },
            })
        if intent_name.startswith("download") and self._last_downloaded_path:
            artifacts.append({
                "kind": "download",
                "label": self._last_downloaded_path,
                "data": {"path": self._last_downloaded_path},
            })
        if intent_name.startswith("screenshot") and self.last_screenshot_path:
            artifacts.append({
                "kind": "screenshot",
                "label": self.last_screenshot_path,
                "data": {"path": self.last_screenshot_path},
            })
        if intent_name.startswith("code_file"):
            for artifact in self.assistant_state.snapshot().get("artifacts", []):
                if artifact.get("kind") == "code":
                    artifacts.append({
                        "kind": "code",
                        "label": artifact.get("label") or "Generated code",
                        "data": artifact.get("data") or {},
                        "source": "state",
                    })
                    break
        return artifacts

    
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
          1. Deterministic regex routing - fast, no LLM, handles the majority of commands.
          2. Brain classification (model.py) - guarded deterministic + LLM semantic fallback.
             Routes by mode: greeting→chat, capability_query→capabilities list,
             conversational→chat, direct_command/multi→tool execution.
          3. LLM handler - only for genuinely ambiguous queries that slipped through.

        Args:
            user_input: Raw user input string.
            source: Input source, "text" or "voice" - affects normalization.
            return_intent: If True, returns (response, intent_name) tuple.
            stream: If True, returns a generator of speakable chunks.
        """
        if stream:
            self._last_source = source
            self._mem.last_source = source

            pending_result = self._handle_pending_session(user_input, return_intent)
            if pending_result is not None:
                return self._stream_response_chunks(pending_result), ""

            daily_response = self._handle_daily_workflow(user_input)
            if daily_response is not None:
                return self._stream_response_chunks(daily_response), "daily_workflow"

            app_ctx = self._try_app_context_override(user_input)
            if app_ctx is not None:
                return self._stream_response_chunks(app_ctx), "app_context"

            routes = route_simple_intents(user_input, source=source)
            if routes:
                response = self._handle_deterministic_routes(routes, confirmed=False)
                intent_name = ", ".join(route.canonical_action for route in routes)
                return self._stream_response_chunks(response), intent_name

            if is_negated_command(user_input):
                intent_name = "negated_command"
                return self._stream_response_chat(user_input), intent_name

            detail = self._classify_with_brain(user_input)
            if detail is not None:
                response, intent_name = self._dispatch_brain_detail(user_input, detail, source=source)
            else:
                response = self._handle_with_llm(user_input, source=source)
                intent_name = "llm_fallback"

            response = self._polish_action_response(response)
            return self._stream_response_chunks(response), intent_name

        # Store source for speech optimization
        self._last_source = source
        self._mem.last_source = source

        pending_result = self._handle_pending_session(user_input, return_intent)
        if pending_result is not None:
            return pending_result

        try:
            daily_response = self._handle_daily_workflow(user_input)
            if daily_response is not None:
                if return_intent:
                    return daily_response, "daily_workflow"
                return daily_response

            # 0. App-context override - instant hotkey dispatch for context-aware
            #    commands ("next tab" in Chrome, "run" in VS Code, etc.)
            app_ctx = self._try_app_context_override(user_input)
            if app_ctx is not None:
                if return_intent:
                    return app_ctx, "app_context"
                return app_ctx

            # 1a. Follow-up context resolution - "here also", "this too", etc.
            followup_response = self._resolve_followup_phrase(user_input)
            if followup_response is not None:
                response = self._polish_action_response(followup_response)
                self._remember_interaction(user_input, response, "followup_repeat")
                if return_intent:
                    return response, "followup_repeat"
                return response

            # 1. Deterministic routing - no LLM needed for well-formed commands
            routes = route_simple_intents(user_input, source=source)
            if routes:
                response = self._handle_deterministic_routes(routes, confirmed=False)
                intent_name = ", ".join(route.canonical_action for route in routes)
            else:
                # Guard: "don't open Chrome", "never close that" - send to chat, don't execute.
                # This comes after deterministic routing because reminder cancellation
                # commands intentionally begin with words like "cancel" and are handled
                # safely inside route_simple_intents().
                if is_negated_command(user_input):
                    response = self._handle_chat(user_input)
                    if return_intent:
                        return response, "negated_command"
                    return response

                # 2. Brain classification - returns ClassificationDetail with mode + actions
                detail = self._classify_with_brain(user_input)
                if detail is not None:
                    response, intent_name = self._dispatch_brain_detail(user_input, detail, source=source)
                else:
                    # 3. Brain unavailable - fall back to LLM handler directly
                    response = self._handle_with_llm(user_input, source=source)
                    intent_name = "llm_fallback"

            response = self._polish_action_response(response)

            # Track the last meaningful response so "read the full response"
            # works from both voice and text command paths.
            global _last_meaningful_response
            _META_RESPONSES = frozenset({
                "Reading the full response.",
                "There is no previous response to read.",
                "FRIDAY_SLEEP",
            })
            if response and response not in _META_RESPONSES:
                _last_meaningful_response = response
                logger.debug("[process] Stored last_meaningful_response (%d chars)", len(response))

            self._remember_interaction(user_input, response, intent_name)
            self._remember_repeatable_action(user_input, response, intent_name)

            if return_intent:
                return response, intent_name
            return response
        except Exception as e:
            logger.exception("Error processing intent")
            err_str = str(e).lower()
            if any(k in err_str for k in ("connection", "timeout", "network", "refused", "unreachable")):
                err_msg = (
                    "I'm having trouble connecting to my services right now, Boss. "
                    "Direct commands like 'open chrome', 'screenshot', 'what's the time', "
                    "or 'set a reminder' still work while the connection is restored."
                )
            elif any(k in err_str for k in ("quota", "rate limit", "429")):
                err_msg = (
                    "My language model is rate-limited right now, Boss. "
                    "Direct commands still work - try one while it recovers."
                )
            else:
                err_msg = self._friendly_error_response(e)
            if return_intent:
                return err_msg, "error"
            return err_msg

    def _handle_deterministic_routes(self, routes: List[SimpleIntentRoute], confirmed: bool = False) -> str:
        parallel_safe = all(
            any(route.canonical_action.startswith(prefix) for prefix in _PARALLEL_SAFE_ACTIONS)
            for route in routes
        )
        if len(routes) <= 1 or not parallel_safe:
            responses: List[str] = []
            for route in routes:
                result = self._execute_deterministic_route(route, confirmed=confirmed)
                if result:
                    if result.startswith("CONFIRMATION_REQUIRED:"):
                        result = self._handle_confirmation_required(result, route.canonical_action)
                    responses.append(result)
            return self._join_action_responses(responses)

        def exec_route(route: SimpleIntentRoute) -> Optional[str]:
            return self._execute_deterministic_route(route, confirmed=confirmed)

        with ThreadPoolExecutor(max_workers=min(len(routes), 4)) as ex:
            futures = {ex.submit(exec_route, route): route for route in routes}
            responses: List[str] = []
            for future in as_completed(futures):
                route = futures[future]
                result = future.result()
                if result:
                    if result.startswith("CONFIRMATION_REQUIRED:"):
                        result = self._handle_confirmation_required(result, route.canonical_action)
                    responses.append(result)
        return self._join_action_responses(responses)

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

    def _stream_response_chunks_from_generator(self, generator) -> Generator[str, None, None]:
        """Forward chunks from a streaming generator through the TTS chunker."""
        collected = []
        for chunk in generator:
            if chunk and chunk.strip():
                collected.append(chunk)
            yield chunk
        full_response = "".join(collected)
        self._mem.commit_interaction("", full_response)

    def _handle_daily_workflow(self, user_input: str) -> Optional[str]:
        text = self._normalize_confirmation_text(user_input)
        if not text:
            return None

        if text in {
            "what can i say",
            "what can i say here",
            "what should i say",
            "what are my options",
            "show voice commands",
            "voice commands",
            "voice help",
            "command help",
        }:
            return self._command_discovery_response()

        plan_query = self._extract_plan_preview_query(text)
        if plan_query:
            plan_response = self._preview_action_plan(plan_query)
            if plan_response is not None:
                return plan_response

        ambiguous_prompts = {
            "open": "What would you like me to open?",
            "close": "What would you like me to close?",
            "delete": "What would you like me to delete?",
            "remove": "What would you like me to remove?",
            "type": "What would you like me to type?",
            "write": "What would you like me to write?",
        }
        if text in ambiguous_prompts:
            return ambiguous_prompts[text]

        if text in {"download that", "download it", "download this"}:
            if not self._last_download_candidates and self._mem.last_download_candidates:
                self._sync_agent_state_from_memory()
            if self._last_download_candidates:
                return "Which saved result should I download? Say download result 1, 2, or 3."
            return "I need a saved search result first. Search for something, then say download result 1."

        if text in {
            "what are you waiting for",
            "what are you waiting on",
            "repeat the question",
            "repeat pending",
            "what do you need",
        }:
            pending = self.pending_interaction_snapshot()
            if not pending:
                return "Nothing pending right now."
            choices = pending.get("choices") or []
            if choices:
                labels = ", ".join(str(choice.get("label")) for choice in choices if choice.get("label"))
                return f"{pending.get('prompt')} Choices: {labels}."
            return str(pending.get("prompt") or "I'm waiting for your reply.")

        if text in {
            "repeat last command",
            "repeat the last command",
            "repeat last action",
            "repeat that",
            "do that again",
            "do it again",
            "run that again",
            "again",
        }:
            return self._repeat_last_command()

        sub_match = re.fullmatch(
            r"(?:(?:do\s+)?(?:that|it|same|the\s+same)\s+(?:again\s+)?(?:but\s+)?(?:for|with|using)\s+|"
            r"(?:repeat)\s+(?:again\s+)?(?:but\s+)?(?:for\s+)?|"
            r"(?:search|find|look\s+up|download|open)\s+(?:again|but)\s+(?:for\s+)?)"
            r"(?P<new_term>.+)",
            text,
            flags=re.IGNORECASE,
        )
        if sub_match:
            new_term = sub_match.group("new_term").strip()
            if new_term:
                return self._repeat_with_substitution(new_term)

        if text in {
            "summarize what we just did",
            "summarize what we did",
            "what did we just do",
            "recap what we just did",
        }:
            return self._summarize_recent_activity()

        if re.fullmatch(
            r"(?:what\s+(?:were|was)\s+we\s+(?:doing|talking\s+about|working\s+on)|"
            r"what\s+did\s+we\s+(?:do|talk\s+about|discuss|work\s+on)\s+last\s+(?:time|session)|"
            r"recap\s+(?:last|previous)\s+session|"
            r"what\s+happened\s+last\s+(?:time|session)|"
            r"remind\s+me\s+(?:what|where)\s+we\s+(?:left\s+off|were)|"
            r"where\s+did\s+we\s+leave\s+off|"
            r"catch\s+me\s+up)(?:\s*\?)?",
            text,
            flags=re.IGNORECASE,
        ):
            return self._recap_last_session()

        if re.fullmatch(r"(?:continue|resume)(?:\s+(?:that|the|my))?(?:\s+(?:task|work|search|download|code))?", text):
            return self._continue_last_task()

        if text in {"open my work setup", "start my work setup", "launch my work setup"}:
            return self._open_work_setup()

        try:
            from backend.agent.workflows.schedule import handle_schedule_command
            schedule_response = handle_schedule_command(text)
            if schedule_response is not None:
                return schedule_response
        except Exception:
            pass

        if text in {
            "read selected", "read selected text", "what's selected",
            "whats selected", "read selection", "what is selected",
        }:
            return self._read_selected_text()

        if text in {
            "summarize selected", "summarise selected", "summarize selection",
            "summarise selection", "summarize selected text", "tldr selected",
        }:
            return self._summarize_selected_text()

        if text in {
            "search selected", "search selected text", "search selection",
            "look up selected", "google selected", "look up selection",
            "search what i selected", "search for this",
        }:
            return self._search_selected_text()

        if text in {
            "morning briefing", "daily briefing", "startup briefing",
            "what's my briefing", "give me a briefing", "give me my briefing",
            "whats my briefing", "good morning briefing",
        }:
            return self._get_startup_briefing()

        return None

    def _get_startup_briefing(self) -> str:
        from backend.agent.workflows.briefing import build_startup_briefing
        briefing = build_startup_briefing()
        return briefing or "Nothing urgent to report. All clear, Boss."

    def _recap_last_session(self) -> str:
        """Summarize recent session history using the LLM."""
        interactions = self._mem.recent_interactions(limit=10)
        if not interactions:
            return "I don't have any history from our previous sessions, Boss."

        history_lines = []
        for item in interactions:
            user_msg = str(item.get("user", "")).strip()
            assistant_msg = str(item.get("assistant", "")).strip()
            if user_msg:
                history_lines.append(f"User: {user_msg[:120]}")
            if assistant_msg:
                history_lines.append(f"FRIDAY: {assistant_msg[:120]}")

        if not history_lines:
            return "I don't have any history from our previous sessions, Boss."

        history_text = "\n".join(history_lines)
        try:
            client = self.llm_client
            if client is None:
                raise RuntimeError("LLM client unavailable")
            resp = client.chat.completions.create(
                model=self.config.get("model_name", "gpt-4o-mini"),
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are FRIDAY, a personal AI assistant. "
                            "Summarize the following conversation history in 2-3 concise sentences, "
                            "focusing on what the user was trying to accomplish. "
                            "Speak naturally as if briefing the user at the start of a new session."
                        ),
                    },
                    {"role": "user", "content": f"Previous session history:\n{history_text}"},
                ],
                max_tokens=150,
                temperature=0.4,
            )
            summary = resp.choices[0].message.content.strip()
            return summary or "Last session covered several tasks. Check the history for details."
        except Exception as exc:
            logger.debug("[recap] LLM summarization failed: %s", exc)
            # Fallback: surface the last few user messages verbatim
            user_msgs = [str(i.get("user", "")).strip() for i in interactions[-3:] if i.get("user")]
            if user_msgs:
                joined = "; ".join(f'"{m[:80]}"' for m in user_msgs)
                return f"Last session you asked about: {joined}."
            return "I have some history but couldn't summarize it right now, Boss."

    def _repeat_last_command(self) -> str:
        snapshot = self.assistant_state.snapshot()
        last = snapshot.get("last_repeatable_action") or {}
        query = str(last.get("query") or "").strip()
        intent = str(last.get("intent") or "").strip()

        if not query or not self._is_repeatable_intent(intent):
            return "I do not have a safe command to repeat yet."

        response, repeated_intent = self.process(query, source=self._last_source or "text", return_intent=True)
        if repeated_intent == "daily_workflow":
            return "I do not have a safe command to repeat yet."
        return f"Repeating: {query}. {response}"

    # Variable-slot patterns: (regex to match the query template, group name for the slot)
    _REPEAT_SLOT_PATTERNS: List[tuple] = [
        (re.compile(r"^(search\s+for\s+)", re.IGNORECASE), "search for "),
        (re.compile(r"^((?:google|bing|youtube)\s+search\s+)", re.IGNORECASE), None),
        (re.compile(r"^(find\s+)", re.IGNORECASE), "find "),
        (re.compile(r"^(look\s+up\s+)", re.IGNORECASE), "look up "),
        (re.compile(r"^(download\s+)", re.IGNORECASE), "download "),
        (re.compile(r"^(open\s+)", re.IGNORECASE), "open "),
        (re.compile(r"^(play\s+)", re.IGNORECASE), "play "),
    ]

    def _repeat_with_substitution(self, new_term: str) -> str:
        """Replay the last repeatable query with its argument replaced by new_term."""
        snapshot = self.assistant_state.snapshot()
        last = snapshot.get("last_repeatable_action") or {}
        query = str(last.get("query") or "").strip()
        intent = str(last.get("intent") or "").strip()

        if not query:
            return "I don't have a previous command to repeat with that substitution, Boss."

        for pattern, prefix in self._REPEAT_SLOT_PATTERNS:
            m = pattern.match(query)
            if m:
                matched_prefix = m.group(1)
                new_query = matched_prefix + new_term
                response, _ = self.process(new_query, source=self._last_source or "text", return_intent=True)
                return response

        # Fallback: append new_term to the base command (first word)
        first_word = query.split()[0] if query.split() else query
        new_query = f"{first_word} {new_term}"
        response, _ = self.process(new_query, source=self._last_source or "text", return_intent=True)
        return response

    def _extract_plan_preview_query(self, text: str) -> Optional[str]:
        match = re.fullmatch(
            r"(?:(?:preview|plan)\s+(?:this\s+)?(?:command\s+)?(?:to\s+)?|"
            r"(?:show\s+me\s+|make\s+|create\s+)?(?:a\s+)?plan\s+(?:to\s+|for\s+)?)"
            r"(?P<query>.+)",
            text,
            flags=re.IGNORECASE,
        )
        if not match:
            return None
        query = str(match.group("query") or "").strip()
        return query or None

    def _preview_action_plan(self, query: str) -> Optional[str]:
        routes = route_simple_intents(query, source=self._last_source or "text")
        routes = [route for route in routes if self._is_previewable_plan_action(route.canonical_action)]
        if not routes:
            return None

        actions = [route.canonical_action for route in routes]
        plans = [route.action_plan.as_dict() for route in routes]
        labels = [self._format_plan_step_label(action) for action in actions]
        lines = [f"{index}. {label}" for index, label in enumerate(labels, start=1)]

        from backend.core.interaction_session import InteractionChoice

        self.interactions.set(
            "action_plan_confirmation",
            "Plan preview:\n" + "\n".join(lines) + "\nSay yes to run this plan, or no to cancel.",
            payload={"query": query, "actions": actions, "plans": plans},
            choices=[
                InteractionChoice(
                    "yes",
                    "Run plan",
                    tuple(sorted((*_CONFIRMATION_AFFIRMATIVE, "execute plan", "run plan", "start plan"))),
                    "Run these steps",
                ),
                InteractionChoice(
                    "no",
                    "Cancel",
                    tuple(sorted((*_CONFIRMATION_NEGATIVE, "cancel plan", "stop plan", "never mind"))),
                    "Do nothing",
                ),
            ],
        )
        return "Plan preview:\n" + "\n".join(lines) + "\nSay yes to run this plan, or no to cancel."

    @staticmethod
    def _is_previewable_plan_action(action: str) -> bool:
        action = (action or "").strip()
        if not action:
            return False
        if action in {"FRIDAY_SLEEP", "READ_FULL_RESPONSE"}:
            return False
        if action.startswith(("capability_query", "memory ")):
            return False
        return True

    def _format_plan_step_label(self, action: str) -> str:
        parts = shlex.split(action)
        if not parts:
            return "unknown action"
        if parts[0] == "open_app" and len(parts) > 1:
            return f"open {self._clean_action_label(' '.join(parts[1:]))}"
        if parts[0] == "open_url" and len(parts) > 1:
            return f"open {parts[1]}"
        if parts[0] in {"search", "download", "screenshot", "system", "window", "clipboard", "automation"} and len(parts) > 1:
            tool = self._clean_action_label(parts[1])
            args = self._clean_action_label(" ".join(parts[2:]))
            return f"{tool} {args}".strip()
        return self._clean_action_label(action)

    def _execute_action_plan(self, actions: List[str]) -> str:
        responses: List[str] = []
        for action in actions:
            result = self._dispatch_or_legacy(action, confirmed=False)
            if result is None:
                result = self._execute_action(action, confirmed=False)
            if result:
                responses.append(result)
            if self.has_pending_interaction():
                break
        return self._join_action_responses(responses) or "Nothing ran."

    def _summarize_recent_activity(self) -> str:
        events = self.assistant_state.snapshot().get("events", [])[:5]
        if not events:
            events = [
                {
                    "query": item.get("user", ""),
                    "response": item.get("assistant", ""),
                    "intent": "history",
                    "status": "completed",
                }
                for item in self._mem.recent_interactions(limit=5)
            ]
        if not events:
            return "No recent activity yet."

        lines = []
        for event in events[:5]:
            query = str(event.get("query") or "").strip()
            intent = str(event.get("intent") or event.get("kind") or "action").strip()
            response = str(event.get("response") or "").strip()
            if query:
                lines.append(f"- {query} -> {intent}")
            elif response:
                lines.append(f"- {response[:90]}")
        return "Recent activity:\n" + "\n".join(lines) if lines else "No recent activity yet."

    def _continue_last_task(self) -> str:
        pending = self.pending_interaction_snapshot()
        if pending:
            return self._handle_daily_workflow("what are you waiting for") or "I'm waiting for your reply."

        self._sync_agent_state_from_memory()
        if self._last_search_results:
            return self._summarize_search_results(show_more=True)
        if self._last_download_candidates:
            return self._summarize_download_candidates(self._last_download_candidates)

        artifacts = self.assistant_state.snapshot().get("artifacts", [])
        if artifacts:
            latest = artifacts[0]
            label = latest.get("label") or latest.get("kind") or "artifact"
            return f"Last thing I have is {label}."
        return "I do not have a task to continue right now."

    def _command_discovery_response(self) -> str:
        pending = self.pending_interaction_snapshot()
        if pending:
            prompt = str(pending.get("prompt") or "I'm waiting for your reply.").strip()
            labels = [
                str(choice.get("label") or choice.get("id") or "").strip()
                for choice in (pending.get("choices") or [])
                if choice.get("label") or choice.get("id")
            ]
            if labels:
                return f"{prompt} You can say: {', '.join(labels)}."
            return prompt

        if not self._last_search_results and self._mem.last_search_results:
            self._sync_agent_state_from_memory()
        if not self._last_download_candidates and self._mem.last_download_candidates:
            self._sync_agent_state_from_memory()
        suggestions: List[str] = []
        if self._last_search_results:
            suggestions.append("open result 1")
        if self._last_download_candidates:
            suggestions.append("download result 1")
        if self.last_screenshot_path:
            suggestions.append("open the latest screenshot")
        suggestions.extend(self._active_window_command_suggestions())

        suggestions.extend([
            "take a screenshot",
            "describe screen",
            "open chrome",
            "search for python tutorial",
            "set volume to 50",
            "type hello world",
            "read my clipboard",
            "stop",
        ])

        deduped: List[str] = []
        seen = set()
        for suggestion in suggestions:
            key = suggestion.lower()
            if key not in seen:
                seen.add(key)
                deduped.append(suggestion)

        return "You can say things like: " + "; ".join(deduped[:8]) + "."

    def _active_window_command_suggestions(self) -> List[str]:
        try:
            tool = self.dispatcher.registry.get("get_active_window")
            if not tool:
                return []
            result = tool.execute()
            if not result.success or not isinstance(result.data, dict):
                return []
            title = str(result.data.get("title") or "").strip().lower()
        except Exception:
            logger.debug("Could not read active window for command discovery", exc_info=True)
            return []

        if not title:
            return []
        if any(name in title for name in ("chrome", "edge", "firefox", "brave")):
            return ["open a new tab", "next tab", "reload page"]
        if any(name in title for name in ("visual studio code", "vscode", " vs code", "code -")):
            return ["type hello world", "press ctrl s", "read my clipboard"]
        if any(name in title for name in ("file explorer", "explorer", "downloads")):
            return ["list downloads", "copy selected files", "paste files here"]
        return ["what window am I on"]

    def _open_work_setup(self) -> str:
        from backend.core.user_profile import get_profile

        def _as_list(value) -> List[str]:
            if isinstance(value, list):
                return [str(item).strip() for item in value if str(item).strip()]
            if isinstance(value, str):
                return [part.strip() for part in re.split(r"[,;\n]+", value) if part.strip()]
            return []

        profile = get_profile()
        browser = profile.get("preferred_browser") or "chrome"
        editor = profile.get("preferred_editor") or "vscode"
        targets = [
            browser,
            editor,
            *_as_list(profile.get("work_apps")),
            *_as_list(profile.get("preferred_apps")),
            *_as_list(profile.get("work_urls")),
            *_as_list(profile.get("preferred_websites")),
        ]
        responses = []
        seen: set[str] = set()
        for target in targets:
            target = str(target or "").strip()
            if not target or target.lower() in seen:
                continue
            seen.add(target.lower())
            if re.match(r"^(?:https?://|www\.|[a-z0-9.-]+\.[a-z]{2,})(?:/|$)", target, re.IGNORECASE):
                url = target if target.startswith(("http://", "https://")) else f"https://{target}"
                result = self._dispatch_or_legacy(f"open_url {url}")
            else:
                result = self._dispatch_or_legacy(f"open_app {target}")
            if result:
                responses.append(result)
        self.assistant_state.set_active_task("work_setup")
        return " ".join(responses) if responses else "Tell me your preferred browser and editor first."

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
        return _workflow_dispatch_or_legacy(self, action, confirmed=confirmed)

    def _classify_with_brain(self, user_input: str):
        """Classify using the brain (model.py). Returns ClassificationDetail or None on failure."""
        try:
            from backend.core.model import classify_query_detailed, _normalize_prompt_text
            from backend.core.intent_cache import get_intent_cache, IntentCache

            history = list(self._mem.context_messages)
            history_empty = not any(
                m.get("role") in {"user", "assistant"} for m in history[1:]
            )
            cache = get_intent_cache()
            normalized = _normalize_prompt_text(user_input)
            cache_key = normalized.lower().strip()
            use_cache = history_empty and IntentCache.is_cacheable(cache_key)

            if use_cache:
                cached = cache.get(cache_key)
                if cached:
                    from backend.core.model import ClassificationDetail
                    try:
                        return ClassificationDetail(**cached)
                    except Exception:
                        pass

            detail = classify_query_detailed(user_input, history=history)

            if use_cache and detail and getattr(detail, "source", "") == "llm_classifier":
                try:
                    cache.set(cache_key, {
                        "prompt": detail.prompt,
                        "normalized_prompt": detail.normalized_prompt,
                        "mode": detail.mode,
                        "actions": list(detail.actions),
                        "source": detail.source,
                        "confidence": detail.confidence,
                        "reason": detail.reason,
                    })
                except Exception:
                    pass

            return detail
        except Exception as exc:
            logger.warning("Brain classification failed: %s", exc, exc_info=True)
            return None

    def _handle_brain_actions(self, action_lines: List[str]) -> str:
        return _workflow_handle_brain_actions(self, action_lines)

    def _execute_canonical_brain_action(self, action: str) -> Optional[str]:
        return _workflow_execute_canonical_brain_action(self, action)

    def _action_matches_query(self, action: str, query: str) -> bool:
        return _workflow_action_matches_query(action, query)

    def _dispatch_brain_detail(self, user_input: str, detail, source: str = "text") -> tuple:
        """Route a ClassificationDetail to the correct handler."""
        return _workflow_dispatch_brain_detail(self, user_input, detail, source=source)

    def _validate_llm_actions(self, action_lines: List[str], query: str) -> List[str]:
        """Filter LLM-suggested actions that don't match the query intent."""
        return _workflow_validate_llm_actions(self, action_lines, query)

    def _execute_deterministic_route(self, route: SimpleIntentRoute, confirmed: bool = False) -> Optional[str]:
        action = route.canonical_action

        # Capability queries detected by the deterministic router
        if route.matched_rule == "capabilities":
            return self._get_capabilities_response()

        result = self._dispatch_or_legacy(action, confirmed=confirmed)

        return result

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
        return _workflow_handle_time(query)
    
    def _handle_reminder(self, action: str, confirmed: bool = False) -> str:
        """Handle reminder/timer set, list, and cancel commands."""
        return _workflow_handle_reminder(self, action, confirmed=confirmed)

    def _handle_memory_recall(self, action: str) -> str:
        """Handle memory recall commands - recent history or keyword search."""
        return _workflow_handle_memory_recall(self, action)

    def _handle_weather(self, query: str) -> str:
        """Handle weather queries - free using wttr.in"""
        return _workflow_handle_weather(query)
    
    def _handle_system(self, action: str, confirmed: bool = False) -> str:
        """Handle system control commands."""
        return _workflow_handle_system(self, action, confirmed=confirmed)
    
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
            self._remember_downloaded_path(result.get("path"))
            return f"Downloaded to: {path}"
        
        # Need clarification
        if result.get("needs_clarification"):
            options = result.get("options", [])
            options_text = "\n".join(options)
            return f"Which result?\n{options_text}"
        
        return self._friendly_error_response(result.get("error", "Unknown error"), context="download")

    def _remember_downloaded_path(self, path: Optional[str]) -> None:
        """Keep in-memory and persisted session download state aligned."""
        self._last_downloaded_path = path
        self._mem.last_downloaded_path = path

    def _open_last_downloaded_file(self) -> str:
        """Open the most recently downloaded local file."""
        if not self._last_downloaded_path:
            return "No recently downloaded file to open."

        from pathlib import Path
        import webbrowser

        path = Path(self._last_downloaded_path).expanduser()
        if not path.exists():
            return f"Last downloaded file no longer exists: {self._last_downloaded_path}"

        webbrowser.open(path.resolve().as_uri())
        return f"Opened: {self._last_downloaded_path}"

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
        try:
            from backend.core.user_profile import get_profile
            get_profile().record_search(provider)
        except Exception:
            pass
        return _workflow_handle_search_request(self, query, provider=provider, kind=kind)

    def _handle_realtime(self, query: str) -> str:
        """Handle realtime/search queries."""
        try:
            from backend.core.user_profile import get_profile
            get_profile().record_search("auto")
        except Exception:
            pass
        return _workflow_handle_realtime(self, query)

    def _handle_youtube(self, query: str) -> str:
        """Handle YouTube search - opens in browser."""
        try:
            from backend.core.user_profile import get_profile
            get_profile().record_search("youtube")
        except Exception:
            pass
        return _workflow_handle_youtube(query)
    
    def _handle_screenshot(self, action: str, confirmed: bool = False) -> str:
        """Handle screenshot commands."""
        return _workflow_handle_screenshot(self, action, confirmed=confirmed)
    
    def _handle_list_screenshots(self) -> str:
        """Handle listing all screenshots with details."""
        return _workflow_list_screenshots_summary()
    
    def _handle_clipboard(self, action: str) -> str:
        """Handle clipboard commands."""
        return _workflow_handle_clipboard(self, action)
    
    def _handle_files(self, action: str) -> str:
        """Handle file operations (user-safe directories only)."""
        return _workflow_handle_files(self, action)
    
    def _handle_download(self, action: str) -> str:
        """Handle download commands."""
        return _workflow_handle_download(self, action)
    
    def _generate_for_typing(self, prompt: str) -> str:
        """Generate polished prose to paste/type into the active app."""
        return _workflow_generate_for_typing(prompt)

    def _handle_content(self, action: str) -> str:
        """Generate written content for display in FRIDAY instead of typing it."""
        return _workflow_handle_content(self, action)

    def _handle_automation(self, action: str, confirmed: bool = False) -> str:
        """Handle keyboard hotkeys and GUI automation (click, type, scroll, find-click)."""
        return _workflow_handle_automation(self, action, confirmed=confirmed)

    @staticmethod
    def _code_request_prefers_paste(query: str) -> bool:
        return _workflow_code_request_prefers_paste(query)

    @staticmethod
    def _code_request_prefers_file(query: str) -> bool:
        return _workflow_code_request_prefers_file(query)

    @staticmethod
    def _clean_code_paste_prompt(query: str) -> str:
        return _workflow_clean_code_paste_prompt(query)

    @staticmethod
    def _code_preview(code: str, language: str) -> str:
        return _workflow_code_preview(code, language)
    
    def _handle_code(self, query: str) -> str:
        """Handle code generation using the hybrid CodingAgent."""
        return _workflow_handle_code(self, query)

    def _handle_code_file(self, query: str, agent=None) -> str:
        """Generate code and save it to a file without executing it."""
        return _workflow_handle_code_file(self, query, agent)

    def _handle_code_paste(self, query: str, agent=None) -> str:
        """Generate code and paste it at the cursor without executing or saving."""
        return _workflow_handle_code_paste(self, query, agent)
    
    def _handle_with_llm(self, query: str, source: str = "text") -> str:
        """
        Use LLM brain to process query with tool context.
        This allows the LLM to better understand user intent.
        """
        return _workflow_handle_with_llm(self, query, source=source)
    
    def _dispatch_legacy_screenshot_action(self, action_line: str, confirmed: bool = False) -> Optional[str]:
        """Map old LLM screenshot action names into the central dispatcher."""
        return _workflow_dispatch_legacy_screenshot_action(self, action_line, confirmed=confirmed)

    def _dispatch_legacy_window_action(self, action_line: str, confirmed: bool = False) -> Optional[str]:
        """Map old LLM window action names into the central dispatcher."""
        return _workflow_dispatch_legacy_window_action(self, action_line, confirmed=confirmed)

    def _dispatch_legacy_system_action(self, action_line: str, confirmed: bool = False) -> Optional[str]:
        """Map old LLM system action names into the central dispatcher."""
        return _workflow_dispatch_legacy_system_action(self, action_line, confirmed=confirmed)

    def _dispatch_legacy_automation_action(self, action_line: str, confirmed: bool = False) -> Optional[str]:
        """Map old automation action names into the central dispatcher."""
        return _workflow_dispatch_legacy_automation_action(self, action_line, confirmed=confirmed)

    def _dispatch_legacy_app_action(self, action_line: str, confirmed: bool = False) -> Optional[str]:
        """Map old LLM app/url action names into the central dispatcher."""
        return _workflow_dispatch_legacy_app_action(self, action_line, confirmed=confirmed)

    def _execute_action(self, action_line: str, confirmed: bool = False) -> Optional[str]:
        """Quarantined legacy fallback for action strings not yet in dispatcher."""
        return _workflow_execute_action(self, action_line, confirmed=confirmed)
    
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
                return f"Done - I've forgotten your {key.replace('_', ' ')}, Boss."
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

    def _get_selected_text(self) -> Optional[str]:
        """Return the currently selected text in the active window, or None."""
        try:
            from backend.tools.window import get_selected_text
            result = get_selected_text()
            if result.get("success"):
                return result.get("text", "")
        except Exception as exc:
            logger.debug("[FridayAgent] get_selected_text failed: %s", exc)
        return None

    def _read_selected_text(self) -> str:
        text = self._get_selected_text()
        if not text:
            return "No text appears to be selected right now, Boss."
        preview = text[:400] + ("…" if len(text) > 400 else "")
        return f"Selected text:\n{preview}"

    def _summarize_selected_text(self) -> str:
        text = self._get_selected_text()
        if not text or not text.strip():
            return "No text appears to be selected right now, Boss."
        try:
            from backend.core.llm import chat_completion
            messages = [
                {
                    "role": "system",
                    "content": "Summarize the following text in 2-3 concise sentences, preserving key facts:",
                },
                {"role": "user", "content": text[:3000]},
            ]
            summary = (chat_completion(messages, temperature=0.3) or "").strip()
            if summary:
                return f"Summary of selected text:\n{summary}"
        except Exception as exc:
            logger.debug("[FridayAgent] summarize_selected failed: %s", exc)
        return "Couldn't summarize the selection right now, Boss."

    def _search_selected_text(self) -> str:
        text = self._get_selected_text()
        if not text or not text.strip():
            return "No text appears to be selected right now, Boss."
        query = text[:120].strip()
        return self._handle_search_request(query, provider="auto", kind="web")

    def _handle_chat(self, query: str) -> str:
        """Handle general conversation."""
        remember_response = self._handle_remember(query)
        if remember_response is not None:
            return remember_response
        if self._client_llm_enabled():
            return self._prepare_client_llm_response(query, source=self._last_source or "text")
        try:
            response = self.chatbot.chat(query, stream=False)
            return self._polish_action_response(response) if response else "No response."
        except Exception as e:
            logger.exception("Chatbot error")
            return self._friendly_error_response(e)

    def _stream_response_chat(self, query: str) -> Generator[str, None, None]:
        """Stream chatbot response as speakable chunks."""
        remember_response = self._handle_remember(query)
        if remember_response is not None:
            yield from self._stream_response_chunks(remember_response)
            return
        if self._client_llm_enabled():
            yield from self._stream_response_chunks("I'll answer that in the browser.")
            return
        try:
            generator = self.chatbot.chat(query, stream=True)
            yield from self._stream_response_chunks_from_generator(generator)
        except Exception as e:
            logger.exception("Chatbot error")
            yield self._friendly_error_response(e)


# Factory function
def create_agent(config: Optional[Dict] = None) -> FridayAgent:
    """Create and return a FridayAgent instance."""
    return FridayAgent(config)
