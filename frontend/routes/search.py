"""Search result and download-result API routes."""

from __future__ import annotations

import logging
from typing import Callable

from flask import Blueprint, jsonify, request

logger = logging.getLogger(__name__)

DispatchTool = Callable[..., dict]
EnsureAgent = Callable[[], object]


def create_search_blueprint(
    dispatch_tool_for_api: DispatchTool,
    ensure_text_agent: EnsureAgent,
) -> Blueprint:
    """Create search/result routes with app dependencies injected."""
    blueprint = Blueprint("search_api", __name__)

    @blueprint.route("/api/search", methods=["POST"])
    def api_search():
        """Execute search and return structured results."""
        try:
            data = request.get_json() or {}
            query = data.get("query", "")
            kind = data.get("kind", "web")
            max_results = data.get("max_results", 5)

            if not query:
                return jsonify({"success": False, "error": "Empty query"}), 400

            logger.info(
                "Search request kind=%s max_results=%s query=%r",
                kind,
                max_results,
                query[:200],
            )

            if kind == "image":
                result = dispatch_tool_for_api("search image_search", query=query, max_results=max_results)
            elif kind == "file":
                result = dispatch_tool_for_api("search file_search", query=query, max_results=max_results)
            elif kind == "video":
                result = dispatch_tool_for_api(
                    "search search",
                    query=query,
                    kind="video",
                    provider="ddg",
                    max_results=max_results,
                )
            else:
                result = dispatch_tool_for_api(
                    "search search",
                    query=query,
                    kind="web",
                    max_results=max_results,
                )

            return jsonify({
                "success": result.get("success", False),
                "query": query,
                "kind": result.get("kind", kind),
                "results": result.get("results", []),
                "count": len(result.get("results", [])),
            })
        except Exception as exc:
            logger.exception("Search API error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/results", methods=["GET"])
    def api_get_results():
        """Get cached search/download results."""
        try:
            from backend.tools.downloader import get_download_cache

            agent = ensure_text_agent()
            search_results = getattr(agent, "_last_search_results", []) or []
            download_results = get_download_cache() or []
            results = search_results if search_results else download_results

            return jsonify({
                "success": True,
                "results": results,
                "count": len(results),
            })
        except Exception as exc:
            logger.exception("Results API error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/results/<int:result_index>/open", methods=["POST"])
    def api_open_result(result_index: int):
        """Open a specific result by index in browser."""
        try:
            from backend.tools.downloader import get_download_cache

            agent = ensure_text_agent()
            results = getattr(agent, "_last_search_results", []) or get_download_cache()

            if not results or result_index < 1 or result_index > len(results):
                return jsonify({"success": False, "error": "Result not found"}), 404

            result = results[result_index - 1]
            url = result.get("href") or result.get("url")

            if url:
                open_result = dispatch_tool_for_api("open_url", url=url)
                if not open_result.get("success"):
                    return jsonify({
                        "success": False,
                        "error": open_result.get("error", "Could not open result"),
                    }), 500
                return jsonify({
                    "success": True,
                    "index": result_index,
                    "title": result.get("title"),
                    "url": url,
                })
            return jsonify({"success": False, "error": "No URL"}), 404
        except Exception as exc:
            logger.exception("Open result API error")
            return jsonify({"success": False, "error": str(exc)}), 500

    @blueprint.route("/api/results/<int:result_index>/download", methods=["POST"])
    def api_download_result(result_index: int):
        """Download a specific result by index."""
        try:
            from backend.tools.downloader import get_download_cache, set_download_cache

            agent = ensure_text_agent()
            search_results = getattr(agent, "_last_search_results", []) or []
            download_results = get_download_cache() or []
            results = search_results or download_results

            if not results or result_index < 1 or result_index > len(results):
                return jsonify({"success": False, "error": "Result not found"}), 404

            if search_results and not download_results:
                set_download_cache(search_results)

            result = dispatch_tool_for_api("download download_from_cache", index=result_index)

            if result.get("success"):
                agent._last_downloaded_path = result.get("path")
                return jsonify({
                    "success": True,
                    "index": result_index,
                    "filename": result.get("filename"),
                    "path": result.get("path"),
                })
            return jsonify({"success": False, "error": result.get("error", "Download failed")}), 500
        except Exception as exc:
            logger.exception("Download result API error")
            return jsonify({"success": False, "error": str(exc)}), 500

    return blueprint

