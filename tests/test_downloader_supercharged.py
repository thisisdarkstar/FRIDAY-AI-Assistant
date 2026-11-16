"""
Tests for supercharged media and document downloader:
- Filename sanitization and extension extraction
- Safety preflights and size limits
- Candidate resolution and scoring
- Candidate caching and download_from_cache
- YouTube download configuration
"""

import pytest
from unittest.mock import patch, MagicMock
from backend.tools.downloader import (
    _sanitize_filename,
    _extract_extension,
    _validate_target,
    _candidate_score,
    set_download_cache,
    get_download_cache,
    download_from_cache,
    download_youtube,
    get_download_path,
)


def test_sanitize_filename():
    assert _sanitize_filename('invalid:file*name?.pdf') == "invalid_file_name_.pdf"
    assert _sanitize_filename('../../evil.exe') == "evil.exe"
    assert _sanitize_filename('') == "download"


def test_extract_extension():
    assert _extract_extension("https://example.com/docs/cheat.pdf") == "pdf"
    assert _extract_extension("https://example.com/path/without_ext") is None
    assert _extract_extension("report.xlsx") == "xlsx"
    assert _extract_extension("docx") == "docx"


def test_validate_target():
    # 1. Unsupported scheme
    err_scheme = _validate_target(
        url="ftp://example.com/file.zip",
        content_type="application/zip",
        content_length=1000,
        expected_kind="file",
        allowed_extensions={"zip"},
    )
    assert "Only http and https" in err_scheme

    # 2. Exceeds size limit (e.g. 500 MB when limit is 100 MB)
    err_size = _validate_target(
        url="https://example.com/huge.zip",
        content_type="application/zip",
        content_length=500 * 1024 * 1024,
        expected_kind="file",
        allowed_extensions={"zip"},
    )
    assert "size limit" in err_size

    # 3. HTML returned when expecting file
    err_html = _validate_target(
        url="https://example.com/404_page",
        content_type="text/html; charset=utf-8",
        content_length=5000,
        expected_kind="file",
        allowed_extensions={"pdf"},
    )
    assert "HTML page" in err_html


def test_candidate_scoring():
    candidate_pdf = {"file_ext": "pdf", "url": "https://example.com/test.pdf", "mime_hint": "application/pdf"}
    score_pdf = _candidate_score(candidate_pdf, content_kind="file", requested_ext="pdf")

    candidate_html = {"file_ext": "html", "url": "https://example.com/test.html", "mime_hint": "text/html"}
    score_html = _candidate_score(candidate_html, content_kind="file", requested_ext="pdf")

    assert score_pdf > score_html


def test_download_candidates_cache_and_download_from_cache():
    candidates = [
        {"index": 1, "title": "Doc 1", "url": "https://example.com/doc1.pdf", "file_ext": "pdf"},
        {"index": 2, "title": "Doc 2", "url": "https://example.com/doc2.pdf", "file_ext": "pdf"},
    ]
    set_download_cache(candidates)
    assert len(get_download_cache()) == 2

    # Mock download_candidate
    with patch("backend.tools.downloader.download_candidate", return_value={"success": True, "path": "test.pdf"}):
        res1 = download_from_cache("1")
        assert res1["success"] is True

        res2 = download_from_cache("second")
        assert res2["success"] is True


def test_download_youtube_mocked():
    with patch("yt_dlp.YoutubeDL") as mock_ydl_cls:
        mock_ydl_inst = MagicMock()
        mock_ydl_cls.return_value.__enter__.return_value = mock_ydl_inst
        mock_ydl_inst.extract_info.return_value = {"title": "Test Video"}
        mock_ydl_inst.prepare_filename.return_value = "C:/Users/demo/Downloads/Friday/Test Video.mp4"

        res = download_youtube("https://www.youtube.com/watch?v=12345")
        assert res["success"] is True
        assert res["title"] == "Test Video"
        assert res["format"] == "mp4"
