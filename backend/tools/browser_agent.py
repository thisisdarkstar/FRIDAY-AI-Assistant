"""
FRIDAY Antigravity-Style Interactive Browser Subagent
Features:
1. Real visible Chromium browser session via Playwright (or CDP attach)
2. Interactive DOM Snapshot & Numeric Element Indexing ([1], [2], [3]...)
3. Element Action Dispatchers (click, type, select, hover, scroll, key press)
4. Multi-Tab & Session Management (new_tab, list_tabs, switch_tab, close_tab)
5. Page Artifacts (full-page screenshot, PDF generation, text extraction)
6. Autonomous Multi-Step Browser Loop (browse_interactive_task)
"""

import asyncio
import json
import logging
import os
import time
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# JavaScript snippet injected into page to index all interactive elements with numeric IDs
DOM_INDEXER_JS = """
(() => {
    let idCounter = 1;
    const elements = [];
    
    // Clear old markers
    document.querySelectorAll('[data-friday-id]').forEach(el => el.removeAttribute('data-friday-id'));

    const isVisible = (elem) => {
        if (!(elem instanceof Element)) return false;
        const style = window.getComputedStyle(elem);
        if (style.display === 'none' || style.visibility === 'hidden' || style.opacity === '0') return false;
        const rect = elem.getBoundingClientRect();
        return rect.width > 0 && rect.height > 0 && rect.top <= (window.innerHeight || document.documentElement.clientHeight) + 1000;
    };

    const selector = 'button, a[href], input, textarea, select, [role="button"], [role="link"], [role="tab"], [role="checkbox"], [role="menuitem"], [role="combobox"], [contenteditable="true"], [tabindex]:not([tabindex="-1"])';
    const nodes = document.querySelectorAll(selector);

    nodes.forEach(el => {
        if (!isVisible(el)) return;
        const id = idCounter++;
        el.setAttribute('data-friday-id', id.toString());

        const tag = el.tagName.toLowerCase();
        const type = el.getAttribute('type') || '';
        const name = el.getAttribute('name') || '';
        const placeholder = el.getAttribute('placeholder') || '';
        const ariaLabel = el.getAttribute('aria-label') || '';
        const text = (el.innerText || el.textContent || '').trim().replace(/\\s+/g, ' ').slice(0, 100);
        const href = el.getAttribute('href') || '';
        const value = (el.value || '').trim();

        let desc = `<${tag}`;
        if (type) desc += ` type="${type}"`;
        if (name) desc += ` name="${name}"`;
        if (placeholder) desc += ` placeholder="${placeholder}"`;
        if (ariaLabel) desc += ` aria-label="${ariaLabel}"`;
        if (href) desc += ` href="${href.slice(0, 80)}"`;
        if (value) desc += ` value="${value.slice(0, 50)}"`;
        desc += `>${text ? ' ' + text : ''}</${tag}>`;

        elements.push({
            id: id,
            tag: tag,
            description: desc,
            text: text,
            placeholder: placeholder,
            href: href
        });
    });

    return {
        title: document.title,
        url: window.location.href,
        elementsCount: elements.length,
        elements: elements.slice(0, 75) // Top visible elements
    };
})()
"""


class AntigravityBrowserAgent:
    """Controls a visible Playwright browser with DOM inspection, element indexing, and tab management."""

    def __init__(self, cdp_url: str = "http://localhost:9222"):
        self.cdp_url = cdp_url
        self.pw = None
        self.browser = None
        self.context = None
        self.active_page = None
        self._lock = asyncio.Lock()

    async def _ensure_browser(self):
        """Ensure Playwright browser instance and active page are ready."""
        if self.active_page is not None and not self.active_page.is_closed():
            return self.active_page

        async with self._lock:
            if self.active_page is not None and not self.active_page.is_closed():
                return self.active_page

            try:
                from playwright.async_api import async_playwright
                if self.pw is None:
                    self.pw = await async_playwright().start()

                # 1. Try attaching to existing Chrome with remote debugging
                try:
                    self.browser = await self.pw.chromium.connect_over_cdp(self.cdp_url)
                    logger.info(f"[BrowserAgent] Connected over CDP to {self.cdp_url}")
                    if self.browser.contexts:
                        self.context = self.browser.contexts[0]
                    else:
                        self.context = await self.browser.new_context(no_viewport=True)
                except Exception:
                    # 2. Launch visible Chromium/Chrome window
                    logger.info("[BrowserAgent] Launching visible Chrome browser window with full viewport...")
                    launch_kwargs = {
                        "headless": False,
                        "args": [
                            "--disable-blink-features=AutomationControlled",
                            "--start-maximized",
                            "--no-sandbox",
                            "--disable-dev-shm-usage"
                        ]
                    }
                    try:
                        # Attempt to launch system Google Chrome first
                        self.browser = await self.pw.chromium.launch(channel="chrome", **launch_kwargs)
                    except Exception as chrome_err:
                        try:
                            self.browser = await self.pw.chromium.launch(channel="msedge", **launch_kwargs)
                        except Exception:
                            logger.warning(f"[BrowserAgent] Channel 'chrome' and 'msedge' launch failed ({chrome_err}), falling back to bundled chromium...")
                            self.browser = await self.pw.chromium.launch(**launch_kwargs)
                    self.context = await self.browser.new_context(
                        no_viewport=True,
                        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
                    )

                pages = self.context.pages
                self.active_page = pages[0] if pages else await self.context.new_page()
                return self.active_page

            except Exception as e:
                logger.error(f"[BrowserAgent] Browser initialization error: {e}")
                return None

    # --- Navigation & DOM Inspection ---

    async def navigate(self, url: str) -> Dict[str, Any]:
        """Navigate active browser page to URL."""
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser engine unavailable"}

            if not url.startswith(("http://", "https://")):
                url = "https://" + url

            logger.info(f"[BrowserAgent] Navigating to: {url}")
            await page.goto(url, wait_until="domcontentloaded", timeout=20000)
            await asyncio.sleep(0.5)

            title = await page.title()
            snapshot = await self.get_dom_snapshot()
            return {
                "success": True,
                "title": title,
                "url": page.url,
                "interactive_elements_count": snapshot.get("elements_count", 0),
                "snapshot_preview": snapshot.get("snapshot", "")[:1200]
            }
        except Exception as e:
            logger.error(f"[BrowserAgent] Navigation error: {e}")
            return {"success": False, "error": str(e)}

    async def get_dom_snapshot(self) -> Dict[str, Any]:
        """Inspect page and return interactive accessibility tree with numeric element IDs."""
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}

            data = await page.evaluate(DOM_INDEXER_JS)
            title = data.get("title", "")
            url = data.get("url", "")
            elements = data.get("elements", [])

            # Format into clean Markdown representation
            lines = [
                f"# Page: {title}",
                f"# URL: {url}",
                f"# Interactive Elements ({len(elements)} visible):",
                ""
            ]
            for el in elements:
                lines.append(f"- [{el['id']}] {el['description']}")

            markdown_snapshot = "\n".join(lines)
            return {
                "success": True,
                "title": title,
                "url": url,
                "elements_count": data.get("elementsCount", 0),
                "snapshot": markdown_snapshot,
                "elements": elements
            }
        except Exception as e:
            logger.error(f"[BrowserAgent] Error taking DOM snapshot: {e}")
            return {"success": False, "error": str(e)}

    # --- Element Interactions ---

    def _resolve_target_selector(self, target: Any) -> str:
        """Convert numeric ID, alias, or raw selector into valid Playwright selector."""
        target_str = str(target).strip()
        if target_str.lower() in ("top_video", "first_video", "first_result"):
            return "ytd-video-renderer a#video-title, ytd-video-renderer a#thumbnail, #contents ytd-video-renderer a, a[href*='/watch?v=']"
        if isinstance(target, int) or target_str.isdigit():
            return f'[data-friday-id="{target}"]'
        return target_str

    async def click_element(self, target: Any) -> Dict[str, Any]:
        """
        Click an element using semantic locator hierarchy:
        Tier 1: Direct CSS/XPath selector or numeric Friday ID
        Tier 2: Accessible Role / Name (get_by_role, get_by_label, get_by_title)
        Tier 3: Visible text content (get_by_text)
        Tier 4: Coordinate fallback (mouse click at bounding box center)
        """
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}

            target_str = str(target).strip()
            selector = self._resolve_target_selector(target)
            logger.info(f"[BrowserAgent] Semantic Click attempting target: '{target_str}' (primary selector: '{selector}')")

            # Special case: YouTube top search result
            if "youtube.com/results" in page.url and (target == 1 or selector.startswith('[data-friday-id="1"]') or "video-title" in selector):
                yt_top = await page.query_selector("ytd-video-renderer a#video-title, a#video-title, a[href*='/watch?v=']")
                if yt_top:
                    await yt_top.click(timeout=7000)
                    await asyncio.sleep(0.5)
                    return {
                        "success": True,
                        "message": "Clicked top YouTube search result",
                        "current_url": page.url,
                        "current_title": await page.title()
                    }

            # Tier 1: Try primary selector or data-friday-id
            try:
                # If target selector is numeric data-friday-id and not currently in DOM, snapshot first
                if selector.startswith('[data-friday-id="'):
                    el_check = await page.query_selector(selector)
                    if not el_check:
                        await self.get_dom_snapshot()

                await page.wait_for_selector(selector, timeout=3500)
                await page.click(selector, timeout=3500)
                await asyncio.sleep(0.5)
                return {
                    "success": True,
                    "message": f"Clicked element via selector '{selector}'",
                    "current_url": page.url,
                    "current_title": await page.title()
                }
            except Exception as e1:
                logger.debug(f"[BrowserAgent] Tier 1 click failed ({e1}), falling back to Tier 2 (Accessible Role/Name)...")

            # Tier 2: Accessible Role / Name
            try:
                for role in ("button", "link", "menuitem", "tab", "checkbox", "radio"):
                    loc = page.get_by_role(role, name=target_str).first
                    if await loc.count() > 0:
                        await loc.click(timeout=3000)
                        await asyncio.sleep(0.5)
                        return {
                            "success": True,
                            "message": f"Clicked element via accessible role '{role}' (name='{target_str}')",
                            "current_url": page.url,
                            "current_title": await page.title()
                        }
            except Exception as e2:
                logger.debug(f"[BrowserAgent] Tier 2 click failed ({e2}), falling back to Tier 3 (Visible Text)...")

            # Tier 3: Visible Text Match
            try:
                text_loc = page.get_by_text(target_str, exact=False).first
                if await text_loc.count() > 0:
                    # Attempt coordinate click if regular click is intercepted
                    try:
                        await text_loc.click(timeout=3000)
                    except Exception:
                        box = await text_loc.bounding_box()
                        if box:
                            cx = box["x"] + box["width"] / 2
                            cy = box["y"] + box["height"] / 2
                            logger.info(f"[BrowserAgent] Tier 4: Coordinate fallback click at ({cx:.1f}, {cy:.1f})")
                            await page.mouse.click(cx, cy)
                        else:
                            raise

                    await asyncio.sleep(0.5)
                    return {
                        "success": True,
                        "message": f"Clicked element via visible text match '{target_str}'",
                        "current_url": page.url,
                        "current_title": await page.title()
                    }
            except Exception as e3:
                logger.debug(f"[BrowserAgent] Tier 3 click failed ({e3})")

            return {
                "success": False,
                "error": f"Element not found or unclickable across all semantic tiers for target: '{target}'"
            }

        except Exception as e:
            logger.error(f"[BrowserAgent] Click error on '{target}': {e}")
            return {"success": False, "error": str(e)}

    async def type_text(self, target: Any, text: str, press_enter: bool = False, clear: bool = True) -> Dict[str, Any]:
        """Type text into an input field or textarea by element ID or selector."""
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}

            selector = self._resolve_target_selector(target)
            logger.info(f"[BrowserAgent] Typing into {selector}: '{text}' (Enter: {press_enter})")
            await page.wait_for_selector(selector, timeout=7000)

            if clear:
                await page.fill(selector, "")

            await page.type(selector, text, delay=20)

            if press_enter:
                await page.press(selector, "Enter")
                await asyncio.sleep(0.5)

            return {
                "success": True,
                "message": f"Typed '{text}' into element {target}",
                "current_url": page.url
            }
        except Exception as e:
            logger.error(f"[BrowserAgent] Type error on '{target}': {e}")
            return {"success": False, "error": str(e)}

    async def select_option(self, target: Any, value: str) -> Dict[str, Any]:
        """Select a dropdown value by element ID or selector."""
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}

            selector = self._resolve_target_selector(target)
            await page.select_option(selector, value=value, timeout=5000)
            return {"success": True, "message": f"Selected '{value}' on element {target}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def hover_element(self, target: Any) -> Dict[str, Any]:
        """Hover mouse over an element by element ID or selector."""
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}

            selector = self._resolve_target_selector(target)
            await page.hover(selector, timeout=5000)
            return {"success": True, "message": f"Hovered over element {target}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def scroll_page(self, direction: str = "down", amount: int = 500) -> Dict[str, Any]:
        """Scroll active browser page, or fall back to active desktop window without launching a new Chrome."""
        try:
            if not (self.active_page and not self.active_page.is_closed()):
                from backend.tools.gui import scroll_active_window
                return scroll_active_window(direction=direction, amount=amount)

            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}

            if direction == "top":
                await page.evaluate("window.scrollTo(0, 0)")
            elif direction == "bottom":
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            elif direction == "up":
                await page.evaluate(f"window.scrollBy(0, -{amount})")
            else:
                await page.evaluate(f"window.scrollBy(0, {amount})")

            await asyncio.sleep(0.3)
            return {"success": True, "message": f"Scrolled {direction} by {amount}px"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def press_key(self, key: str) -> Dict[str, Any]:
        """Press a keyboard key in the active page (e.g. Enter, Escape, Tab, ArrowDown)."""
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}

            await page.keyboard.press(key)
            return {"success": True, "message": f"Pressed key '{key}'"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def go_back(self) -> Dict[str, Any]:
        """Navigate back in browser history."""
        try:
            page = await self._ensure_browser()
            await page.go_back(timeout=10000)
            return {"success": True, "title": await page.title(), "url": page.url}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def go_forward(self) -> Dict[str, Any]:
        """Navigate forward in browser history."""
        try:
            page = await self._ensure_browser()
            await page.go_forward(timeout=10000)
            return {"success": True, "title": await page.title(), "url": page.url}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def reload_page(self) -> Dict[str, Any]:
        """Reload the current page."""
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}
            await page.reload(timeout=15000)
            return {"success": True, "message": "Page reloaded", "url": page.url}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # --- Tab Management ---

    async def new_tab(self, url: Optional[str] = None) -> Dict[str, Any]:
        """Open a new browser tab and optionally navigate to URL (uses active desktop browser if Playwright isn't attached)."""
        try:
            if not (self.active_page and not self.active_page.is_closed()):
                from backend.tools.apps import browser_tab_action
                return browser_tab_action(action="new", url=url)

            await self._ensure_browser()
            new_p = await self.context.new_page()
            self.active_page = new_p

            if url:
                if not url.startswith(("http://", "https://")):
                    url = "https://" + url
                await new_p.goto(url, wait_until="domcontentloaded", timeout=20000)

            pages = self.context.pages
            idx = pages.index(new_p) if new_p in pages else len(pages) - 1
            return {
                "success": True,
                "tab_index": idx,
                "total_tabs": len(pages),
                "title": await new_p.title() if url else "New Tab",
                "url": new_p.url
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def list_tabs(self) -> Dict[str, Any]:
        """List all open browser tabs with index, title, and URL."""
        try:
            await self._ensure_browser()
            pages = self.context.pages
            tabs = []
            for i, p in enumerate(pages):
                tabs.append({
                    "index": i,
                    "title": await p.title() if not p.is_closed() else "Closed",
                    "url": p.url if not p.is_closed() else "",
                    "is_active": p == self.active_page
                })
            return {"success": True, "total_tabs": len(tabs), "tabs": tabs}
        except Exception as e:
            return {"success": False, "error": str(e), "tabs": []}

    async def switch_tab(self, tab_index: Optional[int] = None, tab_id: Optional[int] = None, **kwargs) -> Dict[str, Any]:
        """Switch active focus to a specific tab index."""
        try:
            idx = tab_index if tab_index is not None else tab_id
            if idx is None:
                return {"success": False, "error": "tab_index or tab_id is required"}
            tab_index = int(idx)
            await self._ensure_browser()
            pages = self.context.pages
            if tab_index < 0 or tab_index >= len(pages):
                return {"success": False, "error": f"Tab index {tab_index} out of range (0-{len(pages)-1})"}

            target_page = pages[tab_index]
            await target_page.bring_to_front()
            self.active_page = target_page
            return {
                "success": True,
                "active_tab_index": tab_index,
                "title": await target_page.title(),
                "url": target_page.url
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def close_tab(self, tab_index: Optional[int] = None) -> Dict[str, Any]:
        """Close a specific tab or the currently active tab."""
        try:
            await self._ensure_browser()
            pages = self.context.pages
            if not pages:
                return {"success": False, "error": "No open tabs"}

            if tab_index is None:
                p_to_close = self.active_page
            elif 0 <= tab_index < len(pages):
                p_to_close = pages[tab_index]
            else:
                return {"success": False, "error": f"Tab index {tab_index} invalid"}

            await p_to_close.close()
            remaining = self.context.pages
            self.active_page = remaining[0] if remaining else None
            return {"success": True, "remaining_tabs": len(remaining)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # --- Page Artifacts & Text Extraction ---

    async def extract_text(self) -> Dict[str, Any]:
        """Extract clean visible text content from the current page."""
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}
            text = await page.inner_text("body")
            return {"success": True, "text": text[:4000], "url": page.url, "title": await page.title()}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def take_page_screenshot(self, save_path: Optional[str] = None, full_page: bool = False) -> Dict[str, Any]:
        """Capture a screenshot of the active browser page."""
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}

            if not save_path:
                os.makedirs("data/screenshots", exist_ok=True)
                save_path = f"data/screenshots/browser_{int(time.time())}.png"

            await page.screenshot(path=save_path, full_page=full_page)
            return {"success": True, "path": save_path, "message": f"Browser screenshot saved to {save_path}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def save_page_as_pdf(self, save_path: Optional[str] = None) -> Dict[str, Any]:
        """Save the current web page as a PDF file."""
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}

            if not save_path:
                user_docs = os.path.join(os.path.expanduser("~"), "Downloads")
                os.makedirs(user_docs, exist_ok=True)
                title = await page.title()
                safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '_', '-')).rstrip()
                save_path = os.path.join(user_docs, f"{safe_title or 'webpage'}_{int(time.time())}.pdf")

            await page.pdf(path=save_path, format="A4")
            return {"success": True, "path": save_path, "message": f"Page PDF saved to {save_path}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def evaluate_javascript(self, script: str) -> Dict[str, Any]:
        """Execute custom JavaScript code in the active page context and return the result."""
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}

            res = await page.evaluate(script)
            return {"success": True, "result": res}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def wait_for_media_playback(self, timeout: float = 8.0) -> Dict[str, Any]:
        """
        Poll active browser page until HTML5 audio or video element starts playing.
        If paused or unplayed on YouTube/sites, attempts auto-click or play button press.
        """
        try:
            page = await self._ensure_browser()
            if not page:
                return {"success": False, "error": "Browser unavailable"}

            start = time.perf_counter()
            while time.perf_counter() - start < timeout:
                try:
                    # Check HTML5 media playback status
                    is_playing = await page.evaluate(
                        "Boolean(document.querySelector('video, audio') && !document.querySelector('video, audio').paused && !document.querySelector('video, audio').ended && document.querySelector('video, audio').currentTime > 0)"
                    )
                    if is_playing:
                        return {"success": True, "message": "Media is playing", "elapsed_s": round(time.perf_counter() - start, 2)}

                    # If video exists but is paused after waiting, attempt to click the player/play button
                    if time.perf_counter() - start > 2.0:
                        try:
                            play_btn = await page.query_selector(".ytp-play-button, button[aria-label*='Play'], video")
                            if play_btn:
                                await play_btn.click(timeout=1000)
                        except Exception:
                            pass
                except Exception:
                    pass
                await asyncio.sleep(0.5)

            return {"success": False, "message": f"Media playback did not commence within {timeout}s"}
        except Exception as e:
            logger.error(f"[BrowserAgent] wait_for_media_playback error: {e}")
            return {"success": False, "error": str(e)}

    # --- Autonomous Multi-Step Browser Loop ---

    async def browse_interactive_task(
        self,
        task_prompt: str,
        start_url: Optional[str] = None,
        max_steps: int = 6
    ) -> Dict[str, Any]:
        """
        Execute an autonomous multi-step web task using Antigravity observe-reason-act loop.
        Navigates, reads DOM snapshots, clicks buttons, types in inputs, and synthesizes final answer.
        """
        from backend.agent.core import friday_agent

        if start_url:
            await self.navigate(start_url)
        else:
            page = await self._ensure_browser()
            if not page or page.url == "about:blank":
                # Default search if no URL provided
                await self.navigate(f"https://www.duckduckgo.com/?q={task_prompt.replace(' ', '+')}")

        action_log = []

        for step in range(1, max_steps + 1):
            snapshot_res = await self.get_dom_snapshot()
            if not snapshot_res.get("success"):
                return {"success": False, "error": "Failed to inspect page DOM"}

            prompt = f"""You are the FRIDAY Antigravity Browser Subagent controlling a live Chromium browser.
User Goal: {task_prompt}

Current Page Title: {snapshot_res.get('title')}
Current URL: {snapshot_res.get('url')}

Active DOM Interactive Elements Snapshot:
```markdown
{snapshot_res.get('snapshot', '')[:2500]}
```

Previous Actions Taken:
{json.dumps(action_log, indent=2)}

Decide your next action to progress toward the user goal.
Return ONLY a valid JSON object matching ONE of these formats:
1. Click element: {{"action": "click", "element_id": 5}}
2. Type text: {{"action": "type", "element_id": 1, "text": "my search query", "press_enter": true}}
3. Scroll: {{"action": "scroll", "direction": "down", "amount": 600}}
4. Navigate URL: {{"action": "navigate", "url": "https://..."}}
5. Task Complete / Goal Met: {{"action": "complete", "final_answer": "Summary of findings or extracted information"}}

Do NOT include text outside the JSON object."""

            system_instruction = "You are the FRIDAY Chromium Browser Subagent. You inspect live web DOM elements and output strict JSON actions only."
            raw_decision = (await friday_agent.raw_completion(system_instruction, prompt, temperature=0.1)).strip()

            try:
                # Extract JSON
                start_i = raw_decision.find("{")
                end_i = raw_decision.rfind("}") + 1
                if start_i >= 0 and end_i > start_i:
                    decision = json.loads(raw_decision[start_i:end_i])
                else:
                    decision = {"action": "complete", "final_answer": raw_decision}
            except Exception:
                decision = {"action": "complete", "final_answer": raw_decision}

            act = decision.get("action", "").lower()
            action_log.append({"step": step, "decision": decision})

            if act == "complete":
                return {
                    "success": True,
                    "goal": task_prompt,
                    "final_answer": decision.get("final_answer", raw_decision),
                    "steps_taken": step,
                    "action_log": action_log
                }
            elif act == "click":
                el_id = decision.get("element_id")
                await self.click_element(el_id)
            elif act == "type":
                el_id = decision.get("element_id")
                txt = decision.get("text", "")
                p_enter = decision.get("press_enter", False)
                await self.type_text(el_id, txt, press_enter=p_enter)
            elif act == "scroll":
                d = decision.get("direction", "down")
                amt = decision.get("amount", 500)
                await self.scroll_page(direction=d, amount=amt)
            elif act == "navigate":
                u = decision.get("url", "")
                await self.navigate(u)

            await asyncio.sleep(1.0)

        # Fallback extract after max steps
        text_res = await self.extract_text()
        return {
            "success": True,
            "goal": task_prompt,
            "final_answer": text_res.get("text", "")[:2000],
            "steps_taken": max_steps,
            "action_log": action_log
        }

    async def close(self) -> None:
        """Cleanly close all browser pages, context, and playwright instance."""
        try:
            if self.context:
                await self.context.close()
                self.context = None
            if self.browser:
                await self.browser.close()
                self.browser = None
            if self.pw:
                await self.pw.stop()
                self.pw = None
            self.page = None
        except Exception as e:
            logger.debug(f"[BrowserAgent] Error closing browser: {e}")

    async def close_browser(self) -> None:
        """Alias for close()."""
        await self.close()


# Global Browser Agent Instance
browser_agent = AntigravityBrowserAgent()


def register_browser_tools(bridge: Any) -> None:
    """Register Antigravity browser agent tools into MCP bridge."""
    bridge.register_manual_tool(
        name="browser_navigate",
        description="Open visible browser and navigate to a website URL",
        input_schema={
            "type": "object",
            "properties": {"url": {"type": "string", "description": "Target website URL"}},
            "required": ["url"]
        },
        handler=browser_agent.navigate,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_get_dom_snapshot",
        description="Inspect active web page and get clean markdown tree of all interactive elements with numeric IDs ([1], [2], [3]...)",
        input_schema={"type": "object", "properties": {}},
        handler=browser_agent.get_dom_snapshot,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_click",
        description="Click an element on the active webpage by its numeric ID (e.g. 5) or CSS selector",
        input_schema={
            "type": "object",
            "properties": {
                "target": {"type": ["integer", "string"], "description": "Element numeric ID (e.g. 1) or CSS selector"}
            },
            "required": ["target"]
        },
        handler=browser_agent.click_element,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_type",
        description="Type text into an input field or textarea by element ID or selector",
        input_schema={
            "type": "object",
            "properties": {
                "target": {"type": ["integer", "string"], "description": "Element numeric ID or selector"},
                "text": {"type": "string", "description": "Text string to type"},
                "press_enter": {"type": "boolean", "default": False, "description": "Press Enter after typing"}
            },
            "required": ["target", "text"]
        },
        handler=browser_agent.type_text,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_scroll",
        description="Scroll active webpage up, down, to top, or to bottom",
        input_schema={
            "type": "object",
            "properties": {
                "direction": {"type": "string", "enum": ["up", "down", "top", "bottom"], "default": "down"},
                "amount": {"type": "integer", "default": 500, "description": "Scroll distance in pixels"}
            }
        },
        handler=browser_agent.scroll_page,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_new_tab",
        description="Open a new browser tab and optionally navigate to URL",
        input_schema={
            "type": "object",
            "properties": {"url": {"type": "string", "description": "Optional URL to open in new tab"}}
        },
        handler=browser_agent.new_tab,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_list_tabs",
        description="List all open browser tabs with index, title, and URL",
        input_schema={"type": "object", "properties": {}},
        handler=browser_agent.list_tabs,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_switch_tab",
        description="Switch active browser focus to a specific tab index",
        input_schema={
            "type": "object",
            "properties": {"tab_index": {"type": "integer", "description": "Tab index to switch to"}},
            "required": ["tab_index"]
        },
        handler=browser_agent.switch_tab,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_close_tab",
        description="Close a specific tab index or active tab",
        input_schema={
            "type": "object",
            "properties": {"tab_index": {"type": "integer", "description": "Optional tab index to close"}}
        },
        handler=browser_agent.close_tab,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_extract_text",
        description="Extract visible text content from current webpage",
        input_schema={"type": "object", "properties": {}},
        handler=browser_agent.extract_text,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_screenshot",
        description="Capture screenshot of active webpage",
        input_schema={
            "type": "object",
            "properties": {
                "save_path": {"type": "string", "description": "Optional file path"},
                "full_page": {"type": "boolean", "default": False}
            }
        },
        handler=browser_agent.take_page_screenshot,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_save_pdf",
        description="Save current webpage as a PDF file in Downloads",
        input_schema={
            "type": "object",
            "properties": {"save_path": {"type": "string", "description": "Optional PDF output path"}}
        },
        handler=browser_agent.save_page_as_pdf,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_perform_task",
        description="Autonomous Antigravity Web Mission: Perform a multi-step browsing task (search, click, fill, extract) and return final result",
        input_schema={
            "type": "object",
            "properties": {
                "task_prompt": {"type": "string", "description": "Detailed description of what to accomplish on the web"},
                "start_url": {"type": "string", "description": "Optional starting URL"}
            },
            "required": ["task_prompt"]
        },
        handler=browser_agent.browse_interactive_task,
        server_name="browser"
    )

    # Aliases for flexible LLM tool invocation
    bridge.register_manual_tool(
        name="browse_interactive_task",
        description="Autonomous Antigravity multi-step web browsing task",
        input_schema={
            "type": "object",
            "properties": {
                "task_prompt": {"type": "string"},
                "start_url": {"type": "string"}
            },
            "required": ["task_prompt"]
        },
        handler=browser_agent.browse_interactive_task,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_snapshot_dom",
        description="Inspect active web page and get clean markdown tree with numeric element IDs",
        input_schema={"type": "object", "properties": {}},
        handler=browser_agent.get_dom_snapshot,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_press_key",
        description="Send a keyboard key press to the browser (e.g. 'Enter', 'Escape', 'Tab', 'ArrowDown')",
        input_schema={
            "type": "object",
            "properties": {"key": {"type": "string", "description": "Key name (Enter, Tab, Escape, etc.)"}},
            "required": ["key"]
        },
        handler=browser_agent.press_key,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_take_screenshot",
        description="Capture screenshot of active webpage",
        input_schema={
            "type": "object",
            "properties": {
                "save_path": {"type": "string", "description": "Optional file path"}
            }
        },
        handler=browser_agent.take_page_screenshot,
        server_name="browser"
    )

    bridge.register_manual_tool(
        name="browser_wait_media",
        description="Wait until audio or video in the active browser page starts playing and verify playback",
        input_schema={
            "type": "object",
            "properties": {
                "timeout": {"type": "number", "default": 8.0, "description": "Seconds to wait for playback"}
            }
        },
        handler=browser_agent.wait_for_media_playback,
        server_name="browser"
    )

