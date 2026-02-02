"""
Friday AI Chatbot Module

This module implements a conversational AI assistant named "Friday" that provides
intelligent responses to user queries using OpenAI-compatible language models.

Features:
- Persistent chat history logging
- Context-aware conversations with memory window
- Error handling and retry mechanisms
- Configurable model parameters
- Streaming response output

Author: AI Assistant
Version: 1.0
"""

import os
import json
import logging
from typing import List, Dict
from pathlib import Path
from datetime import datetime
from openai import OpenAI, APIError, APITimeoutError
from dotenv import load_dotenv
from backend.utils.prompts import FRIDAY_PERSONA

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

# Create logs directory if it doesn't exist
log_dir = Path('backend/logs')
log_dir.mkdir(parents=True, exist_ok=True)
log_file = log_dir / 'Chatbot_history.json'

# Clear any existing handlers to prevent duplicate logging
for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)

# Configure root logger to only write to our log file
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
    ]
)

# Configure httpx logger to use our handler (suppresses verbose HTTP logs)
httpx_logger = logging.getLogger('httpx')
httpx_logger.handlers.clear()
httpx_logger.addHandler(logging.FileHandler(log_file, encoding='utf-8'))
httpx_logger.propagate = False

# Get logger for this module
logger = logging.getLogger(__name__)

# =============================================================================
# ENVIRONMENT AND CONFIGURATION
# =============================================================================

# Load environment variables from .env file
load_dotenv()

# Application configuration with environment variable fallbacks
CONFIG = {
    "model_name": os.getenv("LLM_MODEL", "qwen2.5-1.5b-instruct"),  # Default model
    "endpoint": os.getenv("LLM_ENDPOINT", "http://localhost:1234/v1"),  # LM Studio endpoint
    "api_key": os.getenv("LLM_API_KEY", "lm-studio"),  # Default API key
    "chat_log_path": Path("backend/logs/Chatbot_history.json"),  # Chat history file
    "memory_window": 10,  # Number of conversation pairs to keep in context
    "max_tokens": 1500,  # Maximum response length
    "temperature": 0.5,  # Response creativity (0.0 = deterministic, 1.0 = creative)
    "request_timeout": 30.0,  # API request timeout in seconds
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
# CHAT HISTORY MANAGEMENT FUNCTIONS
# =============================================================================

def load_chat_log() -> List[Dict[str, str]]:
    """
    Load chat history from JSON file with comprehensive error handling.
    
    Returns:
        List[Dict[str, str]]: List of chat entries with timestamp, user, and assistant messages.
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


def save_chat_log(log: List[Dict[str, str]]) -> None:
    """
    Save chat history to JSON file with error handling.
    
    Args:
        log: List of chat entries to save, each containing timestamp, user, and assistant messages.
    """
    try:
        CONFIG["chat_log_path"].parent.mkdir(parents=True, exist_ok=True)
        with CONFIG["chat_log_path"].open('w', encoding='utf-8') as f:
            json.dump(log, f, indent=4, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Error saving chat log: {e}")


# =============================================================================
# AI RESPONSE GENERATION
# =============================================================================

def get_chat_response(messages: List[Dict[str, str]]) -> str:
    """
    Get response from the language model with robust error handling and retry mechanism.
    
    Args:
        messages: List of message dictionaries in OpenAI format (role, content).
                 Includes system prompt, conversation history, and current user message.
    
    Returns:
        str: AI-generated response. Returns error message if all retries fail.
    """
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=CONFIG["model_name"],
                messages=messages,
                temperature=CONFIG["temperature"],
                max_tokens=CONFIG["max_tokens"],
            )
            return response.choices[0].message.content.strip()
            
        except APITimeoutError:
            if attempt == max_retries - 1:
                logger.error("API request timed out after retries")
                return "I'm having trouble connecting to the AI service. Please try again later."
            logger.warning(f"API timeout, retrying... (attempt {attempt + 1}/{max_retries})")
            
        except APIError as e:
            logger.error(f"API error: {e}")
            return "I'm experiencing technical difficulties. Please try again in a moment."
            
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return "An unexpected error occurred. Please try again."


# =============================================================================
# MAIN CHAT SESSION
# =============================================================================

def chat_session() -> None:
    """
    Main interactive chat session loop.
    
    This function manages the entire conversation flow:
    - Initializes the conversation with Friday's persona
    - Loads chat history for context continuity
    - Handles user input and AI responses
    - Manages conversation memory window
    - Provides graceful error handling and exit
    """
    # Display welcome message
    print("Friday: Hi! I'm Friday, your personal assistant. How may I help you today?")
    
    # Initialize message history with system prompt
    messages = [{"role": "system", "content": FRIDAY_PERSONA}]
    
    # Load previous conversation history
    history = load_chat_log()
    
    # Load recent conversation history as context (within memory window)
    # This provides continuity between sessions
    for entry in history[-CONFIG["memory_window"]:]:
        messages.extend([
            {"role": "user", "content": entry["user"]},
            {"role": "assistant", "content": entry["assistant"]}
        ])
    
    try:
        # Main conversation loop
        while True:
            try:
                # Get user input with validation
                user_input = input("\nYou: ").strip()
                if not user_input:
                    print("Please enter a message.")
                    continue
                
                # Add user message to conversation context
                messages.append({"role": "user", "content": user_input})
                
                # Generate and display AI response
                print("\nFriday: ", end="", flush=True)
                answer = get_chat_response(messages)
                
                # Stream the response word by word for better user experience
                for chunk in answer.split(' '):
                    print(chunk, end=' ', flush=True)
                print()  # Add newline after response
                
                # Update conversation history
                messages.append({"role": "assistant", "content": answer})
                history.append({
                    "timestamp": datetime.now().isoformat(),
                    "user": user_input,
                    "assistant": answer,
                })
                
                # Persist conversation history to disk
                save_chat_log(history)
                
                # Enforce message window to prevent context overflow
                # Keeps only recent messages + system prompt within memory limits
                if len(messages) > CONFIG["memory_window"] * 2 + 1:  # *2 for user/assistant pairs, +1 for system message
                    messages = [messages[0]] + messages[-(CONFIG["memory_window"] * 2):]
            
            except Exception as e:
                logger.error(f"Error in chat loop: {e}")
                print("Sorry, I encountered an error. Let's try that again.")
                continue
                
    except KeyboardInterrupt:
        # Graceful exit on Ctrl+C
        print("\n\nFriday: Goodbye! Have a great day! 👋")
    except Exception as e:
        # Handle unexpected critical errors
        logger.critical(f"Fatal error in chat session: {e}")
        print("\nA critical error occurred. Please restart the application.")


# =============================================================================
# MODULE ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    """
    Entry point for running the chatbot directly.
    
    Usage:
        python -m backend.Chatbot
    """
    chat_session()
