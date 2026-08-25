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


browser_agent = BrowserAgent()


def register_browser_tools(bridge: Any) -> None:
    """Register browser agent tools into MCP bridge."""
    bridge.register_manual_tool(
        name="browser_navigate",
        description="Navigate the browser to a specific URL",
        input_schema={
            "type": "object",
            "properties": {"url": {"type": "string"}},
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
            "properties": {"selector": {"type": "string"}},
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
