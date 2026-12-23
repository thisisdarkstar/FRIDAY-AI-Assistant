"""
FRIDAY Semantic Windows UI Automation Tools.
Inspects Windows accessibility trees (UIA) and interacts with controls (buttons, inputs, menus, tabs)
without relying on blind coordinate clicking.
Integrated with persistent Windows Probe sidecar for sub-20ms control queries and Visual Guide Mode.
"""

import asyncio
import logging
import time
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


def _safe_broadcast(event_type: str, data: Dict[str, Any]):
    """Safely broadcast event over WebSocket without crashing sync execution."""
    try:
        from backend.server.websocket_manager import ws_manager
        loop = None
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            pass

        if loop and loop.is_running():
            asyncio.create_task(ws_manager.broadcast(event_type, data))
        else:
            asyncio.run(ws_manager.broadcast(event_type, data))
    except Exception as e:
        logger.debug(f"[UIA] Broadcast notice: {e}")


def inspect_active_window_controls(max_depth: int = 3) -> Dict[str, Any]:
    """
    Extract the accessibility tree and interactive controls (buttons, text boxes, tabs, checkboxes)
    from the currently active foreground window using the persistent Windows probe sidecar,
    falling back to Python uiautomation if unavailable.
    """
    # 1. Try persistent Windows probe sidecar for sub-20ms cached inspection
    try:
        from backend.tools.windows_probe import windows_probe
        res = windows_probe.list_controls(max_controls=80, budget_ms=600)
        if res.get("elements") is not None:
            elements = res.get("elements", [])
            formatted = []
            for el in elements:
                r = el.get("rect")
                bbox = [r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]] if r else None
                formatted.append({
                    "id": el.get("id"),
                    "name": el.get("name", ""),
                    "type": el.get("type", "Control"),
                    "automation_id": el.get("automationId", ""),
                    "bounding_box": bbox,
                })
            return {
                "success": True,
                "provider": "probe_sidecar",
                "control_count": len(formatted),
                "controls": formatted,
                "ms": res.get("ms", 0)
            }
    except Exception as probe_err:
        logger.debug(f"[UIA] Probe list_controls fallback: {probe_err}")

    # 2. Fallback to python uiautomation (initialize COM on worker threads)
    try:
        import uiautomation as auto
        with auto.UIAutomationInitializerInThread():
            root = auto.GetForegroundControl()
            if not root:
                return {"success": False, "error": "No active foreground window detected"}

            controls = []

            def _traverse(control, depth=0):
                if depth > max_depth or len(controls) >= 50:
                    return
                name = getattr(control, "Name", "")
                ctl_type = getattr(control, "ControlTypeName", "")
                auto_id = getattr(control, "AutomationId", "")
                is_enabled = getattr(control, "IsEnabled", True)

                if name or ctl_type in ("ButtonControl", "EditControl", "TabItemControl", "CheckBoxControl"):
                    rect = getattr(control, "BoundingRectangle", None)
                    controls.append({
                        "name": name,
                        "type": ctl_type,
                        "automation_id": auto_id,
                        "is_enabled": is_enabled,
                        "depth": depth,
                        "bounding_box": [rect.left, rect.top, rect.right, rect.bottom] if rect else None
                    })

                for child in control.GetChildren():
                    _traverse(child, depth + 1)

            _traverse(root, depth=0)
            return {
                "success": True,
                "provider": "uiautomation_fallback",
                "window_name": getattr(root, "Name", "Unknown"),
                "control_count": len(controls),
                "controls": controls
            }
    except Exception as e:
        logger.error(f"Error inspecting UI controls: {e}")
        return {"success": False, "error": str(e)}


def guide_user_step(
    instruction: str,
    element_name: Optional[str] = None,
    control_type: Optional[str] = None,
    bounding_box: Optional[List[int]] = None,
    note: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Provide interactive on-screen visual guidance (Co-Pilot Guide Mode).
    Highlights and points to a specific button or control in the active window without hijacking
    the user's mouse. Renders a spotlight pointer and instructional banner on the HUD.
    """
    target_info = None
    target_rect = None

    # If explicit bounding box provided
    if bounding_box and len(bounding_box) == 4:
        target_rect = {
            "x": int(bounding_box[0]),
            "y": int(bounding_box[1]),
            "w": int(bounding_box[2] - bounding_box[0]),
            "h": int(bounding_box[3] - bounding_box[1])
        }
        target_info = {
            "name": element_name or "Target Area",
            "type": control_type or "BoundingBox",
            "rect": target_rect
        }

    # Otherwise search by name using the persistent probe
    if not target_rect and element_name:
        try:
            from backend.tools.windows_probe import windows_probe
            found = windows_probe.find_control(name=element_name, control_type=control_type)
            if found.get("element"):
                el = found["element"]
                target_info = {
                    "id": el.get("id"),
                    "name": el.get("name", element_name),
                    "type": el.get("type", control_type or "Control"),
                    "rect": el.get("rect")
                }
                target_rect = el.get("rect")
        except Exception as probe_err:
            logger.debug(f"[UIA Guide] Probe find failed: {probe_err}")

    # Fallback search with uiautomation if probe didn't resolve rect
    if not target_rect and element_name:
        try:
            import uiautomation as auto
            root = auto.GetForegroundControl()
            if root:
                clean_name = str(element_name).strip()
                target = None
                for child in root.GetChildren():
                    if clean_name.lower() in getattr(child, "Name", "").lower():
                        target = child
                        break
                if not target:
                    target = root.Control(searchDepth=4, SubName=clean_name)
                if target and target.Exists(maxSearchSeconds=1):
                    r = getattr(target, "BoundingRectangle", None)
                    if r:
                        target_rect = {"x": r.left, "y": r.top, "w": r.width(), "h": r.height()}
                        target_info = {
                            "name": getattr(target, "Name", clean_name),
                            "type": getattr(target, "ControlTypeName", "Control"),
                            "rect": target_rect
                        }
        except Exception as uia_err:
            logger.debug(f"[UIA Guide] uiautomation search fallback note: {uia_err}")

    # Broadcast guidance event to HUD
    broadcast_data = {
        "instruction": instruction,
        "target": target_info,
        "rect": target_rect,
        "note": note or ""
    }
    _safe_broadcast("guide_target", broadcast_data)

    return {
        "success": True,
        "mode": "guide",
        "instruction": instruction,
        "target": target_info,
        "bounding_box": [target_rect["x"], target_rect["y"], target_rect["x"] + target_rect["w"], target_rect["y"] + target_rect["h"]] if target_rect else None,
        "note": note or "Visual spotlight broadcasted to desktop HUD."
    }


def click_ui_element_by_name(
    element_name: Optional[str] = None,
    control_type: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Click a specific named button, tab, or control in the active window by its accessibility Name.
    e.g. element_name='Play', 'Save', 'Submit', 'Search', 'Close'.
    """
    raw_name = element_name if element_name is not None else (kwargs.get("name") or kwargs.get("target") or "")
    clean_name = str(raw_name).strip()
    if not clean_name:
        return {"success": False, "error": "element_name is required"}

    # Fast-path click using probe find + coordinate click
    try:
        from backend.tools.windows_probe import windows_probe
        found = windows_probe.find_control(name=clean_name, control_type=control_type)
        if found.get("element"):
            r = found["element"].get("rect")
            if r and r.get("w", 0) > 0 and r.get("h", 0) > 0:
                cx = r["x"] + r["w"] // 2
                cy = r["y"] + r["h"] // 2
                import pyautogui
                pyautogui.click(cx, cy)
                return {
                    "success": True,
                    "provider": "probe_click",
                    "message": f"Clicked '{clean_name}'.",
                    "element_name": clean_name,
                    "coordinates": [cx, cy],
                }
    except Exception as probe_click_err:
        logger.debug(f"[UIA] Probe click fallback: {probe_click_err}")

    # Fallback to direct UIAutomation pattern invoke
    try:
        import uiautomation as auto
        root = auto.GetForegroundControl()
        if not root:
            return {"success": False, "error": "No active window found"}

        target = None
        for child in root.GetChildren():
            if clean_name.lower() in getattr(child, "Name", "").lower():
                target = child
                break

        if not target:
            if control_type:
                target = root.Control(searchDepth=4, Name=clean_name, ControlTypeName=control_type)
            else:
                target = root.Control(searchDepth=4, SubName=clean_name)

        if target and target.Exists(maxSearchSeconds=1):
            target.Click()
            return {
                "success": True,
                "message": f"Clicked UI element '{clean_name}' ({getattr(target, 'ControlTypeName', 'Control')})",
                "element_name": clean_name
            }

        return {"success": False, "error": f"UI element '{clean_name}' not found in active window"}
    except Exception as e:
        logger.error(f"Error clicking UI element: {e}")
        return {"success": False, "error": str(e)}


def set_ui_text_field(field_name_or_id: str, text: str, **kwargs) -> Dict[str, Any]:
    """
    Directly set text into a named Edit/Input field in the active window using UIAutomation ValuePattern.
    """
    try:
        import uiautomation as auto
        root = auto.GetForegroundControl()
        if not root:
            return {"success": False, "error": "No active window found"}

        clean_field = str(field_name_or_id).strip()
        clean_text = str(text)

        target = root.EditControl(searchDepth=4, SubName=clean_field)
        if not target.Exists(maxSearchSeconds=1):
            target = root.Control(searchDepth=4, AutomationId=clean_field)

        if target and target.Exists(maxSearchSeconds=1):
            pattern = target.GetValuePattern()
            if pattern:
                pattern.SetValue(clean_text)
            else:
                target.Click()
                target.SendKeys(clean_text)
            return {"success": True, "message": f"Set text into field '{clean_field}'"}

        return {"success": False, "error": f"Input field '{clean_field}' not found in active window"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_focused_ui_control() -> Dict[str, Any]:
    """Inspect which control currently has keyboard focus in the operating system."""
    try:
        import uiautomation as auto
        focused = auto.GetFocusedControl()
        if not focused:
            return {"success": False, "error": "No focused control detected"}

        rect = getattr(focused, "BoundingRectangle", None)
        return {
            "success": True,
            "name": getattr(focused, "Name", ""),
            "control_type": getattr(focused, "ControlTypeName", ""),
            "automation_id": getattr(focused, "AutomationId", ""),
            "is_enabled": getattr(focused, "IsEnabled", True),
            "bounding_box": [rect.left, rect.top, rect.right, rect.bottom] if rect else None
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def register_uia_tools(bridge: Any) -> None:
    """Register Semantic Windows UIAutomation and Co-Pilot Guide tools into MCP bridge."""
    bridge.register_manual_tool(
        name="inspect_active_window_controls",
        description="Inspect all accessibility UI controls (buttons, inputs, tabs, lists) in the active window with exact screen bounding coordinates",
        input_schema={
            "type": "object",
            "properties": {
                "max_depth": {"type": "integer", "default": 3, "description": "Maximum tree traversal depth"}
            }
        },
        handler=inspect_active_window_controls,
        server_name="uia"
    )
    bridge.register_manual_tool(
        name="guide_user_step",
        description="Provide on-screen visual guidance (Co-Pilot Guide Mode). Highlights and points to a button/control on the screen with an arrow/spotlight without taking over the mouse.",
        input_schema={
            "type": "object",
            "properties": {
                "instruction": {"type": "string", "description": "Short imperative instruction (e.g. 'Click the File menu in the top left')"},
                "element_name": {"type": "string", "description": "Name or text of the UI control to highlight"},
                "control_type": {"type": "string", "description": "Optional control type (Button, MenuItem, TabItem, Edit)"},
                "note": {"type": "string", "description": "Optional note or warning (e.g. 'This will save your project')"}
            },
            "required": ["instruction"]
        },
        handler=guide_user_step,
        server_name="uia"
    )
    bridge.register_manual_tool(
        name="click_ui_element_by_name",
        description="Click a named button, tab, or control in the active window (e.g. 'Play', 'Save', 'Submit', 'Search')",
        input_schema={
            "type": "object",
            "properties": {
                "element_name": {"type": "string", "description": "Name or text of the UI element to click"},
                "control_type": {"type": "string", "description": "Optional control type (ButtonControl, TabItemControl, etc.)"}
            },
            "required": ["element_name"]
        },
        handler=click_ui_element_by_name,
        server_name="uia"
    )
    bridge.register_manual_tool(
        name="set_ui_text_field",
        description="Directly input text into a named input/edit field in the active window using UIAutomation ValuePattern",
        input_schema={
            "type": "object",
            "properties": {
                "field_name_or_id": {"type": "string", "description": "Name or AutomationId of the text field"},
                "text": {"type": "string", "description": "Text to insert into the field"}
            },
            "required": ["field_name_or_id", "text"]
        },
        handler=set_ui_text_field,
        server_name="uia"
    )
    bridge.register_manual_tool(
        name="get_focused_ui_control",
        description="Get information about the control that currently holds system keyboard focus",
        input_schema={"type": "object", "properties": {}},
        handler=get_focused_ui_control,
        server_name="uia"
    )
    from backend.tools.som import show_numbered_controls, click_control_number
    bridge.register_manual_tool(
        name="show_numbered_controls",
        description="Overlay Set-of-Mark numbered badges (1..48) on interactive controls in the active window for accurate visual grounding.",
        input_schema={
            "type": "object",
            "properties": {
                "max_controls": {"type": "integer", "description": "Maximum number of controls to label (default 48)"},
                "duration_ms": {"type": "integer", "description": "Overlay display duration in milliseconds (default 8000)"},
            },
        },
        handler=show_numbered_controls,
        server_name="uia"
    )
    bridge.register_manual_tool(
        name="click_control_number",
        description="Click a control by its Set-of-Mark tag number from show_numbered_controls after verifying the active window did not change.",
        input_schema={
            "type": "object",
            "properties": {
                "tag": {"type": "integer", "description": "Tag number (1..48) shown on screen"},
            },
            "required": ["tag"],
        },
        handler=click_control_number,
        server_name="uia"
    )
