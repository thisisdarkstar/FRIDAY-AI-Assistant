"""
FRIDAY Search & Information Tools
Multi-provider web search, Wikipedia summaries, image search, document file search,
news search, real-time Open-Meteo weather, and interactive search result caching.
"""

from __future__ import annotations

import logging
import os
import re
import webbrowser
from typing import Any, Dict, List, Optional
import requests

logger = logging.getLogger(__name__)

# In-memory session cache for recent search results (1-indexed for user references)
SEARCH_RESULTS_CACHE: List[Dict[str, Any]] = []


def set_search_cache(results: List[Dict[str, Any]]) -> None:
    """Update in-memory search results session cache."""
    global SEARCH_RESULTS_CACHE
    SEARCH_RESULTS_CACHE = list(results)


def get_search_cache() -> List[Dict[str, Any]]:
    """Retrieve in-memory search results session cache."""
    return list(SEARCH_RESULTS_CACHE)


def search_web(query: str, max_results: int = 5) -> Dict[str, Any]:
    """
    Search the web using DuckDuckGo with automatic candidate session caching.
    Supports natural follow-ups like 'open the first result' or 'download the second link'.
    """
    try:
        from ddgs import DDGS
        results = []
        with DDGS() as ddgs:
            for idx, r in enumerate(ddgs.text(query, max_results=max_results), start=1):
                results.append({
                    "index": idx,
                    "title": r.get("title"),
                    "url": r.get("href"),
                    "snippet": r.get("body")
                })
        set_search_cache(results)
        return {"success": True, "query": query, "count": len(results), "results": results}
    except Exception as e:
        logger.error(f"DuckDuckGo search failed: {e}")
        # Graceful Wikipedia fallback for knowledge queries
        try:
            wiki_res = search_wikipedia(query, sentences=2)
            if wiki_res.get("success"):
                fallback_results = [{
                    "index": 1,
                    "title": wiki_res.get("title"),
                    "url": wiki_res.get("url"),
                    "snippet": wiki_res.get("summary")
                }]
                set_search_cache(fallback_results)
                return {"success": True, "query": query, "fallback": "wikipedia", "count": 1, "results": fallback_results}
        except Exception:
            pass
        return {"success": False, "error": str(e), "results": []}


def image_search(query: str, max_results: int = 5) -> Dict[str, Any]:
    """Search images on the web, returning image URLs, thumbnails, and source titles."""
    try:
        from ddgs import DDGS
        results = []
        with DDGS() as ddgs:
            for idx, r in enumerate(ddgs.images(query, max_results=max_results), start=1):
                results.append({
                    "index": idx,
                    "title": r.get("title"),
                    "image_url": r.get("image"),
                    "thumbnail": r.get("thumbnail"),
                    "url": r.get("url") or r.get("image"),
                    "source": r.get("source"),
                })
        set_search_cache(results)
        return {"success": True, "query": query, "count": len(results), "results": results}
    except Exception as e:
        logger.error(f"DuckDuckGo image search failed: {e}")
        return {"success": False, "error": str(e), "results": []}


def file_search(query: str, file_ext: str = "pdf", max_results: int = 5) -> Dict[str, Any]:
    """
    Search specifically for downloadable documents/files (e.g. PDF, PPTX, XLSX) on the web.
    Caches candidates so follow-up commands like 'download the first one' can resolve immediately.
    """
    clean_ext = file_ext.strip().lstrip(".").lower() or "pdf"
    targeted_query = f"{query} filetype:{clean_ext}"
    try:
        from ddgs import DDGS
        results = []
        with DDGS() as ddgs:
            for idx, r in enumerate(ddgs.text(targeted_query, max_results=max_results), start=1):
                href = r.get("href", "")
                results.append({
                    "index": idx,
                    "title": r.get("title"),
                    "url": href,
                    "snippet": r.get("body"),
                    "file_ext": clean_ext,
                })
        set_search_cache(results)
        return {"success": True, "query": query, "file_ext": clean_ext, "count": len(results), "results": results}
    except Exception as e:
        logger.error(f"File search failed: {e}")
        return {"success": False, "error": str(e), "results": []}


def news_search(query: str = "", max_results: int = 5) -> Dict[str, Any]:
    """Search latest breaking news articles via DuckDuckGo."""
    try:
        from ddgs import DDGS
        results = []
        with DDGS() as ddgs:
            for idx, r in enumerate(ddgs.news(query or "breaking news", max_results=max_results), start=1):
                results.append({
                    "index": idx,
                    "title": r.get("title"),
                    "url": r.get("url"),
                    "source": r.get("source"),
                    "date": r.get("date"),
                    "snippet": r.get("body"),
                })
        set_search_cache(results)
        return {"success": True, "query": query, "count": len(results), "results": results}
    except Exception as e:
        logger.error(f"News search failed: {e}")
        return {"success": False, "error": str(e), "results": []}


def open_search_result(result_ref: str) -> Dict[str, Any]:
    """
    Open a search result from the last search by index or ordinal (e.g. '1', '2nd', 'first').
    Resolves the URL from the session search candidate cache and launches it in the default browser.
    """
    results = get_search_cache()
    if not results:
        return {"success": False, "error": "No recent search results found in session cache."}

    idx_map = {
        "first": 0, "1st": 0, "one": 0, "1": 0,
        "second": 1, "2nd": 1, "two": 1, "2": 1,
        "third": 2, "3rd": 2, "three": 2, "3": 2,
        "fourth": 3, "4th": 3, "four": 3, "4": 3,
        "fifth": 4, "5th": 4, "five": 4, "5": 4,
    }

    ref = str(result_ref).lower().strip()
    idx = idx_map.get(ref, -1)

    if idx == -1:
        nums = re.findall(r"\d+", ref)
        if nums:
            idx = int(nums[0]) - 1

    if 0 <= idx < len(results):
        item = results[idx]
        url = item.get("url") or item.get("image_url")
        if url:
            try:
                webbrowser.open(url)
                return {
                    "success": True,
                    "url": url,
                    "index": idx + 1,
                    "title": item.get("title"),
                    "message": f"Opened result #{idx + 1}: {item.get('title')}",
                }
            except Exception as ex:
                return {"success": False, "error": f"Failed to launch browser for URL {url}: {ex}"}

    return {
        "success": False,
        "error": f"Could not find result '{result_ref}' in the last {len(results)} search results.",
    }


def search_wikipedia(query: str, sentences: int = 3) -> Dict[str, Any]:
    """Look up summaries and articles on Wikipedia."""
    try:
        import wikipedia
        summary = wikipedia.summary(query, sentences=sentences)
        page = wikipedia.page(query)
        return {
            "success": True,
            "title": page.title,
            "summary": summary,
            "url": page.url,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_weather(location: str = "auto") -> Dict[str, Any]:
    """Get current real-time weather and forecast using Open-Meteo (open-source, zero API key)."""
    try:
        lat, lon, place_name = 28.6139, 77.2090, "New Delhi"
        if location and location.lower() not in {"auto", "current", "here"}:
            geo_url = (
                f"https://geocoding-api.open-meteo.com/v1/search?name="
                f"{requests.utils.quote(location)}&count=1&language=en&format=json"
            )
            geo_res = requests.get(geo_url, timeout=5).json()
            if geo_res.get("results"):
                top = geo_res["results"][0]
                lat, lon = top["latitude"], top["longitude"]
                place_name = f"{top['name']}, {top.get('country', '')}"

        weather_url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&"
            f"current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m"
        )
        w_res = requests.get(weather_url, timeout=5).json()
        current = w_res.get("current", {})

        return {
            "success": True,
            "location": place_name,
            "temperature_celsius": current.get("temperature_2m"),
            "apparent_temperature_celsius": current.get("apparent_temperature"),
            "humidity_percent": current.get("relative_humidity_2m"),
            "wind_speed_kmh": current.get("wind_speed_10m"),
            "precipitation_mm": current.get("precipitation"),
        }
    except Exception as e:
        logger.error(f"Weather lookup error: {e}")
        return {"success": False, "error": str(e)}


def download_file(url: str, save_dir: str = "data/downloads") -> Dict[str, Any]:
    """Download a file from a URL to local disk."""
    try:
        os.makedirs(save_dir, exist_ok=True)
        filename = url.split("/")[-1].split("?")[0] or "downloaded_file"
        save_path = os.path.join(save_dir, filename)

        with requests.get(url, stream=True, timeout=30) as r:
            r.raise_for_status()
            with open(save_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)

        return {"success": True, "message": f"Downloaded to {save_path}", "path": save_path}
    except Exception as e:
        return {"success": False, "error": str(e)}


def register_search_tools(bridge: Any) -> None:
    """Register search & information tools into MCP bridge."""
    bridge.register_manual_tool(
        name="search_web",
        description="Search the web for real-time information, news, or articles with session candidate caching",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"},
                "max_results": {"type": "integer", "default": 5}
            },
            "required": ["query"]
        },
        handler=search_web,
        server_name="search"
    )

    bridge.register_manual_tool(
        name="open_search_result",
        description="Open a search result URL from the last search by index (e.g. '1', '2', 'first', 'second')",
        input_schema={
            "type": "object",
            "properties": {
                "result_ref": {"type": "string", "description": "Index or ordinal of the result, e.g. '1', '2', 'first'"}
            },
            "required": ["result_ref"]
        },
        handler=open_search_result,
        server_name="search"
    )

    bridge.register_manual_tool(
        name="file_search",
        description="Search specifically for downloadable document files (PDF, PPTX, XLSX, etc.) on the web",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Topic or file name"},
                "file_ext": {"type": "string", "default": "pdf", "description": "File extension, e.g. 'pdf', 'xlsx'"},
                "max_results": {"type": "integer", "default": 5}
            },
            "required": ["query"]
        },
        handler=file_search,
        server_name="search"
    )

    bridge.register_manual_tool(
        name="image_search",
        description="Search images across the web with thumbnails and source links",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Image search query"},
                "max_results": {"type": "integer", "default": 5}
            },
            "required": ["query"]
        },
        handler=image_search,
        server_name="search"
    )

    bridge.register_manual_tool(
        name="news_search",
        description="Search latest breaking news articles",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "News topic or keywords"},
                "max_results": {"type": "integer", "default": 5}
            }
        },
        handler=news_search,
        server_name="search"
    )

    bridge.register_manual_tool(
        name="get_weather",
        description="Get real-time live weather conditions for any city or location",
        input_schema={
            "type": "object",
            "properties": {"location": {"type": "string", "description": "City name, e.g. 'London' or 'New York'"}},
        },
        handler=get_weather,
        server_name="search"
    )
