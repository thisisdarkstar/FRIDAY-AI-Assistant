"""
Download Tools - Download files from URL or YouTube
"""

import os
import logging
import requests
from typing import Optional
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_DOWNLOAD_PATH = os.path.join(os.path.expanduser("~"), "Downloads", "Friday")


def get_download_path() -> str:
    """Get default download path."""
    os.makedirs(DEFAULT_DOWNLOAD_PATH, exist_ok=True)
    return DEFAULT_DOWNLOAD_PATH


def get_filename_from_url(url: str) -> str:
    """Extract filename from URL."""
    from urllib.parse import unquote, urlparse
    path = urlparse(url).path
    filename = os.path.basename(path)
    return unquote(filename) or "download"


def download_file(url: str, save_path: str = None, filename: str = None) -> dict:
    """Download file from URL."""
    try:
        if save_path is None:
            save_path = DEFAULT_DOWNLOAD_PATH
        
        os.makedirs(save_path, exist_ok=True)
        
        if filename is None:
            filename = get_filename_from_url(url)
        
        filepath = os.path.join(save_path, filename)
        
        logger.info(f"Downloading: {url}")
        
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        downloaded = 0
        
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
        
        logger.info(f"Downloaded: {filepath}")
        
        return {
            "success": True,
            "path": filepath,
            "filename": filename,
            "size": downloaded,
            "url": url
        }
        
    except Exception as e:
        logger.error(f"Download error: {e}")
        return {"success": False, "error": str(e)}


def download_youtube(url: str, format: str = "mp4", quality: str = "best") -> dict:
    """Download video from YouTube."""
    try:
        import yt_dlp
        
        save_path = DEFAULT_DOWNLOAD_PATH
        os.makedirs(save_path, exist_ok=True)
        
        ydl_opts = {
            'outtmpl': os.path.join(save_path, '%(title)s.%(ext)s'),
            'format': 'best' if quality == "best" else f'best[height<={quality}]',
        }
        
        if format == "mp3":
            ydl_opts['format'] = 'bestaudio/best'
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
            }]
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
        
        return {
            "success": True,
            "path": filename,
            "title": info.get('title'),
            "url": url
        }
        
    except ImportError:
        return {"success": False, "error": "yt-dlp not installed. Run: pip install yt-dlp"}
    except Exception as e:
        logger.error(f"YouTube download error: {e}")
        return {"success": False, "error": str(e)}
