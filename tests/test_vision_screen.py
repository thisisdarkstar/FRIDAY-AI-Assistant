"""
Vision screen understanding tests.

All LLM calls and PIL ImageGrab are mocked - no network access, no screen
capture, no pyautogui needed.
"""

from __future__ import annotations

import base64
import io
import json
import unittest
from unittest import mock
from PIL import Image


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_small_image(color=(100, 149, 237)) -> Image.Image:
    """Return a 32x32 solid-colour image usable in tests."""
    img = Image.new("RGB", (32, 32), color)
    return img


def _encode_image(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def _patch_imagegrab(img: Image.Image):
    return mock.patch("PIL.ImageGrab.grab", return_value=img)


def _patch_llm(response_text: str):
    """Patch _call_vision_llm to return response_text."""
    return mock.patch(
        "backend.tools.screenshot._call_vision_llm",
        return_value=response_text,
    )


# ---------------------------------------------------------------------------
# describe_screen_with_vision
# ---------------------------------------------------------------------------

class DescribeScreenVisionTests(unittest.TestCase):

    def tearDown(self):
        # Clear the vision cache between tests
        import backend.tools.screenshot as ss
        ss._VISION_CACHE.clear()

    @_patch_imagegrab(_make_small_image())
    def test_returns_description_from_llm(self, _grab):
        from backend.tools.screenshot import describe_screen_with_vision

        with _patch_llm("Visual Studio Code is open with a Python file.") as mock_llm:
            result = describe_screen_with_vision()

        self.assertTrue(result["success"])
        self.assertIn("Visual Studio Code", result["description"])
        mock_llm.assert_called_once()

    @_patch_imagegrab(_make_small_image())
    def test_question_is_forwarded_to_llm(self, _grab):
        from backend.tools.screenshot import describe_screen_with_vision

        with _patch_llm("The title says 'Getting Started'.") as mock_llm:
            result = describe_screen_with_vision(question="What does the title say?")

        self.assertTrue(result["success"])
        prompt_used = mock_llm.call_args[0][1]
        self.assertIn("What does the title say?", prompt_used)

    @_patch_imagegrab(_make_small_image())
    def test_result_is_cached_for_same_image_and_question(self, _grab):
        from backend.tools.screenshot import describe_screen_with_vision

        call_count = [0]

        def _fake_llm(b64, prompt, **kw):
            call_count[0] += 1
            return "Cached response."

        with mock.patch("backend.tools.screenshot._call_vision_llm", side_effect=_fake_llm):
            r1 = describe_screen_with_vision()
            r2 = describe_screen_with_vision()

        self.assertEqual(call_count[0], 1)
        self.assertFalse(r1.get("cached"))
        self.assertTrue(r2.get("cached"))

    @_patch_imagegrab(_make_small_image())
    def test_cache_misses_after_ttl(self, _grab):
        """Two calls with a simulated TTL expiry should call LLM twice."""
        import backend.tools.screenshot as ss
        from backend.tools.screenshot import describe_screen_with_vision

        call_count = [0]

        def _fake_llm(b64, prompt, **kw):
            call_count[0] += 1
            return "Fresh response."

        with mock.patch("backend.tools.screenshot._call_vision_llm", side_effect=_fake_llm):
            r1 = describe_screen_with_vision()
            # Expire the cache entry by backdating its timestamp
            for key in list(ss._VISION_CACHE.keys()):
                ts, payload = ss._VISION_CACHE[key]
                ss._VISION_CACHE[key] = (ts - ss._VISION_CACHE_TTL - 1, payload)
            r2 = describe_screen_with_vision()

        self.assertEqual(call_count[0], 2)
        self.assertFalse(r2.get("cached"))

    @_patch_imagegrab(_make_small_image())
    def test_region_bbox_passed_to_imagegrab(self, mock_grab):
        from backend.tools.screenshot import describe_screen_with_vision

        with _patch_llm("A text editor region."):
            describe_screen_with_vision(x=10, y=20, width=100, height=200)

        mock_grab.assert_called_once_with(bbox=(10, 20, 110, 220))

    def test_missing_partial_region_returns_error(self):
        from backend.tools.screenshot import describe_screen_with_vision

        result = describe_screen_with_vision(x=10, y=20)  # missing width, height
        self.assertFalse(result["success"])
        self.assertIn("Region needs", result["error"])

    def test_zero_width_region_returns_error(self):
        from backend.tools.screenshot import describe_screen_with_vision

        result = describe_screen_with_vision(x=0, y=0, width=0, height=100)
        self.assertFalse(result["success"])

    @_patch_imagegrab(_make_small_image())
    def test_llm_error_returns_failure(self, _grab):
        from backend.tools.screenshot import describe_screen_with_vision

        with mock.patch(
            "backend.tools.screenshot._call_vision_llm",
            side_effect=Exception("API key missing"),
        ):
            result = describe_screen_with_vision()

        self.assertFalse(result["success"])
        self.assertIn("API key missing", result["error"])


# ---------------------------------------------------------------------------
# find_element_with_vision
# ---------------------------------------------------------------------------

class FindElementVisionTests(unittest.TestCase):

    def tearDown(self):
        import backend.tools.screenshot as ss
        ss._VISION_CACHE.clear()

    def _mock_pyautogui_size(self, w=1920, h=1080):
        return mock.patch("pyautogui.size", return_value=(w, h))

    def _found_json(self, x=200, y=150, confidence=0.9, label="Save", reasoning="Button at top-right"):
        return json.dumps({
            "found": True,
            "x": x,
            "y": y,
            "confidence": confidence,
            "label": label,
            "reasoning": reasoning,
        })

    @_patch_imagegrab(_make_small_image())
    def test_found_element_returns_coordinates(self, _grab):
        from backend.tools.screenshot import find_element_with_vision

        with self._mock_pyautogui_size(), _patch_llm(self._found_json()):
            result = find_element_with_vision("save button")

        self.assertTrue(result["success"])
        self.assertTrue(result["found"])
        self.assertEqual(result["x"], 200)
        self.assertEqual(result["y"], 150)
        self.assertFalse(result.get("preview"))

    @_patch_imagegrab(_make_small_image())
    def test_low_confidence_returns_preview(self, _grab):
        from backend.tools.screenshot import find_element_with_vision

        with self._mock_pyautogui_size(), _patch_llm(self._found_json(confidence=0.6)):
            result = find_element_with_vision("save button")

        self.assertTrue(result["success"])
        self.assertTrue(result["preview"])
        self.assertIn("confidence", result["message"].lower())

    @_patch_imagegrab(_make_small_image())
    def test_not_found_returns_failure(self, _grab):
        from backend.tools.screenshot import find_element_with_vision

        not_found = json.dumps({
            "found": False,
            "x": 0,
            "y": 0,
            "confidence": 0.1,
            "label": "",
            "reasoning": "No such element visible",
        })
        with self._mock_pyautogui_size(), _patch_llm(not_found):
            result = find_element_with_vision("invisible unicorn button")

        self.assertFalse(result["success"])
        self.assertFalse(result["found"])

    @_patch_imagegrab(_make_small_image())
    def test_coordinates_clamped_to_screen_bounds(self, _grab):
        from backend.tools.screenshot import find_element_with_vision

        out_of_bounds = json.dumps({
            "found": True,
            "x": 99999,
            "y": 99999,
            "confidence": 0.95,
            "label": "Off-screen",
            "reasoning": "Coordinates outside screen",
        })
        with self._mock_pyautogui_size(w=1920, h=1080), _patch_llm(out_of_bounds):
            result = find_element_with_vision("off-screen element")

        self.assertTrue(result["success"])
        self.assertLessEqual(result["x"], 1919)
        self.assertLessEqual(result["y"], 1079)

    @_patch_imagegrab(_make_small_image())
    def test_non_json_llm_response_returns_failure(self, _grab):
        from backend.tools.screenshot import find_element_with_vision

        with self._mock_pyautogui_size(), _patch_llm("I cannot identify that element."):
            result = find_element_with_vision("mystery widget")

        self.assertFalse(result["success"])
        self.assertIn("non-JSON", result["error"])

    def test_empty_description_returns_error(self):
        from backend.tools.screenshot import find_element_with_vision

        result = find_element_with_vision("")
        self.assertFalse(result["success"])
        self.assertIn("description", result["error"].lower())

    @_patch_imagegrab(_make_small_image())
    def test_llm_error_returns_failure(self, _grab):
        from backend.tools.screenshot import find_element_with_vision

        with self._mock_pyautogui_size(), mock.patch(
            "backend.tools.screenshot._call_vision_llm",
            side_effect=ConnectionError("timeout"),
        ):
            result = find_element_with_vision("submit button")

        self.assertFalse(result["success"])
        self.assertIn("timeout", result["error"])


# ---------------------------------------------------------------------------
# Vision tools registration check
# ---------------------------------------------------------------------------

class VisionToolRegistrationTests(unittest.TestCase):
    def test_describe_screen_with_vision_registered(self):
        from backend.tools.registry import get_registry, register_all_tools
        register_all_tools()
        registry = get_registry()
        tool = registry.get("describe_screen_with_vision")
        self.assertIsNotNone(tool)
        self.assertEqual(tool.category, "screenshot")

    def test_find_element_with_vision_registered(self):
        from backend.tools.registry import get_registry, register_all_tools
        register_all_tools()
        registry = get_registry()
        tool = registry.get("find_element_with_vision")
        self.assertIsNotNone(tool)
        self.assertEqual(tool.category, "screenshot")

    def test_vision_describe_args_schema_has_question_field(self):
        from backend.tools.registry import get_registry, register_all_tools
        register_all_tools()
        tool = get_registry().get("describe_screen_with_vision")
        self.assertIsNotNone(tool.arg_schema)
        fields = list(tool.arg_schema.model_fields.keys())
        self.assertIn("question", fields)

    def test_vision_find_args_schema_requires_description(self):
        from backend.tools.registry import get_registry, register_all_tools, VisionFindArgs
        schema = VisionFindArgs.model_json_schema()
        self.assertIn("description", schema.get("required", []))


# ---------------------------------------------------------------------------
# Intent router routes for vision phrases
# ---------------------------------------------------------------------------

class VisionIntentRoutingTests(unittest.TestCase):
    def _route(self, text: str):
        from backend.utils.intent_router import route_simple_intents
        routes = route_simple_intents(text)
        return routes[0] if routes else None

    def test_what_do_you_see_routes_to_vision_describe(self):
        route = self._route("what do you see")
        self.assertIsNotNone(route)
        self.assertIn("vision", route.canonical_action)

    def test_describe_what_you_see_routes_to_vision_describe(self):
        route = self._route("describe what you see")
        self.assertIsNotNone(route)
        self.assertIn("vision", route.canonical_action)

    def test_look_at_my_screen_routes_to_vision_describe(self):
        route = self._route("look at my screen")
        self.assertIsNotNone(route)
        self.assertIn("vision", route.canonical_action)

    def test_find_save_button_routes_to_vision_find(self):
        route = self._route("find the save button")
        self.assertIsNotNone(route)
        self.assertIn("find_element_with_vision", route.canonical_action)

    def test_locate_close_icon_routes_to_vision_find(self):
        route = self._route("locate the close icon")
        self.assertIsNotNone(route)
        self.assertIn("find_element_with_vision", route.canonical_action)

    def test_regular_describe_screen_still_routes_to_ocr(self):
        route = self._route("describe screen")
        self.assertIsNotNone(route)
        self.assertEqual(route.canonical_action, "screenshot describe_screen")


if __name__ == "__main__":
    unittest.main()
