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
from enum import Enum
from dataclasses import dataclass

from backend.utils.intent_router import SimpleIntentRoute, route_simple_intents

logger = logging.getLogger(__name__)

SAFE_BRAIN_ACTION_PREFIXES = (
    "open_app ",
    "close_app ",
    "system ",
    "system_info ",
    "realtime ",
    "window ",
    "screenshot ",
    "FRIDAY_SLEEP",
)


def _tool_error_suffix(result: Optional[Dict[str, Any]]) -> str:
    if not result:
        return ""
    error = result.get("error")
    return f" Error: {error}" if error else ""


class IntentCategory(Enum):
    """Categories for intent classification."""
    SYSTEM = "system"         # Volume, brightness, shutdown, etc.
    TIME = "time"             # Current time
    WEATHER = "weather"       # Weather info
    REALTIME = "realtime"     # News, search, web
    GENERAL = "general"       # Static knowledge, chat
    OPEN = "open"             # Open apps/websites
    CLOSE = "close"           # Close apps
    PLAY = "play"             # Play media
    IMAGE = "generate image"  # Image generation
    SEARCH = "google search"  # Explicit Google search
    YOUTUBE = "youtube search"  # YouTube search
    CONTENT = "content"       # Writing emails, code, essays
    REMINDER = "reminder"     # Alarms, reminders
    WINDOW = "window"         # Window management
    CLIPBOARD = "clipboard"   # Clipboard operations
    SCREENSHOT = "screenshot" # Screenshot capture
    FILES = "files"           # File operations
    DOWNLOAD = "download"      # Download files
    AUTOMATION = "automation" # Mouse/keyboard automation
    CODE = "code"            # Code writing/execution
    MULTI = "multi"           # Multiple commands
    COMPLEX = "complex"       # Multi-step tasks requiring agent
    UNKNOWN = "unknown"


@dataclass
class Intent:
    """Represents classified user intent."""
    category: IntentCategory
    action: str
    raw_query: str


class DecisionClassifier:
    """Classifies user queries into intent categories using Model.py as brain."""
    
    SYSTEM_KEYWORDS = [
        "volume", "brightness", "mute", "shutdown", "restart", "sleep",
        "lock", "screen off", "turn up", "turn down", "increase", "decrease"
    ]
    TIME_KEYWORDS = ["time", "what time", "current time", "clock"]
    WEATHER_KEYWORDS = ["weather", "temperature", "forecast", "sunny", "rainy", "climate"]
    REALTIME_KEYWORDS = [
        "news", "stock", "date", "today", "current",
        "who is", "what is happening", "latest", "search"
    ]
    OPEN_KEYWORDS = ["open", "start", "launch", "check"]
    CLOSE_KEYWORDS = ["close", "quit", "exit", "stop"]
    PLAY_KEYWORDS = ["play", "resume", "pause", "skip"]
    IMAGE_KEYWORDS = ["generate", "create image", "draw", "make image"]
    SEARCH_KEYWORDS = ["search", "look up", "find"]
    YOUTUBE_KEYWORDS = ["youtube", "watch", "video"]
    CONTENT_KEYWORDS = ["write", "email", "essay", "letter", "compose"]
    REMINDER_KEYWORDS = ["remind", "alarm", "schedule", "notify"]
    WINDOW_KEYWORDS = ["minimize", "maximize", "window", "move window", "resize", "switch to", "switch app", "close tab", "next tab", "previous tab", "new tab", "activate", "app by name"]
    SCREENSHOT_KEYWORDS = ["screenshot", "capture screen", "take photo", "screen shot", "take a screenshot"]
    CLIPBOARD_KEYWORDS = ["copy", "paste", "clipboard", "copy text"]
    FILES_KEYWORDS = ["read file", "write file", "delete file", "create folder", "list files", "list the files", "show files", "files in"]
    DOWNLOAD_KEYWORDS = ["download", "save file", "save as", "save this"]
    AUTOMATION_KEYWORDS = ["click", "type", "press key", "mouse"]
    CODE_KEYWORDS = ["write code", "create script", "python", "javascript", "code", "program", "run code", "execute"]
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client
        self._model_classifier = None
    
    def _get_model_classifier(self):
        """Lazy load Model.py classifier."""
        if self._model_classifier is None:
            try:
                from backend.core.model import classify_query as model_classify
                self._model_classifier = model_classify
            except Exception as e:
                logger.warning(f"Could not load Model.py classifier: {e}")
                self._model_classifier = None
        return self._model_classifier
    
    def classify(self, query: str) -> Intent:
        """
        Classify the user query into an intent.
        Uses Model.py (LLM) as primary brain, falls back to rules.
        
        Args:
            query: User input string
            
        Returns:
            Intent object with category and action
        """
        # Try Model.py first (the brain) - use LLM for ALL queries
        model_classify = self._get_model_classifier()
        if model_classify:
            try:
                result = model_classify(query)
                if result and len(result) > 0:
                    # Parse "category action" format from Model.py
                    first_result = result[0].strip()
                    parts = first_result.split(" ", 1)
                    category_str = parts[0].lower()
                    action = parts[1] if len(parts) > 1 else query
                    
                    # Map to enum - expanded to include all categories
                    category_map = {
                        "system": IntentCategory.SYSTEM,
                        "system_info": IntentCategory.SYSTEM,
                        "realtime": IntentCategory.REALTIME,
                        "general": IntentCategory.GENERAL,
                        "open": IntentCategory.OPEN,
                        "open_app": IntentCategory.OPEN,
                        "close": IntentCategory.CLOSE,
                        "close_app": IntentCategory.CLOSE,
                        "play": IntentCategory.PLAY,
                        "youtube": IntentCategory.YOUTUBE,
                        "google": IntentCategory.REALTIME,
                        "search": IntentCategory.REALTIME,
                        "generate": IntentCategory.IMAGE,
                        "content": IntentCategory.CONTENT,
                        "reminder": IntentCategory.REMINDER,
                        "window": IntentCategory.WINDOW,
                        "screenshot": IntentCategory.SCREENSHOT,
                        "clipboard": IntentCategory.CLIPBOARD,
                        "files": IntentCategory.FILES,
                        "download": IntentCategory.DOWNLOAD,
                        "automation": IntentCategory.AUTOMATION,
                        "code": IntentCategory.CODE,
                        "click": IntentCategory.AUTOMATION,
                        "double click": IntentCategory.AUTOMATION,
                        "python": IntentCategory.CODE,
                    }
                    
                    # Even if LLM returns "general", check keywords for specific commands
                    category = category_map.get(category_str, IntentCategory.GENERAL)
                    
                    # If multiple intents (comma-separated results from LLM)
                    if len(result) > 1:
                        # Store multiple results for processing
                        return Intent(
                            category=IntentCategory.MULTI,
                            action=query,  # Store original query
                            raw_query=query
                        )
                    
                    if category == IntentCategory.GENERAL:
                        # Try rule-based classification as fallback for general
                        rule_category, rule_action = self._rule_based_classify(query.lower().strip())
                        if rule_category != IntentCategory.GENERAL:
                            return Intent(
                                category=rule_category,
                                action=rule_action,
                                raw_query=query
                            )
                    
                    return Intent(
                        category=category,
                        action=action,
                        raw_query=query
                    )
            except Exception as e:
                logger.warning(f"Model.py classification failed: {e}")
        
        # Fall back to rule-based
        query_lower = query.lower().strip()
        
        # Check for multi-intent (comma separated)
        if "," in query:
            query_lower = query_lower.split(",")[0].strip()
        
        category, action = self._rule_based_classify(query_lower)
        
        return Intent(
            category=category,
            action=action if action else query,
            raw_query=query
        )
    
    def _rule_based_classify(self, query: str) -> tuple[IntentCategory, str]:
        """Rule-based intent classification."""
        
        # System commands
        for kw in self.SYSTEM_KEYWORDS:
            if kw in query:
                return IntentCategory.SYSTEM, query
        
        # Time queries
        for kw in self.TIME_KEYWORDS:
            if kw in query:
                return IntentCategory.TIME, query
        
        # Weather queries
        for kw in self.WEATHER_KEYWORDS:
            if kw in query:
                return IntentCategory.WEATHER, query
        
        # Open apps/websites
        for kw in self.OPEN_KEYWORDS:
            if query.startswith(kw) or f" {kw}" in query:
                return IntentCategory.OPEN, query.replace(kw, "").strip()
        
        # Close apps
        for kw in self.CLOSE_KEYWORDS:
            if query.startswith(kw) or f" {kw}" in query:
                return IntentCategory.CLOSE, query.replace(kw, "").strip()
        
        # Play media
        for kw in self.PLAY_KEYWORDS:
            if query.startswith(kw) or f" {kw}" in query:
                return IntentCategory.PLAY, query.replace(kw, "").strip()
        
        # Image generation
        for kw in self.IMAGE_KEYWORDS:
            if kw in query:
                return IntentCategory.IMAGE, query.replace(kw, "").strip()
        
        # YouTube
        for kw in self.YOUTUBE_KEYWORDS:
            if kw in query:
                return IntentCategory.YOUTUBE, query.replace(kw, "").strip()
        
        # Search
        for kw in self.SEARCH_KEYWORDS:
            if query.startswith(kw):
                return IntentCategory.REALTIME, query.replace(kw, "").strip()
        
        # Content/Writing
        for kw in self.CONTENT_KEYWORDS:
            if kw in query:
                return IntentCategory.CONTENT, query
        
        # Reminders
        for kw in self.REMINDER_KEYWORDS:
            if kw in query:
                return IntentCategory.REMINDER, query
        
        # Window management
        for kw in self.WINDOW_KEYWORDS:
            if kw in query:
                return IntentCategory.WINDOW, query
        
        # Screenshot
        for kw in self.SCREENSHOT_KEYWORDS:
            if kw in query:
                return IntentCategory.SCREENSHOT, query
        
        # Clipboard
        for kw in self.CLIPBOARD_KEYWORDS:
            if kw in query:
                return IntentCategory.CLIPBOARD, query
        
        # Files
        for kw in self.FILES_KEYWORDS:
            if kw in query:
                return IntentCategory.FILES, query
        
        # Download
        for kw in self.DOWNLOAD_KEYWORDS:
            if kw in query:
                return IntentCategory.DOWNLOAD, query
        
        # Automation
        for kw in self.AUTOMATION_KEYWORDS:
            if kw in query:
                return IntentCategory.AUTOMATION, query
        
        # Code
        for kw in self.CODE_KEYWORDS:
            if kw in query:
                return IntentCategory.CODE, query
        
        # Realtime
        for kw in self.REALTIME_KEYWORDS:
            if kw in query:
                return IntentCategory.REALTIME, query
        
        # Default to general
        return IntentCategory.GENERAL, query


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
        
        self.llm_config = get_llm_config()
        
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
        self.last_screenshot_path = None
        
        if config:
            self.config.update(config)
        
        self._init_components()
    
    def _init_components(self):
        """Initialize all components lazily."""
        # Don't initialize LLM client here - lazy load
        self._llm_client = None
        self._chatbot = None
        self._agent = None
        self._tools = {}
        
        # Initialize classifier without LLM client first
        self.classifier = DecisionClassifier(None)
    
    @property
    def llm_client(self):
        """Lazy load LLM client."""
        if self._llm_client is None:
            try:
                from openai import OpenAI
                client_config = self.llm_config.get_openai_client_config()
                self._llm_client = OpenAI(**client_config)
                # Update classifier with client
                self.classifier.llm_client = self._llm_client
            except Exception as e:
                logger.warning(f"Could not initialize LLM client: {e}")
        return self._llm_client
    
    @property
    def chatbot(self):
        """Lazy load chatbot."""
        if self._chatbot is None:
            from backend.core.chatbot import FridayBot
            self._chatbot = FridayBot(self.config)
        return self._chatbot
    
    @property
    def smolagent(self):
        """Lazy load smolagent for complex tasks."""
        if self._agent is None:
            from smolagents import CodeAgent, LiteLLMModel
            from smolagents import DuckDuckGoSearchTool, WikipediaSearchTool, PythonInterpreterTool
            
            # Use LLM config for smolagent
            model_config = self.llm_config.get_smolagents_model_config()
            model_config["num_ctx"] = 8192
            
            model = LiteLLMModel(**model_config)
            
            self._agent = CodeAgent(
                tools=[
                    PythonInterpreterTool(),
                    DuckDuckGoSearchTool(),
                    WikipediaSearchTool(),
                ],
                model=model
            )
        return self._agent
    
    def process(self, user_input: str, return_intent: bool = False):
        """
        Process user input and return response.
        Deterministic routing handles simple commands first, then the LLM
        handles ambiguous or open-ended requests.
        
        Args:
            user_input: Raw user input string
            return_intent: If True, returns (response, intent_category) tuple
            
        Returns:
            Response string, or tuple (response, intent_category) if return_intent=True
        """
        try:
            # Check for capability queries first (before LLM)
            user_lower = user_input.lower().strip()
            capability_keywords = [
                "what can you do", "what are your capabilities", "what can you help with",
                "help me", "what do you know", "list your commands", "your capabilities",
                "what things can you help with", "what can you help me with",
                "what all can you do", "everything you can do", "show me what you can do"
            ]
            if any(kw in user_lower for kw in capability_keywords):
                return self._get_capabilities_response()
            
            routes = route_simple_intents(user_input, source="text")
            if routes:
                response = self._handle_deterministic_routes(routes)
                intent_name = ", ".join(route.canonical_action for route in routes)
            else:
                brain_actions = self._classify_with_brain(user_input)
                actionable_brain_actions = [
                    action for action in brain_actions if not action.lower().startswith("general")
                ]

                if actionable_brain_actions and all(
                    action == "FRIDAY_SLEEP" or action.startswith(SAFE_BRAIN_ACTION_PREFIXES)
                    for action in actionable_brain_actions
                ):
                    response = self._handle_brain_actions(actionable_brain_actions)
                    intent_name = ", ".join(actionable_brain_actions)
                elif brain_actions and all(action.lower().startswith("general") for action in brain_actions):
                    response = self._handle_chat(user_input)
                    intent_name = "general"
                else:
                    response = self._handle_with_llm(user_input)
                    intent_name = "llm_brain"
                    if response == "FRIDAY_SLEEP":
                        intent_name = IntentCategory.SYSTEM.value
            if return_intent:
                return response, intent_name
            return response
        except Exception as e:
            logger.error(f"Error processing intent: {e}")
            err_msg = f"I encountered an error: {str(e)}"
            if return_intent:
                return err_msg, "error"
            return err_msg

    def _handle_deterministic_routes(self, routes: List[SimpleIntentRoute]) -> str:
        responses: List[str] = []
        for route in routes:
            result = self._execute_deterministic_route(route)
            if result:
                responses.append(result)
        return " | ".join(responses) if responses else "Action executed."

    def _classify_with_brain(self, user_input: str) -> List[str]:
        model_classify = self.classifier._get_model_classifier()
        if not model_classify:
            return []

        try:
            results = model_classify(user_input)
        except Exception as exc:
            logger.warning(f"Model.py classification failed inside FridayAgent: {exc}")
            return []

        cleaned = [
            item.strip()
            for item in results
            if isinstance(item, str) and item.strip()
        ]
        return cleaned

    def _handle_brain_actions(self, action_lines: List[str]) -> str:
        responses: List[str] = []
        for action in action_lines:
            result = self._execute_canonical_brain_action(action)
            if result:
                responses.append(result)
        return " | ".join(responses) if responses else "Action executed."

    def _execute_canonical_brain_action(self, action: str) -> Optional[str]:
        if action == "FRIDAY_SLEEP":
            return "FRIDAY_SLEEP"

        if action.startswith("system_info "):
            metric = action.replace("system_info", "", 1).strip() or "summary"
            return self._format_system_info(metric)

        if action.startswith("realtime "):
            return self._handle_realtime(action.replace("realtime", "", 1).strip())

        if action.startswith("system "):
            return self._handle_system(action.replace("system", "", 1).strip())

        return self._execute_action(action)

    def _execute_deterministic_route(self, route: SimpleIntentRoute) -> Optional[str]:
        action = route.canonical_action

        if action == "FRIDAY_SLEEP":
            return "FRIDAY_SLEEP"

        if action.startswith("system_info "):
            metric = route.target or "summary"
            return self._format_system_info(metric)

        if action.startswith("realtime "):
            return self._handle_realtime(action.replace("realtime", "", 1).strip())

        if action.startswith("screenshot "):
            return self._handle_screenshot(action)

        if action.startswith("system "):
            return self._handle_system(action.replace("system", "", 1).strip())

        return self._execute_action(action)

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
- Open: "open the latest screenshot", "open screenshot 2"
- Delete: "delete screenshot", "delete all screenshots"
- List: "list screenshots"

**Info & Search**
- Time/Date: "what's the time?", "what day is it?"
- System: "system info", "cpu usage", "battery status"
- Web: "search for python tutorial", "who is Elon Musk"

**More**
- Control media (play/pause), clipboard, files, code"""
    
    def _execute_single_intent(self, category: IntentCategory, action: str) -> Optional[str]:
        """Execute a single intent and return response."""
        try:
            if category == IntentCategory.OPEN:
                return self._handle_open(action)
            elif category == IntentCategory.CLOSE:
                return self._handle_close(action)
            elif category == IntentCategory.SYSTEM:
                return self._handle_system(action)
            elif category == IntentCategory.SCREENSHOT:
                return self._handle_screenshot(action)
            elif category == IntentCategory.REALTIME:
                return self._handle_realtime(action)
            elif category == IntentCategory.YOUTUBE:
                return self._handle_youtube(action)
            elif category == IntentCategory.FILES:
                return self._handle_files(action)
            elif category == IntentCategory.DOWNLOAD:
                return self._handle_download(action)
            elif category == IntentCategory.AUTOMATION:
                return self._handle_automation(action)
            elif category == IntentCategory.CODE:
                return self._handle_code(action)
            elif category == IntentCategory.WINDOW:
                return self._handle_window(action)
            elif category == IntentCategory.CLIPBOARD:
                return self._handle_clipboard(action)
            # GENERAL falls through to chatbot
            return None
        except Exception as e:
            logger.error(f"Error executing intent: {e}")
            return None
    
    def _handle_time(self, query: str) -> str:
        """Handle time queries - completely free!"""
        from datetime import datetime
        
        now = datetime.now()
        time_str = now.strftime("%I:%M %p")
        date_str = now.strftime("%A, %B %d, %Y")
        
        if "date" in query.lower():
            return f"Today is {date_str}."
        return f"The current time is {time_str}."
    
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
        except Exception as e:
            logger.error(f"Weather error: {e}")
            return "Weather service is currently unavailable."
    
    def _handle_system(self, action: str) -> str:
        """Handle system control commands."""
        from backend.tools.system import (
            adjust_volume, adjust_brightness, mute_audio,
            shutdown_pc, restart_pc, lock_pc, sleep_pc, system_info
        )
        
        action_lower = action.lower()
        
        if any(w in action_lower for w in ["volume", "mute", "sound"]):
            if "unmute" in action_lower:
                result = mute_audio(False)
                return "Audio unmuted." if result.get("success") else "Failed to unmute."
            
            if "mute" in action_lower:
                result = mute_audio(True)
                return "Audio muted." if result.get("success") else "Failed to mute."
            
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
                    else f"Failed to increase volume.{_tool_error_suffix(result)}"
                )
            
            if "decrease" in action_lower or "down" in action_lower or "quieter" in action_lower or "lower" in action_lower:
                from backend.tools.system import get_volume_level
                current = get_volume_level()
                new_level = max(0, current - 10)
                result = adjust_volume(new_level)
                return (
                    f"Volume decreased to {new_level}%."
                    if result.get("success")
                    else f"Failed to decrease volume.{_tool_error_suffix(result)}"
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
                    else f"Failed to increase brightness.{_tool_error_suffix(result)}"
                )
            
            if "decrease" in action_lower or "down" in action_lower or "dim" in action_lower or "darker" in action_lower:
                from backend.tools.system import get_brightness_level
                current = get_brightness_level()
                new_level = max(0, current - 10)
                result = adjust_brightness(new_level)
                return (
                    f"Brightness decreased to {new_level}%."
                    if result.get("success")
                    else f"Failed to decrease brightness.{_tool_error_suffix(result)}"
                )
        
        if "shutdown" in action_lower or "shut down" in action_lower:
            result = shutdown_pc()
            return "Shutting down." if result.get("success") else "Failed to shutdown."
        
        if "restart" in action_lower or "reboot" in action_lower:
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
            return "Putting the PC to sleep." if result.get("success") else "Failed to put the PC to sleep."
        
        if "info" in action_lower or "system" in action_lower:
            info = system_info()
            if info.get("success"):
                return (f"System: {info['platform']} | "
                       f"CPU: {info['cpu_percent']}% | "
                       f"RAM: {info['memory_percent']}% | "
                       f"Battery: {info.get('battery', 'N/A')}%")
        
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
    
    def _handle_realtime(self, query: str) -> str:
        """Handle realtime/search queries."""
        from backend.tools.search import web_search, wikipedia_search, news_search
        
        query_lower = query.strip().lower()
        
        # Catch time queries (misclassified as realtime)
        if any(kw in query_lower for kw in ["time", "clock", "what time"]):
            return self._handle_time(query)

        if any(kw in query_lower for kw in ["date", "what day", "today"]):
            return self._handle_time(query)
        
        # Catch weather queries (misclassified as realtime)
        if any(kw in query_lower for kw in ["weather", "temperature", "forecast", "sunny", "rainy"]):
            return self._handle_weather(query)
        
        # Check for Wikipedia
        if "who is" in query_lower or "what is" in query_lower or "explain" in query_lower:
            topic = query_lower.replace("who is", "").replace("what is", "").replace("explain", "").strip()
            result = wikipedia_search(topic)
            if result.get("success"):
                return result["summary"]
        
        # Check for news
        if "news" in query_lower:
            result = news_search(query_lower.replace("news", "").strip())
            if result.get("success"):
                if result["results"]:
                    return f"Top news: {result['results'][0]['title']}"
        
        # Regular web search
        result = web_search(query)
        if result.get("success") and result["results"]:
            top = result["results"][0]
            return f"{top['title']}: {top['body'][:200]}..."
        
        return "Search failed."
    
    def _handle_youtube(self, query: str) -> str:
        """Handle YouTube search."""
        from backend.tools.search import youtube_search
        from backend.tools.apps import open_url
        
        query = query.strip()
        
        # First search
        result = youtube_search(query)
        
        if result.get("success") and result["results"]:
            # Open first result
            video_url = result["results"][0]["href"]
            open_url(video_url)
            return f"Playing: {result['results'][0]['title']}"
        
        return "No videos found."
    
    def _handle_image(self, prompt: str) -> str:
        """Handle image generation."""
        # Placeholder for image generation integration
        return f"Image generation for '{prompt}' - Feature coming soon."
    
    def _handle_play(self, query: str) -> str:
        """Handle media playback."""
        # Could integrate with Spotify, YouTube, etc.
        # For now, route to YouTube
        return self._handle_youtube(query)
    
    def _handle_complex(self, query: str) -> str:
        """Handle complex multi-step tasks using smolagent."""
        try:
            result = self.smolagent.run(query)
            return str(result)
        except Exception as e:
            logger.error(f"Agent error: {e}")
            return f"Agent error: {str(e)}. Falling back to chatbot."
    
    def _handle_content(self, query: str) -> str:
        """Handle content creation (writing)."""
        return self._handle_chat(query)
    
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
            return "Tab closed." if result.get("success") else f"Failed: {result.get('error')}"
        
        if "next tab" in action_lower or ("switch" in action_lower and "next" in action_lower):
            result = switch_browser_tab("next")
            return "Switched to next tab." if result.get("success") else f"Failed: {result.get('error')}"
        
        if "previous tab" in action_lower or "prev tab" in action_lower or ("switch" in action_lower and "previous" in action_lower):
            result = switch_browser_tab("previous")
            return "Switched to previous tab." if result.get("success") else f"Failed: {result.get('error')}"
        
        # "switch to tab 3" or "go to tab 3"
        import re
        tab_match = re.search(r'tab\s+(\d+)', action_lower)
        if tab_match:
            tab_num = int(tab_match.group(1))
            result = switch_to_browser_tab(tab_num)
            return f"Switched to tab {tab_num}." if result.get("success") else f"Failed: {result.get('error')}"
        
        if "new tab" in action_lower or "open new tab" in action_lower:
            # Check if there's a URL in the action
            url_match = re.search(r'(https?://[^\s]+)', action)
            url = url_match.group(1) if url_match else ""
            result = open_new_browser_tab(url)
            return "New tab opened." if result.get("success") else f"Failed: {result.get('error')}"
        
        # App-specific operations (minimize/maximize/close app by name)
        if "close" in action_lower and not "tab" in action_lower:
            # Extract app name from "close edge" or "close the edge"
            app_match = re.search(r'close\s+(?:the\s+)?(.+?)(?:\s|$)', action_lower)
            if app_match:
                app_name = app_match.group(1).strip()
                if app_name and app_name not in ["window", "tab", "browser"]:
                    result = close_app_by_name(app_name)
                    return f"Closed {app_name}." if result.get("success") else f"Failed: {result.get('error')}"
        
        if "minimize" in action_lower:
            app_match = re.search(r'minimize\s+(?:the\s+)?(.+?)(?:\s|$)', action_lower)
            if app_match:
                app_name = app_match.group(1).strip()
                if app_name and app_name not in ["window"]:
                    result = minimize_app_by_name(app_name)
                    return f"Minimized {app_name}." if result.get("success") else f"Failed: {result.get('error')}"
        
        if "maximize" in action_lower or "expand" in action_lower:
            app_match = re.search(r'(?:maximize|expand)\s+(?:the\s+)?(.+?)(?:\s|$)', action_lower)
            if app_match:
                app_name = app_match.group(1).strip()
                if app_name and app_name not in ["window"]:
                    result = maximize_app_by_name(app_name)
                    return f"Maximized {app_name}." if result.get("success") else f"Failed: {result.get('error')}"
        
        # General window operations
        if "minimize" in action_lower or "minimise" in action_lower:
            result = minimize_window()
            return "Window minimized." if result.get("success") else f"Failed: {result.get('error')}"
        
        if "maximize" in action_lower or "maximise" in action_lower or "expand" in action_lower:
            result = maximize_window()
            return "Window maximized." if result.get("success") else f"Failed: {result.get('error')}"
        
        if "close" in action_lower:
            result = close_window()
            return "Window closed." if result.get("success") else f"Failed: {result.get('error')}"
        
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
                    return f"Switched to {app_name}." if result.get("success") else f"Failed: {result.get('error')}"
            else:
                # Just "switch app" or "switch to next app"
                result = switch_to_app()
                return "Switched to next app." if result.get("success") else f"Failed: {result.get('error')}"
        
        if "previous" in action_lower and ("app" in action_lower or "window" in action_lower):
            result = switch_to_previous_app()
            return "Switched to previous app." if result.get("success") else f"Failed: {result.get('error')}"
        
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
            return "Screenshot failed."
        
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
                return f"Deleted {count} screenshot(s)."
            return result.get("error", "Failed to delete screenshots.")
        
        # Delete screenshot - requires explicit "delete" + "screenshot"
        if "delete" in action_lower and "screenshot" in action_lower:
            result = delete_screenshot()
            return "Screenshot deleted." if result.get("success") else "Failed to delete."
        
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
            return "Screenshot failed."
        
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
            
            lines = [f"Found {count} screenshot(s):"]
            for f in files:
                idx = f.get("index", "?")
                name = f.get("name", "unknown")
                lines.append(f"{idx}. {name}")
            return "\n".join(lines)
        return "Failed to list screenshots."
    
    def _handle_image(self, prompt: str) -> str:
        """Handle image generation - now also handles screenshots."""
        from backend.tools.screenshot import take_screenshot
        
        prompt_lower = prompt.lower()
        
        # Check if it's actually a screenshot request
        if any(kw in prompt_lower for kw in ["screenshot", "capture screen", "screen shot", "take photo"]):
            result = take_screenshot()
            if result.get("success"):
                return "Screenshot taken."
            return "Screenshot failed."
        
        return "Image generation feature coming soon."
    
    def _handle_clipboard(self, action: str) -> str:
        """Handle clipboard commands."""
        from backend.tools.clipboard import read_clipboard, write_clipboard, get_clipboard_history
        
        action_lower = action.lower()
        
        if "read" in action_lower or "show" in action_lower or "what" in action_lower:
            content = read_clipboard()
            if content:
                return f"Clipboard: {content[:200]}"
            return "Clipboard is empty."
        
        if "history" in action_lower:
            history = get_clipboard_history()
            if history:
                return f"Clipboard history: {'; '.join(history[-3:])}"
            return "No clipboard history."
        
        # If there's a target like "copy X", extract it
        if "copy" in action_lower:
            # Extract what to copy from action
            text = action_lower.replace("copy", "").strip()
            if text:
                write_clipboard(text)
                return f"Copied to clipboard: {text}"
        
        return "Clipboard command not recognized."
    
    def _handle_files(self, action: str) -> str:
        """Handle file operations."""
        from backend.tools.files import (
            read_file, write_file, delete_file,
            list_directory, create_directory, file_exists
        )
        
        action_lower = action.lower()
        
        # List files/directory - check for drive letters or paths
        if "list" in action_lower or "show files" in action_lower or "what files" in action_lower or "files in" in action_lower:
            import os
            
            # Extract path from command
            path = None
            
            # Check for drive letters (c drive, d drive, etc.)
            if "c:" in action_lower or "c drive" in action_lower:
                path = "C:/"
            elif "d:" in action_lower or "d drive" in action_lower:
                path = "D:/"
            elif "e:" in action_lower or "e drive" in action_lower:
                path = "E:/"
            elif "downloads" in action_lower:
                path = os.path.expanduser("~/Downloads")
            elif "desktop" in action_lower:
                path = os.path.expanduser("~/Desktop")
            elif "documents" in action_lower:
                path = os.path.expanduser("~/Documents")
            
            # Default to Downloads if no specific path found
            if path is None:
                path = os.path.expanduser("~/Downloads")
            
            result = list_directory(path)
            if result.get("success"):
                items = result.get("items", [])[:10]
                names = [i["name"] for i in items]
                return f"Files in {path}: {', '.join(names)}"
            return f"Could not list directory: {result.get('error')}"
        
        # Create folder
        if "create folder" in action_lower or "make folder" in action_lower:
            # Extract folder name
            folder_name = action_lower.replace("create folder", "").replace("make folder", "").strip()
            if folder_name:
                import os
                path = os.path.join(os.path.expanduser("~"), folder_name)
                result = create_directory(path)
                if result.get("success"):
                    return f"Created folder: {folder_name}"
                return f"Failed: {result.get('error')}"
        
        return "File command not recognized. Try: list files, create folder."
    
    def _handle_download(self, action: str) -> str:
        """Handle download commands."""
        from backend.tools.downloader import download_file, download_youtube, get_download_path
        
        action_lower = action.lower()
        
        # YouTube download
        if "youtube" in action_lower or "video" in action_lower or "song" in action_lower:
            # This would need URL extraction - return a prompt
            return "For YouTube downloads, please provide the video URL."
        
        # Generic URL download
        if "http://" in action_lower or "https://" in action_lower:
            # Extract URL
            urls = re.findall(r'https?://[^\s]+', action_lower)
            if urls:
                result = download_file(urls[0])
                if result.get("success"):
                    return f"Downloaded: {result.get('filename')} to {result.get('path')}"
                return f"Download failed: {result.get('error')}"
        
        return "For downloads, please provide a URL."
    
    def _handle_automation(self, action: str) -> str:
        """Handle mouse/keyboard automation."""
        from backend.tools.automation import (
            mouse_click, mouse_move, type_text, press_key, press_hotkey
        )
        
        action_lower = action.lower()
        
        if "click" in action_lower:
            if "double" in action_lower:
                result = mouse_click()
                return "Clicked." if result.get("success") else f"Failed: {result.get('error')}"
            
            # Try to parse coordinates
            nums = re.findall(r'\d+', action)
            if len(nums) >= 2:
                x, y = int(nums[0]), int(nums[1])
                result = mouse_click(x, y)
            else:
                result = mouse_click()
            return "Clicked." if result.get("success") else f"Failed: {result.get('error')}"
        
        if "type" in action_lower or "write" in action_lower:
            text = action_lower.replace("type", "").replace("write", "").strip()
            if text:
                result = type_text(text)
                return f"Typed: {text}" if result.get("success") else f"Failed: {result.get('error')}"
        
        if "press" in action_lower:
            key = action_lower.replace("press", "").strip()
            if key:
                result = press_key(key)
                return f"Pressed: {key}" if result.get("success") else f"Failed: {result.get('error')}"
        
        return "Automation command not recognized."
    
    def _handle_code(self, query: str) -> str:
        """Handle code generation and execution."""
        from backend.tools.code import create_code_file, execute_code
        
        query_lower = query.lower()
        
        # Check if user wants to run code
        if "run" in query_lower or "execute" in query_lower or "run code" in query_lower:
            # Extract code to run - this is complex, so use smolagent
            return self._handle_complex(query)
        
        # Check if user wants to create a file
        if "create" in query_lower or "write" in query_lower or "make" in query_lower:
            # Detect language
            language = "python"
            if "javascript" in query_lower or " js " in query_lower:
                language = "javascript"
            elif "html" in query_lower:
                language = "html"
            elif "css" in query_lower:
                language = "css"
            elif "batch" in query_lower or ".bat" in query_lower:
                language = "batch"
            elif "powershell" in query_lower or " ps1" in query_lower:
                language = "powershell"
            
            # Extract filename
            filename_match = re.search(r'(?:file|script|program|called|named)\s+["\']?(\w+\.?\w*)["\']?', query_lower)
            if filename_match:
                filename = filename_match.group(1)
            else:
                filename = f"script_{language}"
            
            # Extract description
            description = query
            
            result = create_code_file(filename, template=language, description=description)
            
            if result.get("success"):
                return f"Created {filename} at {result.get('path')}. Would you like me to run it?"
            return f"Failed to create file: {result.get('error')}"
        
        # Default - ask LLM for code
        return self._handle_chat(query)
    
    def _handle_with_llm(self, query: str) -> str:
        """
        Use LLM brain to process query with tool context.
        This allows the LLM to better understand user intent.
        """
        from backend.core.llm import chat_completion
        from backend.utils.prompts import FRIDAY_PERSONA
        from datetime import datetime
        
        now = datetime.now()
        current_date = now.strftime("%A, %B %d, %Y")
        current_time = now.strftime("%I:%M %p")
        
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
            {"role": "system", "content": FRIDAY_PERSONA + "\n\n" + tool_context},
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
            
            # BEFORE executing actions, validate they make sense for the query
            if action_lines:
                query_lower = query.lower()
                
                # If query doesn't contain explicit action words, don't execute screenshot
                if any("screenshot" in a.lower() or "take_screenshot" in a.lower() for a in action_lines):
                    if "screenshot" not in query_lower:
                        action_lines = []  # Clear - shouldn't take screenshot
                
                # If query is a question or statement, don't open apps
                if any("open" in a.lower() or "open_app" in a.lower() for a in action_lines):
                    if any(q in query_lower for q in ["what", "how", "can you", "list", "your"]):
                        action_lines = []
                
                # FRIDAY_SLEEP validation - only trigger if query explicitly contains sleep words
                if any("friday_sleep" in a.lower() for a in action_lines):
                    sleep_words = ["go to sleep", "sleep friday", "friday sleep", "go to bed", "goodnight"]
                    if not any(s in query_lower for s in sleep_words):
                        action_lines = []  # Don't trigger sleep unless explicitly requested
            
            # If no ACTION lines, check user query intent directly
            if not action_lines:
                query_lower = query.lower()
                routed_actions = route_simple_intents(query, source="text")
                if routed_actions:
                    action_lines = [route.canonical_action for route in routed_actions]
                
                # Check for screenshot/screen source - handle common misheard variations
                if not action_lines and any(kw in query_lower for kw in ["screenshot", "screen source", "screen shot", "screen snap", "snap"]):
                    if "delete" in query_lower:
                        action_lines = ["delete_screenshot"]
                    elif "open" in query_lower or "show" in query_lower:
                        action_lines = ["take_screenshot_and_open"]
                    elif "list" in query_lower:
                        action_lines = ["list_screenshots"]
                    elif "close" in query_lower:
                        action_lines = ["close_current_window"]
                    else:
                        action_lines = ["take_screenshot"]
                
                # Check for delete all screenshots
                elif not action_lines and "delete" in query_lower and ("all" in query_lower or "clear" in query_lower):
                    if "screenshot" in query_lower or "screen" in query_lower:
                        action_lines = ["delete_all_screenshots"]
                    else:
                        return self._handle_chat(query) if len(query.split()) > 3 else "I didn't catch that. What would you like to delete?"
                
                # Check for delete commands without screenshot keyword
                elif not action_lines and "delete" in query_lower:
                    return self._handle_chat(query) if len(query.split()) > 3 else "I didn't catch that. What would you like to delete?"
                
                # Check for open commands - direct match
                elif not action_lines and (query_lower.startswith("open ") or " open " in query_lower):
                    # Extract app name from "open X"
                    import re
                    match = re.search(r'open\s+(.+?)(?:\s+and|\s+then|$)', query_lower)
                    if match:
                        app_name = match.group(1).strip()
                        action_lines = [f"open_app {app_name}"]
                    elif query_lower.startswith("open "):
                        app_name = query_lower[5:].strip()
                        action_lines = [f"open_app {app_name}"]
                
                # Check for close commands
                elif not action_lines and (query_lower.startswith("close ") or " close " in query_lower):
                    import re
                    match = re.search(r'close\s+(.+?)(?:\s+and|\s+then|$)', query_lower)
                    if match:
                        app_name = match.group(1).strip()
                        action_lines = [f"close_app {app_name}"]
                    elif query_lower.startswith("close "):
                        app_name = query_lower[6:].strip()
                        action_lines = [f"close_app {app_name}"]
                
                # Check for switch to app / activate app
                if not action_lines and ("switch to " in query_lower or "activate " in query_lower):
                    import re
                    match = re.search(r'(?:switch to|activate)\s+(?:the\s+)?(.+?)(?:\s|$)', query_lower)
                    if match:
                        app_name = match.group(1).strip()
                        action_lines = [f"window activate_app_by_name {app_name}"]
                
                # Check for minimize/maximize specific app
                if not action_lines and "minimize " in query_lower:
                    import re
                    match = re.search(r'minimize\s+(?:the\s+)?(.+?)(?:\s|$)', query_lower)
                    if match:
                        app_name = match.group(1).strip()
                        action_lines = [f"window minimize_app_by_name {app_name}"]
                
                if not action_lines and ("maximize " in query_lower or "expand " in query_lower):
                    import re
                    match = re.search(r'(?:maximize|expand)\s+(?:the\s+)?(.+?)(?:\s|$)', query_lower)
                    if match:
                        app_name = match.group(1).strip()
                        action_lines = [f"window maximize_app_by_name {app_name}"]
                
                # Check for browser tab operations
                if not action_lines and "close" in query_lower and ("tab" in query_lower or "browser" in query_lower):
                    action_lines = ["window close_browser_tab"]
                elif not action_lines and ("next tab" in query_lower or "switch tab" in query_lower):
                    action_lines = ["window switch_browser_tab next"]
                elif not action_lines and "previous tab" in query_lower:
                    action_lines = ["window switch_browser_tab previous"]
                elif not action_lines and ("new tab" in query_lower or "open new tab" in query_lower):
                    action_lines = ["window open_new_browser_tab"]

                if not action_lines and (
                    any(kw in query_lower for kw in ["system info", "check stats", "check system", "system stats", "current system stats"])
                    or ("battery" in query_lower and any(x in query_lower for x in ["status", "percent", "level"]))
                    or ("cpu" in query_lower and any(x in query_lower for x in ["usage", "status", "percent", "stats", "info"]))
                    or (any(x in query_lower for x in ["ram", "memory"]) and any(x in query_lower for x in ["usage", "status", "percent", "stats", "info"]))
                ):
                    routed_actions = route_simple_intents(query, source="text")
                    if routed_actions:
                        return self._handle_deterministic_routes(routed_actions)
                
                # Check for time queries
                elif not action_lines and ("time" in query_lower or "what time" in query_lower):
                    from datetime import datetime
                    current_time = datetime.now().strftime("%I:%M %p")
                    return f"Current time is {current_time}."
                
                # Check for capabilities/questions about what FRIDAY can do
                elif not action_lines and any(kw in query_lower for kw in ["what can you", "what do you", "list your", "your capabilities", "tasks you", "features"]):
                    return self._get_capabilities_response()
                
                # Check for code/program creation - more strict
                elif not action_lines and any(kw in query_lower for kw in ["write", "create", "make", "code", "program"]):
                    # Only take screenshot if explicitly "screenshot" or "capture"
                    if "screenshot" not in query_lower and "capture" not in query_lower:
                        return self._handle_code(query)
            
            if not action_lines:
                # No actions - check if it's a question or statement that needs conversational response
                query_lower = query.lower()
                
                # System info query
                if any(kw in query_lower for kw in ["system info", "check stats", "check system", "system stats"]):
                    return self._format_system_info("summary")
                
                # Time query
                if "time" in query_lower:
                    from datetime import datetime
                    current_time = datetime.now().strftime("%I:%M %p")
                    return f"Current time is {current_time}."
                
                # Capabilities question
                if any(kw in query_lower for kw in ["what can you", "what do you", "list your", "your capabilities", "tasks you", "features", "things you"]):
                    return self._get_capabilities_response()
                
                # Just return the LLM response for other cases
                return response
            
            # Execute each action
            responses = []
            for action_line in action_lines:
                action_result = self._execute_action(action_line)
                if action_result:
                    responses.append(action_result)
            
            if responses:
                return " | ".join(responses)
            return "Action executed."
            
        except Exception as e:
            logger.error(f"LLM handle error: {e}")
        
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
                return f"Volume set to {level}%." if result.get("success") else "Failed."
            
            # Check for increase/decrease
            if "increase" in action_line.lower() or "up" in action_line.lower() or "louder" in action_line.lower():
                from backend.tools.system import get_volume_level, adjust_volume
                current = get_volume_level()
                result = adjust_volume(min(100, current + 10))
                return f"Volume increased to {min(100, current + 10)}%." if result.get("success") else "Failed."
            
            if "decrease" in action_line.lower() or "down" in action_line.lower() or "quieter" in action_line.lower():
                from backend.tools.system import get_volume_level, adjust_volume
                current = get_volume_level()
                result = adjust_volume(max(0, current - 10))
                return f"Volume decreased to {max(0, current - 10)}%." if result.get("success") else "Failed."
        
        if any(x in action_line.lower() for x in ["brightness", "adjust_brightness"]):
            if "maximum" in action_line.lower() or "max" in action_line.lower() or "full" in action_line.lower():
                from backend.tools.system import adjust_brightness
                result = adjust_brightness(100)
                return f"Brightness set to 100%." if result.get("success") else "Failed."
            if "minimum" in action_line.lower() or "min" in action_line.lower() or "zero" in action_line.lower():
                from backend.tools.system import adjust_brightness
                result = adjust_brightness(0)
                return f"Brightness set to 0%." if result.get("success") else "Failed."
            match = re.search(r'(\d+)', action_line)
            if match:
                from backend.tools.system import adjust_brightness
                level = int(match.group(1))
                result = adjust_brightness(level)
                return f"Brightness set to {level}%." if result.get("success") else "Failed."
            
            # Increase/decrease
            if "increase" in action_line.lower() or "up" in action_line.lower() or "brighter" in action_line.lower():
                from backend.tools.system import get_brightness_level, adjust_brightness
                current = get_brightness_level()
                result = adjust_brightness(min(100, current + 10))
                return f"Brightness increased to {min(100, current + 10)}%." if result.get("success") else "Failed."
            
            if "decrease" in action_line.lower() or "down" in action_line.lower() or "dim" in action_line.lower() or "darker" in action_line.lower():
                from backend.tools.system import get_brightness_level, adjust_brightness
                current = get_brightness_level()
                result = adjust_brightness(max(0, current - 10))
                return f"Brightness decreased to {max(0, current - 10)}%." if result.get("success") else "Failed."
        
        # Mute/unmute
        if re.search(r"\bunmute\b", action_lower):
            from backend.tools.system import mute_audio
            result = mute_audio(False)
            return "Audio unmuted." if result.get("success") else "Failed."

        if re.search(r"\bmute\b", action_lower):
            from backend.tools.system import mute_audio
            result = mute_audio(True)
            return "Audio muted." if result.get("success") else "Failed."
        
        # Web search
        if action_line.startswith("web_search ") or action_line.startswith("search "):
            query = action_line.replace("web_search", "").replace("search", "").strip()
            from backend.tools.search import web_search
            result = web_search(query)
            if result.get("success") and result.get("results"):
                top = result["results"][0]
                return f"{top.get('title', 'Result')}: {top.get('body', '')[:200]}..."
            return "Search failed."
        
        # Screenshot (only take, don't open)
        if action_line == "take_screenshot":
            from backend.tools.screenshot import take_screenshot
            result = take_screenshot()
            if result.get("success"):
                return "Screenshot taken."
            return "Screenshot failed."
        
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
                except:
                    pass
            
            # Otherwise take new screenshot and open
            result = take_screenshot()
            if result.get("success"):
                path = result.get("path", "")
                if path:
                    self.last_screenshot_path = path
                    open_app(path)
                    return f"Screenshot saved and opened."
            return "Screenshot failed."
        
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
                except:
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
            return "Screenshot failed."
        
        # Delete screenshot (most recent)
        if action_line == "delete_screenshot":
            from backend.tools.screenshot import delete_screenshot
            result = delete_screenshot()
            if result.get("success"):
                return "Screenshot deleted."
            return "Failed to delete screenshot."
        
        # Delete all screenshots
        if action_line == "delete_all_screenshots":
            from backend.tools.screenshot import delete_all_screenshots
            result = delete_all_screenshots()
            if result.get("success"):
                count = result.get("deleted", 0)
                return f"Deleted {count} screenshot(s)."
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
                return f"Found {count} screenshot(s)."
            return "Failed to list screenshots."
        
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
            return "Tab closed." if result.get("success") else f"Failed: {result.get('error')}"
        
        if "window switch_browser_tab" in action_line:
            from backend.tools.window import switch_browser_tab
            direction = "next" if "next" in action_line else "previous"
            result = switch_browser_tab(direction)
            return f"Switched to {direction} tab." if result.get("success") else f"Failed: {result.get('error')}"
        
        if action_line.startswith("window open_new_browser_tab"):
            from backend.tools.window import open_new_browser_tab
            result = open_new_browser_tab()
            return "New tab opened." if result.get("success") else f"Failed: {result.get('error')}"

        if action_line.startswith("window switch_to_browser_tab "):
            tab_number = action_line.replace("window switch_to_browser_tab", "").strip()
            if tab_number.isdigit():
                from backend.tools.window import switch_to_browser_tab
                result = switch_to_browser_tab(int(tab_number))
                return f"Switched to tab {tab_number}." if result.get("success") else f"Failed: {result.get('error')}"
        
        # Window operations - app control
        if action_line.startswith("window activate_app_by_name "):
            app_name = action_line.replace("window activate_app_by_name", "").strip()
            if app_name:
                from backend.tools.window import activate_app_by_name
                result = activate_app_by_name(app_name)
                return f"Switched to {app_name}." if result.get("success") else f"Failed: {result.get('error')}"
        
        if action_line.startswith("window minimize_app_by_name "):
            app_name = action_line.replace("window minimize_app_by_name", "").strip()
            if app_name:
                from backend.tools.window import minimize_app_by_name
                result = minimize_app_by_name(app_name)
                return f"Minimized {app_name}." if result.get("success") else f"Failed: {result.get('error')}"
        
        if action_line.startswith("window maximize_app_by_name "):
            app_name = action_line.replace("window maximize_app_by_name", "").strip()
            if app_name:
                from backend.tools.window import maximize_app_by_name
                result = maximize_app_by_name(app_name)
                return f"Maximized {app_name}." if result.get("success") else f"Failed: {result.get('error')}"
        
        if action_line.startswith("window switch_to_app"):
            from backend.tools.window import switch_to_app
            result = switch_to_app()
            return "Switched to next app." if result.get("success") else f"Failed: {result.get('error')}"
        
        if action_line.startswith("window switch_to_previous_app"):
            from backend.tools.window import switch_to_previous_app
            result = switch_to_previous_app()
            return "Switched to previous app." if result.get("success") else f"Failed: {result.get('error')}"

        if action_line == "window minimize_window":
            from backend.tools.window import minimize_window
            result = minimize_window()
            return "Window minimized." if result.get("success") else f"Failed: {result.get('error')}"

        if action_line == "window maximize_window":
            from backend.tools.window import maximize_window
            result = maximize_window()
            return "Window maximized." if result.get("success") else f"Failed: {result.get('error')}"

        if action_line == "window close_window":
            from backend.tools.window import close_window
            result = close_window()
            return "Window closed." if result.get("success") else f"Failed: {result.get('error')}"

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
            return "Putting the PC to sleep." if result.get("success") else "Failed."
        
        # Unknown action
        return None
    
    def _handle_chat(self, query: str) -> str:
        """Handle general conversation."""
        try:
            response = self.chatbot.chat(query, stream=False)
            return response if response else "No response."
        except Exception as e:
            logger.error(f"Chatbot error: {e}")
            return f"I encountered an error: {str(e)}"


# Factory function
def create_agent(config: Optional[Dict] = None) -> FridayAgent:
    """Create and return a FridayAgent instance."""
    return FridayAgent(config)
