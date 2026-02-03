"""
Enhanced search functionality for web, images, and files with improved error handling and rate limiting.

This module provides functionality to search the web, images, and files using multiple search engines
with proper rate limiting, retries, and error handling.
"""
import asyncio
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, TypeVar
from urllib.parse import quote_plus

import aiohttp
import warnings
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
# Suppress strict XML parsing warning as we are parsing HTML with some XML-like features potentially
warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

from fake_useragent import UserAgent
from ddgs import DDGS
from tqdm import tqdm

from .models import SearchResult
from .logger import get_logger
from .utils import RateLimiter, fetch_with_retry

# Type variable for generic return types
T = TypeVar('T')

# Configure logger
logger = get_logger(__name__)

# Default request headers to mimic a browser
DEFAULT_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'DNT': '1',
}

@dataclass
class SearchOptions:
    """Configuration options for search operations."""
    max_retries: int = 3
    timeout: int = 30
    rate_limit_delay: float = 1.0  # seconds between requests
    max_concurrent: int = 5  # maximum concurrent requests
    user_agent: Optional[str] = None
    headers: Optional[Dict[str, str]] = None
    
    def __post_init__(self) -> None:
        """Initialize default values."""
        if self.headers is None:
            self.headers = DEFAULT_HEADERS.copy()
        if self.user_agent:
            self.headers['User-Agent'] = self.user_agent

# RateLimiter class removed (used from utils)

class SearchEngine:
    """Base class for search engines."""
    
    def __init__(self, options: Optional[SearchOptions] = None):
        """Initialize search engine with options."""
        self.options = options or SearchOptions()
        # Use RateLimiter from utils (needs explicit instantiation pattern or different args?)
        # utils.RateLimiter takes (max_requests, per_seconds, ...)
        # SearchOptions gives rate_limit_delay (seconds between requests).
        # So per_seconds = rate_limit_delay, max_requests = 1.
        
        self.rate_limiter = RateLimiter(max_requests=1, per_seconds=self.options.rate_limit_delay)
    
    async def search(self, query: str, max_results: int = 10) -> List[SearchResult]:
        """Perform a search.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            
        Returns:
            List of search results
        """
        raise NotImplementedError("Subclasses must implement search()")
    
    async def search_images(self, query: str, max_results: int = 10) -> List[SearchResult]:
        """Search for images.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            
        Returns:
            List of image search results
        """
        raise NotImplementedError("Subclasses must implement search_images()")
    
    async def search_files(self, query: str, file_types: Optional[List[str]] = None, 
                          max_results: int = 10) -> List[SearchResult]:
        """Search for files.
        
        Args:
            query: Search query string
            file_types: List of file extensions to search for (e.g., ['pdf', 'docx'])
            max_results: Maximum number of results to return
            
        Returns:
            List of file search results
        """
        raise NotImplementedError("Subclasses must implement search_files()")

class DuckDuckGoSearch(SearchEngine):
    """DuckDuckGo search engine implementation."""
    
    def __init__(self, options: Optional[SearchOptions] = None):
        """Initialize DuckDuckGo search engine."""
        super().__init__(options)
        self.ddgs = DDGS()
    
    async def search(self, query: str, max_results: int = 10) -> List[SearchResult]:
        """Search DuckDuckGo for web results.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            
        Returns:
            List of search results
        """
        try:
            await self.rate_limiter.wait()
            results = []
            
            # Use synchronous DDGS in a thread pool
            loop = asyncio.get_event_loop()
            ddgs_results = await loop.run_in_executor(
                None, 
                lambda: list(self.ddgs.text(query, max_results=max_results))
            )
            
            for idx, result in enumerate(ddgs_results, 1):
                results.append(SearchResult(
                    title=result.get('title', '').strip(),
                    url=result.get('href', ''),
                    snippet=result.get('body', '').strip(),
                    source='duckduckgo',
                    metadata={'rank': idx}
                ))
                
            logger.info(f"DuckDuckGo search for '{query}' returned {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"DuckDuckGo search failed for '{query}': {str(e)}")
            return []
    
    async def search_images(self, query: str, max_results: int = 10) -> List[SearchResult]:
        """Search DuckDuckGo for images.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            
        Returns:
            List of image search results
        """
        try:
            await self.rate_limiter.wait()
            results = []
            
            # Use synchronous DDGS in a thread pool
            loop = asyncio.get_event_loop()
            ddgs_results = await loop.run_in_executor(
                None, 
                lambda: list(self.ddgs.images(query, max_results=max_results))
            )
            
            for idx, result in enumerate(ddgs_results, 1):
                results.append(SearchResult(
                    title=result.get('title', '').strip(),
                    url=result.get('image', ''),
                    image_url=result.get('thumbnail', ''),
                    source='duckduckgo',
                    # result_type='image', # result_type is not in SearchResult model
                    # rank=idx # rank is not in SearchResult model but seems useful, assuming it was added or I should ignore it. 
                    # Checking models.py... SearchResult has: title, url, source, snippet, image_url, file_type, metadata.
                    # It does NOT have rank or result_type. I will map them to metadata or ignore.
                    metadata={'rank': idx, 'type': 'image'}
                ))
            
            logger.info(f"DuckDuckGo image search for '{query}' returned {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"DuckDuckGo image search failed for '{query}': {str(e)}")
            return []

    async def search_files(self, query: str, file_types: Optional[List[str]] = None, 
                          max_results: int = 10) -> List[SearchResult]:
        """Search DuckDuckGo for files."""
        if file_types:
            query += ' ' + ' OR '.join([f'filetype:{ext}' for ext in file_types])
            
        try:
             # Re-use search logic but parse as files
            results = await self.search(query, max_results)
            for result in results:
                # Add file type info
                ext = Path(result.url).suffix
                if ext:
                    result.file_type = ext[1:].lower()
            return results
        except Exception as e:
            logger.error(f"DuckDuckGo file search failed: {e}")
            return []

class BingSearch(SearchEngine):
    """Bing search engine implementation."""
    
    BASE_URL = "https://www.bing.com"
    
    async def _make_request(self, url: str, params: Optional[Dict[str, Any]] = None) -> Optional[str]:
        """Make an HTTP request with retries and rate limiting."""
        headers = self.options.headers or {}
        await self.rate_limiter.wait()
        
        response = await fetch_with_retry(
            url, 
            params=params, 
            headers=headers, 
            timeout=aiohttp.ClientTimeout(total=self.options.timeout),
            max_retries=self.options.max_retries
        )
        
        if response:
            return await response.text()
        return None
    
    async def search(self, query: str, max_results: int = 10) -> List[SearchResult]:
        """Search Bing for web results.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            
        Returns:
            List of search results
        """
        try:
            search_url = f"{self.BASE_URL}/search"
            params = {
                'q': query,
                'count': max_results,
                'first': 1,
                'format': 'rss'
            }
            
            html = await self._make_request(search_url, params)
            if not html:
                return []
                
            soup = BeautifulSoup(html, 'html.parser')
            results = []
            
            for idx, item in enumerate(soup.select('li.b_algo'), 1):
                if idx > max_results:
                    break
                    
                title_elem = item.find('h2')
                link_elem = title_elem.find('a') if title_elem else None
                snippet_elem = item.find('p')
                
                if not (title_elem and link_elem):
                    continue
                    
                results.append(SearchResult(
                    title=title_elem.get_text(strip=True),
                    url=link_elem.get('href', ''),
                    snippet=snippet_elem.get_text(strip=True) if snippet_elem else '',
                    source='bing',
                    metadata={'rank': idx}
                ))
                
            logger.info(f"Bing search for '{query}' returned {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Bing search failed for '{query}': {str(e)}")
            return []
    
    async def search_images(self, query: str, max_results: int = 10) -> List[SearchResult]:
        """Search Bing for images.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            
        Returns:
            List of image search results
        """
        try:
            search_url = f"{self.BASE_URL}/images/search"
            params = {
                'q': query,
                'qft': '+filterui:imagesize-large',  # Filter for larger images
                'form': 'IRFLTR',
                'first': 1,
                'count': max_results
            }
            
            html = await self._make_request(search_url, params)
            if not html:
                return []
                
            soup = BeautifulSoup(html, 'html.parser')
            results = []
            
            # Bing's image results are loaded via JavaScript, so we need to look for the data structure
            for idx, img in enumerate(soup.select('img.mimg'), 1):
                if idx > max_results:
                    break
                    
                img_url = img.get('src') or img.get('data-src')
                if not img_url:
                    continue
                    
                # Convert relative URLs to absolute
                if img_url.startswith('//'):
                    img_url = 'https:' + img_url
                elif img_url.startswith('/'):
                    img_url = self.BASE_URL + img_url
                
                results.append(SearchResult(
                    title=f"Image result {idx} for '{query}'",
                    url=img_url,
                    source='bing',
                    metadata={'rank': idx, 'type': 'image'}
                ))
                
            logger.info(f"Bing image search for '{query}' returned {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Bing image search failed for '{query}': {str(e)}")
            return []

    async def search_files(self, query: str, file_types: Optional[List[str]] = None, 
                          max_results: int = 10) -> List[SearchResult]:
        """Search Bing for files.
        
        Args:
            query: Search query string
            file_types: List of file extensions to search for
            max_results: Maximum number of results to return
            
        Returns:
            List of file search results
        """
        try:
            if file_types:
                # Construct filetype filter
                ft_filter = " OR ".join([f"filetype:{ft}" for ft in file_types])
                query = f"{query} ({ft_filter})"
            
            # Use standard web search
            results = await self.search(query, max_results)
            
            # Enrich results with file type
            from urllib.parse import urlparse
            for result in results:
                path = Path(urlparse(result.url).path)
                if path.suffix:
                    result.file_type = path.suffix[1:].lower()
                    
            return results
            
        except Exception as e:
            logger.error(f"Bing file search failed for '{query}': {str(e)}")
            return []

class SearchManager:
    """Manages multiple search engines and aggregates results."""
    
    def __init__(self, engines: Optional[List[str]] = None, options: Optional[SearchOptions] = None):
        """Initialize search manager with specified engines.
        
        Args:
            engines: List of search engines to use ('duckduckgo', 'bing')
            options: Search options
        """
        self.options = options or SearchOptions()
        self.engines: Dict[str, SearchEngine] = {}
        
        # Initialize requested engines
        engines = engines or ['duckduckgo', 'bing']
        
        if 'duckduckgo' in engines:
            self.engines['duckduckgo'] = DuckDuckGoSearch(self.options)
        if 'bing' in engines:
            self.engines['bing'] = BingSearch(self.options)
    
    async def search(self, query: str, max_results: int = 10) -> List[SearchResult]:
        """Search across all configured engines and aggregate results."""
        if not self.engines:
            logger.warning("No search engines configured")
            return []
        
        tasks = [
            engine.search(query, max_results)
            for engine in self.engines.values()
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Flatten and deduplicate results
        all_results: List[SearchResult] = []
        seen_urls = set()
        
        for engine_results in results:
            if isinstance(engine_results, Exception):
                logger.error(f"Search error: {str(engine_results)}")
                continue
                
            for result in engine_results:
                if result.url and result.url not in seen_urls:
                    all_results.append(result)
                    seen_urls.add(result.url)
        
        return all_results[:max_results]
    
    async def search_images(self, query: str, max_results: int = 10) -> List[SearchResult]:
        """Search for images across all configured engines."""
        if not self.engines:
            logger.warning("No search engines configured")
            return []
        
        tasks = [
            engine.search_images(query, max_results)
            for engine in self.engines.values()
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Flatten and deduplicate results
        all_results: List[SearchResult] = []
        seen_urls = set()
        
        for engine_results in results:
            if isinstance(engine_results, Exception):
                logger.error(f"Image search error: {str(engine_results)}")
                continue
                
            for result in engine_results:
                if result.url and result.url not in seen_urls:
                    all_results.append(result)
                    seen_urls.add(result.url)
        
        # Sort by rank if available in metadata, otherwise keep order
        all_results.sort(key=lambda x: (x.metadata or {}).get('rank', float('inf')))
        return all_results[:max_results]

    async def search_files(self, query: str, file_types: Optional[List[str]] = None,
                          max_results: int = 10) -> List[SearchResult]:
        """Search for files across all configured engines."""
        if not self.engines:
            logger.warning("No search engines configured")
            return []
        
        tasks = [
            engine.search_files(query, file_types, max_results)
            for engine in self.engines.values()
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Flatten and deduplicate results
        all_results: List[SearchResult] = []
        seen_urls = set()
        
        for engine_results in results:
            if isinstance(engine_results, Exception):
                logger.error(f"File search error: {str(engine_results)}")
                continue
                
            for result in engine_results:
                if result.url and result.url not in seen_urls:
                    all_results.append(result)
                    seen_urls.add(result.url)
        
        return all_results[:max_results]

# Convenience functions
def create_search_manager(engines: Optional[List[str]] = None, **kwargs) -> SearchManager:
    """Create a search manager with specified engines and options."""
    options = SearchOptions(**kwargs)
    return SearchManager(engines=engines, options=options)

async def search(query: str, max_results: int = 10, **kwargs) -> List[SearchResult]:
    """Search the web using default search engines."""
    async with create_search_manager(**kwargs) as manager:
        return await manager.search(query, max_results)

async def search_images(query: str, max_results: int = 10, **kwargs) -> List[SearchResult]:
    """Search for images using default search engines."""
    async with create_search_manager(**kwargs) as manager:
        return await manager.search_images(query, max_results)

async def search_files(query: str, file_types: Optional[List[str]] = None, 
                       max_results: int = 10, **kwargs) -> List[SearchResult]:
    """Search for files using default search engines."""
    async with create_search_manager(**kwargs) as manager:
        return await manager.search_files(query, file_types, max_results)

# Add async context manager support to SearchManager
# Add async context manager support to SearchManager
# For an async context manager, __aenter__ must be an async function (or return an awaitable).
# Since lambda self: self is not async and doesn't return an awaitable, 'async with' fails.
async def _aenter(self):
    return self

async def _aexit(self, exc_type, exc_val, exc_tb):
    pass

SearchManager.__aenter__ = _aenter
SearchManager.__aexit__ = _aexit

