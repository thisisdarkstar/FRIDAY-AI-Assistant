"""
FRIDAY Semantic Windows UI Automation Tools
Inspects Windows accessibility trees (UIA) and interacts with controls (buttons, inputs, menus, tabs)
without relying on blind coordinate clicking.
"""

import logging
import time
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


def inspect_active_window_controls(max_depth: int = 3) -> Dict[str, Any]:
    """
    Extract the accessibility tree and interactive controls (buttons, text boxes, tabs, checkboxes)
    from the currently active foreground window using Windows UIAutomation.
    """
    try:
        import uiautomation as auto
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
            "window_name": getattr(root, "Name", "Unknown"),
            "control_count": len(controls),
            "controls": controls
        }
    except Exception as e:
        logger.error(f"Error inspecting UI controls: {e}")
        return {"success": False, "error": str(e)}


def click_ui_element_by_name(element_name: str, control_type: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """
    Click a specific named button, tab, or control in the active window by its accessibility Name.
    e.g. element_name='Play', 'Save', 'Submit', 'Search', 'Close'.
    """
    try:
        import uiautomation as auto
        root = auto.GetForegroundControl()
        if not root:
            return {"success": False, "error": "No active window found"}

        clean_name = str(element_name).strip()
        
        # 1. Search for matching control
        target = None
        for child in root.GetChildren():
            if clean_name.lower() in getattr(child, "Name", "").lower():
                target = child
                break

        if not target:
            # Deep search matching control type if provided
            if control_type:
                target = root.Control(searchDepth=4, Name=clean_name, ControlTypeName=control_type)
            else:
                target = root.Control(searchDepth=4, SubName=clean_name)

        if target and target.Exists(maxSearchSeconds=1):
            target.Click()
            return {
                "success": True,
                "grounding_strategy": "uia",
                "message": f"Clicked UI element '{clean_name}' ({getattr(target, 'ControlTypeName', 'Control')})",
                "element_name": clean_name
            }

        # Fallback to OCR visual text detection across the screen if UIA tree doesn't expose it
        try:
            from backend.tools.vision import click_text_on_screen
            ocr_res = click_text_on_screen(text_query=clean_name)
            if ocr_res.get("success"):
                return {
                    "success": True,
                    "grounding_strategy": "ocr_fallback",
                    "message": f"Clicked '{clean_name}' via visual OCR grounding at ({ocr_res.get('clicked_x')}, {ocr_res.get('clicked_y')})",
                    "element_name": clean_name
                }
        except Exception as ocr_err:
            logger.debug(f"OCR fallback failed: {ocr_err}")

        return {"success": False, "error": f"UI element '{clean_name}' not found in active window or visual screen"}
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

        # Search for Edit control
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
    """Register Semantic Windows UIAutomation tools into MCP bridge."""
    bridge.register_manual_tool(
        name="inspect_active_window_controls",
        description="Inspect all accessibility UI controls (buttons, inputs, tabs, lists) in the active window without guessing coordinates",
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
