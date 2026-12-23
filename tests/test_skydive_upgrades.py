"""
Unit tests for FRIDAY P0-P3 upgrades inspired by Freefall, Opensky, and open-skydive.
Uses stdlib unittest so it runs cleanly in the project venv without requiring pytest.
"""

import unittest
from PIL import Image, ImageDraw

from backend.utils.input_guard import InputGuard, InputGuardError
from backend.utils.screen_privacy import is_sensitive_window_title, mask_sensitive_regions
from backend.utils.screen_diff import ChangeGate, region_diff_score
from backend.utils.pii_redactor import summarize_typed_text
from backend.tools.som import assign_control_numbers, render_som_on_image
from backend.agent.verifier import expected_toggle_state, verify_control_state_change
from backend.agent.stream_guard import StreamDelta, StreamGuard
from backend.server.policy import SafetyPolicyEngine


class TestSkydiveUpgrades(unittest.TestCase):
    def test_input_guard_abort_and_resume(self):
        g = InputGuard(takeover_tolerance_px=20)
        g.begin_session()
        g.assert_can_act("click_mouse")
        g.abort("user hit ctrl+shift+esc")
        self.assertTrue(g.is_aborted())
        with self.assertRaises(InputGuardError) as ctx:
            g.assert_can_act("click_mouse")
        self.assertEqual(ctx.exception.code, "EMERGENCY_STOP")
        g.resume()
        g.assert_can_act("click_mouse")

    def test_input_guard_pointer_takeover_pauses(self):
        g = InputGuard(takeover_tolerance_px=15)
        g._takeover_enabled = True
        g.begin_session()
        g.record_cursor(100, 100)
        # Within tolerance -> OK
        self.assertFalse(g.check_pointer_takeover((110, 105)))
        # Outside tolerance -> pauses
        self.assertTrue(g.check_pointer_takeover((250, 100)))
        self.assertTrue(g.is_paused())
        with self.assertRaises(InputGuardError) as ctx:
            g.assert_can_act("click_mouse", check_takeover=False)
        self.assertEqual(ctx.exception.code, "PAUSED")

    def test_screen_privacy_masks_background_password_manager(self):
        self.assertTrue(is_sensitive_window_title("1Password - Vault"))
        self.assertFalse(is_sensitive_window_title("Notepad", "notepad.exe"))

        img = Image.new("RGB", (200, 200), (255, 255, 255))
        sensitive = [{"bbox": (20, 20, 80, 80), "title": "Bitwarden", "is_foreground": False}]
        masked, meta = mask_sensitive_regions(
            img,
            sensitive_rects=sensitive,
            password_field_rect=(120, 120, 160, 140),
            for_cloud=True,
        )
        self.assertFalse(meta["blocked"])
        self.assertEqual(meta["masked_count"], 2)
        self.assertEqual(masked.getpixel((50, 50)), (0, 0, 0))
        self.assertEqual(masked.getpixel((130, 130)), (0, 0, 0))
        self.assertEqual(masked.getpixel((10, 10)), (255, 255, 255))

    def test_screen_privacy_blocks_foreground_password_manager_for_cloud(self):
        img = Image.new("RGB", (100, 100), (255, 255, 255))
        sensitive = [{"bbox": (0, 0, 100, 100), "title": "KeePassXC", "is_foreground": True}]
        _, meta = mask_sensitive_regions(img, sensitive_rects=sensitive, for_cloud=True)
        self.assertTrue(meta["blocked"])
        _, local_meta = mask_sensitive_regions(img, sensitive_rects=sensitive, for_cloud=False)
        self.assertFalse(local_meta["blocked"])

    def test_summarize_typed_text_never_leaks_passwords(self):
        self.assertEqual(summarize_typed_text("supersecret123", is_password=True), "[typed 14 chars: password]")
        self.assertNotIn("sk-1234567890", summarize_typed_text("token sk-1234567890abcdef1234"))
        self.assertEqual(summarize_typed_text("hello world"), "hello world")

    def test_change_gate_and_region_diff(self):
        gate = ChangeGate(threshold=2.0, heartbeat_s=10.0)
        img_a = Image.new("RGB", (160, 100), (30, 30, 30))
        img_b = img_a.copy()
        kept1, _ = gate.check(img_a, now=0.0)
        kept2, score2 = gate.check(img_b, now=1.0)
        self.assertTrue(kept1)
        self.assertFalse(kept2)
        self.assertEqual(score2, 0.0)

        # Heartbeat forces keep
        kept3, _ = gate.check(img_b, now=12.0)
        self.assertTrue(kept3)

        # Region change detected
        img_c = img_a.copy()
        ImageDraw.Draw(img_c).rectangle([10, 10, 50, 50], fill=(255, 255, 255))
        self.assertGreater(region_diff_score(img_a, img_c, (0, 0, 60, 60)), 50.0)
        self.assertEqual(region_diff_score(img_a, img_c, (100, 50, 150, 90)), 0.0)

    def test_som_reading_order_and_render(self):
        raw = [
            {"name": "Bottom", "type": "ButtonControl", "bounding_box": [10, 100, 80, 130]},
            {"name": "TopRight", "type": "ButtonControl", "bounding_box": [120, 12, 180, 38]},
            {"name": "TopLeft", "type": "ButtonControl", "bounding_box": [10, 10, 70, 36]},
            # Duplicate of TopLeft inside 4px bucket
            {"name": "TopLeftDup", "type": "ButtonControl", "bounding_box": [11, 11, 71, 37]},
        ]
        tagged = assign_control_numbers(raw, max_tags=48)
        self.assertEqual([c["name"] for c in tagged], ["TopLeft", "TopRight", "Bottom"])
        self.assertEqual([c["tag"] for c in tagged], [1, 2, 3])

        img = Image.new("RGB", (220, 160), (20, 20, 20))
        annotated = render_som_on_image(img, tagged)
        self.assertEqual(annotated.size, img.size)
        self.assertNotEqual(annotated.tobytes(), img.tobytes())

    def test_verifier_expected_toggle_state(self):
        self.assertTrue(expected_toggle_state("CheckBoxControl", False))
        self.assertFalse(expected_toggle_state("CheckBoxControl", True))
        self.assertTrue(expected_toggle_state("TabItemControl", False))
        self.assertTrue(verify_control_state_change("CheckBoxControl", False, True)["verified"])
        self.assertFalse(verify_control_state_change("CheckBoxControl", False, False)["verified"])

    def test_policy_safe_navigation_keys(self):
        policy = SafetyPolicyEngine()
        self.assertTrue(policy.is_safe_navigation_key("tab"))
        self.assertTrue(policy.is_safe_navigation_key("Ctrl+Shift+Tab"))
        self.assertFalse(policy.is_safe_navigation_key("enter"))
        self.assertFalse(policy.is_safe_navigation_key("delete"))

    def test_stream_guard_dedup_reorder_and_divergence(self):
        sg = StreamGuard()
        # Out-of-order chunk waits for gap
        self.assertEqual(sg.feed(StreamDelta("world", offset=6, attempt=0)), "")
        self.assertEqual(sg.missing, 1)
        # Gap fills and emits both
        self.assertEqual(sg.feed(StreamDelta("hello ", offset=0, attempt=0)), "hello world")
        self.assertEqual(sg.missing, 0)
        self.assertEqual(sg.reordered, 1)
        # Duplicate chunk dropped
        self.assertEqual(sg.feed(StreamDelta("hello ", offset=0, attempt=0)), "")
        self.assertEqual(sg.repeats, 1)
        # Conflicting retry triggers divergence abort
        self.assertEqual(sg.feed(StreamDelta("other", offset=0, attempt=1)), "")
        self.assertEqual(sg.feed(StreamDelta("!", offset=5, attempt=1)), "")
        self.assertIsNotNone(sg.diverged)


if __name__ == "__main__":
    unittest.main()
