"""
FRIDAY Search & Information Tools
Multi-provider web search, Wikipedia summaries, real-time Open-Meteo weather, and file downloader.
"""

import logging
import os
import requests
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


def search_web(query: str, max_results: int = 5) -> Dict[str, Any]:
    """Search the web using DuckDuckGo."""
    try:
        from ddgs import DDGS
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": r.get("title"),
                    "url": r.get("href"),
                    "snippet": r.get("body")
                })
        return {"success": True, "query": query, "results": results}
    except Exception as e:
        logger.error(f"DuckDuckGo search failed: {e}")
        return {"success": False, "error": str(e), "results": []}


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
            "url": page.url
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_weather(location: str = "auto") -> Dict[str, Any]:
    """Get current real-time weather and forecast using Open-Meteo (open-source, zero API key)."""
    try:
        # Default coordinates (e.g. London / Delhi fallback or geocode location)
        lat, lon, place_name = 28.6139, 77.2090, "New Delhi"
        if location and location.lower() not in {"auto", "current", "here"}:
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={requests.utils.quote(location)}&count=1&language=en&format=json"
            geo_res = requests.get(geo_url, timeout=5).json()
            if geo_res.get("results"):
                top = geo_res["results"][0]
                lat, lon = top["latitude"], top["longitude"]
                place_name = f"{top['name']}, {top.get('country', '')}"

        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m"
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
        description="Search the web for real-time information, news, or articles",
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
        name="search_wikipedia",
        description="Get factual encyclopedia summaries from Wikipedia",
        input_schema={
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"]
        },
        handler=search_wikipedia,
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
    bridge.register_manual_tool(
        name="download_file",
        description="Download a file from an HTTP/HTTPS URL",
        input_schema={
            "type": "object",
            "properties": {"url": {"type": "string"}},
            "required": ["url"]
        },
        handler=download_file,
        server_name="search"
    )
