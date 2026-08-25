"""
FRIDAY Async Agent Core
Multi-turn agentic loop with local LLM inference (Nous Hermes / Qwen 2.5), MCP tool calling, and memory injection.
"""

import json
import logging
import os
from typing import Any, AsyncGenerator, Dict, List, Optional
from openai import AsyncOpenAI

from backend.tools.mcp_bridge import mcp_bridge
from backend.memory.store import memory_store
from backend.tools.registry import default_registry

logger = logging.getLogger(__name__)


class FridayAgentCore:
    """Next-gen async agent core with structured tool execution and persistent memory."""

    def __init__(
        self,
        api_base: Optional[str] = None,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
    ):
        self.api_base = api_base or os.getenv("LLM_ENDPOINT", "http://localhost:1234/v1")
        self.api_key = api_key or os.getenv("LLM_API_KEY", "not-needed")
        self.model_name = model_name or os.getenv("LLM_MODEL", "qwen2.5-1.5b-instruct")
        
        self.client = AsyncOpenAI(
            base_url=self.api_base,
            api_key=self.api_key,
        )
        self.tool_bridge = default_registry

    def _build_system_prompt(self) -> str:
        """Construct system prompt with injected user profile and preferences."""
        profile = memory_store.get_all_preferences()
        profile_str = json.dumps(profile, indent=2) if profile else "No profile stored yet."

        return f"""You are FRIDAY, a fast, proactive, and capable personal AI assistant running locally on Windows.
You can control the computer, browse the web, manage reminders, adjust volume and brightness, launch apps, and interact with the user via voice and text.

USER PROFILE & STORED PREFERENCES:
{profile_str}

GUIDELINES:
1. Be concise, direct, and helpful. For simple tasks, confirm with short natural feedback.
2. Use the provided tools when an action is required. Never hallucinate hardware or tool execution.
3. If the user asks you to remember or save personal information, use the memory store or profile tools.
"""

    async def run_step(self, user_query: str, history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """Execute a single query with tool resolution."""
        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": self._build_system_prompt()}
        ]
        
        # Add conversation history
        if history:
            messages.extend(history)
            
        messages.append({"role": "user", "content": user_query})
        
        tools = self.tool_bridge.get_openai_tools()
        
        try:
            # 1. Initial LLM Call with Tool Definitions
            response = await self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                tools=tools if tools else None,
                tool_choice="auto" if tools else None,
                temperature=0.3,
            )
            choice = response.choices[0]
            message = choice.message

            # 2. Check for Tool Calls
            if message.tool_calls:
                messages.append(message)
                for tool_call in message.tool_calls:
                    fn_name = tool_call.function.name
                    fn_args = json.loads(tool_call.function.arguments or "{}")
                    logger.info(f"Agent executing tool: {fn_name} with args {fn_args}")

                    tool_res = await self.tool_bridge.call_tool(fn_name, fn_args)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": fn_name,
                        "content": json.dumps(tool_res)
                    })

                # 3. Follow-up LLM Call with Tool Results
                followup = await self.client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    temperature=0.3,
                )
                final_text = followup.choices[0].message.content or ""
                return {"success": True, "response": final_text, "tools_called": [tc.function.name for tc in message.tool_calls]}

            return {"success": True, "response": message.content or "", "tools_called": []}

        except Exception as e:
            logger.error(f"Agent execution error: {e}", exc_info=True)
            return {"success": False, "error": str(e), "response": f"I encountered an issue: {e}"}

    async def stream_response(self, user_query: str) -> AsyncGenerator[str, None]:
        """Stream response chunks asynchronously for real-time voice and UI output."""
        res = await self.run_step(user_query)
        full_text = res.get("response", "")
        # Yield in sentence-like chunks
        for chunk in full_text.split(". "):
            if chunk:
                yield (chunk + ". ").strip()


# Global agent instance
friday_agent = FridayAgentCore()
