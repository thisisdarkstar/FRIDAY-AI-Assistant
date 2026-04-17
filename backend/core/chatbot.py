"""
Friday AI Chatbot Module

This module implements a robust, object-oriented interface for the Friday AI Assistant.
It is designed to be easily imported and reused across the application while providing
a full-featured standalone CLI mode.

Features:
- Encapsulated `FridayBot` class for state management
- Real streaming response support (Generator based)
- Automatic history persistence and context window management
- Robust error handling and configuration
- "Module-safe" logging (doesn't hijack root logger on import)

Usage:
    # As a module
    from backend.core.chatbot import FridayBot
    bot = FridayBot()
    response = bot.chat("Hello!")

    # As a script
    python -m backend.core.chatbot
"""

import os
import json
import logging
import threading
import itertools
import time
import sys
from typing import List, Dict, Optional, Generator, Union
from pathlib import Path
from datetime import datetime
try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None # Handle missing dependency gracefully

from openai import OpenAI, APIError, APITimeoutError

# Import Persona
try:
    from backend.utils.prompts import FRIDAY_PERSONA
except ImportError:
    FRIDAY_PERSONA = "You are Friday, a highly intelligent and helpful AI assistant."

# =============================================================================
# LOGGING SETUP
# =============================================================================

def setup_module_logging():
    """Confingure logging specifically for this module's standalone execution."""
    log_dir = Path(__file__).parent / 'logs'
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / 'Chatbot_history.json' # Using .json extension but it's a log file? Keeping original naming.
    
    # Configure specific logger for this module
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    
    # Avoid adding duplicate handlers if reloaded
    if not logger.handlers:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
    return logger, log_file

# Initialize module logger (safe import)
logger = logging.getLogger(__name__)

# =============================================================================
# FRIDAY BOT CLASS
# =============================================================================

class FridayBot:
    """
    The main coordinator for the Friday AI Assistant.
    
    Attributes:
        client (OpenAI): The API client instance.
        history (List[Dict]): Full conversation history.
        config (Dict): Configuration parameters.
    """
    
    DEFAULTS = {
        "model_name": "qwen2.5-1.5b-instruct",
        "endpoint": "http://localhost:1234/v1",
        "api_key": "lm-studio",
        "memory_window": 10,
        "max_tokens": 1500,
        "temperature": 0.7,
        "timeout": 30.0,
        "history_file": Path(__file__).parent / "logs/Chatbot_history.json"
    }

    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the FridayBot instance.

        Args:
            config (Dict, optional): Configuration overrides. Keys:
                - model_name (str): The LLM model identifier.
                - endpoint (str): API base URL.
                - api_key (str): API Key.
                - memory_window (int): How many exchange pairs to keep in context.
                - history_file (Path|str): Path to save chat history.
        """
        if load_dotenv:
            load_dotenv()
        elif not os.environ.get("LLM_API_KEY"):
            logger.warning("python-dotenv not found. Environment variables must be set manually.")
        
        # Merge defaults with env vars and provided config
        self.config = self.DEFAULTS.copy()
        
        # Env var overrides
        if os.getenv("LLM_MODEL"): self.config["model_name"] = os.getenv("LLM_MODEL")
        if os.getenv("LLM_ENDPOINT"): self.config["endpoint"] = os.getenv("LLM_ENDPOINT")
        if os.getenv("LLM_API_KEY"): self.config["api_key"] = os.getenv("LLM_API_KEY")
        
        # Argument overrides
        if config:
            self.config.update(config)
            
        # Ensure history file path is a Path object
        if isinstance(self.config["history_file"], str):
            self.config["history_file"] = Path(self.config["history_file"])

        self._init_client()
        self.history: List[Dict] = self.load_history()
        self.context_messages: List[Dict] = []
        self._refresh_context()

    def _init_client(self):
        """Initialize the OpenAI-compatible client."""
        try:
            self.client = OpenAI(
                base_url=self.config["endpoint"],
                api_key=self.config["api_key"],
                timeout=self.config["timeout"]
            )
            # Simple ping/test could be added here if needed
        except Exception as e:
            logger.error(f"Failed to initialize AI Client: {e}")
            raise RuntimeError(f"Could not initialize AI Client: {e}")

    def load_history(self) -> List[Dict]:
        """Load persistent chat history from disk."""
        path = self.config["history_file"]
        if not path.exists():
            return []
        try:
            content = path.read_text(encoding='utf-8').strip()
            return json.loads(content) if content else []
        except (json.JSONDecodeError, OSError) as e:
            logger.error(f"Error loading chat history from {path}: {e}")
            return []

    def save_history(self) -> None:
        """Save current chat history to disk."""
        path = self.config["history_file"]
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=4, ensure_ascii=False)
        except OSError as e:
            logger.error(f"Error saving chat history to {path}: {e}")

    def _refresh_context(self):
        """Rebuild the context buffer from configuration and history."""
        self.context_messages = [{"role": "system", "content": FRIDAY_PERSONA}]
        
        # Add recent history (last N pairs)
        window = self.config["memory_window"]
        recent = self.history[-window:] if window > 0 else []
        
        for entry in recent:
            if "user" in entry and "assistant" in entry:
                self.context_messages.append({"role": "user", "content": entry["user"]})
                self.context_messages.append({"role": "assistant", "content": entry["assistant"]})

    def chat(self, user_input: str, stream: bool = True) -> Union[str, Generator[str, None, None]]:
        """
        Send a message to Friday and get a response.

        Args:
            user_input (str): The user's query.
            stream (bool): If True, returns a generator yielding response chunks.
                           If False, returns the complete response string.

        Returns:
            str | Generator: The AI's response.
        """
        if not user_input.strip():
            return ""

        # Prepare request context
        current_messages = self.context_messages.copy()
        current_messages.append({"role": "user", "content": user_input})

        try:
            if stream:
                return self._stream_response(current_messages, user_input)
            else:
                return self._blocking_response(current_messages, user_input)
                
        except Exception as e:
            error_msg = f"I encountered an error: {str(e)}"
            logger.error(error_msg)
            return error_msg

    def _blocking_response(self, messages: List[Dict], user_input: str) -> str:
        """Handle synchronous non-streaming response."""
        response = self.client.chat.completions.create(
            model=self.config["model_name"],
            messages=messages,
            temperature=self.config["temperature"],
            max_tokens=self.config["max_tokens"],
        )
        answer = response.choices[0].message.content.strip()
        
        # Cleanup prefixes that models sometimes generate
        for prefix in ["Friday:", "Assistant:", "AI:"]:
            if answer.startswith(prefix):
                answer = answer[len(prefix):].strip()
                
        self._commit_interaction(user_input, answer)
        return answer

    def _stream_response(self, messages: List[Dict], user_input: str) -> Generator[str, None, None]:
        """Handle streaming response."""
        stream = self.client.chat.completions.create(
            model=self.config["model_name"],
            messages=messages,
            temperature=self.config["temperature"],
            max_tokens=self.config["max_tokens"],
            stream=True
        )
        
        collected_response = []
        
        try:
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    collected_response.append(content)
                    yield content
        except Exception as e:
            logger.error(f"Stream interruption: {e}")
            yield " [Connection Interrupted]"
            
        full_answer = "".join(collected_response)
        self._commit_interaction(user_input, full_answer)

    def _commit_interaction(self, user_input: str, assistant_output: str):
        """Update internal state and persistent storage with the new interaction."""
        # 1. Update Persistent History
        entry = {
            "timestamp": datetime.now().isoformat(),
            "user": user_input,
            "assistant": assistant_output
        }
        self.history.append(entry)
        self.save_history()

        # 2. Update Context Window (InMemory)
        self.context_messages.append({"role": "user", "content": user_input})
        self.context_messages.append({"role": "assistant", "content": assistant_output})
        
        # Enforce Window Size
        # Keep System Prompt (index 0) + Last N*2 messages
        max_len = 1 + (self.config["memory_window"] * 2)
        if len(self.context_messages) > max_len:
            self.context_messages = [self.context_messages[0]] + self.context_messages[-(max_len-1):]

# =============================================================================
# CLI UTILITIES
# =============================================================================

class ConsoleSpinner:
    """A threaded spinner animation keying specifically on 'Friday: ' prefix."""
    def __init__(self, message="Thinking..."):
        self.message = message
        self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self._spin, daemon=True)

    def start(self):
        self.stop_event.clear()
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        self.thread.join()
        # Clean current line and prepare for output
        sys.stdout.write('\r' + ' ' * (len(self.message) + 20) + '\r')
        sys.stdout.flush()

    def _spin(self):
        # Braille spinner patterns or simple chars
        spinner = itertools.cycle(['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'])
        while not self.stop_event.is_set():
            sys.stdout.write(f'\rFriday: {self.message} {next(spinner)}')
            sys.stdout.flush()
            time.sleep(0.1)

# =============================================================================
# CLI ENTRY POINT
# =============================================================================

def cli_session():
    """Interactive Command Line Interface for Friday."""
    # Setup CLI-specific logging
    setup_module_logging()
    
    print("Initialize Friday AI...")
    try:
        bot = FridayBot()
        print(f"Connected to {bot.config['model_name']} at {bot.config['endpoint']}")
    except Exception as e:
        print(f"Error initializing: {e}")
        return

    print("\nFriday: Hi! I'm Friday. Ready to help. (Ctrl+C to exit)")
    
    try:
        while True:
            try:
                user_input = input("\nYou: ").strip()
                if not user_input: continue
                if user_input.lower() in ['exit', 'quit']: break
                
                # Start spinner animation
                spinner = ConsoleSpinner()
                spinner.start()
                
                try:
                    # Request streaming response
                    response_generator = bot.chat(user_input, stream=True)
                    
                    # Wait for first chunk (this is where it blocks/thinks)
                    first_chunk = next(response_generator)
                    
                    # Stop spinner once we have data
                    spinner.stop()
                    
                    # Print the prefix and first chunk
                    print("Friday: ", end="", flush=True)
                    print(first_chunk, end="", flush=True)
                    
                    # Stream the rest
                    for chunk in response_generator:
                        print(chunk, end="", flush=True)
                    print() # Newline after response
                    
                except StopIteration:
                    # Generator ended immediately (empty response)
                    spinner.stop()
                    print("Friday: ...")
                except Exception as e:
                    spinner.stop()
                    logger.error(f"Stream error: {e}")
                    print(f"Friday: [Error] {e}")
                
            except KeyboardInterrupt:
                print("\n\nFriday: Goodbye! 👋")
                break
            except Exception as e:
                logger.error(f"Session error: {e}")
                print(f"\nError: {e}")
                
    except Exception as e:
         logger.critical(f"Fatal CLI error: {e}")

if __name__ == "__main__":
    cli_session()
