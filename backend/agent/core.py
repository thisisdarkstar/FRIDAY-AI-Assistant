"""
FRIDAY Async Agent Core
Multi-turn agentic loop supporting:
- Ollama (default local endpoint: http://localhost:11434/v1)
- Groq Cloud API (ultra-fast inference: openai/gpt-oss-120b, llama-3.3-70b-versatile, etc.)
- OpenAI / LM Studio / Local OpenAI-compatible endpoints
- Model Context Protocol (MCP) tool execution & SQLite persistent memory injection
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
    """Next-gen async agent core supporting Ollama, Groq, and OpenAI-compatible inference."""

    def __init__(
        self,
        provider: Optional[str] = None,
        api_base: Optional[str] = None,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
    ):
        self.provider = (provider or os.getenv("LLM_PROVIDER", "ollama")).lower().strip()
        self.groq_api_key = os.getenv("GROQ_API_KEY", "").strip()

        # Check if provider should be Groq
        if self.provider == "groq" or (self.groq_api_key and self.groq_api_key != "your_groq_api_key_here" and not api_base):
            self.provider = "groq"
            try:
                from groq import AsyncGroq
                self.client = AsyncGroq(api_key=self.groq_api_key)
                self.model_name = model_name or os.getenv("GROQ_MODEL", os.getenv("LLM_MODEL", "openai/gpt-oss-120b"))
                logger.info(f"Initialized Groq client with model '{self.model_name}'")
            except Exception as e:
                logger.warning(f"Failed to initialize Groq client ({e}), falling back to OpenAI/Ollama.")
                self.provider = "ollama"

        if self.provider != "groq":
            # Default to Ollama (http://localhost:11434/v1)
            self.api_base = api_base or os.getenv("LLM_ENDPOINT", "http://localhost:11434/v1")
            self.api_key = api_key or os.getenv("LLM_API_KEY", "ollama")
            self.model_name = model_name or os.getenv("LLM_MODEL", "qwen2.5:1.5b")
            
            self.client = AsyncOpenAI(
                base_url=self.api_base,
                api_key=self.api_key,
                timeout=15.0
            )
            logger.info(f"Initialized OpenAI-compatible client (Provider: {self.provider}, Base: {self.api_base}, Model: {self.model_name})")

        self.tool_bridge = default_registry

    def configure_model(
        self,
        provider: str,
        model_name: str,
        api_key: Optional[str] = None,
        api_base: Optional[str] = None
    ) -> Dict[str, Any]:
        """Dynamically switch active LLM provider and model."""
        self.provider = provider.lower().strip()
        self.model_name = model_name.strip()

        if self.provider == "groq":
            groq_key = api_key or os.getenv("GROQ_API_KEY", "")
            if not groq_key or groq_key == "your_groq_api_key_here":
                raise ValueError("GROQ_API_KEY is required to switch to Groq provider.")
            from groq import AsyncGroq
            self.client = AsyncGroq(api_key=groq_key)
            logger.info(f"Switched provider to Groq (Model: {self.model_name})")
        else:
            self.api_base = api_base or (
                "http://localhost:11434/v1" if self.provider == "ollama" else "https://api.openai.com/v1"
            )
            self.api_key = api_key or ("ollama" if self.provider == "ollama" else os.getenv("OPENAI_API_KEY", "dummy"))
            self.client = AsyncOpenAI(
                base_url=self.api_base,
                api_key=self.api_key,
                timeout=15.0
            )
            logger.info(f"Switched provider to {self.provider} (Base: {self.api_base}, Model: {self.model_name})")

        return self.get_model_info()

    def get_model_info(self) -> Dict[str, Any]:
        """Return information about currently active model and available providers."""
        return {
            "provider": self.provider,
            "model": self.model_name,
            "api_base": getattr(self, "api_base", "Groq Cloud API"),
        }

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

    def _parse_tool_calls(self, message: Any) -> List[Dict[str, Any]]:
        """Extract tool calls from either standard OpenAI tool_calls structure or Hermes 3 XML format."""
        calls = []
        
        # 1. Native OpenAI / Ollama structured tool_calls
        if getattr(message, "tool_calls", None):
            for tc in message.tool_calls:
                try:
                    fn_args = json.loads(tc.function.arguments or "{}")
                except Exception:
                    fn_args = {}
                calls.append({
                    "id": getattr(tc, "id", "call_default"),
                    "name": tc.function.name,
                    "arguments": fn_args
                })
            return calls

        content = getattr(message, "content", "") or ""

        # 2. Hermes 3 XML format: <tool_call>{"name": "...", "arguments": {...}}</tool_call>
        if "<tool_call>" in content and "</tool_call>" in content:
            import re
            matches = re.findall(r"<tool_call>(.*?)</tool_call>", content, re.DOTALL)
            for i, match in enumerate(matches):
                try:
                    parsed = json.loads(match.strip())
                    calls.append({
                        "id": f"call_hermes_{i}",
                        "name": parsed.get("name", ""),
                        "arguments": parsed.get("arguments", {})
                    })
                except Exception as e:
                    logger.debug(f"Failed to parse Hermes tool_call XML: {e}")

        return calls

    async def run_step(self, user_query: str, history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """Execute a single query with tool resolution."""
        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": self._build_system_prompt()}
        ]
        
        if history:
            messages.extend(history)
            
        messages.append({"role": "user", "content": user_query})
        
        tools = self.tool_bridge.get_openai_tools()
        
        try:
            # 1. Initial LLM Call with Tool Definitions
            create_params: Dict[str, Any] = {
                "model": self.model_name,
                "messages": messages,
                "temperature": 0.3,
            }
            if tools:
                create_params["tools"] = tools
                create_params["tool_choice"] = "auto"

            response = await self.client.chat.completions.create(**create_params)
            choice = response.choices[0]
            message = choice.message

            # 2. Check for Tool Calls (Standard or Hermes 3 format)
            extracted_calls = self._parse_tool_calls(message)
            if extracted_calls:
                messages.append(message)
                executed_tools = []
                for tool_call in extracted_calls:
                    fn_name = tool_call["name"]
                    fn_args = tool_call["arguments"]
                    logger.info(f"Agent executing tool: {fn_name} with args {fn_args}")

                    # Broadcast tool execution start over WebSocket
                    try:
                        from backend.server.websocket_manager import ws_manager
                        await ws_manager.broadcast("tool_call", {"tool": fn_name, "arguments": fn_args})
                    except Exception:
                        pass

                    tool_res = await self.tool_bridge.call_tool(fn_name, fn_args)
                    executed_tools.append(fn_name)

                    # Broadcast tool execution completion
                    try:
                        from backend.server.websocket_manager import ws_manager
                        await ws_manager.broadcast("tool_result", {"tool": fn_name, "success": tool_res.get("success", True)})
                    except Exception:
                        pass

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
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
                return {"success": True, "response": final_text, "tools_called": executed_tools}

            return {"success": True, "response": message.content or "", "tools_called": []}

        except Exception as e:
            logger.error(f"Agent execution error ({self.provider}): {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "response": f"I encountered an issue connecting to the model ({self.provider}): {e}"
            }

    async def stream_response(self, user_query: str) -> AsyncGenerator[str, None]:
        """Stream response chunks asynchronously for real-time voice and UI output."""
        res = await self.run_step(user_query)
        full_text = res.get("response", "")
        for chunk in full_text.split(". "):
            if chunk:
                yield (chunk + ". ").strip()


# Global agent instance
friday_agent = FridayAgentCore()
