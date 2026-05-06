"""Search and realtime lookup workflow helpers."""

from __future__ import annotations

from typing import Any


def handle_search_request(
    agent: Any,
    query: str,
    *,
    provider: str = "auto",
    kind: str = "web",
) -> str:
    """Handle web/image/file search requests."""
    from backend.tools.search import file_search, image_search, search

    cleaned_query = query.strip()
    if not cleaned_query:
        return "Search query is missing."

    if kind == "image":
        result = image_search(cleaned_query, provider=provider, max_results=5)
    elif kind == "file":
        result = file_search(
            cleaned_query,
            provider=provider,
            max_results=5,
            file_ext=agent._extract_requested_extension(cleaned_query),
        )
    else:
        result = search(cleaned_query, kind="web", provider=provider, max_results=5)

    if not result.get("success"):
        return agent._friendly_error_response(
            result.get("error", "No results found."),
            context="search",
        )

    agent._remember_search_results(cleaned_query, result.get("results", []))
    for_speech = getattr(agent, "_last_source", "text") == "voice"
    return agent._summarize_search_results(for_speech=for_speech)


def handle_realtime(agent: Any, query: str) -> str:
    """Handle realtime/search-style queries."""
    from backend.tools.search import news_search, wikipedia_search

    query_lower = query.strip().lower()

    if query_lower in {"show more results", "more results", "show more"}:
        return agent._summarize_search_results(show_more=True)

    if query_lower.startswith("image search "):
        return handle_search_request(
            agent,
            query[len("image search "):].strip(),
            kind="image",
        )

    if query_lower.startswith("file search "):
        return handle_search_request(
            agent,
            query[len("file search "):].strip(),
            kind="file",
        )

    if any(keyword in query_lower for keyword in ["time", "clock", "what time"]):
        return agent._handle_time(query)

    if any(keyword in query_lower for keyword in ["date", "what day", "today"]):
        return agent._handle_time(query)

    if any(keyword in query_lower for keyword in ["weather", "temperature", "forecast", "sunny", "rainy"]):
        return agent._handle_weather(query)

    if "who is" in query_lower or "what is" in query_lower or "explain" in query_lower:
        topic = (
            query_lower.replace("who is", "")
            .replace("what is", "")
            .replace("explain", "")
            .strip()
        )
        result = wikipedia_search(topic)
        if result.get("success"):
            return result["summary"]
        return handle_search_request(agent, topic, provider="auto", kind="web")

    if "news" in query_lower:
        result = news_search(query_lower.replace("news", "").strip())
        if result.get("success") and result["results"]:
            return f"Top news: {result['results'][0]['title']}"

    normalized_query = query.strip()
    if query_lower.startswith("search for "):
        normalized_query = query[11:].strip()
    elif query_lower.startswith("search "):
        normalized_query = query[7:].strip()

    return handle_search_request(agent, normalized_query, provider="auto", kind="web")


def handle_youtube(query: str) -> str:
    """Open a YouTube search in the browser."""
    from backend.tools.search import youtube_search_and_open

    query = query.strip()
    result = youtube_search_and_open(query)

    if result.get("success"):
        return f"Opened YouTube search for '{query}' in browser."

    return f"No videos found. {result.get('error', '')}"

