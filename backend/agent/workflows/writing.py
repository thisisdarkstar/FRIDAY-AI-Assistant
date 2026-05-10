"""Writing and content-generation workflow helpers."""

from __future__ import annotations

import logging
import re
from typing import Any

logger = logging.getLogger(__name__)


def generate_for_typing(prompt: str) -> str:
    """Generate polished prose to paste/type into the active app."""
    from backend.core.llm import chat_completion
    from backend.tools.search import wikipedia_search

    prompt = re.sub(
        r"\s+(?:(?:and|then)\s+)*(?:type|paste|insert|put|write)\s+"
        r"(?:(?:it|that|this|the\s+(?:draft|text|content|email|application))\s+)?"
        r"(?:here|in\s+(?:this|the)\s+\w+|into\s+(?:this|the)\s+\w+|on\s+(?:this|the)\s+\w+)\s*$",
        "",
        prompt,
        flags=re.IGNORECASE,
    ).strip()
    prompt_lower = prompt.lower()
    context = ""

    research_triggers = (
        "about ",
        "history of ",
        "overview of ",
        "summary of ",
        "explanation of ",
        "explain ",
        "what is ",
        "who is ",
    )
    is_research = any(
        prompt_lower.startswith(trigger) or f" {trigger}" in prompt_lower
        for trigger in research_triggers
    )

    if is_research:
        topic = prompt_lower
        for lead in (
            "about the ",
            "about ",
            "the history of ",
            "history of ",
            "summary of ",
            "overview of ",
            "explanation of ",
            "explain ",
            "what is ",
            "who is ",
        ):
            if topic.startswith(lead):
                topic = topic[len(lead):]
                break
        topic = re.sub(r"\s+(?:briefly|in detail|in short|in brief)\s*$", "", topic.strip())
        wiki = wikipedia_search(topic)
        if wiki.get("success"):
            context = f"Reference information: {wiki['summary']}\n\n"

    messages = [
        {
            "role": "system",
            "content": (
                "You are a practical writing assistant for computer automation. Generate polished "
                "text that can be pasted directly into the active field. Return ONLY the final text: "
                "no preamble, no explanation, no markdown fences, and no labels like 'Here is'. "
                "For emails, include a subject line only when the user asks for one or when it is "
                "clearly useful; otherwise write the body. For applications, letters, notices, and "
                "formal requests, use a clean professional format with greeting, short paragraphs, "
                "and closing. If key personal details are missing, use tasteful placeholders like "
                "[Your Name] instead of inventing facts."
            ),
        },
        {
            "role": "user",
            "content": f"{context}Write the following for me to type: {prompt}",
        },
    ]
    result = chat_completion(messages=messages, temperature=0.7, max_tokens=1500, stream=False)
    cleaned = (result or "").strip()
    if cleaned.lower().startswith("error:"):
        logger.warning("Writing generation failed: %s", cleaned[:200])
        return ""
    return cleaned


def generate_for_typing_stream(prompt: str):
    """
    Same as generate_for_typing but returns a token generator for streaming.
    The caller should pass the generator to type_stream_chunks().
    """
    from backend.core.llm import chat_stream
    from backend.tools.search import wikipedia_search

    prompt = re.sub(
        r"\s+(?:(?:and|then)\s+)*(?:type|paste|insert|put|write)\s+"
        r"(?:(?:it|that|this|the\s+(?:draft|text|content|email|application))\s+)?"
        r"(?:here|in\s+(?:this|the)\s+\w+|into\s+(?:this|the)\s+\w+|on\s+(?:this|the)\s+\w+)\s*$",
        "",
        prompt,
        flags=re.IGNORECASE,
    ).strip()
    prompt_lower = prompt.lower()
    context = ""

    research_triggers = (
        "about ",
        "history of ",
        "overview of ",
        "summary of ",
        "explanation of ",
        "explain ",
        "what is ",
        "who is ",
    )
    is_research = any(
        prompt_lower.startswith(trigger) or f" {trigger}" in prompt_lower
        for trigger in research_triggers
    )

    if is_research:
        topic = prompt_lower
        for lead in (
            "about the ",
            "about ",
            "the history of ",
            "history of ",
            "summary of ",
            "overview of ",
            "explanation of ",
            "explain ",
            "what is ",
            "who is ",
        ):
            if topic.startswith(lead):
                topic = topic[len(lead):]
                break
        topic = re.sub(r"\s+(?:briefly|in detail|in short|in brief)\s*$", "", topic.strip())
        wiki = wikipedia_search(topic)
        if wiki.get("success"):
            context = f"Reference information: {wiki['summary']}\n\n"

    messages = [
        {
            "role": "system",
            "content": (
                "You are a practical writing assistant for computer automation. Generate polished "
                "text that can be pasted directly into the active field. Return ONLY the final text: "
                "no preamble, no explanation, no markdown fences, and no labels like 'Here is'. "
                "For emails, include a subject line only when the user asks for one or when it is "
                "clearly useful; otherwise write the body. For applications, letters, notices, and "
                "formal requests, use a clean professional format with greeting, short paragraphs, "
                "and closing. If key personal details are missing, use tasteful placeholders like "
                "[Your Name] instead of inventing facts."
            ),
        },
        {
            "role": "user",
            "content": f"{context}Write the following for me to type: {prompt}",
        },
    ]
    return chat_stream(messages=messages, temperature=0.7)


def handle_content(agent: Any, action: str) -> str:
    """Generate written content for display in FRIDAY instead of typing it."""
    prompt = re.sub(r"^generate\s+", "", action.strip(), flags=re.IGNORECASE).strip()
    if not prompt:
        return "What would you like me to write?"
    generated = agent._generate_for_typing(prompt)
    if not generated:
        return "Could not generate the draft \u2014 the LLM returned an empty response."
    return generated

