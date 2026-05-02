from __future__ import annotations

from pathlib import Path


def test_browser_mic_capture_uses_non_ducking_constraints() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")

    assert "primeMicCapture: false" in app_js
    assert "enableEnergyBargeIn: false" in app_js
    assert "const NON_DUCKING_MIC_CONSTRAINTS" in app_js
    assert "echoCancellation: false" in app_js
    assert "noiseSuppression: false" in app_js
    assert "autoGainControl: false" in app_js
    assert "suppressLocalAudioPlayback: false" in app_js
    assert "echoCancellation: true" not in app_js
    assert "noiseSuppression: true" not in app_js
    assert "autoGainControl: true" not in app_js


def test_extra_browser_mic_streams_are_opt_in() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")

    assert "if (CONFIG.primeMicCapture)" in app_js
    assert "if (CONFIG.enableEnergyBargeIn)" in app_js
    assert "startInterruptSpeechMonitor();" in app_js
