"""
FRIDAY Self-Check Diagnostics CLI (`scripts/doctor.py`)
Inspired by Open-Skydive's desktop/doctor.mjs.

Usage:
    python scripts/doctor.py
"""

import json
import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent


def _row(check_id: str, label: str, status: str, detail: str, fix: str = "") -> Dict[str, str]:
    return {"id": check_id, "label": label, "status": status, "detail": detail, "fix": fix}


def check_python() -> Dict[str, str]:
    ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    ok = sys.version_info >= (3, 10)
    return _row("python", "Python", "OK" if ok else "FAIL", ver, "" if ok else "Install Python 3.10+.")


def check_imports() -> List[Dict[str, str]]:
    pkgs = [
        ("PIL", "Pillow (imaging/masking)"),
        ("pyautogui", "PyAutoGUI (input)"),
        ("uiautomation", "UIAutomation (Windows)"),
        ("pytesseract", "pytesseract (OCR wrapper)"),
    ]
    out = []
    for mod, label in pkgs:
        try:
            __import__(mod)
            out.append(_row(f"pkg_{mod}", label, "OK", "installed"))
        except Exception as e:
            out.append(_row(f"pkg_{mod}", label, "WARN", f"missing ({e.__class__.__name__})", f"Install {mod} in the active venv."))
    return out


def check_tesseract() -> Dict[str, str]:
    tess = shutil.which("tesseract")
    if not tess and platform.system() == "Windows":
        for candidate in (
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe"),
            os.path.expandvars(r"%LOCALAPPDATA%\Tesseract-OCR\tesseract.exe"),
        ):
            if os.path.isfile(candidate):
                tess = candidate
                break
    if not tess:
        return _row("tesseract", "Tesseract OCR", "WARN", "not found on PATH or standard install paths", "Install Tesseract OCR and add it to PATH.")
    try:
        proc = subprocess.run([tess, "--list-langs"], capture_output=True, text=True, timeout=4)
        langs = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip() and not ln.startswith("List of available")]
        has_eng = "eng" in langs
        src = "PATH" if shutil.which("tesseract") else tess
        detail = f"langs: {', '.join(langs[:6])} ({src})" if langs else f"installed ({src})"
        return _row(
            "tesseract",
            "Tesseract OCR",
            "OK" if has_eng else "WARN",
            detail,
            "" if has_eng else "Install the English ('eng') traineddata pack.",
        )
    except Exception as e:
        return _row("tesseract", "Tesseract OCR", "WARN", str(e), "Verify Tesseract installation.")


def check_ollama() -> List[Dict[str, str]]:
    url = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/") + "/api/tags"
    try:
        with urllib.request.urlopen(url, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        names = {m.get("name", "") for m in data.get("models", [])}
        rows = [_row("ollama", "Ollama daemon", "OK", f"{len(names)} models available")]
        for req in ("friday:latest", "friday-vision:latest"):
            present = req in names or f"{req}:latest" in names
            rows.append(_row(
                f"model_{req}",
                f"Model {req}",
                "OK" if present else "WARN",
                "present" if present else "missing",
                "" if present else f"Ensure {req} is pulled/built in Ollama.",
            ))
        return rows
    except Exception as e:
        return [_row("ollama", "Ollama daemon", "FAIL", f"unreachable ({e})", "Start Ollama (`ollama serve`).")]


def check_windows_probe() -> Dict[str, str]:
    probe_ps1 = ROOT / "backend" / "tools" / "probe.ps1"
    if platform.system() != "Windows":
        return _row("windows_probe", "Windows Probe", "WARN", "non-Windows host")
    if not probe_ps1.exists():
        return _row("windows_probe", "Windows Probe", "FAIL", "probe.ps1 missing")
    t0 = time.perf_counter()
    try:
        sys.path.insert(0, str(ROOT))
        from backend.tools.windows_probe import windows_probe
        fg = windows_probe.get_foreground()
        ms = int((time.perf_counter() - t0) * 1000)
        ok = bool(fg.get("ok", True)) and "error" not in fg
        return _row("windows_probe", "Windows Probe", "OK" if ok else "WARN", f"handshake {ms}ms", "" if ok else str(fg.get("error", "")))
    except Exception as e:
        return _row("windows_probe", "Windows Probe", "WARN", str(e))


def check_ui_build() -> Dict[str, str]:
    dist = ROOT / "apps" / "desktop-ui" / "dist" / "index.html"
    ok = dist.exists()
    return _row(
        "ui_dist",
        "Desktop UI build",
        "OK" if ok else "WARN",
        str(dist) if ok else "dist/index.html missing",
        "" if ok else "Run `npm run build` in apps/desktop-ui.",
    )


def run_doctor() -> int:
    checks: List[Dict[str, str]] = [check_python(), *check_imports(), check_tesseract(), *check_ollama(), check_windows_probe(), check_ui_build()]
    has_fail = False
    print("FRIDAY Doctor Report")
    print("=" * 68)
    for c in checks:
        status = c["status"]
        if status == "FAIL":
            has_fail = True
        print(f"[{status:4s}] {c['label']:28s} | {c['detail']}")
        if c["fix"]:
            print(f"       -> fix: {c['fix']}")
    print("=" * 68)
    fails = sum(1 for c in checks if c["status"] == "FAIL")
    warns = sum(1 for c in checks if c["status"] == "WARN")
    print(f"Summary: {len(checks) - fails - warns} OK, {warns} WARN, {fails} FAIL")
    return 1 if has_fail else 0


if __name__ == "__main__":
    raise SystemExit(run_doctor())
