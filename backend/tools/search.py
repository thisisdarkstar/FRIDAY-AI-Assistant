"""
Search Tools - Web, YouTube, Wikipedia, News
"""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class SearchManager:
    """All search operations."""
    
    @staticmethod
    def web_search(query: str, max_results: int = 5) -> Dict[str, Any]:
        """Web search using DuckDuckGo."""
        try:
            from ddgs import DDGS
            ddgs = DDGS()
            results = []
            
            for i, result in enumerate(ddgs.text(query, max_results=max_results)):
                if i >= max_results:
                    break
                results.append({
                    "title": result.get("title", ""),
                    "href": result.get("href", ""),
                    "body": result.get("body", "")
                })
            
            return {"success": True, "query": query, "results": results}
        except Exception as e:
            logger.error(f"Search error: {e}")
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def youtube_search(query: str, max_results: int = 5) -> Dict[str, Any]:
        """YouTube search."""
        try:
            from ddgs import DDGS
            ddgs = DDGS()
            results = []
            
            for i, result in enumerate(ddgs.youtube(query, max_results=max_results)):
                if i >= max_results:
                    break
                results.append({
                    "title": result.get("title", ""),
                    "href": result.get("href", ""),
                    "duration": result.get("duration", ""),
                    "channel": result.get("channel", "")
                })
            
            return {"success": True, "query": query, "results": results}
        except Exception as e:
            logger.error(f"YouTube search error: {e}")
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def wikipedia_search(query: str, sentences: int = 3) -> Dict[str, Any]:
        """Wikipedia search."""
        try:
            import wikipedia
            wikipedia.set_lang("en")
            
            page = wikipedia.page(query)
            summary = page.summary[:500] if page.summary else ""
            
            return {
                "success": True,
                "query": query,
                "title": page.title,
                "url": page.url,
                "summary": summary,
            }
        except wikipedia.exceptions.DisambiguationError as e:
            return {"success": False, "error": "Ambiguous", "options": e.options[:5]}
        except wikipedia.exceptions.PageError:
            return {"success": False, "error": "Page not found"}
        except Exception as e:
            logger.error(f"Wikipedia error: {e}")
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def news_search(query: str = "", max_results: int = 5) -> Dict[str, Any]:
        """News search."""
        try:
            from ddgs import DDGS
            ddgs = DDGS()
            results = []
            
            search_query = f"{query} news" if query else "latest news"
            
            for i, result in enumerate(ddgs.news(search_query, max_results=max_results)):
                if i >= max_results:
                    break
                results.append({
                    "title": result.get("title", ""),
                    "url": result.get("url", ""),
                    "source": result.get("source", ""),
                    "date": result.get("date", ""),
                })
            
            return {"success": True, "query": search_query, "results": results}
        except Exception as e:
            logger.error(f"News search error: {e}")
            return {"success": False, "error": str(e)}


# Public API
def web_search(query: str, max_results: int = 5) -> Dict[str, Any]:
    return SearchManager.web_search(query, max_results)

def youtube_search(query: str, max_results: int = 5) -> Dict[str, Any]:
    return SearchManager.youtube_search(query, max_results)

def wikipedia_search(query: str, sentences: int = 3) -> Dict[str, Any]:
    return SearchManager.wikipedia_search(query, sentences)

def news_search(query: str = "", max_results: int = 5) -> Dict[str, Any]:
    return SearchManager.news_search(query, max_results)
