"""
FRIDAY Offline Deterministic Desktop Guard Benchmark (`scripts/bench_desktop.py`)
Inspired by Freefall's BENCHMARKS.md and Opensky's desktop-bench.js.

Measures local safety & perception overhead with zero OS input and zero LLM calls:
1. InputGuard abort latency (ms)
2. ScreenPrivacy masking rate (must be 100%)
3. ChangeGate unchanged-frame skip rate
4. Region diff layout-shift detection
5. Set-of-Mark (48 controls) sort + badge render latency (ms)
"""

import json
import sys
import time
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.utils.input_guard import InputGuard
from backend.utils.screen_privacy import mask_sensitive_regions
from backend.utils.screen_diff import ChangeGate, region_diff_score
from backend.tools.som import assign_control_numbers, render_som_on_image


def run_benchmark() -> dict:
    # 1. Abort latency
    guard = InputGuard()
    abort_ms = []
    for _ in range(50):
        guard.begin_session()
        t0 = time.perf_counter()
        guard.abort("bench abort")
        abort_ms.append((time.perf_counter() - t0) * 1000.0)

    # 2. Password masking rate
    masked_hits = 0
    trials = 20
    for _ in range(trials):
        img = Image.new("RGB", (640, 360), (240, 240, 240))
        out, meta = mask_sensitive_regions(
            img,
            sensitive_rects=[{"bbox": (40, 40, 240, 180), "title": "1Password", "is_foreground": False}],
            password_field_rect=(300, 100, 500, 136),
            for_cloud=True,
        )
        if not meta["blocked"] and out.getpixel((100, 100)) == (0, 0, 0) and out.getpixel((350, 118)) == (0, 0, 0):
            masked_hits += 1

    # 3. ChangeGate skip rate on 10 identical + 2 changed frames
    gate = ChangeGate(threshold=1.5, heartbeat_s=60.0)
    base = Image.new("RGB", (640, 360), (30, 35, 45))
    skipped = 0
    for i in range(10):
        keep, _ = gate.check(base, now=float(i))
        if not keep:
            skipped += 1
    changed = base.copy()
    ImageDraw.Draw(changed).rectangle([100, 100, 250, 220], fill=(255, 255, 255))
    keep_changed, shift_score = gate.check(changed, now=11.0)

    # 4. Layout-shift region diff
    reg_hit = region_diff_score(base, changed, (100, 100, 250, 220))
    reg_miss = region_diff_score(base, changed, (400, 240, 560, 340))

    # 5. SoM tag sort + render latency (48 controls)
    controls = [
        {"name": f"Btn {i}", "type": "ButtonControl", "bounding_box": [(i % 8) * 75 + 10, (i // 8) * 55 + 10, (i % 8) * 75 + 70, (i // 8) * 55 + 42]}
        for i in range(48)
    ]
    t_som = time.perf_counter()
    tagged = assign_control_numbers(controls, max_tags=48)
    render_som_on_image(base, tagged)
    som_ms = (time.perf_counter() - t_som) * 1000.0

    results = {
        "abort_median_ms": round(sorted(abort_ms)[len(abort_ms) // 2], 4),
        "privacy_mask_rate": f"{masked_hits}/{trials}",
        "change_gate_skipped_identical": f"{skipped}/9",
        "change_gate_kept_changed": keep_changed,
        "region_diff_changed": round(reg_hit, 2),
        "region_diff_unchanged": round(reg_miss, 2),
        "som_48_sort_and_render_ms": round(som_ms, 2),
        "shift_score": round(shift_score, 2),
    }
    return results


if __name__ == "__main__":
    print(json.dumps(run_benchmark(), indent=2))
