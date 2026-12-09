---
name: window_and_app_workflows
description: Multi-step app launching, closing/switching apps or browsers, snapping windows, and managing browser tabs.
triggers:
  - close chrome and
  - close edge and
  - close brave and
  - open in brave
  - open in chrome
  - open in edge
  - reopen all
  - closed tabs
  - snap window
  - side by side
tools:
  - close_window
  - close_browser_tab
  - launch_app
  - focus_window
  - snap_window
  - browser_tab_action
escalate: true
---

1. For **"close X and open Y"** (e.g., `"Close Chrome and open Brave browser"`):
   - First call `close_window(title_keyword="chrome")` (or `close_browser_tab` if only a site/tab like `"youtube"` was requested).
   - Then call `launch_app(app_name="brave")`.
2. For **"open <site> in <browser>"** (e.g., `"open YouTube in Brave"`):
   - First call `launch_app(app_name="<browser>")` so that browser is active.
   - Then call `browser_tab_action(action="new", url="https://<site>.com")`.
3. For **"reopen closed tab(s)"**:
   - Ensure the target browser is focused via `focus_window` if named, then call `browser_tab_action(action="reopen")`.
4. For **"snap X left and Y right"** (or side-by-side layouts):
   - Launch/focus each window and call `snap_window(title_keyword=..., position="left"|"right", monitor_index=...)`.
