"""
AI Decision Model Module

This module implements an intelligent query classification system that uses
language models to determine user intent and route commands to appropriate
handlers. It serves as the decision engine for the AI assistant.

Features:
- Intent classification with multiple categories
- Command parsing and normalization
- Few-shot learning for improved accuracy
- Robust error handling and fallbacks
- Persistent logging and chat history
- Support for multi-command queries

Author: AI Assistant
Version: 1.0
"""

from __future__ import annotations
from typing import List, TypedDict
from pathlib import Path
import json
import logging
import os
from openai import OpenAI
from dotenv import load_dotenv
from backend.utils.prompts import preamble, FEWSHOTS

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

# Ensure logs directory exists
logs_dir = Path("backend") / "logs"
logs_dir.mkdir(exist_ok=True, parents=True)
log_file = logs_dir / "model.log"

# Clear existing log handlers to prevent duplicate logging
for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)

# Create standardized log formatter
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Create file handler for model-specific logging
file_handler = logging.FileHandler(log_file, encoding='utf-8')
file_handler.setFormatter(formatter)

# Configure root logger with our handler
root_logger = logging.getLogger()
root_logger.setLevel(logging.INFO)
root_logger.addHandler(file_handler)

# Configure module-specific logger
logger = logging.getLogger(__name__)
logger.info(f"Logging to {log_file.absolute()}")

# =============================================================================
# ENVIRONMENT AND TYPE DEFINITIONS
# =============================================================================

# Load environment variables from .env file
load_dotenv()

# Type definitions for better code clarity and IDE support
class ChatMessage(TypedDict):
    """Type definition for OpenAI chat message format."""
    role: str  # 'system', 'user', or 'assistant'
    content: str  # Message content

class ChatLogEntry(TypedDict):
    """Type definition for chat history entries."""
    timestamp: str  # ISO format timestamp
    user: str  # User's message
    assistant: str  # Assistant's response

# =============================================================================
# CONFIGURATION
# =============================================================================

# Application configuration with environment variable fallbacks
CONFIG = {
    "model_name": os.getenv("LLM_MODEL", "qwen2.5-1.5b-instruct"),  # Default model for classification
    "endpoint": os.getenv("LLM_ENDPOINT", "http://localhost:1234/v1"),  # LM Studio endpoint
    "api_key": os.getenv("LLM_API_KEY", "lm-studio"),  # Default API key
    "chat_log_path": Path(os.getenv("CHAT_LOG_PATH", "backend/logs/ChatLog.json")),  # Chat history file
    "log_enabled": True,  # Enable/disable chat logging
    "request_timeout": 30.0,  # API request timeout in seconds
    "max_retries": 3,  # Maximum retry attempts for API calls
    "retry_delay": 1.0,  # Delay between retries in seconds
}

# =============================================================================
# OPENAI CLIENT INITIALIZATION
# =============================================================================

# Initialize OpenAI-compatible client for LM Studio or similar services
client = OpenAI(
    base_url=CONFIG["endpoint"],
    api_key=CONFIG["api_key"],
    timeout=CONFIG["request_timeout"]
)

# =============================================================================
# CONSTANTS AND MAPPINGS
# =============================================================================

# Valid intent types that the classifier can recognize
KNOWN_TYPES = {
    "general",  # General conversation and queries
    "realtime",  # Real-time information (weather, news, etc.)
    "open",  # Open applications or files
    "close",  # Close applications or windows
    "play",  # Play media content
    "generate image",  # Image generation requests
    "system",  # System commands (volume, brightness, etc.)
    "content",  # Content creation or explanation
    "google search",  # Web search queries
    "youtube search",  # YouTube-specific searches
    "reminder",  # Reminder and scheduling
    "click",  # Mouse click actions
    "double click",  # Double-click actions
    "window",  # Window management
    "screenshot",  # Screenshot capture
    "clipboard",  # Clipboard operations
    "files",  # File operations
    "download",  # Download files
    "automation",  # Automation
    "code",  # Code writing
}

# Canonical mappings for response normalization
# Maps common variations to standardized forms
CANONICAL_MAP = {
    "content python": "general explain python",  # Normalize Python content requests
    "system mute system volume": "system mute",  # Simplify volume mute command
    "system exit": "system exit",  # Standardize exit command
}


# =============================================================================
# CHAT HISTORY MANAGEMENT FUNCTIONS
# =============================================================================

def load_chat_log() -> List[ChatLogEntry]:
    """
    Load chat history from JSON file with comprehensive error handling.
    
    Returns:
        List[ChatLogEntry]: List of chat entries with timestamp, user, and assistant messages.
                         Returns empty list if file doesn't exist or is corrupted.
    """
    try:
        CONFIG["chat_log_path"].parent.mkdir(parents=True, exist_ok=True)
        
        if not CONFIG["chat_log_path"].exists():
            return []
            
        content = CONFIG["chat_log_path"].read_text(encoding='utf-8').strip()
        if not content:
            return []
            
        return json.loads(content)
    except json.JSONDecodeError as e:
        logger.error(f"Error decoding chat log: {e}")
        return []
    except Exception as e:
        logger.error(f"Unexpected error loading chat log: {e}")
        return []


def save_chat_log(log: List[ChatLogEntry]) -> None:
    """
    Save chat history to JSON file with error handling and conditional logging.
    
    Args:
        log: List of chat entries to save, each containing timestamp, user, and assistant messages.
    """
    if not CONFIG["log_enabled"]:
        return
        
    try:
        CONFIG["chat_log_path"].parent.mkdir(parents=True, exist_ok=True)
        with CONFIG["chat_log_path"].open('w', encoding='utf-8') as f:
            json.dump(log, f, indent=4, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Error saving chat log: {e}")


# =============================================================================
# RESPONSE NORMALIZATION
# =============================================================================

def normalize_response(responses: List[str]) -> List[str]:
    """
    Normalize and clean up LLM output for stricter tests and edge-case tolerance.
    
    This function processes raw LLM responses to ensure consistency:
    - Strips whitespace and converts to lowercase
    - Maps variations to canonical forms using CANONICAL_MAP
    - Filters out non-string responses
    
    Args:
        responses: List of response strings to normalize
        
    Returns:
        List[str]: List of normalized response strings
    """
    if not responses:
        return []
        
    cleaned = []
    for response in responses:
        if not isinstance(response, str):
            logger.warning(f"Skipping non-string response: {response}")
            continue
            
        normalized = response.strip().lower()
        cleaned.append(CANONICAL_MAP.get(normalized, normalized))
        
    return cleaned


# =============================================================================
# INTENT CLASSIFICATION ENGINE
# =============================================================================

def classify_query(prompt: str) -> List[str]:
    """
    Classify a user query using LLM as decision agent to determine intent tags.
    
    This function implements a multi-layered classification approach:
    1. Fast path for common system commands (keyword matching)
    2. Special handling for YouTube searches
    3. Multi-command parsing for complex queries
    4. Real-time query detection
    5. LLM-based classification for complex cases
    
    Args:
        prompt: User input to classify
        
    Returns:
        List[str]: List of valid intent tags that match the user's intent
        
    Raises:
        RuntimeError: If there's an error communicating with the LLM API
    """
    # Input validation
    if not prompt or not isinstance(prompt, str):
        logger.warning("Empty or invalid prompt provided to classify_query")
        return ["general"]
    
    # Pre-process the prompt for better classification
    prompt_lower = prompt.lower().strip()
    
    # =====================================================================
    # FAST PATH: Common commands (keyword matching for speed)
    # =====================================================================
    system_commands = {
        'mute': 'system mute',
        'unmute': 'system unmute',
        'volume': 'system volume',
        'volume up': 'system increase volume',
        'volume down': 'system decrease volume',
        'set volume': 'system set volume',
        'turn up the volume': 'system increase volume',
        'turn down the volume': 'system decrease volume',
        'increase volume': 'system increase volume',
        'decrease volume': 'system decrease volume',
        'brightness': 'system brightness',
        'brightness up': 'system increase brightness',
        'brightness down': 'system decrease brightness',
        'exit': 'system exit',
        'shutdown': 'system shutdown',
        'restart': 'system restart',
        'lock': 'system lock',
        'lock pc': 'system lock',
        'lock screen': 'system lock',
        'sleep': 'system sleep',
        'screenshot': 'screenshot',
        'take a screenshot': 'screenshot take a screenshot',
        'capture screen': 'screenshot capture screen',
        'screen shot': 'screenshot screen shot',
        'list files': 'files list files',
        'show files': 'files show files',
        'files in': 'files',
        'download': 'download',
        'click': 'automation click',
        'type': 'automation type',
        'press key': 'automation press key',
        'copy': 'clipboard copy',
        'paste': 'clipboard paste',
        'clipboard': 'clipboard',
        'minimize': 'window minimize',
        'maximize': 'window maximize',
        'close window': 'window close',
        'python script': 'code python',
        'create script': 'code create script',
        'write code': 'code write code',
    }
    
    # Check for direct command matches first (performance optimization)
    for cmd, response in system_commands.items():
        if cmd in prompt_lower:
            logger.debug(f"Matched command: {cmd} -> {response}")
            # Always preserve the full prompt as action
            return [f"{response} {prompt}"]
    
    # =====================================================================
    # SPECIAL HANDLING: YouTube searches
    # =====================================================================
    if 'youtube' in prompt_lower and ('search' in prompt_lower or 'find' in prompt_lower):
        query = prompt_lower.replace('search', '').replace('find', '').replace('youtube', '').strip()
        return [f'youtube search {query}']

    # =====================================================================
    # MULTI-COMMAND PARSING: Handle comma or 'and' separated commands
    # =====================================================================
    if ',' in prompt_lower or ' and ' in prompt_lower:
        # Normalize the input by replacing ' and ' with comma and then split by comma
        normalized = prompt_lower.replace(' and ', ',').split(',')
        parts = [p.strip() for p in normalized if p.strip()]
        
        if len(parts) > 1:
            result = []
            for part in parts:
                part = part.strip()
                if not part:
                    continue
                
                # Check if it starts with a command
                if part.startswith(('open ', 'launch ', 'start ')):
                    app = part.replace('open', '').replace('launch', '').replace('start', '').strip()
                    if app:
                        result.append(f'open {app}')
                elif part.startswith('close '):
                    app = part.replace('close', '').strip()
                    if app:
                        result.append(f'close {app}')
                elif part.startswith('search ') or part.startswith('find '):
                    query = part.replace('search', '').replace('find', '').strip()
                    result.append(f'realtime {query}')
                else:
                    # Treat as "open [app]" - the action handler will try to open it
                    result.append(f'open {part}')
            
            if result:
                return result

    # =====================================================================
    # SINGLE COMMAND HANDLING: Open/close commands
    # =====================================================================
    if prompt_lower.startswith(('open ', 'launch ', 'start ')):
        app = prompt_lower.replace('open', '').replace('launch', '').replace('start', '').strip()
        return [f'open {app}'] if app else ['general']
    elif prompt_lower.startswith('close '):
        app = prompt_lower.replace('close', '').strip()
        return [f'close {app}'] if app else ['general']

    # =====================================================================
    # REAL-TIME QUERY DETECTION
    # =====================================================================
    realtime_indicators = [
        'who is', 'who are', 'current', 'today', 'now', 'latest', 'right now',
        'recent', 'newest', 'happening now', 'live', 'aqi', 'temperature',
        'weather', 'news', 'update', 'stock', 'price', 'time', 'date'
    ]
    
    if any(indicator in prompt_lower for indicator in realtime_indicators):
        return [f'realtime {prompt_lower}']
    
    # =====================================================================
    # LLM-BASED CLASSIFICATION: Complex queries requiring semantic understanding
    # =====================================================================
    try:
        # Construct messages with system prompt, few-shot examples, and user query
        messages: List[ChatMessage] = [
            {"role": "system", "content": preamble},
            *FEWSHOTS,  # Few-shot examples for better classification
            {"role": "user", "content": prompt}
        ]
        
        # Call the language model for classification
        result = client.chat.completions.create(
            model=CONFIG["model_name"],
            messages=messages,
            temperature=0.0,  # Zero temp for maximum determinism
            max_tokens=25,    # Extremely short constraint to prevent hallucination
            stream=False 
        )
        
        content = result.choices[0].message.content.strip()
        logger.info(f"LLM Classification: {content}")
        
        if not content:
            return ["general"]
            
        # Parse and clean the response
        output = []
        
        # Split by comma or newline to handle potential multiple intents
        parts = content.replace('\n', ',').split(',')
        
        for s in parts:
            s = s.strip().lower()
            if not s: continue
            
            # Remove any non-alphanumeric prefix if model adds them (e.g. "1. open...")
            # Simple heuristic: split by space and take the first likely category
            
            # Check for standard formatted response "category query"
            matched_intent = None
            for intent in KNOWN_TYPES:
                if s.startswith(intent):
                    matched_intent = s
                    break
            
            if matched_intent:
                # Map to canonical form if exists
                matched_intent = CANONICAL_MAP.get(matched_intent, matched_intent)
                output.append(matched_intent)
            else:
                 # Fallback: if keywords found in strict mapping logic fails
                 pass
        
        if not output:
            # If strict parsing failed, fallback to general if it looks like a question
            if "?" in prompt:
                 return [f"general {prompt_lower}"]
            return ["general"]
            
        return output
        
    except Exception as e:
        logger.error(f"Error in classify_query: {e}")
        return ["general"]


# =============================================================================
# CLI/TEST MODE
# =============================================================================

if __name__ == "__main__":
    """
    Command-line interface for testing the classification model.
    
    This mode allows interactive testing of the classify_query function
    without running the full application. Useful for debugging and
    development of the classification logic.
    
    Usage:
        python -m backend.Model
    """
    print("Decision Model CLI (Ctrl+C to exit)")
    while True:
        try:
            # Get user input for testing
            user_input = input(">>> ")
            if not user_input.strip():
                print("[!] Please enter a non-empty query.")
                continue
            try:
                # Test classification
                result = classify_query(user_input)
                print(result)
            except Exception as e:
                print(f"[!] Error: {e}")
        except KeyboardInterrupt:
            print("\n[!] Exiting Decision Model.")
            break
        except Exception as e:
            print(f"[!] Unexpected error: {e}")
