"""
Web page and file fetching functionality with async support.
"""
import os
import aiohttp
import logging
from pathlib import Path
from typing import Optional, Dict, Union
from urllib.parse import urlparse, urljoin
from datetime import datetime

from bs4 import BeautifulSoup
from tqdm.asyncio import tqdm

from .models import WebPage
from .utils import fetch_with_retry, get_session

logger = logging.getLogger(__name__)

async def fetch_webpage(url: str, timeout: int = 30, headers: Optional[Dict[str, str]] = None) -> Optional[WebPage]:
    """
    Fetch a web page and extract relevant information asynchronously.
    
    Args:
        url: URL of the web page to fetch
        timeout: Request timeout in seconds
        headers: Optional custom headers
        
    Returns:
        WebPage object with page content and metadata, or None if fetch failed
    """
    try:
        response = await fetch_with_retry(
            url, 
            timeout=aiohttp.ClientTimeout(total=timeout), 
            headers=headers
        )
        
        if not response:
            return None
        
        # Read content (ensure text is read)
        html_content = await response.text()
        
        # Parse the HTML content
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Extract title
        title = soup.title.string if soup.title else ''
        
        # Extract meta description
        description = ''
        meta_desc = soup.find('meta', attrs={'name': 'description'}) or \
                   soup.find('meta', attrs={'property': 'og:description'})
        if meta_desc and meta_desc.get('content'):
            description = meta_desc['content'].strip()
            
        # Extract main content
        main_content = ''
        main_tag = soup.find('main') or soup.find('article') or soup.find('div', class_='content')
        if main_tag:
            main_content = main_tag.get_text(' ', strip=True)
        else:
            body = soup.find('body')
            if body:
                main_content = body.get_text(' ', strip=True)
        
        # Extract links
        links = []
        for a in soup.find_all('a', href=True):
            href = a['href']
            full_url = urljoin(url, href)
            links.append({'url': full_url, 'text': a.get_text(strip=True)})
        
        return WebPage(
            url=url,
            title=title,
            content=main_content,
            status_code=response.status,
            headers=dict(response.headers),
            description=description,
            content_type=response.headers.get('content-type', ''),
            links=links
        )
        
    except Exception as e:
        logger.error(f"Failed to fetch {url}: {str(e)}")
        return None

async def download_file(
    url: str, 
    save_dir: Union[str, Path] = None, 
    filename: str = None, 
    chunk_size: int = 8192,
    timeout: int = 60,
    headers: Optional[Dict[str, str]] = None
) -> Optional[Path]:
    """
    Download a file from a URL to the specified directory asynchronously.
    
    Args:
        url: URL of the file to download
        save_dir: Directory to save the file (default: current directory)
        filename: Name to save the file as (default: extract from URL)
        chunk_size: Size of chunks to download at a time
        timeout: Request timeout in seconds
        headers: Optional custom headers
        
    Returns:
        Path to the downloaded file, or None if download failed
    """
    try:
        # Ensure save directory exists
        save_dir = Path(save_dir or '.').resolve()
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # Get filename from URL if not provided
        if not filename:
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path) or 'downloaded_file'
        
        filepath = save_dir / filename
        
        # Fetch with retry but get response object back
        response = await fetch_with_retry(
            url, 
            timeout=aiohttp.ClientTimeout(total=timeout), 
            headers=headers
        )
        
        if not response:
            return None
            
        # Get total file size for progress bar
        total_size = int(response.headers.get('content-length', 0))
        
        # Initialize progress bar
        progress_bar = tqdm(
            total=total_size, 
            unit='iB', 
            unit_scale=True,
            desc=f"Downloading {filename}",
            leave=False
        )
        
        # Save file in chunks
        with open(filepath, 'wb') as f:
            while True:
                chunk = await response.content.read(chunk_size)
                if not chunk:
                    break
                f.write(chunk)
                progress_bar.update(len(chunk))
        
        progress_bar.close()
        
        # Verify download if size is known
        if total_size != 0 and progress_bar.n != total_size:
            logger.error(f"Download incomplete: {progress_bar.n} bytes downloaded, expected {total_size}")
            filepath.unlink(missing_ok=True)
            return None
            
        logger.info(f"Successfully downloaded {filepath}")
        return filepath
            
    except Exception as e:
        logger.error(f"Failed to download {url}: {str(e)}")
        # Clean up partially downloaded file if it exists
        if 'filepath' in locals() and filepath.exists():
            filepath.unlink(missing_ok=True)
        return None

async def download_image(
    url: str, 
    save_dir: Union[str, Path] = None, 
    filename: str = None, 
    **kwargs
) -> Optional[Path]:
    """
    Download an image from a URL with proper image handling asynchronously.
    
    Args:
        url: URL of the image to download
        save_dir: Directory to save the image
        filename: Optional filename (without extension)
        **kwargs: Additional arguments to pass to download_file()
        
    Returns:
        Path to the downloaded image, or None if download failed
    """
    # Extract file extension from URL if not provided in filename
    if not filename:
        parsed_url = urlparse(url)
        ext = os.path.splitext(parsed_url.path)[1].lower()
        if not ext or len(ext) > 5:  # If no extension or too long, use jpg as default
            ext = '.jpg'
        filename = f"image_{int(datetime.now().timestamp())}{ext}"
    
    # Ensure filename has an image extension
    if not any(filename.lower().endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']):
        filename += '.jpg'
    
    # Set default save directory if not provided
    if save_dir is None:
        save_dir = Path(__file__).parent / 'downloads' / 'images'
    
    return await download_file(url, save_dir=save_dir, filename=filename, **kwargs)
