---
name: browser_workflows
description: Multi-step browser navigation, tab management, page interaction, and reading/scrolling inside web browsers.
triggers:
  - browser
  - brave
  - chrome
  - edge
  - firefox
  - open tab
  - new tab
  - close tab
  - website
  - navigate to
  - scroll down
  - scroll up
  - search in browser
tools:
  - launch_app
  - browser_tab_action
  - browser_navigate
  - browser_click
  - browser_scroll
  - close_window
escalate: false
---

1. If the requested browser is not open yet, call `launch_app` with `app_name="brave"` (or the browser the user named: `"chrome"`, `"edge"`, `"firefox"`).
2. To open, close, switch, or refresh tabs, use `browser_tab_action` (`action`: `"new"`, `"close"`, `"next"`, `"prev"`, `"refresh"`, `"reopen"`, `"address_bar"`).
3. To open a URL or search query in the active browser, call `browser_navigate`.
4. To interact with visible links/buttons or scroll a webpage, use `browser_click` and `browser_scroll`.
5. For chained requests ("open X and go to Y and scroll/click Z"), execute the steps sequentially across turns, verifying each tool result before moving to the next step.
