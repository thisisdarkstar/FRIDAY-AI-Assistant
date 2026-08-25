"""
FRIDAY Browser Agent Tools
Autonomous web browsing, CDP attachment, page navigation, and DOM text extraction via Playwright.
"""

import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class BrowserAgent:
    """Controls browser windows via Chrome DevTools Protocol (CDP) or Playwright."""

    def __init__(self, cdp_url: str = "http://localhost:9222"):
        self.cdp_url = cdp_url
        self.browser = None
        self.context = None
        self.page = None

    async def _ensure_page(self):
        if self.page is not None:
            return self.page
        try:
            from playwright.async_api import async_playwright
            pw = await async_playwright().start()
            try:
                self.browser = await pw.chromium.connect_over_cdp(self.cdp_url)
                if self.browser.contexts:
                    self.context = self.browser.contexts[0]
                else:
                    self.context = await self.browser.new_context()
                pages = self.context.pages
                self.page = pages[0] if pages else await self.context.new_page()
            except Exception:
                # Launch headless browser if CDP port is not running
                self.browser = await pw.chromium.launch(headless=False)
                self.context = await self.browser.new_context()
                self.page = await self.context.new_page()
            return self.page
        except Exception as e:
            logger.error(f"Failed to initialize browser: {e}")
            return None

    async def navigate(self, url: str) -> Dict[str, Any]:
        """Navigate active browser page to URL."""
        try:
            page = await self._ensure_page()
            if not page:
                return {"success": False, "error": "Playwright / Browser unavailable"}
            if not url.startswith(("http://", "https://")):
                url = "https://" + url
            await page.goto(url, wait_until="domcontentloaded", timeout=15000)
            title = await page.title()
            return {"success": True, "title": title, "url": page.url}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def click_element(self, selector: str) -> Dict[str, Any]:
        """Click an element matching CSS selector or text."""
        try:
            page = await self._ensure_page()
            if not page:
                return {"success": False, "error": "Browser unavailable"}
            await page.click(selector, timeout=5000)
            return {"success": True, "message": f"Clicked {selector}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def extract_text(self) -> Dict[str, Any]:
        """Extract visible text content from the current page."""
        try:
            page = await self._ensure_page()
            if not page:
                return {"success": False, "error": "Browser unavailable"}
            text = await page.inner_text("body")
            return {"success": True, "text": text[:3000], "url": page.url}
        except Exception as e:
            return {"success": False, "error": str(e)}


    async def browse_and_summarize(self, target: str) -> Dict[str, Any]:
        """Navigate to a target URL or search query and extract key text content."""
        try:
            if target.startswith(("http://", "https://", "www.")):
                nav_res = await self.navigate(target)
                if not nav_res.get("success"):
                    return nav_res
                text_res = await self.extract_text()
                return {
                    "success": True,
                    "title": nav_res.get("title"),
                    "url": nav_res.get("url"),
                    "content": text_res.get("text", "")[:2500]
                }
            else:
                from backend.tools.search import search_web
                search_res = search_web(target, max_results=1)
                results = search_res.get("results", [])
                if not results or not results[0].get("url"):
                    return {"success": False, "error": f"No web search results found for '{target}'"}
                top_url = results[0]["url"]
                nav_res = await self.navigate(top_url)
                text_res = await self.extract_text()
                return {
                    "success": True,
                    "query": target,
                    "title": nav_res.get("title") or results[0].get("title"),
                    "url": top_url,
                    "content": text_res.get("text", "")[:2500]
                }
        except Exception as e:
            logger.error(f"Error in browse_and_summarize: {e}")
            return {"success": False, "error": str(e)}


browser_agent = BrowserAgent()


def register_browser_tools(bridge: Any) -> None:
    """Register browser agent tools into MCP bridge."""
    bridge.register_manual_tool(
        name="browser_navigate",
        description="Navigate the browser to a specific URL",
        input_schema={
            "type": "object",
            "properties": {"url": {"type": "string", "description": "Target website URL"}},
            "required": ["url"]
        },
        handler=browser_agent.navigate,
        server_name="browser"
    )
    bridge.register_manual_tool(
        name="browser_click",
        description="Click an element on the current browser page",
        input_schema={
            "type": "object",
            "properties": {"selector": {"type": "string", "description": "CSS selector or text to click"}},
            "required": ["selector"]
        },
        handler=browser_agent.click_element,
        server_name="browser"
    )
    bridge.register_manual_tool(
        name="browser_extract_text",
        description="Extract visible readable text from current browser web page",
        input_schema={"type": "object", "properties": {}},
        handler=browser_agent.extract_text,
        server_name="browser"
    )
    bridge.register_manual_tool(
        name="browse_and_summarize",
        description="Autonomous web research: Navigate to a website or search topic and extract main text content",
        input_schema={
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "URL or research topic to navigate and extract"}
            },
            "required": ["target"]
        },
        handler=browser_agent.browse_and_summarize,
        server_name="browser"
    )
