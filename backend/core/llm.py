"""
LLM Client Module

Provides unified interface for LLM interactions.
"""

import os
import logging
from typing import Optional, Generator
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

_llm_client = None


def get_llm_client() -> OpenAI:
    """Get or create the LLM client singleton."""
    global _llm_client
    
    if _llm_client is None:
        endpoint = os.getenv("LLM_ENDPOINT", os.getenv("OPENAI_API_BASE", "http://localhost:1234/v1"))
        api_key = os.getenv("LLM_API_KEY", os.getenv("OPENAI_API_KEY", "lm-studio"))
        timeout = float(os.getenv("LLM_TIMEOUT", "30.0"))
        
        _llm_client = OpenAI(
            base_url=endpoint,
            api_key=api_key,
            timeout=timeout
        )
        logger.info(f"LLM client initialized: {endpoint}")
    
    return _llm_client


def chat_completion(
    messages: list,
    model: str = None,
    temperature: float = 0.7,
    max_tokens: int = 1500,
    stream: bool = False
) -> str:
    """Send a chat completion request."""
    client = get_llm_client()
    
    if model is None:
        model = os.getenv("LLM_MODEL", os.getenv("MODEL_NAME", "qwen2.5-1.5b-instruct"))
    
    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream
        )
        
        if stream:
            return response
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        logger.error(f"LLM error: {e}")
        return f"Error: {str(e)}"


def chat_stream(messages: list, model: str = None, temperature: float = 0.7) -> Generator[str, None, None]:
    """Stream chat completion."""
    client = get_llm_client()
    
    if model is None:
        model = os.getenv("LLM_MODEL", os.getenv("MODEL_NAME", "qwen2.5-1.5b-instruct"))
    
    try:
        stream = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=1500,
            stream=True
        )
        
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
                
    except Exception as e:
        logger.error(f"LLM stream error: {e}")
        yield f"Error: {str(e)}"


if __name__ == "__main__":
    client = get_llm_client()
    print("LLM Client ready")
