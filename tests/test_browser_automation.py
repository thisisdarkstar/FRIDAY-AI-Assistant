"""
DOM / CDP browser automation tests.

All Playwright interactions are mocked — no real browser required.
Tests cover: tool registration, dispatcher routing, intent routing,
argument parsing, fallback when playwright is missing, and schema validation.
"""

from __future__ import annotations

import unittest
from unittest import mock
from types import SimpleNamespace


# ---------------------------------------------------------------------------
# Playwright mock helpers
# ---------------------------------------------------------------------------

def _make_page(url="https://example.com", title="Example"):
    page = mock.MagicMock()
    page.url = url
    page.title.return_value = title
    page.goto.return_value = mock.MagicMock(status=200)
    page.evaluate.return_value = "Hello world body text"
    page.get_by_text.return_value = mock.MagicMock(
        count=mock.MagicMock(return_value=1),
        first=mock.MagicMock(**{"click.return_value": None}),
    )
    page.get_by_role.return_value = mock.MagicMock(
        count=mock.MagicMock(return_value=0),
        first=mock.MagicMock(**{"click.return_value": None}),
    )
    page.get_by_label.return_value = mock.MagicMock(
        count=mock.MagicMock(return_value=1),
        first=mock.MagicMock(**{"fill.return_value": None}),
    )
    page.get_by_placeholder.return_value = mock.MagicMock(
        count=mock.MagicMock(return_value=0),
        first=mock.MagicMock(**{"fill.return_value": None}),
    )
    return page


def _make_browser(page):
    ctx = mock.MagicMock()
    ctx.pages = [page]
    browser = mock.MagicMock()
    browser.is_connected.return_value = True
    browser.contexts = [ctx]
    return browser


def _patch_browser(page=None):
    _page = page or _make_page()
    _browser = _make_browser(_page)
    return mock.patch("backend.tools.browser._get_browser", return_value=_browser), _page, _browser


# ---------------------------------------------------------------------------
# Tool function unit tests
# ---------------------------------------------------------------------------

class BrowserToolUnitTests(unittest.TestCase):

    def test_connect_check_returns_connected_true(self):
        from backend.tools.browser import browser_connect_check

        patch, page, browser = _patch_browser()
        with patch:
            result = browser_connect_check()

        self.assertTrue(result["success"])
        self.assertTrue(result["connected"])
        self.assertIn("cdp_url", result)

    def test_get_page_info_returns_url_title_domain(self):
        from backend.tools.browser import browser_get_page_info

        page = _make_page(url="https://github.com/foo/bar", title="GitHub")
        patch, _, _ = _patch_browser(page)
        with patch:
            result = browser_get_page_info()

        self.assertTrue(result["success"])
        self.assertEqual(result["url"], "https://github.com/foo/bar")
        self.assertEqual(result["title"], "GitHub")
        self.assertEqual(result["domain"], "github.com")

    def test_navigate_prepends_https_for_bare_domain(self):
        from backend.tools.browser import browser_navigate

        page = _make_page()
        page.url = "https://google.com"
        page.title.return_value = "Google"
        patch, _, _ = _patch_browser(page)
        with patch:
            result = browser_navigate("google.com")

        self.assertTrue(result["success"])
        page.goto.assert_called_once()
        args = page.goto.call_args[0]
        self.assertTrue(args[0].startswith("https://"))

    def test_navigate_keeps_existing_scheme(self):
        from backend.tools.browser import browser_navigate

        page = _make_page()
        patch, _, _ = _patch_browser(page)
        with patch:
            browser_navigate("http://localhost:3000")

        called_url = page.goto.call_args[0][0]
        self.assertTrue(called_url.startswith("http://localhost"))

    def test_navigate_empty_url_returns_error(self):
        from backend.tools.browser import browser_navigate

        result = browser_navigate("")
        self.assertFalse(result["success"])
        self.assertIn("URL", result["error"])

    def test_click_selector_uses_get_by_text(self):
        from backend.tools.browser import browser_click_selector

        page = _make_page()
        patch, _, _ = _patch_browser(page)
        with patch:
            result = browser_click_selector("Login")

        self.assertTrue(result["success"])
        page.get_by_text.assert_called_once_with("Login", exact=False)

    def test_click_selector_empty_text_returns_error(self):
        from backend.tools.browser import browser_click_selector

        result = browser_click_selector("")
        self.assertFalse(result["success"])

    def test_fill_field_uses_get_by_label(self):
        from backend.tools.browser import browser_fill_field

        page = _make_page()
        patch, _, _ = _patch_browser(page)
        with patch:
            result = browser_fill_field("Email", "user@example.com")

        self.assertTrue(result["success"])
        self.assertEqual(result["strategy"], "label")
        page.get_by_label.assert_called_once()

    def test_fill_field_empty_label_returns_error(self):
        from backend.tools.browser import browser_fill_field

        result = browser_fill_field("", "value")
        self.assertFalse(result["success"])

    def test_fill_field_none_value_returns_error(self):
        from backend.tools.browser import browser_fill_field

        result = browser_fill_field("Email", None)
        self.assertFalse(result["success"])

    def test_get_page_text_returns_body_text(self):
        from backend.tools.browser import browser_get_page_text

        page = _make_page()
        page.evaluate.return_value = "This is the page body."
        patch, _, _ = _patch_browser(page)
        with patch:
            result = browser_get_page_text()

        self.assertTrue(result["success"])
        self.assertEqual(result["text"], "This is the page body.")

    def test_run_js_executes_and_returns_result(self):
        from backend.tools.browser import browser_run_js

        page = _make_page()
        page.evaluate.return_value = 42
        patch, _, _ = _patch_browser(page)
        with patch:
            result = browser_run_js("1 + 41")

        self.assertTrue(result["success"])
        self.assertEqual(result["result"], 42)

    def test_run_js_empty_script_returns_error(self):
        from backend.tools.browser import browser_run_js

        result = browser_run_js("")
        self.assertFalse(result["success"])

    def test_playwright_not_installed_returns_graceful_error(self):
        """When playwright is absent, every tool returns a clear error."""
        from backend.tools.browser import browser_get_page_info

        with mock.patch("backend.tools.browser._get_browser", side_effect=RuntimeError("playwright not installed")):
            result = browser_get_page_info()

        self.assertFalse(result["success"])
        self.assertIn("playwright", result["error"].lower())

    def test_no_open_pages_returns_graceful_error(self):
        from backend.tools.browser import browser_get_page_info

        browser = mock.MagicMock()
        browser.is_connected.return_value = True
        ctx = mock.MagicMock()
        ctx.pages = []
        browser.contexts = [ctx]

        with mock.patch("backend.tools.browser._get_browser", return_value=browser):
            result = browser_get_page_info()

        self.assertFalse(result["success"])


# ---------------------------------------------------------------------------
# Tool registration tests
# ---------------------------------------------------------------------------

class BrowserToolRegistrationTests(unittest.TestCase):
    def setUp(self):
        from backend.tools.registry import get_registry, register_all_tools
        register_all_tools()
        self.registry = get_registry()

    def test_all_browser_tools_registered(self):
        expected = [
            "browser_connect_check",
            "browser_get_page_info",
            "browser_navigate",
            "browser_click_selector",
            "browser_fill_field",
            "browser_get_page_text",
            "browser_run_js",
        ]
        for name in expected:
            with self.subTest(tool=name):
                tool = self.registry.get(name)
                self.assertIsNotNone(tool, f"Tool '{name}' not registered")
                self.assertEqual(tool.category, "browser")

    def test_browser_run_js_requires_confirmation(self):
        tool = self.registry.get("browser_run_js")
        self.assertTrue(tool.requires_confirmation)

    def test_browser_navigate_schema_validates_url(self):
        from backend.tools.registry import BrowserNavigateArgs
        args = BrowserNavigateArgs(url="https://example.com")
        self.assertEqual(args.url, "https://example.com")

    def test_browser_click_schema_validates_text(self):
        from backend.tools.registry import BrowserClickArgs
        args = BrowserClickArgs(text="Login")
        self.assertEqual(args.text, "Login")

    def test_browser_fill_schema_validates_label_and_value(self):
        from backend.tools.registry import BrowserFillArgs
        args = BrowserFillArgs(label="Email", value="a@b.com")
        self.assertEqual(args.value, "a@b.com")


# ---------------------------------------------------------------------------
# Intent routing tests
# ---------------------------------------------------------------------------

class BrowserDomIntentRoutingTests(unittest.TestCase):
    def _route(self, text: str):
        from backend.utils.intent_router import route_simple_intents
        routes = route_simple_intents(text)
        return routes[0] if routes else None

    def test_what_page_am_i_on_routes_to_get_page_info(self):
        route = self._route("what page am i on")
        self.assertIsNotNone(route)
        self.assertIn("browser_get_page_info", route.canonical_action)

    def test_current_url_routes_to_get_page_info(self):
        route = self._route("current url")
        self.assertIsNotNone(route)
        self.assertIn("browser_get_page_info", route.canonical_action)

    def test_go_to_url_routes_to_browser_navigate(self):
        route = self._route("go to github.com")
        self.assertIsNotNone(route)
        self.assertIn("browser_navigate", route.canonical_action)
        self.assertIn("github.com", route.canonical_action)

    def test_navigate_to_url_routes_to_browser_navigate(self):
        route = self._route("navigate to https://google.com")
        self.assertIsNotNone(route)
        self.assertIn("browser_navigate", route.canonical_action)

    def test_dom_click_button_routes_to_browser_click(self):
        route = self._route("dom click the submit button")
        self.assertIsNotNone(route)
        self.assertIn("browser_click_selector", route.canonical_action)

    def test_read_the_page_routes_to_browser_get_page_text(self):
        route = self._route("read the page")
        self.assertIsNotNone(route)
        self.assertIn("browser_get_page_text", route.canonical_action)

    def test_check_browser_connection_routes_to_connect_check(self):
        route = self._route("check browser connection")
        self.assertIsNotNone(route)
        self.assertIn("browser_connect_check", route.canonical_action)

    def test_unrelated_phrase_does_not_route_to_browser(self):
        route = self._route("open chrome")
        if route:
            self.assertNotIn("browser_", route.canonical_action)


if __name__ == "__main__":
    unittest.main()
