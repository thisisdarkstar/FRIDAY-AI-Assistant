from types import SimpleNamespace

from backend.tools import automation


class _FakePytesseract:
    def __init__(self):
        self.pytesseract = SimpleNamespace(tesseract_cmd="tesseract")


def test_configure_tesseract_cmd_from_env(monkeypatch):
    configured = r"F:\Program Files\tesseract\tesseract.exe"
    monkeypatch.setenv("TESSERACT_CMD", configured)
    monkeypatch.delenv("PYTESSERACT_TESSERACT_CMD", raising=False)
    monkeypatch.delenv("TESSERACT_PATH", raising=False)

    fake = _FakePytesseract()

    assert automation._configure_tesseract_binary(fake) == configured
    assert fake.pytesseract.tesseract_cmd == configured


def test_configure_tesseract_cmd_from_install_dir(monkeypatch, tmp_path):
    install_dir = tmp_path / "tesseract"
    install_dir.mkdir()
    expected = str(install_dir / "tesseract.exe")

    monkeypatch.delenv("TESSERACT_CMD", raising=False)
    monkeypatch.delenv("PYTESSERACT_TESSERACT_CMD", raising=False)
    monkeypatch.setenv("TESSERACT_PATH", str(install_dir))

    fake = _FakePytesseract()

    assert automation._configure_tesseract_binary(fake) == expected
    assert fake.pytesseract.tesseract_cmd == expected


def test_configure_tesseract_without_env_leaves_default(monkeypatch):
    monkeypatch.delenv("TESSERACT_CMD", raising=False)
    monkeypatch.delenv("PYTESSERACT_TESSERACT_CMD", raising=False)
    monkeypatch.delenv("TESSERACT_PATH", raising=False)

    fake = _FakePytesseract()

    assert automation._configure_tesseract_binary(fake) is None
    assert fake.pytesseract.tesseract_cmd == "tesseract"
