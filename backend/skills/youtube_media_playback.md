---
name: youtube_media_playback
description: Open YouTube (optionally in a specific browser like Brave, Chrome, Edge, or Firefox), search for a song/video/genre, and play the top result.
triggers:
  - open youtube and play
  - youtube and play
  - play on youtube
  - search youtube and play
  - watch on youtube
  - and play
tools:
  - play_music
  - launch_app
  - browser_tab_action
  - browser_navigate
  - browser_click
  - browser_wait_media
  - locate_element_vision
escalate: true
---

Choose the flow based on whether the user named a specific browser (`brave`, `chrome`, `edge`, `firefox`):

### Case A: Playing a requested video/song directly on YouTube (with or without a named browser)
1. Prefer `play_music(query="<song or video title>", platform="youtube", browser="<optional browser>")` — it resolves the top YouTube video URL directly and starts playback in the user's browser (`brave`, `chrome`, `edge`, `firefox`, or system default).
2. Only fall back to `browser_navigate` + `browser_click(target="top_video")` if interactive browser-agent control or visual selection from search results is specifically needed.

### Case B: Interactive multi-step playback inside a named browser
1. Call `launch_app(app_name="<browser>")` (e.g., `"brave"`, `"chrome"`, `"edge"`, `"firefox"`) so that browser is opened and focused.
2. Call `play_music(query="<query>", platform="youtube", browser="<browser>")` (or `browser_tab_action(action="new", url=...)` + `locate_element_vision` if selecting a non-top result).
3. Confirm to the user which browser and video were opened.
