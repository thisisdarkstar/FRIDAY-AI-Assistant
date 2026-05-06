"""
Download Tools - direct URL downloads plus query-to-download candidate resolution.
"""

from __future__ import annotations

import logging
import hashlib
import mimetypes
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import unquote, urlparse

import requests

from backend.tools.search import file_search, image_search

logger = logging.getLogger(__name__)

DEFAULT_DOWNLOAD_PATH = os.path.join(os.path.expanduser("~"), "Downloads", "Friday")
DEFAULT_DOWNLOAD_MAX_FILE_MB = int(os.getenv("DOWNLOAD_MAX_FILE_MB", "100"))
DEFAULT_ALLOWED_FILE_EXTENSIONS = {
    "pdf",
    "doc",
    "docx",
    "ppt",
    "pptx",
    "xls",
    "xlsx",
    "csv",
    "txt",
    "zip",
    "json",
    "xml",
    "md",
    "rtf",
    "epub",
}
DEFAULT_ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "bmp", "webp", "svg", "avif"}
BLOCKED_DOWNLOAD_EXTENSIONS = {
    "exe",
    "dll",
    "sys",
    "bat",
    "cmd",
    "ps1",
    "vbs",
    "js",
    "jse",
    "wsf",
    "msi",
    "scr",
    "com",
    "pif",
    "cpl",
    "reg",
    "lnk",
    "hta",
}
REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    )
}


def _parse_extension_list(raw_value: Optional[str], default: set[str]) -> set[str]:
    if not raw_value:
        return set(default)
    parsed = {item.strip().lower().lstrip(".") for item in raw_value.split(",") if item.strip()}
    return parsed or set(default)


ALLOWED_FILE_EXTENSIONS = _parse_extension_list(
    os.getenv("DOWNLOAD_ALLOWED_FILE_EXTENSIONS"),
    DEFAULT_ALLOWED_FILE_EXTENSIONS,
)
ALLOWED_IMAGE_EXTENSIONS = _parse_extension_list(
    os.getenv("DOWNLOAD_ALLOWED_IMAGE_EXTENSIONS"),
    DEFAULT_ALLOWED_IMAGE_EXTENSIONS,
)


def get_download_path() -> str:
    """Get default download path."""
    os.makedirs(DEFAULT_DOWNLOAD_PATH, exist_ok=True)
    return DEFAULT_DOWNLOAD_PATH


def _supported_scheme(url: str) -> bool:
    scheme = urlparse(url).scheme.lower()
    return scheme in {"http", "https"}


def _sanitize_filename(filename: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", (filename or "").strip())
    cleaned = cleaned.strip(" .")
    return cleaned or "download"


def _extract_extension(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    parsed = value.lower().strip()
    # If the value looks like a URL path (contains separators), extract just the basename
    # before looking for an extension — otherwise "/report" returns "/report" instead of None.
    if "/" in parsed or "\\" in parsed:
        basename = parsed.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
        if "." not in basename:
            return None
        return basename.rsplit(".", 1)[-1] or None
    # Plain extension ("pdf") or filename ("report.pdf")
    if "." in parsed:
        return parsed.rsplit(".", 1)[-1] or None
    return parsed or None


def _extension_from_content_type(content_type: str) -> Optional[str]:
    if not content_type:
        return None
    mime = content_type.split(";", 1)[0].strip().lower()
    guessed = mimetypes.guess_extension(mime)
    if not guessed:
        return None
    return guessed.lstrip(".").lower()


def _is_html_response(content_type: str) -> bool:
    lowered = (content_type or "").lower()
    return lowered.startswith("text/html") or "application/xhtml+xml" in lowered


def _validate_download_extension(
    extension: Optional[str],
    *,
    expected_kind: Optional[str],
    allowed_extensions: Optional[set[str]],
    source: str,
) -> Optional[str]:
    ext = (extension or "").strip().lower().lstrip(".")
    if not ext:
        return None

    if ext in BLOCKED_DOWNLOAD_EXTENSIONS:
        return f"Blocked dangerous {source} type: {ext}"

    if expected_kind == "image" and ext not in ALLOWED_IMAGE_EXTENSIONS:
        return f"Blocked unsupported image type: {ext}"

    if expected_kind == "file" and allowed_extensions and ext not in allowed_extensions:
        return f"Blocked unsupported file type: {ext}"

    return None


def _max_download_bytes() -> int:
    return max(1, DEFAULT_DOWNLOAD_MAX_FILE_MB) * 1024 * 1024


def get_filename_from_url(url: str) -> str:
    """Extract filename from URL."""
    path = urlparse(url).path
    filename = os.path.basename(path)
    return _sanitize_filename(unquote(filename) or "download")


def _build_filename(
    *,
    url: str,
    response: Optional[requests.Response],
    filename: Optional[str],
    content_type: str,
) -> str:
    if filename:
        candidate = filename
    else:
        candidate = ""
        if response:
            content_disposition = response.headers.get("content-disposition", "")
            match = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)"?', content_disposition, re.IGNORECASE)
            if match:
                candidate = unquote(match.group(1))
        if not candidate:
            candidate = get_filename_from_url(response.url if response else url)

    candidate = _sanitize_filename(candidate)
    if "." not in candidate:
        guessed_ext = _extension_from_content_type(content_type)
        if guessed_ext:
            candidate = f"{candidate}.{guessed_ext}"
    return candidate


def _preflight(url: str) -> Dict[str, Any]:
    try:
        response = requests.head(url, allow_redirects=True, headers=REQUEST_HEADERS, timeout=15)
        return {
            "url": response.url or url,
            "content_type": response.headers.get("content-type", ""),
            "content_length": int(response.headers.get("content-length", 0) or 0),
        }
    except Exception:
        return {"url": url, "content_type": "", "content_length": 0}


def _validate_target(
    *,
    url: str,
    content_type: str,
    content_length: int,
    expected_kind: Optional[str],
    allowed_extensions: Optional[set[str]],
) -> Optional[str]:
    if not _supported_scheme(url):
        return "Only http and https downloads are supported"

    if content_length and content_length > _max_download_bytes():
        return f"File exceeds the {DEFAULT_DOWNLOAD_MAX_FILE_MB} MB size limit"

    detected_ext = _extract_extension(urlparse(url).path)

    extension_error = _validate_download_extension(
        detected_ext,
        expected_kind=expected_kind,
        allowed_extensions=allowed_extensions,
        source="URL",
    )
    if extension_error:
        return extension_error

    if expected_kind == "image":
        if content_type and not content_type.lower().startswith("image/") and _is_html_response(content_type):
            return "Expected an image download but the URL resolved to an HTML page"

    if expected_kind == "file":
        if _is_html_response(content_type):
            return "Expected a file download but the URL resolved to an HTML page"

    return None


def _infer_expected_kind(candidate: Dict[str, Any]) -> str:
    mime_hint = (candidate.get("mime_hint") or "").lower()
    file_ext = (candidate.get("file_ext") or "").lower()
    kind = (candidate.get("kind") or "").lower()
    if kind == "image" or mime_hint.startswith("image/") or file_ext in ALLOWED_IMAGE_EXTENSIONS:
        return "image"
    return "file"


def _candidate_score(candidate: Dict[str, Any], *, content_kind: str, requested_ext: Optional[str]) -> int:
    score = 100
    file_ext = (candidate.get("file_ext") or "").lower()
    mime_hint = (candidate.get("mime_hint") or "").lower()
    url = (candidate.get("url") or "").lower()

    if content_kind == "image":
        if file_ext in ALLOWED_IMAGE_EXTENSIONS:
            score += 20
        if mime_hint.startswith("image/"):
            score += 10
    else:
        if file_ext:
            score += 15
        if requested_ext and file_ext == requested_ext:
            score += 25
        elif requested_ext and file_ext and file_ext != requested_ext:
            score -= 10
        if "download" in url:
            score += 4
        if mime_hint.startswith("text/html"):
            score -= 20

    return score


def download_file(
    url: str,
    save_path: str = None,
    filename: str = None,
    *,
    expected_kind: Optional[str] = None,
    allowed_extensions: Optional[set[str]] = None,
    source_query: Optional[str] = None,
) -> dict:
    """Download file from URL with MIME and size validation."""
    try:
        if not _supported_scheme(url):
            return {"success": False, "error": "Only http and https downloads are supported"}

        preflight = _preflight(url)
        validation_error = _validate_target(
            url=preflight.get("url", url),
            content_type=preflight.get("content_type", ""),
            content_length=preflight.get("content_length", 0),
            expected_kind=expected_kind,
            allowed_extensions=allowed_extensions,
        )
        if validation_error:
            return {"success": False, "error": validation_error}

        save_path = save_path or get_download_path()
        os.makedirs(save_path, exist_ok=True)

        logger.info("Downloading: %s", url)
        response = requests.get(url, stream=True, headers=REQUEST_HEADERS, timeout=30)
        response.raise_for_status()

        final_url = response.url or url
        content_type = response.headers.get("content-type", preflight.get("content_type", ""))
        validation_error = _validate_target(
            url=final_url,
            content_type=content_type,
            content_length=int(response.headers.get("content-length", 0) or preflight.get("content_length", 0) or 0),
            expected_kind=expected_kind,
            allowed_extensions=allowed_extensions,
        )
        if validation_error:
            return {"success": False, "error": validation_error}

        resolved_filename = _build_filename(
            url=final_url,
            response=response,
            filename=filename,
            content_type=content_type,
        )
        filename_validation_error = _validate_download_extension(
            _extract_extension(resolved_filename),
            expected_kind=expected_kind,
            allowed_extensions=allowed_extensions,
            source="filename",
        )
        if filename_validation_error:
            return {"success": False, "error": filename_validation_error}

        filepath = os.path.join(save_path, resolved_filename)
        downloaded = 0
        max_bytes = _max_download_bytes()
        sha256 = hashlib.sha256()

        with open(filepath, "wb") as handle:
            for chunk in response.iter_content(chunk_size=8192):
                if not chunk:
                    continue
                downloaded += len(chunk)
                if downloaded > max_bytes:
                    handle.close()
                    Path(filepath).unlink(missing_ok=True)
                    return {
                        "success": False,
                        "error": f"File exceeds the {DEFAULT_DOWNLOAD_MAX_FILE_MB} MB size limit",
                    }
                sha256.update(chunk)
                handle.write(chunk)

        digest = sha256.hexdigest()
        logger.info(
            "Downloaded path=%s final_url=%s content_type=%s size=%s sha256=%s source_query=%r",
            filepath,
            final_url,
            content_type,
            downloaded,
            digest,
            source_query,
        )
        return {
            "success": True,
            "path": filepath,
            "filename": resolved_filename,
            "size": downloaded,
            "url": final_url,
            "final_url": final_url,
            "content_type": content_type,
            "mime": content_type,
            "sha256": digest,
            "source_query": source_query,
        }
    except Exception as exc:
        logger.error("Download error: %s", exc)
        return {"success": False, "error": str(exc)}


def find_download_candidates(
    query: str,
    content_kind: str = "file",
    file_ext: Optional[str] = None,
    provider: str = "auto",
    max_results: int = 5,
) -> Dict[str, Any]:
    """Resolve a natural-language query into ranked download candidates."""
    content_kind = (content_kind or "file").strip().lower()
    requested_ext = _extract_extension(file_ext)

    if content_kind == "image":
        search_result = image_search(query, provider=provider, max_results=max_results)
    else:
        search_result = file_search(query, provider=provider, max_results=max_results, file_ext=requested_ext)

    results = search_result.get("results", [])
    candidates = []
    for item in sorted(
        results,
        key=lambda candidate: _candidate_score(
            candidate,
            content_kind=content_kind,
            requested_ext=requested_ext,
        ),
        reverse=True,
    ):
        candidate = {
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "provider": item.get("provider", ""),
            "domain": item.get("domain", ""),
            "file_ext": item.get("file_ext"),
            "mime_hint": item.get("mime_hint"),
            "score": _candidate_score(item, content_kind=content_kind, requested_ext=requested_ext),
            "kind": content_kind,
            "snippet": item.get("snippet", ""),
            "source_query": query,
        }
        if candidate["url"]:
            candidates.append(candidate)

    indexed_candidates = []
    for index, candidate in enumerate(candidates[:max_results], start=1):
        indexed = dict(candidate)
        indexed["index"] = index
        indexed_candidates.append(indexed)

    response = {
        "success": bool(indexed_candidates),
        "query": query,
        "content_kind": content_kind,
        "file_ext": requested_ext,
        "provider_chain": search_result.get("provider_chain", []),
        "candidates": indexed_candidates,
    }
    if not indexed_candidates:
        response["error"] = search_result.get("error", "No download candidates found")
    return response


def download_candidate(candidate: Dict[str, Any], save_path: str = None, filename: str = None) -> Dict[str, Any]:
    """Download one resolved candidate."""
    if not candidate or not candidate.get("url"):
        return {"success": False, "error": "A valid candidate is required"}

    expected_kind = _infer_expected_kind(candidate)
    allowed_extensions = ALLOWED_IMAGE_EXTENSIONS if expected_kind == "image" else ALLOWED_FILE_EXTENSIONS
    result = download_file(
        candidate["url"],
        save_path=save_path,
        filename=filename,
        expected_kind=expected_kind,
        allowed_extensions=allowed_extensions,
        source_query=candidate.get("source_query"),
    )
    if result.get("success"):
        result["candidate"] = candidate
    return result


def download_from_query(
    query: str,
    content_kind: str = "file",
    file_ext: Optional[str] = None,
    auto_download: bool = False,
    max_results: int = 5,
    provider: str = "auto",
) -> Dict[str, Any]:
    """Search for downloadable assets from a query and optionally download the top match."""
    candidate_result = find_download_candidates(
        query=query,
        content_kind=content_kind,
        file_ext=file_ext,
        provider=provider,
        max_results=max_results,
    )
    if candidate_result.get("success"):
        count = len(candidate_result.get("candidates", []))
        candidate_result.setdefault(
            "message",
            f"Found {count} download candidate{'s' if count != 1 else ''}. Say download result 1, 2, or 3 to choose one.",
        )
    if not candidate_result.get("success") or not auto_download:
        return candidate_result

    top_candidate = candidate_result["candidates"][0]
    download_result = download_candidate(top_candidate)
    if not download_result.get("success"):
        return download_result

    return {
        "success": True,
        "query": query,
        "content_kind": content_kind,
        "file_ext": file_ext,
        "candidate": top_candidate,
        "download": download_result,
    }


def download_youtube(url: str, format: str = "mp4", quality: str = "best") -> dict:
    """Download video from YouTube."""
    try:
        import yt_dlp

        save_path = get_download_path()

        ydl_opts = {
            "outtmpl": os.path.join(save_path, "%(title)s.%(ext)s"),
            "format": "best" if quality == "best" else f"best[height<={quality}]",
        }

        if format == "mp3":
            ydl_opts["format"] = "bestaudio/best"
            ydl_opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
            }]

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

        return {
            "success": True,
            "path": filename,
            "title": info.get("title"),
            "url": url,
        }
    except ImportError:
        return {"success": False, "error": "yt-dlp not installed. Run: pip install yt-dlp"}
    except Exception as exc:
        logger.error("YouTube download error: %s", exc)
        return {"success": False, "error": str(exc)}


def set_download_cache(candidates: List[Dict[str, Any]]) -> None:
    """Compatibility wrapper backed by SessionMemory."""
    from backend.core.session_memory import get_session_memory

    normalized = []
    for index, item in enumerate(candidates or [], start=1):
        candidate = dict(item)
        candidate.setdefault("index", index)
        if not candidate.get("url") and candidate.get("href"):
            candidate["url"] = candidate.get("href")
        normalized.append(candidate)

    get_session_memory().remember_download_candidates("", normalized)


def get_download_cache() -> List[Dict[str, Any]]:
    """Return the current download candidate cache."""
    from backend.core.session_memory import get_session_memory

    return list(get_session_memory().last_download_candidates or [])


def download_from_cache(index: Any) -> dict:
    """Download specific result from cache (1-based index)."""
    try:
        index = int(index)
    except (TypeError, ValueError):
        return {"success": False, "error": f"Invalid index: {index}"}

    from backend.core.session_memory import get_session_memory
    mem = get_session_memory()
    cache = mem.last_download_candidates or []

    if not cache:
        return {"success": False, "error": "No recent search results. Search first."}

    idx = max(0, min(index - 1, len(cache) - 1))
    candidate = dict(cache[idx])
    if not candidate.get("url") and candidate.get("href"):
        candidate["url"] = candidate.get("href")

    if not candidate.get("url") and not candidate.get("href"):
        return {"success": False, "error": f"Result {index} has no URL"}

    # Route through download_candidate so expected_kind and allowed_extensions are respected
    return download_candidate(candidate)


