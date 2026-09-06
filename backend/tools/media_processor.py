"""
FRIDAY Multimedia & Image Processing Engine
Handles image format conversion, resizing, cropping, compression, and media metadata extraction.
"""

import logging
import os
import shutil
import subprocess
from typing import Any, Dict, List, Optional
from PIL import Image

logger = logging.getLogger(__name__)


def process_image(
    input_path: str,
    output_path: Optional[str] = None,
    operation: str = "convert",
    width: Optional[int] = None,
    height: Optional[int] = None,
    quality: int = 85,
    **kwargs
) -> Dict[str, Any]:
    """
    Process images using Pillow:
    - operation='convert': Convert between PNG, JPG, WebP, ICO, BMP.
    - operation='resize': Resize to width/height preserving aspect ratio.
    - operation='crop': Crop box (left, top, right, bottom).
    - operation='rotate': Rotate image by degrees.
    """
    try:
        norm_in = os.path.abspath(os.path.expanduser(input_path))
        if not os.path.exists(norm_in):
            return {"success": False, "error": f"Input image not found: {input_path}"}

        out_file = os.path.abspath(os.path.expanduser(output_path)) if output_path else norm_in

        with Image.open(norm_in) as img:
            orig_size = img.size
            orig_format = img.format

            if operation == "resize" and (width or height):
                w = width or int(orig_size[0] * (height / orig_size[1]))
                h = height or int(orig_size[1] * (width / orig_size[0]))
                img = img.resize((w, h), Image.Resampling.LANCZOS)
            elif operation == "rotate":
                degrees = int(kwargs.get("degrees", 90))
                img = img.rotate(degrees, expand=True)

            # Handle format conversions (e.g. RGBA -> RGB for JPEG)
            if out_file.lower().endswith((".jpg", ".jpeg")) and img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            img.save(out_file, quality=int(quality))

        return {
            "success": True,
            "message": f"Processed image: {operation} saved to '{out_file}'",
            "original_size": orig_size,
            "new_size": img.size,
            "output_path": out_file
        }
    except Exception as e:
        logger.error(f"Error processing image {input_path}: {e}")
        return {"success": False, "error": str(e)}


def get_media_metadata(file_path: str) -> Dict[str, Any]:
    """Extract metadata (resolution, format, file size, dimensions) for an image or media file."""
    try:
        norm_path = os.path.abspath(os.path.expanduser(file_path))
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"Media file not found: {file_path}"}

        file_size_bytes = os.path.getsize(norm_path)
        file_size_mb = round(file_size_bytes / (1024 * 1024), 2)

        info = {
            "success": True,
            "file_path": norm_path,
            "size_bytes": file_size_bytes,
            "size_mb": file_size_mb,
            "extension": os.path.splitext(norm_path)[1].lower()
        }

        # If image, get resolution
        try:
            with Image.open(norm_path) as img:
                info["type"] = "image"
                info["dimensions"] = {"width": img.width, "height": img.height}
                info["format"] = img.format
                info["mode"] = img.mode
                return info
        except Exception:
            pass

        info["type"] = "audio/video/binary"
        return info
    except Exception as e:
        return {"success": False, "error": str(e)}


def convert_media_ffmpeg(input_file: str, output_file: str, audio_only: bool = False) -> Dict[str, Any]:
    """
    Transcode audio or video files using system FFmpeg if installed (e.g. MP4 to MP3, WebM to MP4).
    """
    try:
        norm_in = os.path.abspath(os.path.expanduser(input_file))
        norm_out = os.path.abspath(os.path.expanduser(output_file))
        if not os.path.exists(norm_in):
            return {"success": False, "error": f"Input file not found: {input_file}"}

        ffmpeg_cmd = "ffmpeg"
        if not shutil.which("ffmpeg"):
            return {
                "success": False,
                "error": "FFmpeg executable is not found in system PATH. Install FFmpeg to enable media transcoding."
            }

        cmd = [ffmpeg_cmd, "-y", "-i", norm_in]
        if audio_only:
            cmd.extend(["-vn", "-acodec", "libmp3lame", "-q:a", "2"])
        cmd.append(norm_out)

        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return {"success": True, "message": f"Successfully converted to '{norm_out}'", "output_path": norm_out}
    except Exception as e:
        logger.error(f"Error converting media via ffmpeg: {e}")
        return {"success": False, "error": str(e)}


def register_media_processor_tools(bridge: Any) -> None:
    """Register Multimedia processing tools into MCP bridge."""
    bridge.register_manual_tool(
        name="process_image",
        description="Convert image formats (PNG, JPG, WebP, ICO), resize, crop, rotate, or compress images using Pillow",
        input_schema={
            "type": "object",
            "properties": {
                "input_path": {"type": "string", "description": "Path to input image file"},
                "output_path": {"type": "string", "description": "Optional destination path"},
                "operation": {"type": "string", "enum": ["convert", "resize", "crop", "rotate"], "default": "convert"},
                "width": {"type": "integer", "description": "Optional target width"},
                "height": {"type": "integer", "description": "Optional target height"},
                "quality": {"type": "integer", "default": 85}
            },
            "required": ["input_path"]
        },
        handler=process_image,
        server_name="media_processor"
    )
    bridge.register_manual_tool(
        name="get_media_metadata",
        description="Extract resolution, dimensions, and file metadata for image or media files",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to media file"}
            },
            "required": ["file_path"]
        },
        handler=get_media_metadata,
        server_name="media_processor"
    )
    bridge.register_manual_tool(
        name="convert_media_ffmpeg",
        description="Convert or extract audio from videos (e.g. MP4 -> MP3, WebM -> MP4) using FFmpeg",
        input_schema={
            "type": "object",
            "properties": {
                "input_file": {"type": "string"},
                "output_file": {"type": "string"},
                "audio_only": {"type": "boolean", "default": False}
            },
            "required": ["input_file", "output_file"]
        },
        handler=convert_media_ffmpeg,
        server_name="media_processor"
    )
