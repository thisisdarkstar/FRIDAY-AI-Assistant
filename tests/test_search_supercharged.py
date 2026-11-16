"""
Tests for supercharged search capabilities:
- Session candidate caching
- Ordinal and index-based open_search_result
- File and image search
"""

import pytest
from unittest.mock import patch, MagicMock
from backend.tools.search import (
    search_web,
    open_search_result,
    file_search,
    image_search,
    set_search_cache,
    get_search_cache,
)


def test_search_candidate_caching():
    mock_results = [
        {"title": "Result 1", "href": "https://example.com/1", "body": "Snippet 1"},
        {"title": "Result 2", "href": "https://example.com/2", "body": "Snippet 2"},
    ]
    mock_instance = MagicMock()
    mock_instance.__enter__.return_value = mock_instance
    mock_instance.text.return_value = mock_results

    with patch("ddgs.DDGS", return_value=mock_instance):
        res = search_web("test query", max_results=2)
        assert res["success"] is True
        assert res["count"] == 2
        cached = get_search_cache()
        assert len(cached) == 2
        assert cached[0]["url"] == "https://example.com/1"
        assert cached[1]["url"] == "https://example.com/2"


def test_open_search_result_by_index_and_word():
    mock_candidates = [
        {"index": 1, "title": "Page One", "url": "https://example.com/one"},
        {"index": 2, "title": "Page Two", "url": "https://example.com/two"},
        {"index": 3, "title": "Page Three", "url": "https://example.com/three"},
    ]
    set_search_cache(mock_candidates)

    with patch("webbrowser.open") as mock_open:
        # 1. Test numeric string "2"
        res2 = open_search_result("2")
        assert res2["success"] is True
        assert res2["url"] == "https://example.com/two"
        mock_open.assert_called_with("https://example.com/two")

        # 2. Test word ordinal "first"
        res1 = open_search_result("first")
        assert res1["success"] is True
        assert res1["url"] == "https://example.com/one"
        mock_open.assert_called_with("https://example.com/one")

        # 3. Test ordinal token "3rd"
        res3 = open_search_result("3rd")
        assert res3["success"] is True
        assert res3["url"] == "https://example.com/three"
        mock_open.assert_called_with("https://example.com/three")


def test_open_search_result_invalid_ref():
    set_search_cache([{"index": 1, "title": "Page One", "url": "https://example.com/one"}])
    res = open_search_result("99")
    assert res["success"] is False
    assert "Could not find result" in res["error"]


def test_file_search():
    mock_results = [
        {"title": "Cheatsheet PDF", "href": "https://example.com/sheet.pdf", "body": "PDF content"},
    ]
    mock_instance = MagicMock()
    mock_instance.__enter__.return_value = mock_instance
    mock_instance.text.return_value = mock_results

    with patch("ddgs.DDGS", return_value=mock_instance):
        res = file_search("python", file_ext="pdf")
        assert res["success"] is True
        assert res["file_ext"] == "pdf"
        assert res["results"][0]["url"] == "https://example.com/sheet.pdf"
