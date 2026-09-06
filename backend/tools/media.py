"""
FRIDAY Screen Recording & Multimedia Tools
Provides:
1. Screen recording (to .mp4 via PyAV / Pillow)
2. Background screen recording start/stop
3. Universal Video & Audio media downloader via yt-dlp
4. Audio recording from microphone
"""

import asyncio
import logging
import os
import threading
import time
from typing import Any, Dict, Optional
from PIL import ImageGrab

logger = logging.getLogger(__name__)

# Global state for background screen recording
_screen_recorder_thread = None
_screen_recorder_running = False
_screen_recorder_output_path = None


def record_screen(duration_seconds: int = 10, output_path: Optional[str] = None, fps: int = 15) -> Dict[str, Any]:
    """
    Record desktop screen for a specific duration in seconds and save to .mp4 or .avi.
    Uses Pillow + PyAV (FFmpeg) for ultra-fast native video encoding.
    """
    try:
        import av
        import numpy as np

        if not output_path:
            videos_dir = os.path.join(os.path.expanduser("~"), "Videos", "FRIDAY_Recordings")
            os.makedirs(videos_dir, exist_ok=True)
            output_path = os.path.join(videos_dir, f"screen_record_{int(time.time())}.mp4")
        else:
            output_path = os.path.abspath(os.path.expanduser(output_path))
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

        logger.info(f"[Media] Starting screen recording for {duration_seconds}s at {fps} FPS -> {output_path}")

        # Capture first frame to determine screen resolution
        init_frame = ImageGrab.grab()
        width, height = init_frame.size

        # PyAV video container setup
        container = av.open(output_path, mode="w")
        stream = container.add_stream("libx264" if "mp4" in output_path else "mpeg4", rate=fps)
        stream.width = width
        stream.height = height
        stream.pix_fmt = "yuv420p"

        total_frames = int(duration_seconds * fps)
        frame_interval = 1.0 / fps

        for i in range(total_frames):
            frame_start = time.time()
            img = ImageGrab.grab()
            img_np = np.array(img)

            # Convert RGB to AVVideoFrame
            frame = av.VideoFrame.from_ndarray(img_np, format="rgb24")
            for packet in stream.encode(frame):
                container.mux(packet)

            elapsed = time.time() - frame_start
            sleep_time = max(0.0, frame_interval - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)

        # Flush encoder
        for packet in stream.encode():
            container.mux(packet)
        container.close()

        file_size = os.path.getsize(output_path)
        logger.info(f"[Media] Screen recording completed: {output_path} ({file_size:,} bytes)")
        return {
            "success": True,
            "path": output_path,
            "duration_seconds": duration_seconds,
            "fps": fps,
            "size_bytes": file_size,
            "message": f"Screen recording saved to '{output_path}' ({duration_seconds}s, {file_size:,} bytes)"
        }

    except Exception as e:
        logger.error(f"[Media] Screen recording error: {e}")
        return {"success": False, "error": str(e)}


def start_screen_recording(output_path: Optional[str] = None, fps: int = 15) -> Dict[str, Any]:
    """Start continuous screen recording in the background until stop_screen_recording is called."""
    global _screen_recorder_thread, _screen_recorder_running, _screen_recorder_output_path

    if _screen_recorder_running:
        return {"success": False, "error": "Screen recording is already active in background"}

    try:
        import av
        import numpy as np

        if not output_path:
            videos_dir = os.path.join(os.path.expanduser("~"), "Videos", "FRIDAY_Recordings")
            os.makedirs(videos_dir, exist_ok=True)
            output_path = os.path.join(videos_dir, f"screen_record_bg_{int(time.time())}.mp4")
        else:
            output_path = os.path.abspath(os.path.expanduser(output_path))
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

        _screen_recorder_output_path = output_path
        _screen_recorder_running = True

        def _bg_worker():
            try:
                init_frame = ImageGrab.grab()
                width, height = init_frame.size
                container = av.open(output_path, mode="w")
                stream = container.add_stream("libx264" if "mp4" in output_path else "mpeg4", rate=fps)
                stream.width = width
                stream.height = height
                stream.pix_fmt = "yuv420p"
                frame_interval = 1.0 / fps

                while _screen_recorder_running:
                    t0 = time.time()
                    img = ImageGrab.grab()
                    img_np = np.array(img)
                    frame = av.VideoFrame.from_ndarray(img_np, format="rgb24")
                    for packet in stream.encode(frame):
                        container.mux(packet)
                    dt = time.time() - t0
                    slp = max(0.0, frame_interval - dt)
                    if slp > 0:
                        time.sleep(slp)

                for packet in stream.encode():
                    container.mux(packet)
                container.close()
            except Exception as ex:
                logger.error(f"[Media] Background screen recording worker error: {ex}")

        _screen_recorder_thread = threading.Thread(target=_bg_worker, daemon=True)
        _screen_recorder_thread.start()

        return {
            "success": True,
            "status": "recording",
            "output_path": output_path,
            "message": f"Background screen recording started -> '{output_path}'"
        }
    except Exception as e:
        _screen_recorder_running = False
        return {"success": False, "error": str(e)}


def stop_screen_recording() -> Dict[str, Any]:
    """Stop active background screen recording and finalize output video file."""
    global _screen_recorder_thread, _screen_recorder_running, _screen_recorder_output_path

    if not _screen_recorder_running:
        return {"success": False, "error": "No active screen recording to stop"}

    _screen_recorder_running = False
    if _screen_recorder_thread:
        _screen_recorder_thread.join(timeout=5.0)

    out_p = _screen_recorder_output_path
    size = os.path.getsize(out_p) if out_p and os.path.exists(out_p) else 0

    return {
        "success": True,
        "status": "stopped",
        "output_path": out_p,
        "size_bytes": size,
        "message": f"Screen recording finalized at '{out_p}' ({size:,} bytes)"
    }


# --- Universal Media & Video Downloader (yt-dlp) ---

def download_media_video(url: str, output_directory: Optional[str] = None, extract_audio_only: bool = False) -> Dict[str, Any]:
    """
    Download video or audio from YouTube, Twitter/X, Reddit, TikTok, or 1000+ web platforms via yt-dlp.
    """
    try:
        import yt_dlp

        if not output_directory:
            downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        else:
            downloads_dir = os.path.abspath(os.path.expanduser(output_directory))
        os.makedirs(downloads_dir, exist_ok=True)

        ydl_opts = {
            "outtmpl": os.path.join(downloads_dir, "%(title)s.%(ext)s"),
            "quiet": True,
            "no_warnings": True,
        }

        if extract_audio_only:
            ydl_opts["format"] = "bestaudio/best"
            ydl_opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }]
        else:
            ydl_opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"

        logger.info(f"[Media] Downloading media from {url} via yt-dlp...")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get("title", "downloaded_media")
            filename = ydl.prepare_filename(info)
            if extract_audio_only:
                filename = os.path.splitext(filename)[0] + ".mp3"

        return {
            "success": True,
            "title": title,
            "url": url,
            "path": filename,
            "message": f"Successfully downloaded '{title}' to '{filename}'"
        }
    except Exception as e:
        logger.error(f"[Media] yt-dlp download error: {e}")
        return {"success": False, "error": str(e), "url": url}


def register_media_tools(bridge: Any) -> None:
    """Register screen recording and multimedia tools into MCP bridge."""
    bridge.register_manual_tool(
        name="record_screen",
        description="Record desktop screen for N seconds to an MP4 video file",
        input_schema={
            "type": "object",
            "properties": {
                "duration_seconds": {"type": "integer", "default": 10, "description": "Recording duration in seconds"},
                "output_path": {"type": "string", "description": "Optional output .mp4 file path"},
                "fps": {"type": "integer", "default": 15, "description": "Frames per second"}
            }
        },
        handler=record_screen,
        server_name="media"
    )

    bridge.register_manual_tool(
        name="start_screen_recording",
        description="Start recording the computer screen in the background",
        input_schema={
            "type": "object",
            "properties": {
                "output_path": {"type": "string", "description": "Optional output .mp4 file path"}
            }
        },
        handler=start_screen_recording,
        server_name="media"
    )

    bridge.register_manual_tool(
        name="stop_screen_recording",
        description="Stop active screen recording and save the video file",
        input_schema={"type": "object", "properties": {}},
        handler=stop_screen_recording,
        server_name="media"
    )

    bridge.register_manual_tool(
        name="download_media_video",
        description="Download online video or audio from YouTube, Twitter, Reddit, etc. using yt-dlp",
        input_schema={
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Video or audio URL (e.g. YouTube, Twitter)"},
                "extract_audio_only": {"type": "boolean", "default": False, "description": "If true, extracts MP3 audio only"},
                "output_directory": {"type": "string", "description": "Optional destination folder (defaults to Downloads)"}
            },
            "required": ["url"]
        },
        handler=download_media_video,
        server_name="media"
    )
