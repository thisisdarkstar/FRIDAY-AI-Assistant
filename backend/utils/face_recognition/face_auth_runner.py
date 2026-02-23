"""
Face Auth Runner — Standalone subprocess entry point
-----------------------------------------------------
Runs in its own isolated process so that any dlib/CUDA crash
cannot affect the main Friday process.

Prints ONLY the identified name to stdout (or nothing on failure).
main.py reads stdout to get the result.
"""
import os
import sys

# MUST be set before ANY library that touches CUDA (dlib, TF, etc.)
os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"

# Bootstrap project root
_here         = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.abspath(os.path.join(_here, "../../../"))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

import logging
logging.disable(logging.CRITICAL)   # silence all logging output to stdout

from backend.utils.face_recognition.face_auth import authenticate

if __name__ == "__main__":
    name = authenticate(timeout_seconds=10, required_hits=3)
    if name:
        print(name, flush=True)   # main.py reads this line
    sys.exit(0)
