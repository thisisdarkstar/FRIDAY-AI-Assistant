"""
FRIDAY Intelligent Web Scraper & Crawler Tool
Powered by Crawl4AI - High-speed, LLM-ready markdown extraction and deep web scraping.
"""

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


async def crawl_webpage(
    url: str,
    css_selector: Optional[str] = None,
    word_count_threshold: int = 10
) -> Dict[str, Any]:
    """
    Crawl a webpage using Crawl4AI and return LLM-optimized clean Markdown.
    Extracts text, removes cookie banners/clutter, and captures structured metadata.
    """
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode

        browser_config = BrowserConfig(headless=True, verbose=False)
        run_config = CrawlerRunConfig(
            cache_mode=CacheMode.BYPASS,
            word_count_threshold=word_count_threshold,
            css_selector=css_selector,
        )

        async with AsyncWebCrawler(config=browser_config) as crawler:
            result = await crawler.arun(url=url, config=run_config)

            if result.success:
                return {
                    "success": True,
                    "url": url,
                    "title": result.metadata.get("title", ""),
                    "markdown": result.markdown[:4000] if result.markdown else "",
                    "links_count": len(result.links.get("internal", []) + result.links.get("external", [])),
                    "media_count": len(result.media.get("images", [])),
                }
            else:
                return {
                    "success": False,
                    "error": result.error_message or "Failed to crawl webpage"
                }

    except ImportError:
        logger.warning("crawl4ai not installed, falling back to httpx basic scraper.")
        try:
            import httpx
            import re
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                resp = await client.get(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
                # Basic html to text cleanup
                text = re.sub(r"<[^>]+>", " ", resp.text)
                text = re.sub(r"\s+", " ", text).strip()
                return {
                    "success": True,
                    "url": url,
                    "markdown": text[:3000],
                    "note": "Extracted with basic fallback scraper"
                }
        except Exception as e:
            return {"success": False, "error": str(e)}

    except Exception as e:
        logger.error(f"Error in crawl_webpage: {e}")
        return {"success": False, "error": str(e)}


def register_crawler_tools(bridge: Any) -> None:
    """Register Crawl4AI scraping tools into the MCP bridge."""
    bridge.register_manual_tool(
        name="crawl_webpage",
        description="Crawl any URL and extract clean, LLM-ready Markdown text, structured content, and metadata (powered by Crawl4AI)",
        input_schema={
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Target website URL to crawl and extract"},
                "css_selector": {"type": "string", "description": "Optional CSS selector to scope extraction"}
            },
            "required": ["url"]
        },
        handler=crawl_webpage,
        server_name="crawler"
    )
