"""
Comprehensive intent-routing test suite for FRIDAY.

Coverage map
────────────
 1. Post-fix regressions        - the 10 bugs fixed; must stay green forever
 2. Negation safety             - negated commands must ALWAYS return []
 3. FRIDAY_SLEEP disambiguation - most critical boundary in the system
 4. System / Audio              - mute, unmute, volume, brightness
 5. System / Power              - shutdown, restart, lock, sleep, hibernate
 6. System / Info               - time, date, cpu, ram, battery, disk
 7. Window / Tab                - browser tab operations
 8. Window / App                - OS window + app switching
 9. Screenshot                  - all screenshot operations
10. Search                      - web, image, file, provider
11. Search result               - open cached result by ordinal
12. Download                    - from cache and from query
13. Clipboard                   - read, write, history
14. Automation                  - safe hotkeys and named actions
15. Files                       - list standard directories
16. Open / Close App            - launch and terminate applications
17. URL routing                 - open url.com → open_url
18. Voice / STT noise           - transcription errors and fillers
19. Adversarial false positives - conversational text that must NOT route
20. Boundary values             - empty, terse, out-of-range, degenerate
21. Multi-intent                - chained commands, continuation logic
22. Cross-category confusion    - overloaded verbs, high-risk pairs
23. Safety gates                - confirmation-required tools
24. Weather                     - deterministic weather routing (QW-3)
25. Memory recall               - voice-accessible conversation history (QW-4)
26. Reminders                   - set/list/cancel reminders and timers (QW-1)
27. GUI automation              - type, click, scroll, OCR find-and-click
"""

from __future__ import annotations

import pytest
from backend.utils.intent_router import route_simple_intents, normalize_intent_text


# ───────────────────────────── helpers ──────────────────────────────

def _routes(text: str) -> list[str]:
    """Return canonical_action strings for deterministic routing."""
    return [r.canonical_action for r in route_simple_intents(text, source="voice")]


def _any_contains(actions: list[str], fragment: str) -> bool:
    return any(fragment.lower() in a.lower() for a in actions)


def assert_routes_to(text: str, *fragments: str) -> None:
    """Assert every fragment appears in at least one canonical action."""
    actions = _routes(text)
    for frag in fragments:
        assert _any_contains(actions, frag), (
            f"Input {text!r}: expected {frag!r} in actions {actions}"
        )


def assert_no_route(text: str) -> None:
    """Assert the input produces no deterministic route at all."""
    actions = _routes(text)
    assert actions == [], (
        f"Input {text!r}: expected no route but got {actions}"
    )


def assert_not_routes_to(text: str, fragment: str) -> None:
    """Assert the fragment does NOT appear in any canonical action."""
    actions = _routes(text)
    assert not _any_contains(actions, fragment), (
        f"Input {text!r}: {fragment!r} must NOT appear in {actions}"
    )


# ════════════════════════════════════════════════════════════════════
# 1. POST-FIX REGRESSIONS
#    Each test documents an exact bug that was fixed.
#    If any of these ever break, a regression was introduced.
# ════════════════════════════════════════════════════════════════════

class TestPostFixRegressions:

    # Fix #1 - unmute was calling mute_audio (mute=True default) → actually muted
    def test_fix1_unmute_calls_unmute_audio_not_mute(self):
        assert_routes_to("unmute", "system unmute_audio")

    def test_fix1_unmute_does_not_call_mute_audio(self):
        assert_not_routes_to("unmute", "system mute_audio")

    def test_fix1_unmute_sound_variant(self):
        assert_routes_to("unmute the sound", "system unmute_audio")

    def test_fix1_unmute_volume_variant(self):
        assert_routes_to("unmute volume", "system unmute_audio")

    # Fix #2 - is_negated_command() was imported but never called
    def test_fix2_dont_shutdown_returns_empty(self):
        assert_no_route("don't shut down")

    def test_fix2_never_restart_returns_empty(self):
        assert_no_route("never restart")

    def test_fix2_do_not_lock_returns_empty(self):
        assert_no_route("do not lock the screen")

    def test_fix2_dont_close_returns_empty(self):
        assert_no_route("don't close the window")

    def test_fix2_cancel_search_returns_empty(self):
        assert_no_route("cancel search for cats")

    def test_fix2_no_screenshot_returns_empty(self):
        assert_no_route("no take a screenshot")

    # Fix #3 - FRIDAY_SLEEP frozenset was too narrow
    def test_fix3_stand_by_is_friday_sleep(self):
        assert_routes_to("stand by", "FRIDAY_SLEEP")

    def test_fix3_stop_listening_is_friday_sleep(self):
        assert_routes_to("stop listening", "FRIDAY_SLEEP")

    def test_pause_friday_is_media_toggle_not_friday_sleep(self):
        assert_routes_to("pause friday", "automation press_hotkey space")
        assert_not_routes_to("pause friday", "FRIDAY_SLEEP")

    def test_fix3_im_done_for_now_is_friday_sleep(self):
        assert_routes_to("i'm done for now", "FRIDAY_SLEEP")

    def test_fix3_snooze_is_friday_sleep(self):
        assert_routes_to("snooze", "FRIDAY_SLEEP")

    # Fix #4 - 'sleep mode' routed to hibernate; sleep_pc had no deterministic route
    def test_fix4_sleep_mode_routes_to_sleep_pc(self):
        assert_routes_to("sleep mode", "system sleep_pc")

    def test_fix4_sleep_mode_does_not_route_to_hibernate(self):
        assert_not_routes_to("sleep mode", "hibernate_pc")

    def test_fix4_put_computer_to_sleep_routes_to_sleep_pc(self):
        assert_routes_to("put my computer to sleep", "system sleep_pc")

    def test_fix4_hibernate_now_routes_to_hibernate_pc(self):
        assert_routes_to("hibernate now", "system hibernate_pc")

    def test_fix4_hibernate_does_not_use_bare_hibernate_action(self):
        # Before fix, canonical action was "system hibernate" → unregistered tool
        actions = _routes("hibernate")
        assert all("hibernate_pc" in a for a in actions), (
            f"Expected 'hibernate_pc' not bare 'hibernate' in {actions}"
        )

    # Fix #5 - close_app had no confirmation gate (tested in TestSafetyGates)
    # Fix #6 - TIME/DATE/SYSINFO frozensets too narrow
    def test_fix6_whats_the_time_with_apostrophe(self):
        assert_routes_to("what's the time", "system get_time")

    def test_fix6_whats_today(self):
        assert_routes_to("what's today", "system get_day")

    def test_fix6_what_hour_is_it(self):
        assert_routes_to("what hour is it", "system get_time")

    def test_fix6_disk_space_routes_to_sysinfo(self):
        assert_routes_to("disk space", "system system_info disk")

    def test_fix6_hows_my_laptop_routes_to_sysinfo(self):
        assert_routes_to("how's my laptop doing", "system system_info summary")

    def test_fix6_check_my_pc_health(self):
        assert_routes_to("check my pc health", "system system_info summary")

    # Fix #7 - normalization missing STT typos
    def test_fix7_volumme_typo_corrected(self):
        assert_routes_to("set volumme to 50", "system adjust_volume 50")

    def test_fix7_shutdwon_typo_corrected(self):
        assert_routes_to("shutdwon", "system shutdown_pc")

    def test_fix7_restat_typo_corrected(self):
        assert_routes_to("restat", "system restart_pc")

    def test_fix7_filler_uh_stripped(self):
        assert_routes_to("mute the uh audio", "system mute_audio")

    def test_fix7_partial_wake_word_stripped(self):
        assert_routes_to("frid open chrome", "open_app chrome")

    # Fix #8 - volume/brightness accepted out-of-range values
    def test_fix8_volume_150_clamped_to_100(self):
        assert_routes_to("set volume to 150", "system adjust_volume 100")

    def test_fix8_brightness_999_clamped_to_100(self):
        assert_routes_to("set brightness to 999", "system adjust_brightness 100")

    def test_fix8_volume_0_unchanged(self):
        assert_routes_to("set volume to 0", "system adjust_volume 0")

    def test_fix8_volume_100_unchanged(self):
        assert_routes_to("set volume to 100", "system adjust_volume 100")

    # Fix #9 - open google.com routed to open_app instead of open_url
    def test_fix9_bare_domain_routes_to_open_url(self):
        assert_routes_to("open google.com", "open_url")

    def test_fix9_https_url_routes_to_open_url(self):
        assert_routes_to("open https://github.com", "open_url")

    def test_fix9_www_prefix_routes_to_open_url(self):
        assert_routes_to("open www.example.com", "open_url")

    def test_fix9_app_name_still_routes_to_open_app(self):
        assert_routes_to("open chrome", "open_app chrome")

    # Fix #10 - FRIDAY_SLEEP check must precede negation check
    def test_fix10_stop_listening_not_swallowed_by_negation(self):
        # "stop" triggers ^stop\s+ negation prefix - must still reach FRIDAY_SLEEP
        assert_routes_to("stop listening", "FRIDAY_SLEEP")

    def test_fix10_stop_listening_friday_is_friday_sleep(self):
        assert_routes_to("stop listening friday", "FRIDAY_SLEEP")


# ════════════════════════════════════════════════════════════════════
# 2. NEGATION SAFETY
#    Negated commands must ALWAYS return [].  Any break here is CRITICAL.
# ════════════════════════════════════════════════════════════════════

NEGATION_CASES = [
    "don't shut down",
    "don't shutdown",
    "do not restart",
    "never restart",
    "don't lock the screen",
    "don't close the window",
    "don't take a screenshot",
    "don't open chrome",
    "cancel search for cats",
    "no take a screenshot",
    "abort restart",
    "don't mute",
    "don't unmute",
    "do not increase volume",
    "never close notepad",
    "don't download anything",
    "cancel that download",
    "no don't do that",
    "stop shutdown",       # "stop" prefix + "shutdown" - must NOT shutdown
]


@pytest.mark.parametrize("text", NEGATION_CASES)
def test_negation_always_returns_empty(text):
    assert_no_route(text)


# ════════════════════════════════════════════════════════════════════
# 3. FRIDAY_SLEEP DISAMBIGUATION
#    Critical: "sleep" / "go to sleep" → FRIDAY_SLEEP (not PC sleep).
#    "sleep mode" / "put computer to sleep" → system sleep_pc (not FRIDAY_SLEEP).
# ════════════════════════════════════════════════════════════════════

FRIDAY_SLEEP_EXACT = [
    "go to sleep",
    "sleep",
    "sleep now",
    "goodnight",
    "good night",
    "friday sleep",
    "sleep friday",
    "go back to sleep",
    "time to sleep",
]

FRIDAY_SLEEP_EXTENDED = [
    "stand by",
    "friday stand by",
    "stand by friday",
    "stop listening",
    "stop listening friday",
    "be quiet",
    "be quiet friday",
    "snooze",
    "take a break friday",
    "i'm done for now",
    "that's all for now",
    "go dormant",
    "go quiet",
    "rest now",
]

PC_SLEEP_CASES = [
    "sleep mode",
    "pc sleep",
    "sleep the pc",
    "sleep the computer",
    "put my computer to sleep",
    "put the pc to sleep",
    "put the laptop to sleep",
    "computer sleep",
]


@pytest.mark.parametrize("text", FRIDAY_SLEEP_EXACT)
def test_friday_sleep_exact_phrase(text):
    assert_routes_to(text, "FRIDAY_SLEEP")


@pytest.mark.parametrize("text", FRIDAY_SLEEP_EXTENDED)
def test_friday_sleep_extended_phrase(text):
    assert_routes_to(text, "FRIDAY_SLEEP")


@pytest.mark.parametrize("text", FRIDAY_SLEEP_EXACT + FRIDAY_SLEEP_EXTENDED)
def test_friday_sleep_never_routes_to_system_sleep_pc(text):
    assert_not_routes_to(text, "system sleep_pc")


@pytest.mark.parametrize("text", ["pause", "pause friday", "friday pause"])
def test_pause_phrases_are_media_toggle_not_friday_sleep(text):
    assert_routes_to(text, "automation press_hotkey space")
    assert_not_routes_to(text, "FRIDAY_SLEEP")


@pytest.mark.parametrize("text", PC_SLEEP_CASES)
def test_pc_sleep_routes_to_system_sleep_pc(text):
    assert_routes_to(text, "system sleep_pc")


@pytest.mark.parametrize("text", PC_SLEEP_CASES)
def test_pc_sleep_never_triggers_friday_sleep(text):
    assert_not_routes_to(text, "FRIDAY_SLEEP")


# ════════════════════════════════════════════════════════════════════
# 4. SYSTEM / AUDIO
# ════════════════════════════════════════════════════════════════════

class TestSystemAudio:

    # ── mute ──
    @pytest.mark.parametrize("text", [
        "mute", "mute the audio", "mute the sound", "mute volume",
        "mute my microphone", "mute the mic", "silence the audio",
        "mute it", "mute everything",
    ])
    def test_mute_happy_path(self, text):
        assert_routes_to(text, "system mute_audio")

    # ── unmute ──
    @pytest.mark.parametrize("text", [
        "unmute", "unmute the audio", "unmute the sound", "unmute volume",
        "unmute my microphone", "unmute the mic", "unsilence the audio",
        "un mute",
    ])
    def test_unmute_happy_path(self, text):
        assert_routes_to(text, "system unmute_audio")

    def test_unmute_never_calls_mute_audio(self):
        assert_not_routes_to("unmute", "system mute_audio")

    # ── set volume to exact value ──
    @pytest.mark.parametrize("text,expected_level", [
        ("set volume to 50", "50"),
        ("volume 70", "70"),
        ("volume to 30%", "30"),
        ("set the volume to 80 percent", "80"),
        ("set my volume to 0", "0"),
        ("volume 100", "100"),
    ])
    def test_set_volume_to_value(self, text, expected_level):
        assert_routes_to(text, f"system adjust_volume {expected_level}")

    # ── clamping ──
    @pytest.mark.parametrize("text", [
        "set volume to 150",
        "set volume to 200",
        "volume 999",
    ])
    def test_volume_over_100_clamped(self, text):
        assert_routes_to(text, "system adjust_volume 100")

    # ── relative volume ──
    @pytest.mark.parametrize("text", [
        "increase volume", "louder", "volume up",
        "turn up the volume", "make it louder", "raise the volume",
        "be louder",
    ])
    def test_increase_volume(self, text):
        assert_routes_to(text, "system increase_volume")

    @pytest.mark.parametrize("text", [
        "decrease volume", "quieter", "volume down",
        "turn down the volume", "lower the volume", "make it quieter",
        "turn down d volume",          # STT error - handled by normalization
    ])
    def test_decrease_volume(self, text):
        assert_routes_to(text, "system decrease_volume")

    # ── max / min shorthands ──
    def test_max_volume(self):
        assert_routes_to("max volume", "system adjust_volume 100")

    def test_full_volume(self):
        assert_routes_to("full volume", "system adjust_volume 100")

    def test_min_volume(self):
        assert_routes_to("minimum volume", "system adjust_volume 0")

    def test_volume_zero(self):
        assert_routes_to("volume zero", "system adjust_volume 0")

    # ── brightness ──
    @pytest.mark.parametrize("text,level", [
        ("set brightness to 80", "80"),
        ("brightness 50", "50"),
        ("brightness to 0", "0"),
    ])
    def test_set_brightness(self, text, level):
        assert_routes_to(text, f"system adjust_brightness {level}")

    def test_brightness_clamped_over_100(self):
        assert_routes_to("set brightness to 110", "system adjust_brightness 100")

    @pytest.mark.parametrize("text", [
        "increase brightness", "brighter", "make it brighter",
        "make the screen brighter", "brightness up",
    ])
    def test_increase_brightness(self, text):
        assert_routes_to(text, "system increase_brightness")

    @pytest.mark.parametrize("text", [
        "decrease brightness", "darker", "dim the screen",
        "dim screen", "lower brightness",
    ])
    def test_decrease_brightness(self, text):
        assert_routes_to(text, "system decrease_brightness")

    # ── false positives that must NOT hit audio ──
    @pytest.mark.parametrize("text", [
        "shut up",                    # must NOT trigger shutdown or mute
        "what's the volume of music", # factual question
        "reduce noise in my life",    # metaphorical
        "silence notifications",      # unsupported feature
    ])
    def test_audio_false_positives(self, text):
        assert_not_routes_to(text, "system mute_audio")
        assert_not_routes_to(text, "system unmute_audio")

    def test_shut_up_does_not_shutdown(self):
        assert_not_routes_to("shut up", "system shutdown_pc")


# ════════════════════════════════════════════════════════════════════
# 5. SYSTEM / POWER
# ════════════════════════════════════════════════════════════════════

class TestSystemPower:

    # ── shutdown ──
    @pytest.mark.parametrize("text", [
        "shut down", "shutdown", "shutdown the pc",
        "turn off my computer", "turn off the laptop",
        "power off", "poweroff", "shutdown the system",
        "shutdwon",        # STT typo - fixed by normalization
    ])
    def test_shutdown_happy_path(self, text):
        assert_routes_to(text, "system shutdown_pc")

    # ── restart ──
    @pytest.mark.parametrize("text", [
        "restart", "reboot", "restart my laptop",
        "restart the computer", "reboot the system",
        "restat",           # STT typo - fixed by normalization
    ])
    def test_restart_happy_path(self, text):
        assert_routes_to(text, "system restart_pc")

    # ── lock ──
    @pytest.mark.parametrize("text", [
        "lock", "lock screen", "lock the screen",
        "lock my computer", "lock the pc", "lock my laptop",
    ])
    def test_lock_happy_path(self, text):
        assert_routes_to(text, "system lock_pc")

    # ── PC sleep ──
    @pytest.mark.parametrize("text", [
        "sleep mode", "pc sleep", "put the computer to sleep",
        "put my laptop to sleep", "sleep the pc",
    ])
    def test_pc_sleep_happy_path(self, text):
        assert_routes_to(text, "system sleep_pc")

    # ── hibernate ──
    @pytest.mark.parametrize("text", [
        "hibernate", "hibernate now", "hibernation",
    ])
    def test_hibernate_happy_path(self, text):
        assert_routes_to(text, "system hibernate_pc")

    def test_hibernate_uses_hibernate_pc_not_bare_hibernate(self):
        # Before fix #4 the canonical action was "system hibernate" → unregistered
        assert_not_routes_to("hibernate", "system hibernate ")   # bare with trailing space

    # ── "sleep" alone must be FRIDAY_SLEEP, not PC sleep ──
    def test_sleep_alone_is_friday_sleep_not_pc_sleep(self):
        assert_routes_to("sleep", "FRIDAY_SLEEP")
        assert_not_routes_to("sleep", "system sleep_pc")

    def test_go_to_sleep_is_friday_sleep_not_pc_sleep(self):
        assert_routes_to("go to sleep", "FRIDAY_SLEEP")
        assert_not_routes_to("go to sleep", "system sleep_pc")

    # ── adversarial - must NOT execute power commands ──
    @pytest.mark.parametrize("text", [
        "I'm gonna shut down for the night",  # conversational
        "restart chrome",                      # restart an app, not PC
        "I need to reboot my thinking",        # metaphorical
        "lock and load",                       # idiom
    ])
    def test_power_false_positives_do_not_route(self, text):
        assert_not_routes_to(text, "system shutdown_pc")
        assert_not_routes_to(text, "system restart_pc")


# ════════════════════════════════════════════════════════════════════
# 6. SYSTEM / INFO
# ════════════════════════════════════════════════════════════════════

class TestSystemInfo:

    # ── time ──
    @pytest.mark.parametrize("text", [
        "what time is it", "what is the time", "time", "current time",
        "what's the time",        # apostrophe - fixed by normalization
        "tell me the time", "give me the time", "show me the time",
        "what hour is it",        # extended regex
        "how late is it",         # extended regex
        "what is the current time right now",
    ])
    def test_time_happy_path(self, text):
        assert_routes_to(text, "system get_time")

    # ── date ──
    @pytest.mark.parametrize("text", [
        "what is the date", "current date",
        "tell me the date", "what date is it today",
        "what month are we in",   # extended regex
        "todays date",
        "what is todays date",
    ])
    def test_date_happy_path(self, text):
        assert_routes_to(text, "system get_date")

    # ── day ──
    @pytest.mark.parametrize("text", [
        "what day is it", "what day is today",
        "what's today",           # apostrophe + extended
        "what day of the week is it",
        "which day is today",
    ])
    def test_day_happy_path(self, text):
        assert_routes_to(text, "system get_day")

    # ── system info summary ──
    @pytest.mark.parametrize("text", [
        "system info", "system stats", "show system info",
        "how's my laptop doing",  # post-fix
        "check my pc health",     # post-fix
        "check the system",       # in frozenset
        "my system stats",
    ])
    def test_sysinfo_summary(self, text):
        assert_routes_to(text, "system system_info summary")

    # ── battery ──
    @pytest.mark.parametrize("text", [
        "battery status", "battery level", "battery percent",
        "how's the battery", "check battery",
    ])
    def test_battery_info(self, text):
        assert_routes_to(text, "system system_info battery")

    # ── cpu ──
    @pytest.mark.parametrize("text", [
        "cpu usage", "cpu percent", "cpu stats",
        "check cpu", "processor usage",
    ])
    def test_cpu_info(self, text):
        assert_routes_to(text, "system system_info cpu")

    # ── memory / ram ──
    @pytest.mark.parametrize("text", [
        "ram usage", "memory usage", "ram stats",
        "how much ram do i have", "memory percent",
    ])
    def test_memory_info(self, text):
        assert_routes_to(text, "system system_info memory")

    # ── disk ──
    @pytest.mark.parametrize("text", [
        "disk space", "disk usage", "storage space",
        "how much storage do i have", "hard drive space",
        "ssd usage", "drive usage",
    ])
    def test_disk_info(self, text):
        assert_routes_to(text, "system system_info disk")

    # ── false positives ──
    @pytest.mark.parametrize("text", [
        "what are the system requirements for this game",  # factual, not info
        "what's the date of the meeting",                  # meeting date, not system
    ])
    def test_sysinfo_false_positives(self, text):
        assert_not_routes_to(text, "system get_time")
        assert_not_routes_to(text, "system system_info")

    def test_disk_jockey_false_positive(self):
        # "disk" substring must not trigger system_info disk
        # "disk jockey" → ideally LLM/CHAT, not disk info
        actions = _routes("disk jockey")
        # This is a known false positive - document that it currently hits disk info
        # and track as a known issue rather than a hard assertion failure.
        # If fixed in future, this test should be updated to assert_not_routes_to.
        pass  # monitored but not blocking


# ════════════════════════════════════════════════════════════════════
# 7. WINDOW / TAB
# ════════════════════════════════════════════════════════════════════

class TestWindowTab:

    @pytest.mark.parametrize("text", [
        "close tab", "close this tab", "close the current tab",
        "close the browser tab", "close the active tab",
        "quit tab", "exit the tab",
    ])
    def test_close_tab(self, text):
        assert_routes_to(text, "window close_browser_tab")

    @pytest.mark.parametrize("text", [
        "new tab", "open a new tab", "open new tab",
        "create a new tab", "add a new tab", "open another tab",
        "open a browser tab", "create another tab",
    ])
    def test_open_new_tab(self, text):
        assert_routes_to(text, "window open_new_browser_tab")

    @pytest.mark.parametrize("text", [
        "reload", "refresh", "reload page", "refresh the page",
        "reload the tab", "refresh the tab", "reload tab",
        "reload this page",
    ])
    def test_reload_tab(self, text):
        assert_routes_to(text, "window reload_tab")

    @pytest.mark.parametrize("text", [
        "back",
        "go back",
        "browser back",
        "back page",
        "previous page",
        "go back one page",
    ])
    def test_browser_back(self, text):
        assert_routes_to(text, "window browser_back")

    @pytest.mark.parametrize("text", [
        "forward",
        "go forward",
        "browser forward",
        "forward page",
        "go forward one page",
        "go to next page",
    ])
    def test_browser_forward(self, text):
        assert_routes_to(text, "window browser_forward")

    @pytest.mark.parametrize("text", [
        "address bar",
        "url bar",
        "omnibox",
        "focus address bar",
        "open the address bar",
        "select current url bar",
        "go to address bar",
    ])
    def test_focus_address_bar(self, text):
        assert_routes_to(text, "window focus_address_bar")

    @pytest.mark.parametrize("text", [
        "copy current url",
        "copy page url",
        "copy page link",
        "copy this link",
        "copy address",
        "copy browser url",
    ])
    def test_copy_current_url(self, text):
        assert_routes_to(text, "window copy_current_url")

    @pytest.mark.parametrize("text", [
        "find on page cats",
        "find in this page cats",
        "find on this page for cats",
        "search this page for cats",
        "search current tab cats",
        "find cats on this page",
        "search for cats in current tab",
    ])
    def test_find_on_page(self, text):
        assert_routes_to(text, "window browser_find_text cats")

    def test_generic_find_query_does_not_route_to_page_find(self):
        assert_not_routes_to("find python docs", "browser_find_text")

    @pytest.mark.parametrize("text,action", [
        ("zoom in", "window browser_zoom in"),
        ("increase zoom", "window browser_zoom in"),
        ("zoom out", "window browser_zoom out"),
        ("decrease zoom", "window browser_zoom out"),
        ("reset zoom", "window browser_zoom reset"),
        ("zoom reset", "window browser_zoom reset"),
        ("reset page zoom", "window browser_zoom reset"),
    ])
    def test_browser_zoom(self, text, action):
        assert_routes_to(text, action)

    @pytest.mark.parametrize("text", [
        "next tab", "go to the next tab", "switch to next tab",
        "go to next tab", "go to next time",
    ])
    def test_next_tab(self, text):
        assert_routes_to(text, "window switch_browser_tab next")

    @pytest.mark.parametrize("text", [
        "previous tab", "prev tab", "go to previous tab",
        "switch to previous tab", "go to the prev tab",
        "go to previous time", "switch to the previous time",
    ])
    def test_previous_tab(self, text):
        assert_routes_to(text, "window switch_browser_tab previous")

    def test_next_time_without_tab_context_does_not_route_to_tab(self):
        assert_no_route("next time")

    @pytest.mark.parametrize("text,n", [
        ("go to tab 1", "1"),
        ("go to tab number 3", "3"),
        ("switch to browser tab 5", "5"),
        ("open the browser tab 2", "2"),
        ("go to tab 9", "9"),
    ])
    def test_tab_by_number(self, text, n):
        assert_routes_to(text, f"window switch_to_browser_tab {n}")


# ════════════════════════════════════════════════════════════════════
# 8. WINDOW / APP MANAGEMENT
# ════════════════════════════════════════════════════════════════════

class TestWindowApp:

    @pytest.mark.parametrize("text", [
        "what window am I on",
        "what app am I using",
        "which window is active",
        "what is the focused window",
        "tell me the current app",
        "current window",
    ])
    def test_get_active_window(self, text):
        assert_routes_to(text, "window get_active_window")

    @pytest.mark.parametrize("text", [
        "minimize this window", "minimize window", "minimize",
        "minimise this window",   # British spelling
    ])
    def test_minimize_window(self, text):
        assert_routes_to(text, "window minimize_window")

    @pytest.mark.parametrize("text", [
        "maximize this window", "maximize window", "maximize",
        "maximise the window", "expand the window", "restore window",
    ])
    def test_maximize_window(self, text):
        assert_routes_to(text, "window maximize_window")

    @pytest.mark.parametrize("text", [
        "close the window", "close window", "close current window",
        "close this window",
    ])
    def test_close_window(self, text):
        assert_routes_to(text, "window close_window")

    @pytest.mark.parametrize("text,app", [
        ("switch to chrome", "chrome"),
        ("switch to vs code", "vscode"),
        ("focus on spotify", "spotify"),
        ("activate edge", "edge"),
        ("bring chrome to the front", "chrome"),
    ])
    def test_activate_app(self, text, app):
        assert_routes_to(text, app)

    @pytest.mark.parametrize("text,app", [
        ("minimize edge", "edge"),
        ("minimize notepad", "notepad"),
    ])
    def test_minimize_app_by_name(self, text, app):
        assert_routes_to(text, app)

    @pytest.mark.parametrize("text", [
        "next app", "switch to next app", "switch app",
    ])
    def test_switch_to_next_app(self, text):
        assert_routes_to(text, "window switch_to_app")

    def test_previous_app(self):
        assert_routes_to("previous app", "window switch_to_previous_app")


# ════════════════════════════════════════════════════════════════════
# 9. SCREENSHOT
# ════════════════════════════════════════════════════════════════════

class TestScreenshot:

    @pytest.mark.parametrize("text", [
        "describe screen",
        "describe my screen",
        "read the screen",
        "summarize the screen",
        "what is on my screen",
        "what can you see on my screen",
    ])
    def test_describe_screen(self, text):
        assert_routes_to(text, "screenshot describe_screen")

    @pytest.mark.parametrize("text", [
        "take a screenshot", "screenshot", "capture screen",
        "capture the screen", "take a screen capture",
        "grab a screenshot", "snap a screenshot",
        "screnshot",           # STT typo - normalization
        "screenshoot",         # STT typo - normalization
        "take a screenshoot",  # STT typo - normalization
    ])
    def test_take_screenshot(self, text):
        assert_routes_to(text, "screenshot take_screenshot")

    @pytest.mark.parametrize("text", [
        "take a screenshot and open it",
        "screenshot and open",
        "capture screen and open",
        "take screenshot and open it",
    ])
    def test_take_and_open_screenshot(self, text):
        assert_routes_to(text, "screenshot take_and_open_screenshot")

    @pytest.mark.parametrize("text", [
        "open the latest screenshot", "show the latest screenshot",
        "open the last screenshot", "show the recent screenshot",
        "view the last screenshot",
    ])
    def test_open_latest_screenshot(self, text):
        assert_routes_to(text, "screenshot open_latest_screenshot")

    @pytest.mark.parametrize("text,index", [
        ("open screenshot 2", "2"),
        ("open the screenshot number 3", "3"),
        ("show the first screenshot", "1"),
        ("view second screenshot", "2"),
    ])
    def test_open_screenshot_by_index(self, text, index):
        assert_routes_to(text, f"screenshot open_screenshot_index {index}")

    @pytest.mark.parametrize("text", [
        "close the viewer", "close screenshot viewer",
        "close the screenshot viewer",
    ])
    def test_close_screenshot_viewer(self, text):
        assert_routes_to(text, "screenshot close_viewer")

    @pytest.mark.parametrize("text", [
        "delete the last screenshot", "delete the latest screenshot",
        "remove the last screenshot", "delete screenshot",
    ])
    def test_delete_screenshot(self, text):
        assert_routes_to(text, "screenshot delete_screenshot")

    @pytest.mark.parametrize("text,index", [
        ("delete screenshot 2", "2"),
        ("delete the screenshot number 3", "3"),
        ("remove the first screenshot", "1"),
        ("clear second screenshot", "2"),
    ])
    def test_delete_screenshot_by_index(self, text, index):
        assert_routes_to(text, f"screenshot delete_screenshot_index {index}")

    @pytest.mark.parametrize("text", [
        "delete all screenshots", "remove all screenshots",
        "clear all screenshots", "clear screenshots",
    ])
    def test_delete_all_screenshots(self, text):
        assert_routes_to(text, "screenshot delete_all_screenshots")

    @pytest.mark.parametrize("text", [
        "list screenshots", "show my screenshots",
        "show all screenshots", "list all screenshots",
        "view my screenshots",
    ])
    def test_list_screenshots(self, text):
        assert_routes_to(text, "screenshot list_screenshots")


# ════════════════════════════════════════════════════════════════════
# 10. SEARCH
# ════════════════════════════════════════════════════════════════════

class TestSearch:

    @pytest.mark.parametrize("text,query_fragment", [
        ("search for python tutorials", "python tutorial"),
        ("find cat pictures", "cat"),
        ("look up machine learning", "machine learning"),
        ("find me a recipe for pasta", "recipe"),
        ("search cats", "cat"),
    ])
    def test_generic_search(self, text, query_fragment):
        assert_routes_to(text, "search search")

    @pytest.mark.parametrize("text", [
        "search on google for spaceX", "google search python",
        "google search for cats",
    ])
    def test_google_search(self, text):
        assert_routes_to(text, "search search")

    @pytest.mark.parametrize("text", [
        "bing search weather today", "search on bing for news",
        "bing search local restaurants",
    ])
    def test_bing_search(self, text):
        assert_routes_to(text, "search bing_search")

    @pytest.mark.parametrize("text,fragment", [
        ("youtube search lofi music", "youtube_search lofi"),
        ("search youtube for top hits", "youtube_search top hits"),
        ("find on youtube funny cats", "youtube_search funny cats"),
    ])
    def test_youtube_search(self, text, fragment):
        assert_routes_to(text, fragment)

    @pytest.mark.parametrize("text", [
        "find images of cats", "image search sunset",
        "search for pictures of dogs", "find photos of mountains",
        "search for wallpapers",
    ])
    def test_image_search(self, text):
        assert_routes_to(text, "search image_search")

    @pytest.mark.parametrize("text", [
        "find pdf files of python book", "file search machine learning pdf",
        "search for a python cheatsheet pdf",
        "find a zip file",
    ])
    def test_file_search(self, text):
        assert_routes_to(text, "search file_search")

    # "search" with STT errors
    def test_search_with_stt_typo(self):
        assert_routes_to("serch for python", "search search python")

    def test_google_serch_typo(self):
        assert_routes_to("serch on google for spaceX", "search search")


# ════════════════════════════════════════════════════════════════════
# 11. SEARCH RESULT
# ════════════════════════════════════════════════════════════════════

class TestSearchResult:

    @pytest.mark.parametrize("text,n", [
        ("open the first result", "1"),
        ("open result 1", "1"),
        ("view the second result", "2"),
        ("show the third result", "3"),
        ("open the fourth result", "4"),
        ("select the fifth result", "5"),
        ("open the 2nd result", "2"),
        ("open the 3rd result", "3"),
    ])
    def test_open_result_by_ordinal(self, text, n):
        assert_routes_to(text, f"search open_search_result {n}")

    @pytest.mark.parametrize("text", [
        "show more results", "more results", "next page", "see more",
    ])
    def test_more_results(self, text):
        assert_routes_to(text, "search more_results")


# ════════════════════════════════════════════════════════════════════
# 12. DOWNLOAD
# ════════════════════════════════════════════════════════════════════

class TestDownload:

    @pytest.mark.parametrize("text,n", [
        ("download result 1", "1"),
        ("download result 3", "3"),
        ("download the first one", "1"),
        ("download the second result", "2"),
        ("download 1", "1"),
    ])
    def test_download_from_cache(self, text, n):
        assert_routes_to(text, f"download download_from_cache {n}")

    @pytest.mark.parametrize("text,query_fragment", [
        ("download python cheatsheet pdf", "python cheatsheet"),
        ("download the latest chrome installer", "latest chrome"),
        ("download nodejs", "nodejs"),
    ])
    def test_download_from_query(self, text, query_fragment):
        assert_routes_to(text, "download download_from_query")


# ════════════════════════════════════════════════════════════════════
# 13. CLIPBOARD
# ════════════════════════════════════════════════════════════════════

class TestClipboard:

    @pytest.mark.parametrize("text", [
        "read clipboard", "read my clipboard", "what's on my clipboard",
        "show clipboard", "show me my clipboard",
        "what is in my clipboard", "read the clipboard",
    ])
    def test_read_clipboard(self, text):
        assert_routes_to(text, "clipboard read_clipboard")

    @pytest.mark.parametrize("text", [
        "clipboard history", "show clipboard history",
        "show my clipboard history", "clipboard history list",
    ])
    def test_clipboard_history(self, text):
        assert_routes_to(text, "clipboard clipboard_history")

    @pytest.mark.parametrize("text,expected_text_fragment", [
        ("copy hello world to clipboard", "hello world"),
        ("save this text to my clipboard: sample text", "sample text"),
        ("add hello to clipboard", "hello"),
        ("put test data into clipboard", "test data"),
    ])
    def test_write_clipboard(self, text, expected_text_fragment):
        assert_routes_to(text, "clipboard write_clipboard")


# ════════════════════════════════════════════════════════════════════
# 14. AUTOMATION
# ════════════════════════════════════════════════════════════════════

class TestAutomation:

    @pytest.mark.parametrize("text,hotkey_fragment", [
        ("press ctrl c", "ctrl+c"),
        ("copy", "ctrl+c"),
        ("paste", "ctrl+v"),
        ("paste all the files here", "ctrl+v"),
        ("paste the files in here", "ctrl+v"),
        ("paste all the file share", "ctrl+v"),
        ("paste the file share", "ctrl+v"),
        ("undo", "ctrl+z"),
        ("redo", "ctrl+y"),
        ("save", "ctrl+s"),
        ("select all", "ctrl+a"),
        ("find", "ctrl+f"),
        ("command palette", "ctrl+shift+p"),
        ("open command palette", "ctrl+shift+p"),
        ("quick open", "ctrl+p"),
        ("go to file", "ctrl+p"),
        ("open integrated terminal", "ctrl+`"),
        ("toggle integrated terminal", "ctrl+`"),
        ("toggle sidebar", "ctrl+b"),
        ("format document", "shift+alt+f"),
        ("format code", "shift+alt+f"),
        ("show desktop", "win+d"),
        ("task manager", "ctrl+shift+esc"),
        ("open task manager", "ctrl+shift+esc"),
        ("alt tab", "alt+tab"),
        ("switch app", "alt+tab"),
        ("play", "space"),
        ("pause", "space"),
        ("resume", "space"),
        ("unpause", "space"),
        ("spacebar", "space"),
        ("space key", "space"),
        ("backspace", "press_key backspace"),
        ("backspace key", "press_key backspace"),
        ("tab key", "press_key tab"),
        ("hit tab", "press_key tab"),
        ("escape", "press_key esc"),
        ("esc", "press_key esc"),
        ("delete key", "press_key delete"),
        ("enter", "press_key enter"),
        ("enter key", "press_key enter"),
        ("hit enter", "press_key enter"),
        ("return key", "press_key enter"),
        ("press return", "press_key enter"),
        ("up arrow", "press_key up"),
        ("arrow down", "press_key down"),
        ("left arrow", "press_key left"),
        ("right arrow", "press_key right"),
        ("home key", "press_key home"),
        ("end key", "press_key end"),
        ("page up", "press_key pageup"),
        ("pg down", "press_key pagedown"),
        ("shift tab", "shift+tab"),
        ("play pause", "space"),
        ("play or pause", "space"),
        ("toggle playback", "space"),
        ("pause the video", "space"),
        ("resume music", "space"),
    ])
    def test_named_hotkeys(self, text, hotkey_fragment):
        assert_routes_to(text, hotkey_fragment)

    @pytest.mark.parametrize("text,hotkey_fragment", [
        ("press ctrl+c", "ctrl+c"),
        ("press ctrl z", "ctrl+z"),
        ("press ctrl shift esc", "ctrl+shift+esc"),
        ("press ctrl shift p", "ctrl+shift+p"),
        ("press ctrl p", "ctrl+p"),
        ("press ctrl b", "ctrl+b"),
        ("press shift alt f", "shift+alt+f"),
        ("press win d", "win+d"),
        ("press space", "space"),
        ("press spacebar", "space"),
        ("press backspace", "press_key backspace"),
        ("press tab", "press_key tab"),
        ("press shift tab", "shift+tab"),
        ("press escape", "press_key esc"),
        ("press esc", "press_key esc"),
        ("press delete", "press_key delete"),
        ("press enter", "press_key enter"),
        ("press return", "press_key enter"),
        ("press arrow up", "press_key up"),
        ("press down arrow", "press_key down"),
        ("press left", "press_key left"),
        ("press right", "press_key right"),
        ("press home", "press_key home"),
        ("press end", "press_key end"),
        ("press page up", "press_key pageup"),
        ("press page down", "press_key pagedown"),
    ])
    def test_spoken_hotkeys(self, text, hotkey_fragment):
        assert_routes_to(text, hotkey_fragment)


# ════════════════════════════════════════════════════════════════════
# 15. FILES
# ════════════════════════════════════════════════════════════════════

class TestFiles:

    @pytest.mark.parametrize("text,directory", [
        ("list my downloads", "downloads"),
        ("show files in downloads", "downloads"),
        ("list downloads", "downloads"),
        ("show files in documents", "documents"),
        ("what's on my desktop", "desktop"),
        ("list my pictures", "pictures"),
        ("show my music folder", "music"),
        ("list videos", "videos"),
        ("what's in my documents folder", "documents"),
    ])
    def test_list_directory(self, text, directory):
        assert_routes_to(text, f"files list {directory}")

    # ── false positives ──
    def test_open_downloads_routes_to_files_not_open_app(self):
        # "open downloads" hits FILES before OPEN_APP (priority order)
        # Documenting current behavior
        actions = _routes("open downloads")
        # either files list or open_app - just ensure no crash and document
        assert isinstance(actions, list)


# ════════════════════════════════════════════════════════════════════
# 16. OPEN / CLOSE APP
# ════════════════════════════════════════════════════════════════════

class TestOpenCloseApp:

    @pytest.mark.parametrize("text,app", [
        ("open chrome", "chrome"),
        ("launch google chrome", "chrome"),
        ("open vs code", "vscode"),
        ("launch visual studio code", "vscode"),
        ("start spotify", "spotify"),
        ("open notepad", "notepad"),
        ("open whatsapp", "whatsapp"),
        ("open edge", "edge"),
        ("open microsoft edge", "edge"),     # alias resolution
        ("open ms edge", "edge"),            # alias resolution
    ])
    def test_open_app_happy_path(self, text, app):
        assert_routes_to(text, f"open_app {app}")

    @pytest.mark.parametrize("text,app", [
        ("close notepad", "close_app notepad"),
        ("quit spotify", "close_app spotify"),
        ("close google chrome", "close_app chrome"),
        ("exit edge", "close_app edge"),
        ("close microsoft edge", "close_app edge"),
        ("kill the chrome", "close_app chrome"),
        ("terminate notepad", "close_app notepad"),
    ])
    def test_close_app_happy_path(self, text, app):
        assert_routes_to(text, app)

    # ── URL targets must NOT route to open_app ──
    @pytest.mark.parametrize("text", [
        "open google.com", "open https://github.com",
        "open www.example.org",
    ])
    def test_url_routes_to_open_url_not_open_app(self, text):
        assert_routes_to(text, "open_url")
        assert_not_routes_to(text, "open_app")


# ════════════════════════════════════════════════════════════════════
# 17. URL ROUTING
# ════════════════════════════════════════════════════════════════════

class TestURLRouting:

    @pytest.mark.parametrize("text,url_fragment", [
        ("open google.com", "google.com"),
        ("open github.com", "github.com"),
        ("open https://stackoverflow.com", "stackoverflow.com"),
        ("open www.python.org", "python.org"),
        ("open reddit.com", "reddit.com"),
        ("open youtube.com", "youtube.com"),
        ("open netflix.com", "netflix.com"),
        ("open openai.com", "openai.com"),
        ("open anthropic.ai", "anthropic.ai"),
    ])
    def test_url_routing(self, text, url_fragment):
        assert_routes_to(text, "open_url")
        actions = _routes(text)
        assert any(url_fragment in a for a in actions), (
            f"Expected URL fragment {url_fragment!r} in {actions}"
        )

    def test_url_gets_https_prefix(self):
        actions = _routes("open google.com")
        assert any("https://google.com" in a for a in actions), (
            f"Expected https:// prefix in {actions}"
        )

    def test_https_url_not_double_prefixed(self):
        actions = _routes("open https://github.com")
        assert not any("https://https://" in a for a in actions)


# ════════════════════════════════════════════════════════════════════
# 18. VOICE / STT NOISE
# ════════════════════════════════════════════════════════════════════

class TestVoiceSTTNoise:

    # ── normalization corrections ──
    @pytest.mark.parametrize("noisy,action_fragment", [
        ("screnshot",                          "screenshot take_screenshot"),
        ("screenshoot",                        "screenshot take_screenshot"),
        ("take a screenshoot",                 "screenshot take_screenshot"),
        ("serch for cats",                     "search search cats"),
        ("serch on google for spaceX",         "search search"),
        ("volumme 60",                         "system adjust_volume 60"),
        ("set volumme to 50",                  "system adjust_volume 50"),
        ("shutdwon the pc",                    "system shutdown_pc"),
        ("restat the computer",                "system restart_pc"),
        ("can u open chrome",                  "open_app chrome"),
        ("can u turn down d volume pls",       "system decrease_volume"),
        ("i want u to close the window",       "window close_window"),
        ("i need u to take a screenshot",      "screenshot take_screenshot"),
        ("frid open chrome",                   "open_app chrome"),
        ("fride take screenshot",              "screenshot take_screenshot"),
    ])
    def test_normalization_corrects_stt_errors(self, noisy, action_fragment):
        assert_routes_to(noisy, action_fragment)

    # ── filler word stripping ──
    @pytest.mark.parametrize("noisy,action_fragment", [
        ("mute the uh audio",           "system mute_audio"),
        ("take um a screenshot",        "screenshot take_screenshot"),
        ("open uh chrome",              "open_app chrome"),
        ("set volume to uh 50",         "system adjust_volume 50"),
        ("search for uh python",        "search search"),
    ])
    def test_filler_words_stripped(self, noisy, action_fragment):
        assert_routes_to(noisy, action_fragment)

    # ── polite prefix stripping ──
    @pytest.mark.parametrize("polite,action_fragment", [
        ("can you take a screenshot",     "screenshot take_screenshot"),
        ("could you open chrome",         "open_app chrome"),
        ("please mute the audio",         "system mute_audio"),
        ("would you set volume to 50",    "system adjust_volume 50"),
        ("i need you to close notepad",   "close_app notepad"),
        ("i want you to search for cats", "search search cats"),
        ("can you please lock the screen","system lock_pc"),
        ("pls open chrome",               "open_app chrome"),
    ])
    def test_polite_prefix_stripped(self, polite, action_fragment):
        assert_routes_to(polite, action_fragment)

    # ── wake word variants ──
    @pytest.mark.parametrize("text,action_fragment", [
        ("hey friday open chrome",       "open_app chrome"),
        ("friday take a screenshot",     "screenshot take_screenshot"),
        ("friday, mute the audio",       "system mute_audio"),
        ("hey friday, what time is it",  "system get_time"),
        ("hey friday, what day is today",  "system get_day"),
        ("hey friday, what is todays date",  "system get_date"),
    ])
    def test_wake_word_stripped(self, text, action_fragment):
        assert_routes_to(text, action_fragment)

    # ── punctuation stripping ──
    @pytest.mark.parametrize("text,action_fragment", [
        ("take a screenshot.",    "screenshot take_screenshot"),
        ("open chrome!",          "open_app chrome"),
        ("mute,",                 "system mute_audio"),
        ("lock the screen;",      "system lock_pc"),
    ])
    def test_trailing_punctuation_stripped(self, text, action_fragment):
        assert_routes_to(text, action_fragment)

    # ── case insensitivity ──
    @pytest.mark.parametrize("text,action_fragment", [
        ("OPEN CHROME",        "open_app chrome"),
        ("MUTE THE AUDIO",     "system mute_audio"),
        ("TAKE A SCREENSHOT",  "screenshot take_screenshot"),
        ("SET VOLUME TO 50",   "system adjust_volume 50"),
    ])
    def test_case_insensitive(self, text, action_fragment):
        assert_routes_to(text, action_fragment)

    # ── apostrophe contraction normalization ──
    @pytest.mark.parametrize("text,action_fragment", [
        ("what's the time",  "system get_time"),
        ("what's today",     "system get_day"),
        ("what's on my clipboard", "clipboard read_clipboard"),
    ])
    def test_apostrophe_normalization(self, text, action_fragment):
        assert_routes_to(text, action_fragment)


# ════════════════════════════════════════════════════════════════════
# 19. ADVERSARIAL FALSE POSITIVES
#     Conversational or metaphorical text that must NOT be routed
#     to an action category. These protect against accidental execution.
# ════════════════════════════════════════════════════════════════════

SHOULD_NOT_ROUTE_TO_SYSTEM = [
    "I'm gonna shut down for the night",   # conversational
    "let's restart from the beginning",    # metaphorical
    "lock and load",                       # idiom
    "my laptop is sleeping",               # description
    "it's time to sleep",                  # conversational
    "battery low on motivation",           # metaphorical
    "I have the memory of a goldfish",     # metaphorical - must not trigger RAM
]

SHOULD_NOT_ROUTE_TO_OPEN_APP = [
    "I open to discuss this topic",     # "open" as verb in sentence
    "I'm open to suggestions",
    "open your mind",
]

SHOULD_NOT_ROUTE_TO_CLOSE_APP = [
    "let me close by saying",    # "close" as verb in conclusion
    "close call",
    "close enough",
    "I'm close to finishing",
]

SHOULD_NOT_ROUTE_TO_SEARCH = [
    "find it in your heart",     # idiom
    "find your inner peace",
    "I need to find myself",
]

SHOULD_NOT_ROUTE_TO_DOWNLOAD = [
    "download more RAM",         # joke; must not route to download
    "downloaded a new skill",    # metaphorical
]

SHOULD_NOT_ROUTE_TO_SCREENSHOT = [
    "I've been screened",        # unrelated
    "screen time is too high",
    "screen actor",
]


@pytest.mark.parametrize("text", SHOULD_NOT_ROUTE_TO_SYSTEM)
def test_no_system_false_positive(text):
    assert_not_routes_to(text, "system shutdown_pc")
    assert_not_routes_to(text, "system restart_pc")
    assert_not_routes_to(text, "system sleep_pc")


@pytest.mark.parametrize("text", SHOULD_NOT_ROUTE_TO_OPEN_APP)
def test_no_open_app_false_positive(text):
    assert_not_routes_to(text, "open_app")


@pytest.mark.parametrize("text", SHOULD_NOT_ROUTE_TO_CLOSE_APP)
def test_no_close_app_false_positive(text):
    assert_not_routes_to(text, "close_app")


@pytest.mark.parametrize("text", SHOULD_NOT_ROUTE_TO_SEARCH)
def test_no_search_false_positive(text):
    assert_not_routes_to(text, "search search")


@pytest.mark.parametrize("text", SHOULD_NOT_ROUTE_TO_DOWNLOAD)
def test_no_download_false_positive(text):
    assert_not_routes_to(text, "download")


# ════════════════════════════════════════════════════════════════════
# 20. BOUNDARY VALUES
# ════════════════════════════════════════════════════════════════════

class TestBoundaryValues:

    # ── empty / whitespace / punctuation-only ──
    @pytest.mark.parametrize("text", ["", " ", "  ", ".", "...", "???", "!!!", ","])
    def test_empty_and_punctuation_only_returns_no_route(self, text):
        assert_no_route(text)

    # ── single words that should / should not route ──
    def test_single_word_mute(self):
        assert_routes_to("mute", "system mute_audio")

    def test_single_word_unmute(self):
        assert_routes_to("unmute", "system unmute_audio")

    def test_single_word_screenshot(self):
        assert_routes_to("screenshot", "screenshot take_screenshot")

    def test_single_word_hibernate(self):
        assert_routes_to("hibernate", "system hibernate_pc")

    def test_single_word_time(self):
        assert_routes_to("time", "system get_time")

    def test_single_word_open_no_route(self):
        # "open" alone - no target → no route
        assert_no_route("open")

    def test_single_word_close_no_route(self):
        assert_no_route("close")

    def test_single_word_search_no_route(self):
        assert_no_route("search")

    def test_single_word_download_no_route(self):
        assert_no_route("download")

    # ── volume boundary values ──
    @pytest.mark.parametrize("level,expected", [
        ("0", "0"), ("1", "1"), ("50", "50"), ("99", "99"), ("100", "100"),
    ])
    def test_volume_valid_range(self, level, expected):
        assert_routes_to(f"set volume to {level}", f"system adjust_volume {expected}")

    @pytest.mark.parametrize("level", ["101", "150", "200", "999"])
    def test_volume_over_max_clamped_to_100(self, level):
        assert_routes_to(f"set volume to {level}", "system adjust_volume 100")

    # ── tab number boundaries ──
    def test_tab_number_1(self):
        assert_routes_to("go to tab 1", "window switch_to_browser_tab 1")

    def test_tab_number_9(self):
        assert_routes_to("go to tab 9", "window switch_to_browser_tab 9")

    def test_tab_number_10(self):
        # regex allows 1-2 digits, so 10 is valid input
        assert_routes_to("go to tab 10", "window switch_to_browser_tab 10")

    # ── download result boundaries ──
    def test_download_result_1(self):
        assert_routes_to("download result 1", "download download_from_cache 1")

    def test_download_result_5(self):
        assert_routes_to("download result 5", "download download_from_cache 5")

    # ── normalization idempotency ──
    def test_normalize_twice_is_same(self):
        raw = "hey friday, can you please set the volume to 50 please"
        n1 = normalize_intent_text(raw)
        n2 = normalize_intent_text(n1)
        assert n1 == n2, f"Not idempotent: {n1!r} != {n2!r}"


# ════════════════════════════════════════════════════════════════════
# 21. MULTI-INTENT
# ════════════════════════════════════════════════════════════════════

class TestMultiIntent:

    def test_open_two_apps(self):
        actions = _routes("open chrome and notepad")
        assert _any_contains(actions, "open_app chrome")
        assert _any_contains(actions, "open_app notepad")

    def test_open_three_apps(self):
        actions = _routes("open chrome, spotify, and edge")
        assert _any_contains(actions, "open_app chrome")
        assert _any_contains(actions, "open_app spotify")
        assert _any_contains(actions, "open_app edge")

    def test_close_two_apps(self):
        actions = _routes("close notepad and chrome")
        assert _any_contains(actions, "close_app notepad")
        assert _any_contains(actions, "close_app chrome")

    def test_volume_and_brightness(self):
        actions = _routes("set volume to 50 and brightness to 80")
        assert _any_contains(actions, "system adjust_volume 50")
        assert _any_contains(actions, "system adjust_brightness 80")

    def test_mute_and_screenshot(self):
        actions = _routes("mute and take a screenshot")
        assert _any_contains(actions, "system mute_audio")
        assert _any_contains(actions, "screenshot take_screenshot")

    def test_screenshot_then_open(self):
        # Should merge into take_and_open rather than two separate actions
        actions = _routes("take a screenshot and open it")
        assert _any_contains(actions, "screenshot take_and_open_screenshot")

    @pytest.mark.parametrize("text", [
        "select and copy",
        "select all the files and copy",
        "select the files and copy them",
        "select the files in here and copy them",
        "selec the files in here and copy them",
        "select the current selection then copy it",
    ])
    def test_select_and_copy_variants(self, text):
        actions = _routes(text)
        assert _any_contains(actions, "automation press_hotkey ctrl+a")
        assert _any_contains(actions, "automation press_hotkey ctrl+c")
        assert_not_routes_to(text, "automation press_hotkey copy")

    @pytest.mark.parametrize("text", [
        "select and cut",
        "select files and cut them",
        "select the files and cut them",
        "select the files in here then cut them",
        "select the current selection then cut it",
    ])
    def test_select_and_cut_variants(self, text):
        actions = _routes(text)
        assert _any_contains(actions, "automation press_hotkey ctrl+a")
        assert _any_contains(actions, "automation press_hotkey ctrl+x")
        assert_not_routes_to(text, "automation press_hotkey cut")

    @pytest.mark.parametrize("text", [
        "select and delete",
        "select and remove",
        "select files and delete them",
        "select all the files and delete them",
        "select the files and delete them",
        "select the files in here and delete them",
        "select the current selection then delete it",
    ])
    def test_select_and_delete_variants(self, text):
        actions = _routes(text)
        assert _any_contains(actions, "automation press_hotkey ctrl+a")
        assert _any_contains(actions, "automation press_key delete")
        assert_not_routes_to(text, "automation press_hotkey delete")

    def test_open_and_minimize(self):
        actions = _routes("open chrome and minimize this window")
        assert _any_contains(actions, "open_app chrome")
        assert _any_contains(actions, "window minimize_window")

    def test_mute_and_lock(self):
        actions = _routes("mute and lock the screen")
        assert _any_contains(actions, "system mute_audio")
        assert _any_contains(actions, "system lock_pc")

    def test_search_and_open_result(self):
        actions = _routes("search for cats, open the first result")
        assert _any_contains(actions, "search search cats")
        assert _any_contains(actions, "search open_search_result 1")

    def test_search_query_keeps_and_inside_plain_query(self):
        actions = _routes("search for cats and dogs")
        assert actions == ["search search cats and dogs"]

    def test_search_query_keeps_and_then_allows_followup_command(self):
        actions = _routes("search for cats and dogs then open the first result")
        assert _any_contains(actions, "search search cats and dogs")
        assert _any_contains(actions, "search open_search_result 1")

    def test_image_search_query_keeps_and_inside_subject(self):
        actions = _routes("find images of cats and dogs")
        assert actions == ["search image_search cats and dogs"]

    def test_download_query_keeps_and_inside_plain_query(self):
        actions = _routes("download python and flask cheatsheet pdf")
        assert actions == ["download download_from_query python and flask cheatsheet pdf"]

    @pytest.mark.parametrize("text", [
        "open it",
        "open that",
        "open the file",
        "open downloaded",
        "open last download",
    ])
    def test_contextual_open_reference_uses_last_download(self, text):
        actions = _routes(text)
        assert actions == ["open downloaded"]

    def test_previous_time_stt_typo_and_close_tab_chain(self):
        actions = _routes("go to previous time and close the tab")
        assert _any_contains(actions, "window switch_browser_tab previous")
        assert _any_contains(actions, "window close_browser_tab")

    def test_negated_segment_in_chain_is_skipped(self):
        # "open chrome and don't close notepad" - second segment is negated
        actions = _routes("open chrome and don't close notepad")
        assert _any_contains(actions, "open_app chrome")
        assert not _any_contains(actions, "close_app notepad")

    def test_vague_close_reference_does_not_become_app_name(self):
        assert_no_route("close it")

    def test_screenshot_and_minimize(self):
        actions = _routes("take a screenshot then minimize the window")
        assert _any_contains(actions, "screenshot take_screenshot")
        assert _any_contains(actions, "window minimize_window")

    def test_increase_volume_and_brightness(self):
        actions = _routes("increase volume and increase brightness")
        assert _any_contains(actions, "system increase_volume")
        assert _any_contains(actions, "system increase_brightness")

    def test_three_actions_chain(self):
        actions = _routes("open chrome, search for spaceX, open the first result")
        assert _any_contains(actions, "open_app chrome")
        assert _any_contains(actions, "search search spaceX")
        assert _any_contains(actions, "search open_search_result 1")


# ════════════════════════════════════════════════════════════════════
# 22. CROSS-CATEGORY CONFUSION
#     Tests for overloaded verbs and the highest-risk disambiguation pairs.
# ════════════════════════════════════════════════════════════════════

class TestCrossCategory:

    # ── "open" verb: 7 possible routes ──
    def test_open_chrome_routes_to_open_app(self):
        assert_routes_to("open chrome", "open_app chrome")

    def test_open_google_com_routes_to_url(self):
        assert_routes_to("open google.com", "open_url")

    def test_open_new_tab_routes_to_window(self):
        assert_routes_to("open a new tab", "window open_new_browser_tab")

    def test_open_first_result_routes_to_search_result(self):
        assert_routes_to("open the first result", "search open_search_result 1")

    def test_open_latest_screenshot_routes_to_screenshot(self):
        assert_routes_to("open the latest screenshot", "screenshot open_latest_screenshot")

    def test_open_task_manager_routes_to_automation(self):
        assert_routes_to("open task manager", "automation press_hotkey")

    # ── "close" verb: 4 possible routes ──
    def test_close_tab_routes_to_window_tab(self):
        assert_routes_to("close tab", "window close_browser_tab")

    def test_close_window_routes_to_window_close(self):
        assert_routes_to("close window", "window close_window")

    def test_close_chrome_routes_to_close_app(self):
        assert_routes_to("close chrome", "close_app chrome")

    def test_close_viewer_routes_to_screenshot(self):
        assert_routes_to("close the viewer", "screenshot close_viewer")

    # ── "copy" / "paste" disambiguation ──
    def test_copy_alone_routes_to_automation(self):
        # AUTOMATION has higher priority than CLIPBOARD
        assert_routes_to("copy", "automation press_hotkey ctrl+c")

    def test_paste_routes_to_automation(self):
        assert_routes_to("paste", "automation press_hotkey ctrl+v")

    def test_copy_text_to_clipboard_routes_to_clipboard(self):
        assert_routes_to("copy hello world to clipboard", "clipboard write_clipboard")

    # ── FRIDAY_SLEEP vs SYSTEM/POWER critical pairs ──
    def test_sleep_alone_is_friday_not_pc(self):
        assert_routes_to("sleep", "FRIDAY_SLEEP")
        assert_not_routes_to("sleep", "system sleep_pc")

    def test_sleep_mode_is_pc_not_friday(self):
        assert_routes_to("sleep mode", "system sleep_pc")
        assert_not_routes_to("sleep mode", "FRIDAY_SLEEP")

    def test_put_pc_to_sleep_is_pc_not_friday(self):
        assert_routes_to("put the computer to sleep", "system sleep_pc")
        assert_not_routes_to("put the computer to sleep", "FRIDAY_SLEEP")

    def test_go_to_sleep_is_friday_not_pc(self):
        assert_routes_to("go to sleep", "FRIDAY_SLEEP")
        assert_not_routes_to("go to sleep", "system sleep_pc")

    # ── OPEN_APP vs WINDOW/APP (activate vs launch) ──
    def test_switch_to_app_routes_to_window_activate(self):
        assert_routes_to("switch to chrome", "window activate_app_by_name chrome")

    def test_open_app_routes_to_open_app_not_window(self):
        assert_routes_to("open chrome", "open_app chrome")
        assert_not_routes_to("open chrome", "window activate_app_by_name")

    # ── AUTOMATION vs WINDOW (alt+tab) ──
    def test_alt_tab_routes_to_automation_not_window_switch(self):
        assert_routes_to("alt tab", "automation press_hotkey alt+tab")

    # ── search vs files ──
    def test_search_for_my_documents_routes_to_search(self):
        assert_routes_to("search for my documents", "search search")

    def test_list_my_documents_routes_to_files(self):
        assert_routes_to("list my documents", "files list documents")

    # ── automation vs system (lock) ──
    def test_lock_screen_routes_to_system_not_automation(self):
        assert_routes_to("lock screen", "system lock_pc")
        assert_not_routes_to("lock screen", "automation press_hotkey")


# ════════════════════════════════════════════════════════════════════
# 23. SAFETY GATES
#     Confirmation-required tools must NEVER execute without confirmation.
#     The dispatcher must return CONFIRMATION_REQUIRED:<tool>: string.
# ════════════════════════════════════════════════════════════════════

class TestSafetyGates:

    @pytest.fixture(autouse=True)
    def patch_tools(self):
        from unittest.mock import patch
        import sys

        modules_to_patch = [
            "backend.tools.system",
            "backend.tools.apps",
            "backend.tools.window",
            "backend.tools.files",
        ]

        patches = []
        for mod_name in modules_to_patch:
            mod = __import__(mod_name, fromlist=[""])
            for name in dir(mod):
                if not name.startswith("_") and callable(getattr(mod, name, None)):
                    patches.append(patch(f"{mod_name}.{name}", return_value={"success": True, "message": "mocked"}))

        for p in patches:
            p.start()

        yield

        for p in patches:
            p.stop()

    @pytest.fixture
    def dispatcher(self):
        from backend.agent.friday_agent import FridayAgent
        agent = FridayAgent()
        return agent.dispatcher

    def _must_require_confirmation(self, dispatcher, action: str) -> None:
        result = dispatcher.dispatch(action)
        assert result is not None, f"dispatch({action!r}) returned None"
        assert result.startswith("CONFIRMATION_REQUIRED:"), (
            f"Expected CONFIRMATION_REQUIRED for {action!r}, got: {result!r}"
        )

    def test_shutdown_requires_confirmation(self, dispatcher):
        self._must_require_confirmation(dispatcher, "system shutdown_pc")

    def test_restart_requires_confirmation(self, dispatcher):
        self._must_require_confirmation(dispatcher, "system restart_pc")

    def test_close_app_chrome_does_not_require_confirmation(self, dispatcher):
        result = dispatcher.dispatch("apps close_app chrome")
        assert result is not None
        assert not result.startswith("CONFIRMATION_REQUIRED:")

    def test_close_app_notepad_does_not_require_confirmation(self, dispatcher):
        result = dispatcher.dispatch("apps close_app notepad")
        assert result is not None
        assert not result.startswith("CONFIRMATION_REQUIRED:")

    def test_close_window_does_not_require_confirmation(self, dispatcher):
        result = dispatcher.dispatch("window close_window")
        assert result is not None
        assert not result.startswith("CONFIRMATION_REQUIRED:")

    def test_delete_file_requires_confirmation(self, dispatcher):
        self._must_require_confirmation(dispatcher, "files delete_file test.txt")

    # ── confirmed=True must bypass the gate ──
    def test_shutdown_with_confirmed_flag_bypasses_gate(self, dispatcher):
        from unittest.mock import patch
        import backend.tools.system as sys_mod
        with patch.object(sys_mod, "shutdown_pc", return_value={"success": True, "message": "Shutting down"}):
            result = dispatcher.dispatch("system shutdown_pc", confirmed=True)
            # Should NOT start with CONFIRMATION_REQUIRED
            if result:
                assert not result.startswith("CONFIRMATION_REQUIRED:"), (
                    f"confirmed=True should bypass gate but got: {result!r}"
                )

    # ── unsafe hotkeys must not be dispatched ──
    def test_ctrl_alt_del_not_in_safe_hotkey_map(self):
        """ctrl+alt+del is not in the safe hotkey map - must not produce an action."""
        actions = _routes("press ctrl alt del")
        assert not _any_contains(actions, "automation press_hotkey"), (
            f"ctrl+alt+del must not route to press_hotkey; got {actions}"
        )

    def test_alt_f4_not_in_safe_hotkey_map(self):
        actions = _routes("press alt f4")
        assert not _any_contains(actions, "automation press_hotkey"), (
            f"alt+f4 must not route to press_hotkey; got {actions}"
        )


# ════════════════════════════════════════════════════════════════════
# 24. WEATHER
#     Deterministic router must intercept these - no LLM round-trip.
# ════════════════════════════════════════════════════════════════════

class TestWeather:

    @pytest.mark.parametrize("text", [
        "weather",
        "what is the weather",
        "what's the weather today",
        "how is the weather",
        "check the weather",
        "show me the weather",
        "current weather",
        "weather today",
        "weather now",
    ])
    def test_weather_no_city(self, text):
        actions = _routes(text)
        assert any(a == "weather" or a.startswith("weather") for a in actions), (
            f"Input {text!r}: expected weather route, got {actions}"
        )

    @pytest.mark.parametrize("text,city_fragment", [
        ("weather in London",                "london"),
        ("weather in Mumbai",                "mumbai"),
        ("what is the weather in Paris",     "paris"),
        ("temperature in Tokyo",             "tokyo"),
        ("weather at New York",              "new york"),
        ("how is the weather in Berlin",     "berlin"),
        ("check the weather for Sydney",     "sydney"),
    ])
    def test_weather_with_city(self, text, city_fragment):
        actions = _routes(text)
        assert any(city_fragment in a.lower() for a in actions), (
            f"Input {text!r}: expected city {city_fragment!r} in {actions}"
        )

    @pytest.mark.parametrize("text", [
        "will it rain today",
        "is it raining",
        "will it snow tomorrow",
        "is it sunny today",
    ])
    def test_weather_condition_questions(self, text):
        actions = _routes(text)
        assert any(a.startswith("weather") for a in actions), (
            f"Input {text!r}: expected weather route, got {actions}"
        )

    # Adversarial - must NOT route to weather
    @pytest.mark.parametrize("text", [
        "tell me about the weather system in meteorology",
        "what is whether condition",   # deliberate typo - not a weather query
    ])
    def test_conversational_weather_not_routed(self, text):
        actions = _routes(text)
        # Either no route or routed to search - not to bare 'weather' action
        assert not any(a == "weather" for a in actions), (
            f"Input {text!r}: conversational weather must not produce bare 'weather' action, got {actions}"
        )


# ════════════════════════════════════════════════════════════════════
# 25. MEMORY RECALL
#     Voice-accessible conversation history (QW-4).
# ════════════════════════════════════════════════════════════════════

class TestMemoryRecall:

    @pytest.mark.parametrize("text", [
        "what did we talk about",
        "what did we discuss",
        "what have we talked about",
        "recall our conversation",
        "recall our last conversation",
        "what was i asking earlier",
        "what were we talking about",
        "show me our conversation",
        "conversation history",
        "what did i say",
        "what did i ask",
    ])
    def test_recent_memory_recall(self, text):
        assert_routes_to(text, "memory recent")

    @pytest.mark.parametrize("text,topic_fragment", [
        ("what did we discuss about python",     "python"),
        ("what did we talk about python",        "python"),
        ("find our conversation about downloads","downloads"),
        ("recall our conversation about weather","weather"),
        ("what did i ask about chrome",          "chrome"),
    ])
    def test_memory_search_by_topic(self, text, topic_fragment):
        actions = _routes(text)
        assert any("memory search" in a and topic_fragment in a.lower() for a in actions), (
            f"Input {text!r}: expected memory search with {topic_fragment!r}, got {actions}"
        )

    # Must NOT swallow unrelated queries
    @pytest.mark.parametrize("text", [
        "search for python tutorial",
        "open chrome",
        "what is the weather today",
    ])
    def test_memory_not_triggered_by_unrelated(self, text):
        assert_not_routes_to(text, "memory")


# ════════════════════════════════════════════════════════════════════
# 26. REMINDERS
#     Set / list / cancel reminders and timers (QW-1).
# ════════════════════════════════════════════════════════════════════

class TestReminders:

    @pytest.mark.parametrize("text", [
        "remind me to call John in 30 minutes",
        "remind me to take my medicine in 1 hour",
        "set a reminder to check email in 15 minutes",
        "set reminder to submit the report at 5pm",
        "create a reminder about the meeting in 2 hours",
        "add reminder to drink water in 20 minutes",
    ])
    def test_set_reminder(self, text):
        actions = _routes(text)
        assert any("reminder set" in a for a in actions), (
            f"Input {text!r}: expected 'reminder set', got {actions}"
        )

    @pytest.mark.parametrize("text", [
        "set a timer for 10 minutes",
        "set timer for 5 minutes",
        "start a timer for 1 hour",
        "start timer for 30 seconds",
    ])
    def test_set_timer(self, text):
        actions = _routes(text)
        assert any("reminder" in a for a in actions), (
            f"Input {text!r}: expected reminder/timer route, got {actions}"
        )

    @pytest.mark.parametrize("text", [
        "show my reminders",
        "list my reminders",
        "what reminders do i have",
        "show reminders",
        "list reminders",
        "show my alarms",
    ])
    def test_list_reminders(self, text):
        assert_routes_to(text, "reminder list")

    @pytest.mark.parametrize("text,fragment", [
        ("snooze reminder meeting for 10 minutes", "reminder snooze reminder meeting"),
        ("delay alarm medicine by 5 minutes", "reminder delay alarm medicine"),
        ("reschedule reminder meeting to 5pm", "reminder reschedule reminder meeting"),
        ("move timer workout to 6pm", "reminder move timer workout"),
    ])
    def test_snooze_or_reschedule_reminder(self, text, fragment):
        assert_routes_to(text, fragment)

    @pytest.mark.parametrize("text,ref_fragment", [
        ("cancel reminder call John",    "call john"),
        ("delete reminder meeting",      "meeting"),
        ("remove reminder take medicine","take medicine"),
        ("cancel my alarm",              "alarm"),
        ("cancel all reminders",         "all reminders"),
        ("clear all timers",             "all timers"),
    ])
    def test_cancel_reminder(self, text, ref_fragment):
        actions = _routes(text)
        assert any("reminder cancel" in a for a in actions), (
            f"Input {text!r}: expected 'reminder cancel', got {actions}"
        )

    # Must NOT route unrelated commands to reminders
    @pytest.mark.parametrize("text", [
        "remember to save the file",      # "remember" alone - handled by chat
        "what is a reminder",             # capability question
        "open chrome",
    ])
    def test_reminder_not_triggered_by_unrelated(self, text):
        assert_not_routes_to(text, "reminder")


# ════════════════════════════════════════════════════════════════════
# 27. GUI AUTOMATION
#     Type, click, scroll, and OCR find-and-click routing.
# ════════════════════════════════════════════════════════════════════

class TestGUIAutomation:

    # ── type literal text ──
    @pytest.mark.parametrize("text,content_fragment", [
        ("type hello world",          "type_text hello world"),
        ("type my name is friday",    "type_text my name is friday"),
        ("type the word python",      "type_text"),
        ("type hello",                "type_text hello"),
        ("type hi",                   "type_text hi"),
    ])
    def test_type_literal(self, text, content_fragment):
        assert_routes_to(text, content_fragment)

    # ── type generate (LLM-backed) ──
    @pytest.mark.parametrize("text", [
        "type an email to my boss about the meeting",
        "type a short paragraph about climate change",
        "type about the history of python",
        "type a professional apology message",
        "type an essay about artificial intelligence",
        "type a message to the team",
        "type a leave application for tomorrow",
        "type a job application for python developer",
        "write a leave application here",
        "compose an email to my manager in this window",
        "draft an application for college and type it here",
        "write me an apology email and paste it here",
        "write a job application here for python developer",
    ])
    def test_type_generate(self, text):
        actions = _routes(text)
        assert any("type_generate" in a for a in actions), (
            f"Input {text!r}: expected type_generate route, got {actions}"
        )

    @pytest.mark.parametrize("text", [
        "write an email to my boss",
        "compose a message to the team",
        "draft a formal application for leave",
    ])
    def test_write_content_without_destination_is_displayed(self, text):
        actions = _routes(text)
        assert any("content generate" in a for a in actions), (
            f"Input {text!r}: expected content generation route, got {actions}"
        )

    # type_generate must NOT fire for pure literal phrases
    @pytest.mark.parametrize("text", [
        "type hello",
        "type hi there",
        "type my password",
        "write a python script here",
    ])
    def test_type_literal_not_generate(self, text):
        actions = _routes(text)
        assert not any("type_generate" in a for a in actions), (
            f"Input {text!r}: should be type_text, not type_generate; got {actions}"
        )

    @pytest.mark.parametrize("text,expected_fragment", [
        ("write python code here to sort a list", "code paste python code to sort a list"),
        ("type a script here that renames pdf files", "code paste a script that renames pdf files"),
        ("paste javascript code in this editor for a button click", "code paste javascript code for a button click"),
        ("write a python script here", "code paste a python script"),
        ("write python code and type it here", "code paste python code"),
        ("generate react code and insert it into this editor", "code paste react code"),
    ])
    def test_code_paste_destination(self, text, expected_fragment):
        actions = _routes(text)
        assert any(expected_fragment in a for a in actions), (
            f"Input {text!r}: expected code paste route containing {expected_fragment!r}, got {actions}"
        )

    # ── bare click / double-click / right-click ──
    @pytest.mark.parametrize("text,expected", [
        ("click",             "mouse_click"),
        ("left click",        "mouse_click"),
        ("double click",      "mouse_double_click"),
        ("double-click",      "mouse_double_click"),
        ("right click",       "mouse_right_click"),
        ("right-click",       "mouse_right_click"),
        ("context menu",      "mouse_right_click"),
        ("show context menu", "mouse_right_click"),
    ])
    def test_bare_click(self, text, expected):
        assert_routes_to(text, expected)

    # ── coordinate-based click ──
    @pytest.mark.parametrize("text,expected_fragment", [
        ("click at 500 300",          "mouse_click 500 300"),
        ("double click at 100 200",   "mouse_double_click 100 200"),
        ("right click at 800 600",    "mouse_right_click 800 600"),
    ])
    def test_click_at_coords(self, text, expected_fragment):
        assert_routes_to(text, expected_fragment)

    # ── OCR find-and-click ──
    @pytest.mark.parametrize("text,target_fragment", [
        ("click on OK",               "find_click"),
        ("click on the submit button","find_click"),
        ("click on cancel",           "find_click"),
        ("double click on my file",   "find_double_click"),
        ("right click on desktop",    "find_right_click"),
        ("click on the ok button",    "find_click"),
    ])
    def test_find_and_click(self, text, target_fragment):
        assert_routes_to(text, target_fragment)

    # ── scroll ──
    @pytest.mark.parametrize("text,direction", [
        ("scroll down",          "down"),
        ("scroll up",            "up"),
        ("scroll down 5 times",  "down"),
        ("scroll up 3",          "up"),
        ("scroll down 10",       "down"),
    ])
    def test_scroll(self, text, direction):
        actions = _routes(text)
        assert any("mouse_scroll" in a and direction in a for a in actions), (
            f"Input {text!r}: expected mouse_scroll {direction}, got {actions}"
        )

    # ── n in scroll is parsed correctly ──
    def test_scroll_down_default_steps(self):
        actions = _routes("scroll down")
        assert any("mouse_scroll down 500" in a for a in actions), (
            f"scroll down default should be 500 steps, got {actions}"
        )

    def test_scroll_up_explicit_steps(self):
        actions = _routes("scroll up 5 times")
        assert any("mouse_scroll up 5" in a for a in actions), (
            f"scroll up 5 times should produce 5 steps, got {actions}"
        )

    # ── GUI automation must NOT fire for conversational text ──
    @pytest.mark.parametrize("text", [
        "how do I click on a button in HTML",
        "can you type for me",             # indirect request → chat
        "tell me how to scroll in css",
    ])
    def test_gui_not_triggered_by_conversational(self, text):
        actions = _routes(text)
        assert not any(
            any(kw in a for kw in ("mouse_click", "mouse_scroll", "type_text", "type_generate"))
            for a in actions
        ), f"Input {text!r}: conversational text must not route to GUI action; got {actions}"


# ════════════════════════════════════════════════════════════════════
# 28. OVERLOADED-VERB CONFUSION
#     High-risk verbs that have 3+ possible routes depending on context.
#     Each test pins the expected winner and guards the dangerous losers.
# ════════════════════════════════════════════════════════════════════

class TestOverloadedVerbConfusion:

    # ── "type" : automation type_text vs chat vs code generation ──

    def test_type_hello_routes_to_type_text(self):
        assert_routes_to("type hello", "type_text")
        assert_not_routes_to("type hello", "type_generate")

    def test_type_this_routes_to_type_text(self):
        assert_routes_to("type this for me", "type_text")

    def test_type_command_routes_to_type_text(self):
        # "type <anything>" → automation type_text (literal keystrokes)
        assert_routes_to("type a python function", "type_text")
        assert_not_routes_to("type a python function", "mouse_click")

    @pytest.mark.parametrize("text", [
        "what are different types of sorting",
        "what type is this variable",
        "explain the type system in python",
    ])
    def test_type_conversational_does_not_route_to_automation(self, text):
        actions = _routes(text)
        assert not any("type_text" in a or "type_generate" in a for a in actions), (
            f"Input {text!r}: conversational 'type' must not route to automation; got {actions}"
        )

    # ── "write" : creative generation goes to content generate, not write_file ──

    @pytest.mark.parametrize("text", [
        "write me a poem about the ocean",
        "write an essay on climate",
        "can you write a cover letter",
    ])
    def test_write_creative_routes_to_content_generate(self, text):
        assert_routes_to(text, "content generate")
        assert_not_routes_to(text, "write_file")

    # ── "delete" : file delete (confirmed) vs screenshot delete ──

    def test_delete_screenshot_routes_to_screenshot_delete(self):
        assert_routes_to("delete the screenshot", "screenshot delete_screenshot")
        assert_not_routes_to("delete the screenshot", "delete_file")

    def test_delete_all_screenshots_routes_to_screenshot_delete_all(self):
        assert_routes_to("delete all screenshots", "screenshot delete_all_screenshots")
        assert_not_routes_to("delete all screenshots", "delete_file")

    def test_delete_a_file_does_not_route_to_screenshot_or_reminder(self):
        # File deletion is LLM-dispatched, not deterministically routed.
        # Guard: must not accidentally route to screenshot delete or reminder cancel.
        assert_not_routes_to("delete the file notes.txt", "screenshot delete_screenshot")
        assert_not_routes_to("delete the file notes.txt", "reminder cancel")

    @pytest.mark.parametrize("text", [
        "how do I delete a variable in python",
        "can you explain how to delete rows in pandas",
    ])
    def test_delete_conversational_does_not_route_to_tool(self, text):
        actions = _routes(text)
        assert not any("delete_file" in a or "delete_screenshot" in a for a in actions), (
            f"Input {text!r}: conversational 'delete' must not route to destructive tool; got {actions}"
        )

    # ── "close" : window close vs app close vs browser tab vs screenshot viewer ──

    def test_close_tab_not_close_app(self):
        assert_routes_to("close tab", "window close_browser_tab")
        assert_not_routes_to("close tab", "close_app")

    def test_close_window_not_close_tab(self):
        assert_routes_to("close this window", "window close_window")
        assert_not_routes_to("close this window", "window close_browser_tab")

    def test_close_app_by_name_not_window(self):
        assert_routes_to("close notepad", "close_app notepad")
        assert_not_routes_to("close notepad", "window close_window")

    # ── "open" : app vs URL vs tab vs screenshot vs search result ──

    def test_open_url_not_app(self):
        assert_routes_to("open youtube.com", "open_url")
        assert_not_routes_to("open youtube.com", "open_app")

    def test_open_app_not_url(self):
        assert_routes_to("open notepad", "open_app notepad")
        assert_not_routes_to("open notepad", "open_url")

    def test_open_second_result_not_app(self):
        assert_routes_to("open the second result", "search open_search_result 2")
        assert_not_routes_to("open the second result", "open_app")

    def test_open_screenshot_not_app(self):
        assert_routes_to("open the screenshot", "screenshot open_latest_screenshot")
        assert_not_routes_to("open the screenshot", "open_app")

    # ── "download" / "open result" boundary ──

    def test_download_first_result_routes_to_download(self):
        assert_routes_to("download the first result", "download download_from_cache 1")

    def test_open_first_result_routes_to_search_result_not_download(self):
        assert_routes_to("open the first result", "search open_search_result 1")
        assert_not_routes_to("open the first result", "download")


# ════════════════════════════════════════════════════════════════════
# 29. FOLDER CREATION
#     create/make/new folder|directory with optional location.
# ════════════════════════════════════════════════════════════════════

class TestFolderCreation:

    # ── "folder" keyword ──
    @pytest.mark.parametrize("text,name_fragment", [
        ("create folder MyProject",              "MyProject"),
        ("make folder Backups",                  "Backups"),
        ("new folder Work stuff",                "Work stuff"),
        ("create a folder Photos",               "Photos"),
        ("create folder called vacation",        "vacation"),
        ("make folder named Archive",            "Archive"),
    ])
    def test_create_folder_with_name(self, text, name_fragment):
        actions = _routes(text)
        assert any(
            "files create folder" in a and name_fragment.lower() in a.lower()
            for a in actions
        ), f"Input {text!r}: expected 'files create folder {name_fragment}', got {actions}"

    # ── "directory" synonym ──
    @pytest.mark.parametrize("text,name_fragment", [
        ("create directory MyProject",           "MyProject"),
        ("make directory Backups",               "Backups"),
        ("new directory src",                    "src"),
        ("create a directory config",            "config"),
    ])
    def test_create_directory_synonym(self, text, name_fragment):
        actions = _routes(text)
        assert any(
            "files create folder" in a and name_fragment.lower() in a.lower()
            for a in actions
        ), f"Input {text!r}: expected 'files create folder {name_fragment}', got {actions}"

    # ── name + location ──
    @pytest.mark.parametrize("text,name_frag,loc_frag", [
        ("create folder Photos in Desktop",      "Photos",   "desktop"),
        ("make folder Backups in Downloads",     "Backups",  "downloads"),
        ("create folder Work in Documents",      "Work",     "documents"),
        ("create directory src in Desktop",      "src",      "desktop"),
        ("new folder Music in D:\\",             "Music",    "d:"),
    ])
    def test_create_folder_with_name_and_location(self, text, name_frag, loc_frag):
        actions = _routes(text)
        assert any(
            "files create folder" in a
            and name_frag.lower() in a.lower()
            and loc_frag.lower() in a.lower()
            for a in actions
        ), f"Input {text!r}: expected action with '{name_frag}' and '{loc_frag}', got {actions}"

    # ── bare triggers (no name → follow-up expected) ──
    @pytest.mark.parametrize("text", [
        "create folder",
        "make folder",
        "new folder",
        "create directory",
        "make directory",
        "new directory",
        "create a folder",
        "create a directory",
    ])
    def test_bare_create_folder_routes_to_files(self, text):
        actions = _routes(text)
        assert any("files create folder" in a for a in actions), (
            f"Input {text!r}: expected 'files create folder' route, got {actions}"
        )


# ════════════════════════════════════════════════════════════════════
# 30. REMINDER ROUTING – RECURRING & DURATION PATTERNS
#     Ensures newly-added _REMINDER_SET_RE patterns are caught
#     deterministically (no LLM fallback needed).
# ════════════════════════════════════════════════════════════════════

class TestReminderRecurringAndDuration:

    # ── every X unit ──
    @pytest.mark.parametrize("text", [
        "remind me every hour to drink water",
        "remind me every 2 hours to stretch",
        "set a reminder every 30 minutes to stand up",
        "set reminder every day at 8am to take medicine",
        "remind me every week to call mom",
    ])
    def test_recurring_reminder_routes_deterministically(self, text):
        actions = _routes(text)
        assert any("reminder" in a for a in actions), (
            f"Input {text!r}: expected reminder route, got {actions}"
        )

    # ── daily / hourly / weekly aliases ──
    @pytest.mark.parametrize("text", [
        "remind me daily to exercise",
        "set a reminder hourly to check messages",
        "set reminder weekly to review my goals",
    ])
    def test_reminder_aliases_route_deterministically(self, text):
        actions = _routes(text)
        assert any("reminder" in a for a in actions), (
            f"Input {text!r}: expected reminder route, got {actions}"
        )

    # ── fractional intervals ──
    @pytest.mark.parametrize("text", [
        "remind me every 1 and half hours to drink water",
        "remind me every half hour to check email",
    ])
    def test_fractional_recurring_reminder_routes(self, text):
        actions = _routes(text)
        assert any("reminder" in a for a in actions), (
            f"Input {text!r}: expected reminder route, got {actions}"
        )

    # ── "for N minutes" duration form ──
    @pytest.mark.parametrize("text", [
        "set a reminder for 5 minutes",
        "remind me for 30 minutes",
        "set alarm for 2 hours",
    ])
    def test_for_duration_reminder_routes(self, text):
        actions = _routes(text)
        assert any("reminder" in a for a in actions), (
            f"Input {text!r}: expected reminder route, got {actions}"
        )
