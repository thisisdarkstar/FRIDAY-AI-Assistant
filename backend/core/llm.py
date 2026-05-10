"""
LLM Client Module

Provides unified interface for LLM interactions.
"""

import os
import logging
import time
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
        logger.info("LLM client initialized: %s", endpoint)
    
    return _llm_client


def reset_llm_client() -> None:
    """Discard the cached client so the next call uses current env settings."""
    global _llm_client
    _llm_client = None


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
    
    started_at = time.perf_counter()
    try:
        logger.debug(
            "LLM completion start model=%s stream=%s message_count=%d max_tokens=%d",
            model,
            stream,
            len(messages),
            max_tokens,
        )
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream
        )
        duration_ms = (time.perf_counter() - started_at) * 1000
        logger.info(
            "LLM completion ready model=%s stream=%s duration_ms=%.1f",
            model,
            stream,
            duration_ms,
        )
        
        if stream:
            return response
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        logger.exception("LLM completion failed model=%s stream=%s", model, stream)
        return f"Error: {str(e)}"


def chat_stream(messages: list, model: str = None, temperature: float = 0.7) -> Generator[str, None, None]:
    """Stream chat completion."""
    client = get_llm_client()
    
    if model is None:
        model = os.getenv("LLM_MODEL", os.getenv("MODEL_NAME", "qwen2.5-1.5b-instruct"))
    
    started_at = time.perf_counter()
    chunk_count = 0
    char_count = 0
    try:
        logger.debug(
            "LLM stream start model=%s message_count=%d",
            model,
            len(messages),
        )
        stream = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=1500,
            stream=True
        )
        
        for chunk in stream:
            if chunk.choices[0].delta.content:
                text = chunk.choices[0].delta.content
                chunk_count += 1
                char_count += len(text)
                yield text
        duration_ms = (time.perf_counter() - started_at) * 1000
        logger.info(
            "LLM stream complete model=%s chunks=%d chars=%d duration_ms=%.1f",
            model,
            chunk_count,
            char_count,
            duration_ms,
        )
                
    except Exception as e:
        logger.exception("LLM stream failed model=%s chunks=%d chars=%d", model, chunk_count, char_count)
        yield f"Error: {str(e)}"


if __name__ == "__main__":
    client = get_llm_client()
    print("LLM Client ready")
