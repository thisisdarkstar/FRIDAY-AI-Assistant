"""
DOM / CDP Browser Automation Tools.

Attaches to an already-running Chrome or Edge instance via the Chrome DevTools
Protocol (CDP) using Playwright's `connect_over_cdp()`.  The browser must be
started with --remote-debugging-port=9222 (or the value of BROWSER_CDP_PORT).

If playwright is not installed, or no browser session is reachable, every
function returns {"success": False, "error": "<reason>"} - the caller falls
back to OCR-based automation automatically.

Usage:
    # In Chrome/Edge shortcut or launch script:
    chrome.exe --remote-debugging-port=9222

    # Voice:
    "what page am I on"
    "go to github.com"
    "click the login button"
    "type hello in the search box"
    "read the page"
"""

from __future__ import annotations

import logging
import os
from typing import Any

logger = logging.getLogger(__name__)

_CDP_URL_ENV = "BROWSER_CDP_PORT"
_DEFAULT_CDP_PORT = 9222


def _cdp_url() -> str:
    port = os.getenv(_CDP_URL_ENV, str(_DEFAULT_CDP_PORT))
    return f"http://localhost:{port}"


# ---------------------------------------------------------------------------
# Internal: lazy Playwright browser context
# ---------------------------------------------------------------------------

_playwright_instance = None
_browser_instance = None


def _get_browser():
    """Return a lazily-connected Playwright browser (CDP session)."""
    global _playwright_instance, _browser_instance

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise RuntimeError(
            "playwright is not installed - run: pip install playwright && playwright install chromium"
        )

    if _playwright_instance is None:
        _playwright_instance = sync_playwright().start()

    if _browser_instance is None or not _is_browser_alive():
        cdp_url = _cdp_url()
        logger.info("[browser] Connecting to CDP at %s", cdp_url)
        _browser_instance = _playwright_instance.chromium.connect_over_cdp(cdp_url)

    return _browser_instance


def _is_browser_alive() -> bool:
    try:
        if _browser_instance is None:
            return False
        return _browser_instance.is_connected()
    except Exception:
        return False


def _active_page():
    """Return the first page of the first browser context."""
    browser = _get_browser()
    contexts = browser.contexts
    if not contexts:
        raise RuntimeError("No browser contexts found - is the browser open?")
    pages = contexts[0].pages
    if not pages:
        raise RuntimeError("No pages open in the browser context")
    return pages[0]


def _wrap(fn):
    """Standard error-catching wrapper for all public browser functions."""
    def _inner(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except RuntimeError as exc:
            return {"success": False, "error": str(exc)}
        except Exception as exc:
            logger.warning("[browser] %s: %s", fn.__name__, exc)
            return {"success": False, "error": str(exc)}
    _inner.__name__ = fn.__name__
    _inner.__doc__ = fn.__doc__
    return _inner


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

@_wrap
def browser_connect_check() -> dict[str, Any]:
    """Check whether a CDP browser session is reachable. Safe to call for diagnostics."""
    browser = _get_browser()
    contexts = browser.contexts
    total_pages = sum(len(ctx.pages) for ctx in contexts)
    return {
        "success": True,
        "connected": True,
        "contexts": len(contexts),
        "pages": total_pages,
        "cdp_url": _cdp_url(),
    }


@_wrap
def browser_get_page_info() -> dict[str, Any]:
    """Return the URL, title, and domain of the active browser tab."""
    page = _active_page()
    url = page.url or ""
    title = page.title() or ""
    domain = ""
    if url and "://" in url:
        domain = url.split("://", 1)[1].split("/")[0]
    return {
        "success": True,
        "url": url,
        "title": title,
        "domain": domain,
    }


@_wrap
def browser_navigate(url: str) -> dict[str, Any]:
    """Navigate the active browser tab to a URL."""
    if not url or not url.strip():
        return {"success": False, "error": "URL is required"}

    target = url.strip()
    if not target.startswith(("http://", "https://")):
        target = "https://" + target

    page = _active_page()
    response = page.goto(target, wait_until="domcontentloaded", timeout=15000)
    status = getattr(response, "status", None)
    return {
        "success": True,
        "url": page.url,
        "title": page.title(),
        "status": status,
    }


@_wrap
def browser_click_selector(text: str, selector_hint: str = None) -> dict[str, Any]:
    """
    Click a DOM element matching visible text or an optional CSS/ARIA selector.

    Strategy:
      1. If selector_hint is given, try it first.
      2. Fall back to getByText() (exact=False), getByRole, getByLabel.
    """
    if not text or not text.strip():
        return {"success": False, "error": "Text target is required"}

    page = _active_page()
    target_text = text.strip()

    # Try explicit selector first
    if selector_hint:
        try:
            locator = page.locator(selector_hint)
            locator.first.click(timeout=5000)
            return {"success": True, "action": "click", "selector": selector_hint}
        except Exception:
            pass

    # Try by visible text
    try:
        locator = page.get_by_text(target_text, exact=False)
        locator.first.click(timeout=5000)
        return {"success": True, "action": "click", "matched_text": target_text}
    except Exception:
        pass

    # Try by role + name
    for role in ("button", "link", "menuitem", "tab", "option"):
        try:
            locator = page.get_by_role(role, name=target_text)
            if locator.count() > 0:
                locator.first.click(timeout=5000)
                return {"success": True, "action": "click", "role": role, "name": target_text}
        except Exception:
            continue

    return {"success": False, "error": f"Could not find clickable element matching '{text}'"}


@_wrap
def browser_fill_field(label: str, value: str) -> dict[str, Any]:
    """
    Fill the text input nearest to the given label or placeholder text.

    Strategy:
      1. getByLabel()
      2. getByPlaceholder()
      3. First visible input/textarea if a sole one exists
    """
    if not label or not label.strip():
        return {"success": False, "error": "Field label is required"}
    if value is None:
        return {"success": False, "error": "Value is required"}

    page = _active_page()
    label_text = label.strip()

    for strategy, locator in [
        ("label", page.get_by_label(label_text, exact=False)),
        ("placeholder", page.get_by_placeholder(label_text, exact=False)),
    ]:
        try:
            if locator.count() > 0:
                locator.first.fill(value, timeout=5000)
                return {"success": True, "action": "fill", "strategy": strategy, "label": label_text}
        except Exception:
            continue

    return {"success": False, "error": f"Could not find input field matching '{label}'"}


@_wrap
def browser_get_page_text() -> dict[str, Any]:
    """Return the visible body text of the active page (up to 4000 chars)."""
    page = _active_page()
    text = page.evaluate("() => document.body ? document.body.innerText : ''") or ""
    snippet = " ".join(text.split())[:4000]
    return {
        "success": True,
        "text": snippet,
        "length": len(snippet),
        "url": page.url,
        "title": page.title(),
    }


@_wrap
def browser_run_js(script: str) -> dict[str, Any]:
    """
    Execute JavaScript in the active page and return the result.

    This is a power-user tool - the dispatcher requires write-token confirmation
    before running it.
    """
    if not script or not script.strip():
        return {"success": False, "error": "Script is required"}

    page = _active_page()
    result = page.evaluate(script)
    return {"success": True, "result": result}


def disconnect() -> None:
    """Close the Playwright session gracefully (e.g. on shutdown)."""
    global _playwright_instance, _browser_instance
    try:
        if _browser_instance is not None:
            _browser_instance.close()
    except Exception:
        pass
    try:
        if _playwright_instance is not None:
            _playwright_instance.stop()
    except Exception:
        pass
    _playwright_instance = None
    _browser_instance = None
