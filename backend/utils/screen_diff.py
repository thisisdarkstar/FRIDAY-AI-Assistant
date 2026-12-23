"""
FRIDAY Screen Change Gate & Region Diff Utility
Inspired by Freefall's capture/gate.py and Opensky's stale-target redrawn check.
"""

import time
from typing import Optional, Tuple
from PIL import Image, ImageChops, ImageStat

THUMB_SIZE = (96, 60)


def make_thumbnail(img: Image.Image, size: Tuple[int, int] = THUMB_SIZE) -> Image.Image:
    """Convert a PIL image to a small grayscale thumbnail for fast MAD diffing."""
    return img.convert("L").resize(size, Image.Resampling.BILINEAR)


def diff_score(thumb_a: Optional[Image.Image], thumb_b: Image.Image) -> float:
    """Mean absolute pixel difference (0..255) between two grayscale thumbnails."""
    if thumb_a is None:
        return 255.0
    if thumb_a.size != thumb_b.size:
        thumb_b = thumb_b.resize(thumb_a.size, Image.Resampling.BILINEAR)
    return float(ImageStat.Stat(ImageChops.difference(thumb_a, thumb_b)).mean[0])


def region_diff_score(
    img_a: Image.Image,
    img_b: Image.Image,
    bbox: Tuple[int, int, int, int],
) -> float:
    """Compare a specific rectangular region (left, top, right, bottom) across two frames."""
    wa, ha = img_a.size
    wb, hb = img_b.size
    l = max(0, min(wa, wb, int(bbox[0])))
    t = max(0, min(ha, hb, int(bbox[1])))
    r = max(l + 1, min(wa, wb, int(bbox[2])))
    b = max(t + 1, min(ha, hb, int(bbox[3])))
    crop_a = make_thumbnail(img_a.crop((l, t, r, b)), size=(48, 48))
    crop_b = make_thumbnail(img_b.crop((l, t, r, b)), size=(48, 48))
    return diff_score(crop_a, crop_b)


class ChangeGate:
    """
    Accept a frame only when it visually differs from the last accepted frame
    beyond `threshold`, or when `heartbeat_s` has elapsed so state never goes stale.
    """

    def __init__(self, threshold: float = 1.5, heartbeat_s: float = 2.0):
        self.threshold = threshold
        self.heartbeat_s = heartbeat_s
        self.last_thumb: Optional[Image.Image] = None
        self.last_kept_t: Optional[float] = None
        self.skipped_count: int = 0
        self.kept_count: int = 0

    def check(self, img: Image.Image, now: Optional[float] = None, force: bool = False) -> Tuple[bool, float]:
        """Return (should_keep, mad_score)."""
        ts = time.monotonic() if now is None else now
        thumb = make_thumbnail(img)
        score = diff_score(self.last_thumb, thumb)
        heartbeat_due = (
            self.last_kept_t is None
            or (self.heartbeat_s > 0 and (ts - self.last_kept_t) >= self.heartbeat_s)
        )
        if force or self.last_thumb is None or score >= self.threshold or heartbeat_due:
            self.last_thumb = thumb
            self.last_kept_t = ts
            self.kept_count += 1
            return True, score
        self.skipped_count += 1
        return False, score

    def reset(self) -> None:
        self.last_thumb = None
        self.last_kept_t = None
