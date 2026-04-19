"""Benchmark-local copy of the FRIDAY agent with a safe dry-run executor."""

from __future__ import annotations

from datetime import datetime
import re

from backend.utils.intent_router import normalize_intent_text, route_simple_intents
from backend.utils.prompts import FRIDAY_PERSONA
from tests.llm_benchmark_support import (
    AgentRunResult,
    BenchmarkLLMClient,
    BenchmarkLLMConfig,
    canonicalize_action_line,
    sanitize_target,
)


ACTION_PARSE_PREFIXES = (
    "open_app ",
    "close_app ",
    "system ",
    "system_info ",
    "realtime ",
    "window ",
    "screenshot ",
    "automation ",
    "clipboard ",
    "files ",
    "download ",
    "code ",
    "content ",
    "reminder ",
    "play ",
    "google search ",
    "bing search ",
    "youtube search ",
    "search result ",
    "search more results",
    "download result ",
    "FRIDAY_SLEEP",
)

QUESTION_GUARDS = (
    "what can you",
    "what do you",
    "list your",
    "your capabilities",
    "if i say",
    "tell me about",
    "explain",
    "how do i",
    "how to ",
    "thinking about",
)


class DryRunToolExecutor:
    """Pure benchmark executor that never mutates the host machine."""

    def execute_many(self, action_lines: tuple[str, ...]) -> str:
        return " | ".join(self.execute(action_line) for action_line in action_lines)

    def execute(self, action_line: str) -> str:
        lowered = action_line.lower()

        if action_line == "FRIDAY_SLEEP":
            return "FRIDAY_SLEEP"

        if action_line.startswith("open_app "):
            return f"Dry run: would open {action_line[len('open_app '):].strip()}."

        if action_line.startswith("close_app "):
            return f"Dry run: would close {action_line[len('close_app '):].strip()}."

        if action_line.startswith("system set volume to "):
            level = action_line.rsplit(" ", 1)[-1]
            return f"Dry run: would set volume to {level}%."

        if action_line.startswith("system set brightness to "):
            level = action_line.rsplit(" ", 1)[-1]
            return f"Dry run: would set brightness to {level}%."

        if action_line.startswith("system "):
            return f"Dry run: would execute system command '{action_line[len('system '):].strip()}'."

        if action_line.startswith("screenshot "):
            return "Dry run: would take a screenshot."

        if action_line.startswith("window "):
            return f"Dry run: would execute window command '{action_line[len('window '):].strip()}'."

        if action_line.startswith("system_info "):
            metric = action_line[len("system_info "):].strip() or "summary"
            return f"Dry run: would fetch system info ({metric})."

        if action_line.startswith("realtime "):
            query = action_line[len("realtime "):].strip().lower()
            now = datetime.now()
            if "time" in query:
                return f"The current time is {now.strftime('%I:%M %p')}."
            if "date" in query or "day" in query:
                return f"Today is {now.strftime('%A, %B %d, %Y')}."
            return f"Dry run: would fetch realtime info for '{query}'."

        if action_line.startswith("google search "):
            return f"Dry run: would search Google for '{action_line[len('google search '):].strip()}'."

        if action_line.startswith("bing search "):
            return f"Dry run: would search Bing for '{action_line[len('bing search '):].strip()}'."

        if action_line.startswith("youtube search "):
            return f"Dry run: would open YouTube for '{action_line[len('youtube search '):].strip()}'."
        
        if action_line.startswith("search result "):
            num = action_line[len("search result "):].strip()
            return f"Dry run: would open search result #{num} in browser."
        
        if action_line == "search more results":
            return "Dry run: would show more search results."
        
        if action_line.startswith("download result "):
            num = action_line[len("download result "):].strip()
            return f"Dry run: would download result #{num}."

        return f"Dry run: would execute '{lowered}'."


class BenchmarkFridayAgentCopy:
    """A benchmark-side FRIDAY agent that still uses the live model, but dry-runs actions."""

    def __init__(self, config: BenchmarkLLMConfig):
        self.config = config
        self.client = BenchmarkLLMClient(config)
        self.executor = DryRunToolExecutor()

    def ping(self) -> AgentRunResult:
        return self.process("how are you")

    def process(self, user_input: str) -> AgentRunResult:
        routes = route_simple_intents(user_input, source="text")
        if routes:
            action_lines = tuple(route.canonical_action for route in routes)
            return AgentRunResult(
                response=self.executor.execute_many(action_lines),
                intent_name=", ".join(action_lines),
                action_lines=action_lines,
                source="deterministic",
                used_llm=False,
            )
        return self._handle_with_llm(user_input)

    def _handle_with_llm(self, query: str) -> AgentRunResult:
        now = datetime.now()
        tool_context = f"""
Current Date/Time: {now.strftime("%A, %B %d, %Y")} at {now.strftime("%I:%M %p")}

You are a smart computer assistant in a dry-run benchmark.
If the user clearly wants an action, answer with one or more lines in the format:
ACTION: canonical_action
Otherwise answer conversationally in 1-2 short sentences.

Available actions:
- open_app NAME
- close_app NAME
- system set volume to LEVEL
- system set brightness to LEVEL
- system mute
- system unmute
- screenshot take_screenshot
- system_info summary
- realtime QUERY (generic search, auto-provider)
- google search QUERY (explicit Google)
- bing search QUERY (explicit Bing)
- youtube search QUERY (opens in browser)
- search result 1/2/3 (open cached result)
- window activate_app_by_name NAME
- window minimize_app_by_name NAME
- window maximize_app_by_name NAME
- window close_browser_tab

Never trigger an action for explanation-style questions such as:
- "how to open chrome"
- "if I say close edge, what happens"
- "tell me about screenshots"
"""
        messages = [
            {"role": "system", "content": FRIDAY_PERSONA + "\n\n" + tool_context},
            {"role": "user", "content": query},
        ]
        response = self.client.complete(messages, temperature=0.1, max_tokens=160)
        action_lines = self._extract_action_lines(response)
        action_lines = self._validate_action_lines(action_lines, query)

        if not action_lines:
            action_lines = self._heuristic_action_lines(query)

        if action_lines:
            return AgentRunResult(
                response=self.executor.execute_many(action_lines),
                intent_name=", ".join(action_lines),
                action_lines=action_lines,
                source="llm_action" if self._extract_action_lines(response) else "heuristic_action",
                used_llm=True,
            )

        fallback_response = self._conversation_fallback(query, response)
        return AgentRunResult(
            response=fallback_response,
            intent_name="llm_brain",
            action_lines=(),
            source="llm_conversation",
            used_llm=True,
        )

    def _extract_action_lines(self, response: str) -> tuple[str, ...]:
        lines = []
        for raw_line in response.splitlines():
            line = raw_line.strip()
            if line.lower().startswith("action:"):
                lines.append(canonicalize_action_line(line.split(":", 1)[1].strip()))

        if lines:
            return tuple(lines)

        lowered = response.strip().lower()
        looks_like_action_list = any(lowered.startswith(prefix.lower()) for prefix in ACTION_PARSE_PREFIXES)
        if not looks_like_action_list:
            return ()

        parsed = [
            canonicalize_action_line(part)
            for part in response.replace("\n", ",").split(",")
            if part.strip()
        ]
        return tuple(part for part in parsed if part)

    def _validate_action_lines(self, action_lines: tuple[str, ...], query: str) -> tuple[str, ...]:
        if not action_lines:
            return ()

        query_lower = query.lower()
        if any(guard in query_lower for guard in QUESTION_GUARDS) or query_lower.startswith(("what ", "how ", "why ", "who ")):
            return ()

        if any("screenshot" in action.lower() for action in action_lines) and "screenshot" not in query_lower:
            return ()

        return action_lines

    def _heuristic_action_lines(self, query: str) -> tuple[str, ...]:
        query_lower = normalize_intent_text(query, source="text").lower().strip()
        routes = route_simple_intents(query, source="text")
        if routes:
            return tuple(route.canonical_action for route in routes)

        if any(guard in query_lower for guard in QUESTION_GUARDS) or query_lower.startswith(("what ", "how ", "why ")):
            return ()

        if "what time" in query_lower or "current time" in query_lower or query_lower == "time":
            return (canonicalize_action_line("realtime what is the current time"),)

        if "what date" in query_lower or "current date" in query_lower or "what day is it" in query_lower:
            return (canonicalize_action_line("realtime what is the current date"),)

        if "system info" in query_lower or "check system" in query_lower or "check stats" in query_lower:
            return ("system_info summary",)

        google_match = re.search(r"(?:search\s+in\s+google|google search)\s+(.+)", query_lower)
        if google_match:
            return (canonicalize_action_line(f"google search {sanitize_target(google_match.group(1))}"),)

        bing_match = re.search(r"(?:search\s+in\s+bing|bing search)\s+(.+)", query_lower)
        if bing_match:
            return (canonicalize_action_line(f"bing search {sanitize_target(bing_match.group(1))}"),)

        youtube_match = re.search(r"(?:search\s+on\s+youtube|youtube search)\s+(.+)", query_lower)
        if youtube_match:
            return (canonicalize_action_line(f"youtube search {sanitize_target(youtube_match.group(1))}"),)

        # Search result X - open cached result in browser
        result_match = re.search(r"(?:open\s+)?result\s+(\d+)", query_lower)
        if result_match:
            return (f"search result {result_match.group(1)}",)

        # Download result X
        dl_result_match = re.search(r"download\s+result\s+(\d+)", query_lower)
        if dl_result_match:
            return (f"download result {dl_result_match.group(1)}",)

        # More results
        if "more results" in query_lower or query_lower == "more":
            return ("search more results",)

        if any(indicator in query_lower for indicator in ("search", "look up", "who is", "who are", "weather", "latest", "news")):
            return (canonicalize_action_line(f"realtime {query_lower}"),)

        switch_match = re.search(r"(?:switch to|activate)\s+(.+)$", query_lower)
        if switch_match:
            target = sanitize_target(switch_match.group(1))
            if target:
                return (canonicalize_action_line(f"window activate_app_by_name {target}"),)

        minimize_match = re.search(r"minimi[sz]e\s+(.+)$", query_lower)
        if minimize_match:
            target = sanitize_target(minimize_match.group(1))
            if target and target != "window":
                return (canonicalize_action_line(f"window minimize_app_by_name {target}"),)

        maximize_match = re.search(r"(?:maximi[sz]e|expand)\s+(.+)$", query_lower)
        if maximize_match:
            target = sanitize_target(maximize_match.group(1))
            if target and target != "window":
                return (canonicalize_action_line(f"window maximize_app_by_name {target}"),)

        open_match = re.search(r"(?:^|\b)(?:open|launch|start)\s+(.+)$", query_lower)
        if open_match:
            target = sanitize_target(open_match.group(1))
            if target:
                return (canonicalize_action_line(f"open_app {target}"),)

        close_match = re.search(r"(?:^|\b)(?:close|quit|exit)\s+(.+)$", query_lower)
        if close_match:
            target = sanitize_target(close_match.group(1))
            if target and "tab" not in target:
                return (canonicalize_action_line(f"close_app {target}"),)

        if query_lower in {"screenshot", "take screenshot", "take a screenshot", "capture screen", "screen capture"}:
            return (canonicalize_action_line("screenshot take_screenshot"),)

        if "screenshot" in query_lower and any(verb in query_lower for verb in ("take", "capture")):
            return (canonicalize_action_line("screenshot take_screenshot"),)

        return ()

    def _conversation_fallback(self, query: str, llm_response: str) -> str:
        query_lower = query.lower()
        if "what can you" in query_lower or "your capabilities" in query_lower:
            return (
                "I can help with app control, screenshots, volume and brightness changes, "
                "plus general questions, Boss."
            )
        if not llm_response.strip():
            return "I understood the question, Boss, but I need a clearer prompt."
        return llm_response.strip()
