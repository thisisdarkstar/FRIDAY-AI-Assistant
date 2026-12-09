---
name: screen_and_ui_control
description: Inspect the screen or multi-monitor layout and click UI elements or on-screen text accurately.
triggers:
  - on screen
  - analyze screen
  - what is on my screen
  - all screens
  - other screens
  - second screen
  - third screen
  - 2nd screen
  - 3rd screen
  - second monitor
  - other monitor
  - click the button
  - click on
  - right click
  - double click
tools:
  - analyze_screen
  - click_ui_element_by_name
  - click_text_on_screen
  - locate_element_vision
  - click_mouse
  - double_click_mouse
  - right_click_mouse
escalate: false
---

1. For screen/monitor inspection queries, always call `analyze_screen` (never invent `inspect_monitors` or `analyze_monitors`):
   - `"all screens"` / `"all monitors"`: `analyze_screen(prompt=..., all_monitors=True)`
   - `"other screens"` / `"other monitors"`: `analyze_screen(prompt=..., exclude_primary=True)`
   - `"second screen"` / `"2nd monitor"`: `analyze_screen(prompt=..., monitor_index=1)` (`0` = first/primary, `1` = second, `2` = third)
2. Prefer semantic/OCR targeting over raw coordinates when clicking:
   - Try `click_ui_element_by_name` (`element_name=...`) for standard desktop buttons, menus, and controls.
   - Try `click_text_on_screen` (`text_query=...`) when targeting visible text labels.
   - Use `locate_element_vision` (`element_description=...`, `click=True`) if UIA and OCR cannot find a custom/graphical target.
3. Only call `click_mouse`, `double_click_mouse`, or `right_click_mouse` once you have verified coordinates.
