"""
Face Authentication Module
---------------------------
Provides `authenticate()` which opens the webcam, attempts to recognise the
person in front of the camera, and returns their registered name (or None).

Uses face_recognition's built-in HOG detector (CPU-only) to avoid CUDA
conflicts with faster-whisper which already holds the GPU context.
"""

import os
import sys
import pickle
import time
import logging
import numpy as np

# Force dlib (used by face_recognition) to CPU so it doesn't conflict with
# the CUDA context already held by faster-whisper / PyTorch.
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

# ---------------------------------------------------------------------------
# Paths — same data file used by face_rec_app.py
# ---------------------------------------------------------------------------
_BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
_DATA_DIR  = os.path.abspath(os.path.join(_BASE_DIR, "../../data/faces"))
_DATA_FILE = os.path.join(_DATA_DIR, "faces_data.pkl")

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _load_known_faces():
    """Load encodings + names from the pickle file. Returns (encodings, names)."""
    if not os.path.exists(_DATA_FILE):
        print(f"⚠️  No face data found at: {_DATA_FILE}", flush=True)
        print("   Run face_rec_app.py → option 2 to register faces first.", flush=True)
        logger.warning("[FaceAuth] No face data at %s", _DATA_FILE)
        return [], []
    try:
        with open(_DATA_FILE, "rb") as f:
            data = pickle.load(f)
        encodings = data.get("encodings", [])
        names     = data.get("names", [])
        logger.info("[FaceAuth] Loaded %d face templates.", len(names))
        return encodings, names
    except Exception as e:
        print(f"❌  Failed to load face data: {e}", flush=True)
        logger.error("[FaceAuth] Failed to load face data: %s", e)
        return [], []


def _best_match(face_encoding, known_encodings, known_names, threshold=0.50):
    """Return the best-matching name or 'Unknown'."""
    import face_recognition as fr
    if not known_encodings:
        return "Unknown"
    distances = fr.face_distance(known_encodings, face_encoding)
    best_idx  = int(np.argmin(distances))
    return known_names[best_idx] if distances[best_idx] < threshold else "Unknown"


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def authenticate(
    timeout_seconds: int = 12,
    required_hits:   int = 3,
    window_title:    str = "Friday – Identity Verification",
):
    """
    Open the webcam and identify the person using face_recognition (HOG, CPU).

    Returns the matched name string, or None for unknown / no face / error.
    """
    try:
        import cv2
        import face_recognition as fr
    except ImportError as e:
        print(f"❌  Missing library: {e}", flush=True)
        logger.error("[FaceAuth] Import error: %s", e)
        return None

    # Load face database
    known_encodings, known_names = _load_known_faces()
    if not known_encodings:
        return None

    # Open webcam with retry (may still be held from a previous run)
    cap = None
    for attempt in range(1, 6):
        _cap = cv2.VideoCapture(0)
        if _cap.isOpened():
            cap = _cap
            break
        _cap.release()
        print(f"📷  Waiting for webcam… (attempt {attempt}/5)", flush=True)
        time.sleep(1.2)

    if cap is None:
        print("❌  Webcam unavailable after 5 attempts. Is another app using it?", flush=True)
        logger.error("[FaceAuth] Webcam unavailable.")
        return None

    print(f"\n👁  Face verification — please look at the camera…  ({timeout_seconds}s)", flush=True)

    name_votes: dict = {}
    deadline   = time.time() + timeout_seconds
    frame_idx  = 0
    identified = None

    try:
        while time.time() < deadline:
            ret, frame = cap.read()
            if not ret:
                print("⚠️  Camera read failed.", flush=True)
                break

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            display   = frame.copy()

            # Use HOG detector (CPU, no CUDA conflict)
            boxes = []
            if frame_idx % 3 == 0:
                # Downsample for speed, detect, then scale back
                small  = cv2.resize(frame_rgb, (0, 0), fx=0.5, fy=0.5)
                raw    = fr.face_locations(small, model="hog")
                boxes  = [(t*2, r*2, b*2, l*2) for (t, r, b, l) in raw]

                if boxes:
                    encodings = fr.face_encodings(frame_rgb, boxes)
                    for enc in encodings:
                        name = _best_match(enc, known_encodings, known_names)
                        if name != "Unknown":
                            name_votes[name] = name_votes.get(name, 0) + 1
                            if name_votes[name] >= required_hits:
                                identified = name
                                break

            # Draw overlay
            remaining = max(0, int(deadline - time.time()))
            for (top, right, bottom, left) in boxes:
                color = (0, 220, 0) if identified else (0, 160, 255)
                cv2.rectangle(display, (left, top), (right, bottom), color, 2)

            label = f"Confirmed: {identified}" if identified else f"Scanning… {remaining}s"
            cv2.putText(display, label, (10, 32),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.85, (255, 255, 255), 2)
            cv2.putText(display, "Friday — Identity Verification",
                        (10, display.shape[0] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (140, 140, 140), 1)

            cv2.imshow(window_title, display)
            cv2.waitKey(1)

            if identified:
                time.sleep(0.5)   # pause so user sees the confirmed frame
                break

            frame_idx += 1

    except Exception as e:
        import traceback
        print(f"❌  Face auth error: {e}", flush=True)
        logger.error("[FaceAuth] Error during recognition: %s\n%s", e, traceback.format_exc())
    finally:
        cap.release()
        cv2.destroyAllWindows()

    if identified:
        print(f"✅  Identity confirmed: {identified}", flush=True)
        logger.info("[FaceAuth] Identified: %s", identified)
    else:
        print("❌  Identity not confirmed — access denied.", flush=True)
        logger.warning("[FaceAuth] No match within timeout.")

    return identified
