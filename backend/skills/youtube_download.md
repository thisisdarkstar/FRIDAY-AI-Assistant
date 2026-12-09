---
name: youtube_download
description: Download a YouTube video (MP4) or audio track (MP3) by URL, search query, or currently open YouTube tab.
triggers:
  - download youtube
  - download from youtube
  - download video
  - download mp3
  - download audio
  - convert to mp3
  - save youtube
tools:
  - download_youtube
  - download_media_video
  - browser_navigate
  - browser_click
  - browser_get_dom_snapshot
escalate: true
---

1. Determine the target format:
   - Use `format="mp3"` if the user asks for `mp3`, `audio`, `song`, or `music` audio-only; otherwise use `format="mp4"`.
2. Obtain the YouTube video URL (`https://www.youtube.com/watch?v=...` or `youtu.be/...`):
   - **If the user provided a URL**: pass it straight to `download_youtube(url=..., format=...)`.
   - **If the user said "this video" / "current video"**: call `browser_get_dom_snapshot()` to read the active `url`, then pass it to `download_youtube`.
   - **If the user only gave a title/song name** (e.g., "download metamorphosis phonk mp3 from youtube"):
     a. Call `browser_navigate(url="https://www.youtube.com/results?search_query=<URL-encoded query>")`.
     b. Call `browser_click(target="top_video")` so `current_url` becomes the exact `/watch?v=...` URL.
     c. Call `download_youtube(url=<current_url>, format=...)`.
3. If `download_youtube` fails for a non-YouTube site (Twitter/X, Reddit, TikTok), fall back to `download_media_video(url=..., extract_audio_only=(format == "mp3"))`.
4. Report the saved file path (under `~/Downloads/Friday` or `~/Downloads`) and title to the user.
