"""
Search Tools - normalized multi-provider search across free providers.
"""

from __future__ import annotations

import json
import logging
import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import lru_cache
from cachetools import cached, TTLCache
from typing import Any, Dict, Iterable, List, Optional
from urllib.parse import quote_plus, urlparse, urlsplit, urlunsplit

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

SEARCH_DEFAULT_PROVIDER = os.getenv("SEARCH_DEFAULT_PROVIDER", "auto").strip().lower() or "auto"
SEARCH_PROVIDER_PRIORITY = os.getenv("SEARCH_PROVIDER_PRIORITY", "ddg,bing")
SEARCH_MAX_RESULTS_DEFAULT = int(os.getenv("SEARCH_MAX_RESULTS_DEFAULT", "5"))

REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    )
}

IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp", "bmp", "svg", "avif"}
FILE_EXTENSIONS = {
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

SUPPORTED_PROVIDERS = {
    "web": ("ddg", "bing"),
    "image": ("ddg", "bing"),
    "file": ("ddg", "bing"),
    "news": ("ddg",),
    "video": ("ddg",),
}

AUTHORITY_DOMAINS: Dict[str, int] = {
    "wikipedia.org": 15,
    "github.com": 12,
    "stackoverflow.com": 10,
    "medium.com": 8,
    "docs.python.org": 15,
    "docs.microsoft.com": 12,
    "developer.mozilla.org": 12,
    "www.python.org": 10,
    "www.javascript.com": 10,
    "w3schools.com": 8,
    "tutorialspoint.com": 7,
    "geeksforgeeks.org": 7,
}


def _safe_int(value: Any, default: int) -> int:
    try:
        return max(1, int(value))
    except (TypeError, ValueError):
        return default


def _collapse_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()


def _normalize_kind(kind: str) -> str:
    normalized = _collapse_whitespace((kind or "web").lower())
    aliases = {
        "images": "image",
        "pictures": "image",
        "files": "file",
        "docs": "file",
        "documents": "file",
        "videos": "video",
    }
    return aliases.get(normalized, normalized or "web")


@lru_cache(maxsize=1)
def _parse_provider_priority(raw_priority: str) -> List[str]:
    providers = [
        provider.strip().lower()
        for provider in (raw_priority or "").split(",")
        if provider.strip()
    ]
    return providers or ["ddg", "bing"]


def _provider_chain(provider: Optional[str], kind: str) -> List[str]:
    supported = SUPPORTED_PROVIDERS.get(kind, SUPPORTED_PROVIDERS["web"])
    requested = (provider or SEARCH_DEFAULT_PROVIDER or "auto").strip().lower()

    if requested in {"auto", "google"}:
        ordered = [item for item in _parse_provider_priority(SEARCH_PROVIDER_PRIORITY) if item in supported]
        return ordered or list(supported)

    return [requested] if requested in supported else []


def _canonical_url(url: str) -> str:
    if not url:
        return ""
    parts = urlsplit(url.strip())
    path = parts.path.rstrip("/")
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, parts.query, ""))


def _extract_domain(url: str) -> str:
    if not url:
        return ""
    return urlparse(url).netloc.lower()


def _extract_file_ext(url: str) -> Optional[str]:
    if not url:
        return None
    path = urlparse(url).path.lower()
    if "." not in path:
        return None
    ext = path.rsplit(".", 1)[-1].strip()
    return ext or None


def _normalize_mime_hint(kind: str, file_ext: Optional[str], raw_mime: Optional[str] = None) -> Optional[str]:
    if raw_mime:
        return raw_mime
    if file_ext in IMAGE_EXTENSIONS:
        return f"image/{file_ext if file_ext != 'jpg' else 'jpeg'}"
    if kind == "file" and file_ext == "pdf":
        return "application/pdf"
    return None


def _compose_search_query(query: str, kind: str, site: Optional[str], file_ext: Optional[str]) -> str:
    parts = [_collapse_whitespace(query)]
    if site:
        parts.append(f"site:{site.strip()}")
    if kind == "file" and file_ext:
        parts.append(f"filetype:{file_ext.strip().lstrip('.')}")
    return _collapse_whitespace(" ".join(part for part in parts if part))


def _normalize_result(
    *,
    title: str,
    url: str,
    snippet: str,
    provider: str,
    kind: str,
    mime_hint: Optional[str] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    normalized_url = url.strip()
    file_ext = _extract_file_ext(normalized_url)
    result = {
        "title": _collapse_whitespace(title) or normalized_url or "Untitled result",
        "url": normalized_url,
        "href": normalized_url,
        "snippet": _collapse_whitespace(snippet),
        "body": _collapse_whitespace(snippet),
        "provider": provider,
        "kind": kind,
        "domain": _extract_domain(normalized_url),
        "file_ext": file_ext,
        "mime_hint": _normalize_mime_hint(kind, file_ext, mime_hint),
    }
    if extra:
        result.update(extra)
    return result


def _dedupe_results(results: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen: set[str] = set()
    deduped: List[Dict[str, Any]] = []
    for result in results:
        key = _canonical_url(result.get("url", "")) or (
            f"{result.get('domain', '')}|{result.get('title', '').lower()}"
        )
        if not key or key in seen:
            continue
        seen.add(key)
        deduped.append(result)
    return deduped


def _score_result(result: Dict[str, Any], *, kind: str, file_ext: Optional[str], site: Optional[str], provider_rank: int) -> int:
    score = 100 - provider_rank
    title = (result.get("title") or "").lower()
    snippet = (result.get("snippet") or "").lower()
    domain = (result.get("domain") or "").lower()
    detected_ext = (result.get("file_ext") or "").lower()
    mime_hint = (result.get("mime_hint") or "").lower()
    url = (result.get("url") or "").lower()

    if site and site.lower() in domain:
        score += 10

    # Domain authority boost (official/trusted sources rank higher)
    for auth_domain, auth_score in AUTHORITY_DOMAINS.items():
        if auth_domain in domain:
            score += auth_score
            break

    if kind == "image":
        if detected_ext in IMAGE_EXTENSIONS:
            score += 20
        if mime_hint.startswith("image/"):
            score += 15
        if any(word in title or word in snippet for word in ("image", "photo", "picture", "wallpaper")):
            score += 3
        if detected_ext and detected_ext not in IMAGE_EXTENSIONS:
            score -= 15
    elif kind == "file":
        if detected_ext:
            score += 16
        if mime_hint and not mime_hint.startswith("text/html"):
            score += 6
        if file_ext and detected_ext == file_ext:
            score += 22
        elif file_ext and detected_ext and detected_ext != file_ext:
            score -= 10
        if any(word in url for word in ("download", "file", "attachment")):
            score += 3
        if not detected_ext and mime_hint.startswith("text/html"):
            score -= 20
    else:
        if detected_ext in FILE_EXTENSIONS | IMAGE_EXTENSIONS:
            score -= 4

    return score


class SearchManager:
    """Unified search manager with normalized result shapes."""

    @staticmethod
    def search(
        query: str,
        kind: str = "web",
        provider: Optional[str] = None,
        max_results: Optional[int] = None,
        site: Optional[str] = None,
        file_ext: Optional[str] = None,
        safe_search: str = "moderate",
    ) -> Dict[str, Any]:
        query = _collapse_whitespace(query)
        kind = _normalize_kind(kind)
        file_ext = (file_ext or "").strip().lower().lstrip(".") or None
        max_results = _safe_int(max_results, SEARCH_MAX_RESULTS_DEFAULT)

        if not query:
            return {
                "success": False,
                "query": query,
                "kind": kind,
                "provider_chain": [],
                "results": [],
                "error": "Query is required",
            }

        provider_chain = _provider_chain(provider, kind)
        if not provider_chain:
            return {
                "success": False,
                "query": query,
                "kind": kind,
                "provider_chain": [],
                "results": [],
                "error": f"No supported providers for kind '{kind}'",
            }

        aggregated: List[Dict[str, Any]] = []
        errors: List[str] = []

        with ThreadPoolExecutor(max_workers=min(len(provider_chain), 3)) as executor:
            future_map = {
                executor.submit(
                    SearchManager._run_provider,
                    provider_name,
                    query=query,
                    kind=kind,
                    max_results=max_results,
                    site=site,
                    file_ext=file_ext,
                    safe_search=safe_search,
                ): provider_name
                for provider_name in provider_chain
            }

            for future in as_completed(future_map):
                provider_name = future_map[future]
                try:
                    provider_results = future.result()
                    aggregated.extend(provider_results)
                except Exception as exc:
                    logger.warning("%s search failed for %s: %s", provider_name, kind, exc)
                    errors.append(f"{provider_name}: {exc}")

        deduped = _dedupe_results(aggregated)
        ranked = sorted(
            deduped,
            key=lambda item: _score_result(
                item,
                kind=kind,
                file_ext=file_ext,
                site=site,
                provider_rank=provider_chain.index(item.get("provider", provider_chain[-1])),
            ),
            reverse=True,
        )[:max_results]

        response = {
            "success": bool(ranked),
            "query": query,
            "kind": kind,
            "provider_chain": provider_chain,
            "results": ranked,
        }
        if not ranked:
            response["error"] = "; ".join(errors) if errors else "No results found"
        return response

    @staticmethod
    def _run_provider(
        provider: str,
        *,
        query: str,
        kind: str,
        max_results: int,
        site: Optional[str],
        file_ext: Optional[str],
        safe_search: str,
    ) -> List[Dict[str, Any]]:
        if provider == "ddg":
            return SearchManager._search_ddg(
                query=query,
                kind=kind,
                max_results=max_results,
                site=site,
                file_ext=file_ext,
                safe_search=safe_search,
            )
        if provider == "bing":
            return SearchManager._search_bing(
                query=query,
                kind=kind,
                max_results=max_results,
                site=site,
                file_ext=file_ext,
                safe_search=safe_search,
            )
        raise ValueError(f"Unsupported provider: {provider}")

    @staticmethod
    def _search_ddg(
        *,
        query: str,
        kind: str,
        max_results: int,
        site: Optional[str],
        file_ext: Optional[str],
        safe_search: str,
    ) -> List[Dict[str, Any]]:
        from ddgs import DDGS

        ddgs = DDGS()
        search_query = _compose_search_query(query, kind, site, file_ext)
        results: List[Dict[str, Any]] = []

        if kind == "web":
            raw_results = ddgs.text(search_query, max_results=max_results)
            for item in raw_results:
                results.append(
                    _normalize_result(
                        title=item.get("title", ""),
                        url=item.get("href", "") or item.get("url", ""),
                        snippet=item.get("body", ""),
                        provider="ddg",
                        kind="web",
                    )
                )
        elif kind == "image":
            raw_results = ddgs.images(search_query, max_results=max_results, safesearch=safe_search)
            for item in raw_results:
                image_url = item.get("image") or item.get("url") or item.get("thumbnail") or ""
                results.append(
                    _normalize_result(
                        title=item.get("title", "") or item.get("source", ""),
                        url=image_url,
                        snippet=item.get("source", "") or item.get("body", ""),
                        provider="ddg",
                        kind="image",
                        extra={"source_url": item.get("url", "")},
                    )
                )
        elif kind == "news":
            raw_results = ddgs.news(search_query or "latest news", max_results=max_results)
            for item in raw_results:
                results.append(
                    _normalize_result(
                        title=item.get("title", ""),
                        url=item.get("url", ""),
                        snippet=item.get("body", "") or item.get("excerpt", ""),
                        provider="ddg",
                        kind="news",
                        extra={
                            "source": item.get("source", ""),
                            "date": item.get("date", ""),
                        },
                    )
                )
        elif kind == "video":
            raw_results = ddgs.youtube(search_query, max_results=max_results)
            for item in raw_results:
                results.append(
                    _normalize_result(
                        title=item.get("title", ""),
                        url=item.get("href", "") or item.get("url", ""),
                        snippet=item.get("channel", ""),
                        provider="ddg",
                        kind="video",
                        extra={
                            "duration": item.get("duration", ""),
                            "channel": item.get("channel", ""),
                        },
                    )
                )
        elif kind == "file":
            raw_results = ddgs.text(search_query, max_results=max_results)
            for item in raw_results:
                results.append(
                    _normalize_result(
                        title=item.get("title", ""),
                        url=item.get("href", "") or item.get("url", ""),
                        snippet=item.get("body", ""),
                        provider="ddg",
                        kind="file",
                    )
                )
        else:
            raise ValueError(f"Unsupported DDG kind: {kind}")

        return [item for item in results if item.get("url")]

    @staticmethod
    def _search_bing(
        *,
        query: str,
        kind: str,
        max_results: int,
        site: Optional[str],
        file_ext: Optional[str],
        safe_search: str,
    ) -> List[Dict[str, Any]]:
        del safe_search  # Bing HTML parsing uses the public SERP only.

        search_query = _compose_search_query(query, kind, site, file_ext)
        if kind == "image":
            return SearchManager._search_bing_images(search_query, max_results=max_results)
        return SearchManager._search_bing_web(search_query, max_results=max_results, kind=kind)

    @staticmethod
    def _search_bing_web(query: str, *, max_results: int, kind: str) -> List[Dict[str, Any]]:
        url = f"https://www.bing.com/search?q={quote_plus(query)}"
        response = requests.get(url, headers=REQUEST_HEADERS, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        results: List[Dict[str, Any]] = []
        for item in soup.select("li.b_algo"):
            if len(results) >= max_results:
                break

            link = item.select_one("h2 a")
            if not link:
                continue

            snippet_node = item.select_one(".b_caption p") or item.select_one("p")
            results.append(
                _normalize_result(
                    title=link.get_text(" ", strip=True),
                    url=link.get("href", ""),
                    snippet=snippet_node.get_text(" ", strip=True) if snippet_node else "",
                    provider="bing",
                    kind=kind,
                )
            )

        return [item for item in results if item.get("url")]

    @staticmethod
    def _search_bing_images(query: str, *, max_results: int) -> List[Dict[str, Any]]:
        url = f"https://www.bing.com/images/search?q={quote_plus(query)}"
        response = requests.get(url, headers=REQUEST_HEADERS, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        results: List[Dict[str, Any]] = []

        for item in soup.select("a.iusc"):
            if len(results) >= max_results:
                break

            payload = item.get("m", "")
            metadata: Dict[str, Any] = {}
            if payload:
                try:
                    metadata = json.loads(payload)
                except json.JSONDecodeError:
                    metadata = {}

            image_url = metadata.get("murl") or metadata.get("imgurl") or item.get("href", "")
            source_url = metadata.get("purl") or metadata.get("surl") or ""
            title = item.get("aria-label") or metadata.get("t") or metadata.get("title") or ""
            snippet = metadata.get("s") or _extract_domain(source_url)

            if not image_url:
                continue

            results.append(
                _normalize_result(
                    title=title,
                    url=image_url,
                    snippet=snippet,
                    provider="bing",
                    kind="image",
                    extra={"source_url": source_url},
                )
            )

        return results

    @staticmethod
    def wikipedia_search(query: str, sentences: int = 3) -> Dict[str, Any]:
        """Wikipedia search remains a dedicated encyclopedia lookup."""
        try:
            import wikipedia
        except ImportError:
            return {"success": False, "error": "wikipedia package not installed - run: pip install wikipedia"}

        try:
            wikipedia.set_lang("en")
            page = wikipedia.page(query)
            summary = wikipedia.summary(query, sentences=sentences)

            return {
                "success": True,
                "query": query,
                "title": page.title,
                "url": page.url,
                "summary": summary[:500] if summary else "",
            }
        except wikipedia.exceptions.DisambiguationError as exc:
            return {"success": False, "error": "Ambiguous", "options": exc.options[:5]}
        except wikipedia.exceptions.PageError:
            return {"success": False, "error": "Page not found"}
        except Exception as exc:
            logger.error("Wikipedia error: %s", exc)
            return {"success": False, "error": str(exc)}


def search(
    query: str,
    kind: str = "web",
    provider: Optional[str] = None,
    max_results: Optional[int] = None,
    site: Optional[str] = None,
    file_ext: Optional[str] = None,
    safe_search: str = "moderate",
) -> Dict[str, Any]:
    return SearchManager.search(
        query=query,
        kind=kind,
        provider=provider,
        max_results=max_results,
        site=site,
        file_ext=file_ext,
        safe_search=safe_search,
    )


def web_search(query: str, max_results: Optional[int] = None, provider: Optional[str] = None) -> Dict[str, Any]:
    return search(query, kind="web", provider=provider, max_results=max_results)


def bing_search(query: str, kind: str = "web", max_results: Optional[int] = None) -> Dict[str, Any]:
    return search(query, kind=kind, provider="bing", max_results=max_results)


def image_search(
    query: str,
    max_results: Optional[int] = None,
    provider: Optional[str] = None,
    site: Optional[str] = None,
    safe_search: str = "moderate",
) -> Dict[str, Any]:
    return search(
        query,
        kind="image",
        provider=provider,
        max_results=max_results,
        site=site,
        safe_search=safe_search,
    )


def file_search(
    query: str,
    max_results: Optional[int] = None,
    provider: Optional[str] = None,
    site: Optional[str] = None,
    file_ext: Optional[str] = None,
) -> Dict[str, Any]:
    return search(
        query,
        kind="file",
        provider=provider,
        max_results=max_results,
        site=site,
        file_ext=file_ext,
    )


def youtube_search(query: str, max_results: Optional[int] = None) -> Dict[str, Any]:
    return search(query, kind="video", provider="ddg", max_results=max_results)


def youtube_search_and_open(query: str, max_results: Optional[int] = None) -> Dict[str, Any]:
    """Search YouTube and open results page in browser."""
    import webbrowser
    
    result = search(query, kind="video", provider="ddg", max_results=max_results)
    
    if result.get("success") and result.get("results"):
        # Open YouTube search page in browser with results
        search_url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"
        webbrowser.open(search_url)
        
        return {
            "success": True,
            "query": query,
            "kind": "youtube",
            "url": search_url,
            "results": result.get("results", [])[:5],
            "message": f"Opened YouTube search for '{query}' in browser",
        }
    
    return {
        "success": False,
        "error": result.get("error", "No YouTube results found"),
    }


@cached(cache=TTLCache(maxsize=128, ttl=300))
def wikipedia_search(query: str, sentences: int = 3) -> Dict[str, Any]:
    return SearchManager.wikipedia_search(query, sentences)


def news_search(query: str = "", max_results: Optional[int] = None) -> Dict[str, Any]:
    search_query = query or "latest news"
    return search(search_query, kind="news", provider="ddg", max_results=max_results)

def open_search_result(result_ref: str) -> Dict[str, Any]:
    """Open a search result from the last search by index (e.g. '1', 'first')."""
    from backend.core.session_memory import get_session_memory
    import webbrowser
    
    mem = get_session_memory()
    results = mem.last_search_results
    if not results:
        return {"success": False, "error": "No search results found to open."}
    
    # Map word-indices to numbers
    idx_map = {"first": 0, "1st": 0, "1": 0, "second": 1, "2nd": 1, "2": 1, "third": 2, "3rd": 2, "3": 2}
    
    ref = result_ref.lower().strip()
    idx = -1
    
    if ref in idx_map:
        idx = idx_map[ref]
    else:
        # Try to find a number in the string
        nums = re.findall(r'\d+', ref)
        if nums:
            idx = int(nums[0]) - 1
            
    if 0 <= idx < len(results):
        url = results[idx].get("url")
        if url:
            webbrowser.open(url)
            return {"success": True, "url": url, "message": f"Opening result {idx+1}: {results[idx].get('title')}"}
            
    return {"success": False, "error": f"Could not find result '{result_ref}' in the last {len(results)} results."}
