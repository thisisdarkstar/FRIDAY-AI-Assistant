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
  - launch_app
  - browser_tab_action
  - browser_navigate
  - browser_click
  - browser_wait_media
  - locate_element_vision
escalate: true
---

Choose the flow based on whether the user named a specific browser (`brave`, `chrome`, `edge`, `firefox`):

### Case A: No specific browser named ("open youtube and play <query>")
1. Call `browser_navigate` directly with `url="https://www.youtube.com/results?search_query=<URL-encoded query>"`.
2. Call `browser_click(target="top_video")` to open and start playing the first video result.
3. Optionally call `browser_wait_media()` to verify playback started, then confirm the playing video title.

### Case B: Specific browser named ("open brave and play <query> on youtube", "in chrome play ...")
1. Call `launch_app(app_name="<browser>")` (e.g., `"brave"`, `"chrome"`, `"edge"`, `"firefox"`) so that browser is opened and focused.
2. Call `browser_tab_action(action="new", url="https://www.youtube.com/results?search_query=<URL-encoded query>")` to open the YouTube search results inside that browser window.
3. Call `locate_element_vision(element_description="first YouTube video result title or thumbnail", click=True)` to click the top video result and start playback.
4. Confirm to the user which browser and video were opened.
