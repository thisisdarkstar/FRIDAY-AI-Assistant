from __future__ import annotations

from pathlib import Path

import backend.tools.downloader as downloader


class _FakeResponse:
    def __init__(self, url: str, headers: dict[str, str], chunks: list[bytes]) -> None:
        self.url = url
        self.headers = headers
        self._chunks = chunks

    def raise_for_status(self) -> None:
        return None

    def iter_content(self, chunk_size: int = 8192):
        del chunk_size
        yield from self._chunks


def test_find_download_candidates_ranks_direct_pdf_first(monkeypatch) -> None:
    monkeypatch.setattr(
        downloader,
        "file_search",
        lambda *args, **kwargs: {
            "success": True,
            "provider_chain": ["ddg", "bing"],
            "results": [
                {
                    "title": "Python article",
                    "url": "https://example.com/python-cheatsheet",
                    "provider": "ddg",
                    "domain": "example.com",
                    "file_ext": None,
                    "mime_hint": "text/html",
                    "snippet": "Article page",
                },
                {
                    "title": "Python cheatsheet PDF",
                    "url": "https://files.example.com/python-cheatsheet.pdf",
                    "provider": "bing",
                    "domain": "files.example.com",
                    "file_ext": "pdf",
                    "mime_hint": "application/pdf",
                    "snippet": "Direct PDF",
                },
            ],
        },
    )

    result = downloader.find_download_candidates("python cheatsheet pdf", file_ext="pdf")

    assert result["success"] is True
    assert result["candidates"][0]["index"] == 1
    assert result["candidates"][0]["file_ext"] == "pdf"
    assert result["candidates"][0]["url"].endswith(".pdf")


def test_download_file_rejects_html_for_expected_file(monkeypatch) -> None:
    monkeypatch.setattr(
        downloader,
        "_preflight",
        lambda url: {
            "url": url,
            "content_type": "text/html; charset=utf-8",
            "content_length": 512,
        },
    )

    result = downloader.download_file(
        "https://example.com/report",
        expected_kind="file",
        allowed_extensions={"pdf"},
    )

    assert result["success"] is False
    assert "HTML page" in result["error"]


def test_extract_extension_handles_extensionless_path() -> None:
    """_extract_extension should return None for URL paths with no file extension."""
    assert downloader._extract_extension("/report") is None
    assert downloader._extract_extension("/path/to/page") is None
    assert downloader._extract_extension("/file.pdf") == "pdf"
    assert downloader._extract_extension("pdf") == "pdf"
    assert downloader._extract_extension("report.pdf") == "pdf"
    assert downloader._extract_extension(None) is None
    assert downloader._extract_extension("") is None


def test_download_file_sanitizes_filename_and_writes_file(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(
        downloader,
        "_preflight",
        lambda url: {
            "url": url,
            "content_type": "application/pdf",
            "content_length": 4,
        },
    )
    monkeypatch.setattr(
        downloader.requests,
        "get",
        lambda *args, **kwargs: _FakeResponse(
            "https://example.com/report",
            {
                "content-type": "application/pdf",
                "content-disposition": 'attachment; filename="bad:name?.pdf"',
                "content-length": "4",
            },
            [b"data"],
        ),
    )

    result = downloader.download_file(
        "https://example.com/report",
        save_path=str(tmp_path),
        expected_kind="file",
        allowed_extensions={"pdf"},
    )

    assert result["success"] is True
    assert result["filename"] == "bad_name_.pdf"
    assert Path(result["path"]).exists()


def test_download_from_cache_routes_through_download_candidate(monkeypatch) -> None:
    """download_from_cache should delegate to download_candidate, not download_file directly."""
    candidate_calls: list[dict] = []

    def fake_download_candidate(candidate: dict, save_path=None, filename=None) -> dict:
        candidate_calls.append(candidate)
        return {"success": True, "path": "/fake/file.pdf", "filename": "file.pdf", "candidate": candidate}

    from backend.core.session_memory import get_session_memory
    mem = get_session_memory()
    mem.last_download_candidates = [
        {
            "title": "Python cheatsheet PDF",
            "url": "https://files.example.com/python-cheatsheet.pdf",
            "provider": "ddg",
            "domain": "files.example.com",
            "file_ext": "pdf",
            "mime_hint": "application/pdf",
            "snippet": "Direct PDF",
            "kind": "file",
        }
    ]
    monkeypatch.setattr(downloader, "download_candidate", fake_download_candidate)

    result = downloader.download_from_cache(1)

    assert result["success"] is True
    assert len(candidate_calls) == 1
    assert candidate_calls[0]["file_ext"] == "pdf"


def test_download_from_cache_returns_error_when_empty() -> None:
    """download_from_cache should return an error when the cache is empty."""
    from backend.core.session_memory import get_session_memory
    mem = get_session_memory()
    mem.last_download_candidates = []
    result = downloader.download_from_cache(1)
    assert result["success"] is False
    assert "No recent search results" in result["error"]
