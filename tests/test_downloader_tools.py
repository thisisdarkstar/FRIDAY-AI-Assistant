from __future__ import annotations

import importlib
from pathlib import Path

import backend.tools.downloader as downloader

# backend/tools/__init__.py exposes `search` as a function, so importlib avoids
# accidentally binding to the package attribute instead of the module.
search_tools = importlib.import_module("backend.tools.search")

SearchManager = search_tools.SearchManager
_extract_file_ext = search_tools._extract_file_ext
_extract_domain = search_tools._extract_domain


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


def _search_result(
    *,
    title: str,
    url: str,
    provider: str,
    kind: str,
    snippet: str = "",
    file_ext: str | None = None,
    mime_hint: str | None = None,
) -> dict:
    detected_ext = file_ext or _extract_file_ext(url)
    return {
        "title": title,
        "url": url,
        "href": url,
        "snippet": snippet,
        "body": snippet,
        "provider": provider,
        "kind": kind,
        "domain": _extract_domain(url),
        "file_ext": detected_ext,
        "mime_hint": mime_hint,
    }


def test_search_falls_back_to_bing_when_ddg_returns_nothing(monkeypatch) -> None:
    monkeypatch.setattr(SearchManager, "_search_ddg", staticmethod(lambda **kwargs: []))
    monkeypatch.setattr(
        SearchManager,
        "_search_bing",
        staticmethod(
            lambda **kwargs: [
                _search_result(
                    title="Python tutorial",
                    url="https://example.com/python-tutorial",
                    provider="bing",
                    kind="web",
                    snippet="Learn Python quickly.",
                )
            ]
        ),
    )

    result = search_tools.search("python tutorial", provider="auto", max_results=5)

    assert result["success"] is True
    assert result["provider_chain"] == ["ddg", "bing"]
    assert result["results"][0]["provider"] == "bing"


def test_file_search_dedupes_and_ranks_direct_pdf_higher(monkeypatch) -> None:
    ddg_results = [
        _search_result(
            title="Python cheatsheet article",
            url="https://example.com/python-cheatsheet",
            provider="ddg",
            kind="file",
            snippet="Article overview",
            mime_hint="text/html",
        ),
        _search_result(
            title="Duplicate PDF",
            url="https://files.example.com/python-cheatsheet.pdf",
            provider="ddg",
            kind="file",
            snippet="PDF duplicate",
            file_ext="pdf",
            mime_hint="application/pdf",
        ),
    ]
    bing_results = [
        _search_result(
            title="Python cheatsheet PDF",
            url="https://files.example.com/python-cheatsheet.pdf",
            provider="bing",
            kind="file",
            snippet="Direct PDF",
            file_ext="pdf",
            mime_hint="application/pdf",
        ),
        _search_result(
            title="Another Python cheatsheet PDF",
            url="https://mirror.example.com/python-cheatsheet.pdf",
            provider="bing",
            kind="file",
            snippet="Mirror PDF",
            file_ext="pdf",
            mime_hint="application/pdf",
        ),
    ]

    monkeypatch.setattr(SearchManager, "_search_ddg", staticmethod(lambda **kwargs: ddg_results))
    monkeypatch.setattr(SearchManager, "_search_bing", staticmethod(lambda **kwargs: bing_results))

    result = search_tools.file_search("python cheatsheet pdf", provider="auto", file_ext="pdf", max_results=5)

    assert result["success"] is True
    assert len(result["results"]) == 3
    assert result["results"][0]["file_ext"] == "pdf"
    assert result["results"][0]["mime_hint"] == "application/pdf"
    assert result["results"][-1]["mime_hint"] == "text/html"


def test_authority_domain_boosts_wikipedia_in_web_results(monkeypatch) -> None:
    results = [
        _search_result(
            title="Some random blog",
            url="https://randomblog.example.com/python",
            provider="ddg",
            kind="web",
            snippet="Blog post about Python.",
        ),
        _search_result(
            title="Python - Wikipedia",
            url="https://en.wikipedia.org/wiki/Python_(programming_language)",
            provider="ddg",
            kind="web",
            snippet="Python is a high-level language.",
        ),
    ]

    monkeypatch.setattr(SearchManager, "_search_ddg", staticmethod(lambda **kwargs: results))
    monkeypatch.setattr(SearchManager, "_search_bing", staticmethod(lambda **kwargs: []))

    result = search_tools.search("python", provider="auto", max_results=5)

    assert result["success"] is True
    assert "wikipedia.org" in result["results"][0]["url"]


def test_image_search_filters_non_image_results(monkeypatch) -> None:
    results = [
        _search_result(
            title="Cat article",
            url="https://example.com/cats",
            provider="ddg",
            kind="image",
            snippet="Article about cats",
            mime_hint="text/html",
        ),
        _search_result(
            title="Cat photo",
            url="https://images.example.com/cat.jpg",
            provider="ddg",
            kind="image",
            snippet="",
            mime_hint="image/jpeg",
        ),
    ]

    monkeypatch.setattr(SearchManager, "_search_ddg", staticmethod(lambda **kwargs: results))
    monkeypatch.setattr(SearchManager, "_search_bing", staticmethod(lambda **kwargs: []))

    result = search_tools.image_search("cat", max_results=5)

    assert result["success"] is True
    assert result["results"][0]["url"].endswith(".jpg")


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
    assert result["final_url"] == "https://example.com/report"
    assert result["mime"] == "application/pdf"
    assert len(result["sha256"]) == 64
    assert Path(result["path"]).exists()


def test_download_file_blocks_dangerous_redirect_extension(monkeypatch, tmp_path) -> None:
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
            "https://evil.example.com/payload.exe",
            {"content-type": "application/octet-stream", "content-length": "4"},
            [b"data"],
        ),
    )

    result = downloader.download_file(
        "https://example.com/report.pdf",
        save_path=str(tmp_path),
        expected_kind="file",
        allowed_extensions={"pdf"},
    )

    assert result["success"] is False
    assert "dangerous URL type: exe" in result["error"]
    assert not list(tmp_path.iterdir())


def test_download_file_blocks_dangerous_content_disposition_filename(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(
        downloader,
        "_preflight",
        lambda url: {
            "url": url,
            "content_type": "application/octet-stream",
            "content_length": 4,
        },
    )
    monkeypatch.setattr(
        downloader.requests,
        "get",
        lambda *args, **kwargs: _FakeResponse(
            "https://example.com/download",
            {
                "content-type": "application/octet-stream",
                "content-disposition": 'attachment; filename="payload.exe"',
                "content-length": "4",
            },
            [b"data"],
        ),
    )

    result = downloader.download_file(
        "https://example.com/download",
        save_path=str(tmp_path),
        expected_kind="file",
        allowed_extensions={"pdf"},
    )

    assert result["success"] is False
    assert "dangerous filename type: exe" in result["error"]
    assert not list(tmp_path.iterdir())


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
