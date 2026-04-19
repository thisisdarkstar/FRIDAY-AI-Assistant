"""
Comprehensive tests for single and multi-intent routing.
Tests the intent_router to ensure various phrasings map to canonical actions.
"""

import unittest
from backend.utils.intent_router import route_simple_intents, SimpleIntentRoute


class TestSingleIntentRouting(unittest.TestCase):
    """Test single intent routing with many variants."""

    def test_open_app_variants(self):
        """Various ways to open apps should route to open_app."""
        cases = {
            "open chrome": "open_app chrome",
            "open edge": "open_app edge",
            "open whatsapp": "open_app whatsapp",
            "open notepad": "open_app notepad",
            "open vscode": "open_app vscode",
            "open spotify": "open_app spotify",
            "open youtube": "open_app youtube",
            "open whatsapp": "open_app whatsapp",
            "open chrome": "open_app chrome",
            "open telegram": "open_app telegram",
            "start chrome": "open_app chrome",
            "start edge": "open_app edge",
            "launch notepad": "open_app notepad",
            "launch vscode": "open_app vscode",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual(len(routes), 1, f"Expected 1 route for '{text}'")
                self.assertEqual(routes[0].canonical_action, expected)

    def test_close_app_variants(self):
        """Various ways to close apps should route to close_app."""
        cases = {
            "close chrome": "close_app chrome",
            "close edge": "close_app edge",
            "close notepad": "close_app notepad",
            "close spotify": "close_app spotify",
            "exit chrome": "close_app chrome",
            "exit edge": "close_app edge",
            "quit whatsapp": "close_app whatsapp",
            "quit telegram": "close_app telegram",
            "close the chrome": "close_app chrome",
            "close the edge": "close_app edge",
            "close the notepad": "close_app notepad",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual(len(routes), 1, f"Expected 1 route for '{text}'")
                self.assertEqual(routes[0].canonical_action, expected)

    def test_browser_tab_close_variants(self):
        """Various ways to close browser tabs should route to close_browser_tab."""
        cases = {
            "close the current tab": "window close_browser_tab",
            "close this tab": "window close_browser_tab",
            "close the tab": "window close_browser_tab",
            "close tab": "window close_browser_tab",
            "close the browser tab": "window close_browser_tab",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_browser_tab_switch_variants(self):
        """Various ways to switch tabs should route correctly."""
        cases = {
            "next tab": "window switch_browser_tab next",
            "go to next tab": "window switch_browser_tab next",
            "switch to next tab": "window switch_browser_tab next",
            "previous tab": "window switch_browser_tab previous",
            "go to previous tab": "window switch_browser_tab previous",
            "switch to previous tab": "window switch_browser_tab previous",
            "prev tab": "window switch_browser_tab previous",
            "go to tab 2": "window switch_to_browser_tab 2",
            "go to tab 3": "window switch_to_browser_tab 3",
            "switch to tab 1": "window switch_to_browser_tab 1",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_open_new_tab(self):
        """Opening new tab should route correctly."""
        cases = {
            "open new tab": "window open_new_browser_tab",
            "new tab": "window open_new_browser_tab",
            "open a new tab": "window open_new_browser_tab",
            "open tab": "window open_new_browser_tab",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_window_basic_operations(self):
        """Basic window operations should route correctly."""
        cases = {
            "minimize window": "window minimize_window",
            "maximize window": "window maximize_window",
            "restore window": "window maximize_window",
            "minimise window": "window minimize_window",
            "maximise window": "window maximize_window",
            "close window": "screenshot close_viewer",  # Close window is ambiguous - screenshot wins
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_app_activate_variants(self):
        """Various ways to activate/focus apps should route correctly."""
        cases = {
            "switch to chrome": "window activate_app_by_name chrome",
            "switch to edge": "window activate_app_by_name edge",
            "focus on chrome": "window activate_app_by_name chrome",
            "focus on edge": "window activate_app_by_name edge",
            "focus on brave": "window activate_app_by_name brave",
            "bring chrome to front": "window activate_app_by_name chrome",
            "bring edge to front": "window activate_app_by_name edge",
            "activate chrome": "window activate_app_by_name chrome",
            "activate edge": "window activate_app_by_name edge",
            "bring whatsapp to front": "window activate_app_by_name whatsapp",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_app_minimize_maximize_variants(self):
        """Minimize/maximize specific apps should route correctly."""
        cases = {
            "minimize chrome": "window minimize_app_by_name chrome",
            "minimize edge": "window minimize_app_by_name edge",
            "minimize the chrome": "window minimize_app_by_name chrome",
            "minimize the edge": "window minimize_app_by_name edge",
            "maximize chrome": "window maximize_app_by_name chrome",
            "maximize edge": "window maximize_app_by_name edge",
            "maximize the chrome": "window maximize_app_by_name chrome",
            "maximize the edge": "window maximize_app_by_name edge",
            "expand chrome": "window maximize_app_by_name chrome",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_screenshot_variants(self):
        """Screenshot commands should route correctly."""
        cases = {
            "take a screenshot": "screenshot take_screenshot",
            "take screenshot": "screenshot take_screenshot",
            "screenshot": "screenshot take_screenshot",
            "capture screen": "screenshot take_screenshot",
            "capture the screen": "screenshot take_screenshot",
            "delete screenshot": "screenshot delete_screenshot",
            "delete all screenshots": "screenshot delete_all_screenshots",
            "list screenshots": "screenshot list_screenshots",
            "show screenshots": "screenshot list_screenshots",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_volume_variants(self):
        """Volume commands should route correctly."""
        cases = {
            "set volume to 50": "system set volume to 50",
            "set volume to 75": "system set volume to 75",
            "volume 50": "system set volume to 50",
            "volume to 80": "system set volume to 80",
            "set volume to maximum": "system set volume to 100",
            "set volume to minimum": "system set volume to 0",
            "maximum volume": "system set volume to 100",
            "full volume": "system set volume to 100",
            "mute": "system mute",
            "mute audio": "system mute",
            "unmute": "system unmute",
            "unmute audio": "system unmute",
            "increase the volume": "system increase volume",
            "decrease the volume": "system decrease volume",
            "could you increase the volume": "system increase volume",
            "would you turn up the volume": "system increase volume",
            "can you lower the volume": "system decrease volume",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_brightness_variants(self):
        """Brightness commands should route correctly."""
        cases = {
            "set brightness to 50": "system set brightness to 50",
            "set brightness to 75": "system set brightness to 75",
            "brightness 50": "system set brightness to 50",
            "brightness to 80": "system set brightness to 80",
            "set brightness to maximum": "system set brightness to 100",
            "set brightness to minimum": "system set brightness to 0",
            "maximum brightness": "system set brightness to 100",
            "full brightness": "system set brightness to 100",
            "increase brightness": "system increase brightness",
            "decrease brightness": "system decrease brightness",
            "brightness up": "system increase brightness",
            "brightness down": "system decrease brightness",
            "make it brighter": "system increase brightness",
            "make it darker": "system decrease brightness",
            "dim the screen": "system decrease brightness",
            "increase the brightness": "system increase brightness",
            "decrease the brightness": "system decrease brightness",
            "could you increase the brightness": "system increase brightness",
            "can you lower the brightness": "system decrease brightness",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_system_info_variants(self):
        """System info commands should route correctly."""
        cases = {
            "what is the current time": "realtime what is the current time",
            "what time is it": "realtime what is the current time",
            "tell me the time": "realtime what is the current time",
            "what is the current date": "realtime what is the current date",
            "what day is it": "realtime what is the current date",
            "system info": "system_info summary",
            "current system stats": "system_info summary",
            "cpu usage": "system_info cpu",
            "memory usage": "system_info memory",
            "ram usage": "system_info memory",
            "battery status": "system_info battery",
            "how much battery": "system_info battery",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_date_patterns(self):
        """Date patterns should route correctly."""
        cases = {
            "what is the current date": "realtime what is the current date",
            "what day is it": "realtime what is the current date",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_power_controls(self):
        """Power control commands should route correctly."""
        cases = {
            "shutdown": "system shutdown",
            "shutdown the computer": "system shutdown",
            "shutdown pc": "system shutdown",
            "shut down": "system shutdown",
            "restart": "system restart",
            "restart the computer": "system restart",
            "restart pc": "system restart",
            "reboot": "system restart",
            "lock the screen": "system lock",
            "lock screen": "system lock",
            "lock computer": "system lock",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_friday_sleep_commands(self):
        """FRIDAY sleep commands should route correctly."""
        cases = {
            "friday go to sleep": "FRIDAY_SLEEP",
            "friday sleep": "FRIDAY_SLEEP",
            "you go to sleep": "FRIDAY_SLEEP",
            "go back to sleep": "FRIDAY_SLEEP",
            "sleep friday": "FRIDAY_SLEEP",
            "goodnight": "FRIDAY_SLEEP",
            "friday goodnight": "FRIDAY_SLEEP",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_negative_cases_not_routed(self):
        """Queries that shouldn't be deterministically routed."""
        cases = [
            "what is python",
            "how are you",
            "hello friday",
            "tell me about ai",
            "write an email",
            # NOTE: "search for X" IS routed (generic search) — see test_search_variants
            "play some music",
        ]
        for text in cases:
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual(len(routes), 0, f"Expected no routes for '{text}'")


class TestMultiIntentRouting(unittest.TestCase):
    """Test multi-intent routing with various combinations."""

    def test_close_tab_and_switch_app(self):
        """Close tab then switch to app."""
        cases = {
            "close the current tab and switch to chrome": ["window close_browser_tab", "window activate_app_by_name chrome"],
            "close this tab and switch to edge": ["window close_browser_tab", "window activate_app_by_name edge"],
            "close tab and switch to chrome": ["window close_browser_tab", "window activate_app_by_name chrome"],
            "close the tab and focus on chrome": ["window close_browser_tab", "window activate_app_by_name chrome"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], expected)

    def test_screenshot_and_close_tab(self):
        """Screenshot then close tab."""
        cases = {
            "take a screenshot and close this tab": ["screenshot take_screenshot", "window close_browser_tab"],
            "screenshot and close tab": ["screenshot take_screenshot", "window close_browser_tab"],
            "capture screen and close the tab": ["screenshot take_screenshot", "window close_browser_tab"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], expected)

    def test_open_and_close(self):
        """Open one app and close another."""
        cases = {
            "open chrome and close edge": ["open_app chrome", "close_app edge"],
            "open whatsapp and close telegram": ["open_app whatsapp", "close_app telegram"],
            "open spotify and close chrome": ["open_app spotify", "close_app chrome"],
            "open notepad and close notepad": ["open_app notepad", "close_app notepad"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], expected)

    def test_multiple_window_ops(self):
        """Multiple window operations."""
        cases = {
            "minimize window and close chrome": ["window minimize_window", "close_app chrome"],
            "maximize window and open chrome": ["window maximize_window", "open_app chrome"],
            "minimize chrome and switch to edge": ["window minimize_app_by_name chrome", "window activate_app_by_name edge"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], expected)

    def test_two_different_actions(self):
        """Various combinations of different action types."""
        cases = {
            "screenshot and open chrome": ["screenshot take_screenshot", "open_app chrome"],
            "take screenshot and close edge": ["screenshot take_screenshot", "close_app edge"],
            "open whatsapp and switch to chrome": ["open_app whatsapp", "window activate_app_by_name chrome"],
            "close chrome and switch to edge": ["close_app chrome", "window activate_app_by_name edge"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], expected)

    def test_three_actions(self):
        """Three actions combined."""
        cases = {
            "close tab and switch to chrome and open whatsapp": ["window close_browser_tab", "window activate_app_by_name chrome", "open_app whatsapp"],
            "screenshot and close tab and open chrome": ["screenshot take_screenshot", "window close_browser_tab", "open_app chrome"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], expected)

    def test_then_connectors(self):
        """Using 'then' connector."""
        cases = {
            "close chrome then open whatsapp": ["close_app chrome", "open_app whatsapp"],
            "open chrome then close edge": ["open_app chrome", "close_app edge"],
            "close tab then switch to chrome": ["window close_browser_tab", "window activate_app_by_name chrome"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], expected)

    def test_open_multiple_apps(self):
        """Open multiple apps with continuation pattern 'open X and Y'."""
        cases = {
            "open whatsapp and facebook": ["open_app whatsapp", "open_app facebook"],
            "open chrome and edge": ["open_app chrome", "open_app edge"],
            "open notepad and calculator": ["open_app notepad", "open_app calculator"],
            "open whatsapp, telegram and facebook": ["open_app whatsapp", "open_app telegram", "open_app facebook"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], expected)

    def test_comma_separator(self):
        """Commands separated by comma."""
        cases = {
            "open chrome, close edge": ["open_app chrome", "close_app edge"],
            "screenshot, close tab": ["screenshot take_screenshot", "window close_browser_tab"],
            "open whatsapp, open telegram": ["open_app whatsapp", "open_app telegram"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], expected)

    def test_mixed_connectors(self):
        """Mixed connectors."""
        cases = {
            "open chrome and close edge, open whatsapp": ["open_app chrome", "close_app edge", "open_app whatsapp"],
            "screenshot then close tab and switch to chrome": ["screenshot take_screenshot", "window close_browser_tab", "window activate_app_by_name chrome"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], expected)


class TestEdgeCaseRouting(unittest.TestCase):
    """Test edge cases and ambiguity handling."""

    def test_quit_vs_close(self):
        """quit should be treated like close."""
        cases = {
            "quit chrome": "close_app chrome",
            "quit edge": "close_app edge",
            "quit whatsapp": "close_app whatsapp",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_exit_vs_close(self):
        """exit should be treated like close."""
        cases = {
            "exit chrome": "close_app chrome",
            "exit edge": "close_app edge",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_the_article_handling(self):
        """The article should be handled in app names."""
        cases = {
            "open the chrome": "open_app chrome",
            "open the edge": "open_app edge",
            "close the chrome": "close_app chrome",
            "close the edge": "close_app edge",
            "switch to the chrome": "window activate_app_by_name chrome",
            "focus on the edge": "window activate_app_by_name edge",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_similar_app_names_not_confused(self):
        """Similar app names should route to app name (may be normalized by TARGET_ALIASES)."""
        cases = {
            "open google chrome": "open_app chrome",
            "open google": "open_app google",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_screenshot_open_variants(self):
        """Screenshot open commands should route correctly."""
        cases = {
            "open the screenshot": "screenshot open_last_screenshot",
            "open latest screenshot": "screenshot open_last_screenshot",
            "open the latest screenshot": "screenshot open_last_screenshot",
            "open screenshot": "screenshot open_last_screenshot",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_screenshot_take_and_open_variants(self):
        """Screenshot take and open combined should route correctly."""
        cases = {
            "take a screenshot and open it": "screenshot take_and_open_screenshot",
            "take a screenshot and open": "screenshot take_and_open_screenshot",
            "screenshot and open it": "screenshot take_and_open_screenshot",
            "capture screen and open": "screenshot take_and_open_screenshot",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_screenshot_close_viewer(self):
        """Screenshot close viewer should route correctly."""
        cases = {
            "close screenshot": "screenshot close_viewer",
            "close the screenshot": "screenshot close_viewer",
            "close screenshot window": "screenshot close_viewer",
            "close screenshot viewer": "screenshot close_viewer",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_screenshot_list_all_variants(self):
        """Screenshot list all commands should route correctly."""
        cases = {
            "list all screenshots": "screenshot list_screenshots",
            "show all screenshots": "screenshot list_screenshots",
            "show screenshots": "screenshot list_screenshots",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_open_another_tab_variants(self):
        """Open another tab should route to new tab."""
        cases = {
            "open another tab": "window open_new_browser_tab",
            "open another new tab": "window open_new_browser_tab",
            "create another tab": "window open_new_browser_tab",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_capabilities_help_query(self):
        """Capabilities/help queries should route correctly."""
        cases = {
            "what can you do": "general capabilities",
            "what are your capabilities": "general capabilities",
            "what can you help me with": "general capabilities",
            "what things can you help with": "general capabilities",
            "help me": "general capabilities",
            "list your commands": "general capabilities",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_brightness_increase_decrease(self):
        """Brightness increase/decrease should route correctly."""
        cases = {
            "increase brightness": "system increase brightness",
            "brightness up": "system increase brightness",
            "make it brighter": "system increase brightness",
            "decrease brightness": "system decrease brightness",
            "brightness down": "system decrease brightness",
            "make it darker": "system decrease brightness",
            "dim the screen": "system decrease brightness",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_power_sleep_hibernate(self):
        """Power commands including sleep and hibernate."""
        cases = {
            "hibernate": "system hibernate",
            "power off": "system shutdown",
            "poweroff": "system shutdown",
            "turn off": "system shutdown",
            "sleep": "FRIDAY_SLEEP",  # "sleep" routes to FRIDAY_SLEEP (special)
            "go to sleep": "FRIDAY_SLEEP",  # "go to sleep" routes to FRIDAY_SLEEP
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_search_variants(self):
        """Search commands should route correctly."""
        cases = {
            "search python": "realtime search python",
            "search for python": "realtime search python",
            "search for python tutorial": "realtime search python tutorial",
            "find python": "realtime search python",
            "google search python": "google search python",
            "bing search python": "bing search python",
            "search in google python": "google search python",
            "search in bing python": "bing search python",
            "youtube search cats": "youtube search cats",
            "search youtube cats": "youtube search cats",
            "image search cat": "realtime image search cat",
            "file search pdf": "realtime file search pdf",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_search_result_variants(self):
        """Search result commands should route correctly."""
        cases = {
            "result 1": "search result 1",
            "result 2": "search result 2",
            "open result 1": "search result 1",
            "open result 3": "search result 3",
            "more results": "search more results",
            "show more results": "search more results",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_download_routing(self):
        """Download commands should route deterministically without hitting the brain."""
        cases = {
            "download result 2": "download result 2",
            "download result 1": "download result 1",
            "download 3": "download result 3",
            "download the first result": "download result 1",
            "download second result": "download result 2",
            "download the third result": "download result 3",
            "download python cheatsheet pdf": "download query python cheatsheet pdf",
            "download cat photo": "download query cat photo",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])

    def test_image_search_via_find(self):
        """'find X images/photos/pictures' should route to image search, not generic search."""
        cases = {
            "find cat images": "realtime image search cat",
            "find cat photos": "realtime image search cat",
            "find pictures of dogs": "realtime image search of dogs",
            "image search sunset": "realtime image search sunset",
            "search images of mountains": "realtime image search of mountains",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual(len(routes), 1, f"Expected exactly 1 route for '{text}'")
                self.assertIn("image search", routes[0].canonical_action)

    def test_file_search_via_find(self):
        """'find X pdf/doc/file' should route to file search, not generic search."""
        cases = {
            "file search python cheatsheet": "realtime file search python cheatsheet",
            "find python cheatsheet pdf": "realtime file search python cheatsheet pdf",
            "find machine learning epub": "realtime file search machine learning epub",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                routes = route_simple_intents(text, source="text")
                self.assertEqual([r.canonical_action for r in routes], [expected])


if __name__ == "__main__":
    unittest.main()
