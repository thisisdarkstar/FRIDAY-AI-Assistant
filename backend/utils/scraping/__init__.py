"""
Web Scraping Utilities

This package provides utilities for web scraping, including:
- Web search (DuckDuckGo, Bing)
- Image search and download
- File search and download
- Web page content extraction
"""

from .search import search, search_images, search_files
# Alias search to search_web for backward compatibility (note: it is now async)
search_web = search
from .fetcher import fetch_webpage, download_file, download_image
from .models import SearchResult, WebPage
from .utils import close_session

__all__ = [
    'search',
    'search_web',
    'search_images',
    'search_files',
    'fetch_webpage',
    'download_file',
    'download_image',
    'SearchResult',
    'WebPage',
    'close_session'
]
