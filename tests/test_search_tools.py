from __future__ import annotations

import importlib

# backend/tools/__init__.py does `from backend.tools.search import search`, which sets
# the `search` attribute on the `backend.tools` package to the search *function*.
# `import backend.tools.search as search_tools` then resolves to that function instead
# of the module.  importlib.import_module always returns the module from sys.modules.
search_tools = importlib.import_module("backend.tools.search")

SearchManager = search_tools.SearchManager
_extract_file_ext = search_tools._extract_file_ext
_extract_domain = search_tools._extract_domain


def _result(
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
                _result(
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
        _result(
            title="Python cheatsheet article",
            url="https://example.com/python-cheatsheet",
            provider="ddg",
            kind="file",
            snippet="Article overview",
            mime_hint="text/html",
        ),
        _result(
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
        _result(
            title="Python cheatsheet PDF",
            url="https://files.example.com/python-cheatsheet.pdf",
            provider="bing",
            kind="file",
            snippet="Direct PDF",
            file_ext="pdf",
            mime_hint="application/pdf",
        ),
        _result(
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
    """Wikipedia results should score higher than unknown domains for web search."""
    results = [
        _result(
            title="Some random blog",
            url="https://randomblog.example.com/python",
            provider="ddg",
            kind="web",
            snippet="Blog post about Python.",
        ),
        _result(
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
    """Image search should prefer results with image extensions."""
    results = [
        _result(
            title="Cat article",
            url="https://example.com/cats",
            provider="ddg",
            kind="image",
            snippet="Article about cats",
            mime_hint="text/html",
        ),
        _result(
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
