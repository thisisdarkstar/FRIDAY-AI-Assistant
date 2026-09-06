"""
FRIDAY GUI & System Automation Tools
Full mouse clicks, typing, keyboard hotkeys, cursor tracking, drag-and-drop, and high-level messaging automation.
"""

import logging
import os
import re
import time
import urllib.parse
from typing import Any, Dict, List, Optional, Union
import pyautogui
import pyperclip

logger = logging.getLogger(__name__)

# Configure PyAutoGUI safety & responsiveness
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0.02

KEY_ALIASES = {
    "control": "ctrl",
    "windows": "win",
    "cmd": "win",
    "command": "win",
    "super": "win",
    "escape": "esc",
    "return": "enter",
    "ret": "enter",
    "del": "delete",
    "alt_l": "alt",
    "alt_r": "alt",
    "ctrl_l": "ctrl",
    "ctrl_r": "ctrl",
}


def _normalize_key(key: str) -> str:
    """Normalize common keyboard key name variations."""
    k = str(key).strip().lower()
    return KEY_ALIASES.get(k, k)


def _parse_keys_input(raw: Any) -> List[str]:
    """Parse various LLM input formats into a list of key names."""
    if isinstance(raw, list):
        return [_normalize_key(k) for k in raw if k]
    if isinstance(raw, str):
        # Format: "ctrl+k", "ctrl+alt+del", "ctrl, k"
        parts = re.split(r'[\+,\s]+', raw.strip())
        return [_normalize_key(p) for p in parts if p]
    return []


# --- Mouse Automation ---

def click_mouse(
    x: Optional[int] = None,
    y: Optional[int] = None,
    clicks: int = 1,
    button: str = "left",
    **kwargs
) -> Dict[str, Any]:
    """Click mouse at current position or specified (x, y) screen coordinates."""
    try:
        x_val = x if x is not None else kwargs.get("x_pos")
        y_val = y if y is not None else kwargs.get("y_pos")
        btn = button.lower() if button else "left"

        if x_val is not None and y_val is not None:
            pyautogui.click(x=int(x_val), y=int(y_val), clicks=clicks, button=btn)
            msg = f"Clicked {btn} button at ({x_val}, {y_val}) {clicks} time(s)"
        else:
            pyautogui.click(clicks=clicks, button=btn)
            cur_x, cur_y = pyautogui.position()
            msg = f"Clicked {btn} button at cursor ({cur_x}, {cur_y}) {clicks} time(s)"
        return {"success": True, "message": msg}
    except Exception as e:
        logger.error(f"Error clicking mouse: {e}")
        return {"success": False, "error": str(e)}


def double_click_mouse(x: Optional[int] = None, y: Optional[int] = None, **kwargs) -> Dict[str, Any]:
    """Double-click mouse at current position or (x, y) coordinates."""
    return click_mouse(x=x, y=y, clicks=2, button="left", **kwargs)


def right_click_mouse(x: Optional[int] = None, y: Optional[int] = None, **kwargs) -> Dict[str, Any]:
    """Right-click mouse at current position or (x, y) coordinates."""
    return click_mouse(x=x, y=y, clicks=1, button="right", **kwargs)


def move_mouse(x: int, y: int, duration: float = 0.2, **kwargs) -> Dict[str, Any]:
    """Smoothly move mouse cursor to (x, y) coordinates."""
    try:
        pyautogui.moveTo(int(x), int(y), duration=float(duration))
        return {"success": True, "message": f"Moved mouse to ({x}, {y})"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def drag_mouse(
    start_x: int,
    start_y: int,
    end_x: int,
    end_y: int,
    duration: float = 0.5,
    button: str = "left"
) -> Dict[str, Any]:
    """Drag mouse cursor from start coordinates to end coordinates."""
    try:
        pyautogui.moveTo(int(start_x), int(start_y))
        pyautogui.dragTo(int(end_x), int(end_y), duration=float(duration), button=button)
        return {"success": True, "message": f"Dragged from ({start_x}, {start_y}) to ({end_x}, {end_y})"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_mouse_position() -> Dict[str, Any]:
    """Get current mouse cursor position and primary display resolution."""
    try:
        pos_x, pos_y = pyautogui.position()
        screen_w, screen_h = pyautogui.size()
        return {
            "success": True,
            "x": pos_x,
            "y": pos_y,
            "screen_width": screen_w,
            "screen_height": screen_h
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Keyboard & Text Automation ---

def type_text(
    text: Optional[str] = None,
    press_enter: bool = False,
    use_clipboard: bool = False,
    **kwargs
) -> Dict[str, Any]:
    """Type or paste text into the active application window."""
    try:
        val = text if text is not None else kwargs.get("message", kwargs.get("content", kwargs.get("string", "")))
        val = str(val)
        if not val:
            return {"success": False, "error": "No text provided to type"}

        use_clip = use_clipboard or len(val) > 25 or "\n" in val or "\t" in val or any(ord(c) > 127 for c in val)
        if use_clip:
            # Fast clipboard paste for Unicode / multi-line / large text (preserves indents and special chars)
            pyperclip.copy(val)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.05)
            if press_enter or kwargs.get("enter"):
                pyautogui.press("enter")
            return {"success": True, "message": f"Pasted text ({len(val)} chars)"}
        else:
            pyautogui.write(val, interval=0.01)
            if press_enter or kwargs.get("enter"):
                pyautogui.press("enter")
            return {"success": True, "message": f"Typed text ({len(val)} chars)"}
    except Exception as e:
        logger.error(f"Error typing text: {e}")
        return {"success": False, "error": str(e)}


def press_hotkey(
    keys: Optional[Union[List[str], str]] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Press a keyboard shortcut / combination together.
    Accepts keys as a list (['ctrl', 'c']) or string ('ctrl+k', 'alt+tab', 'win+d').
    """
    try:
        raw_keys = keys if keys is not None else kwargs.get("hotkey", kwargs.get("shortcut", kwargs.get("combination", kwargs.get("key"))))
        parsed = _parse_keys_input(raw_keys)
        if not parsed:
            return {"success": False, "error": "No valid keys specified for hotkey"}

        pyautogui.hotkey(*parsed)
        return {"success": True, "message": f"Pressed hotkey: {'+'.join(parsed)}", "keys": parsed}
    except Exception as e:
        logger.error(f"Error pressing hotkey: {e}")
        return {"success": False, "error": str(e)}


def press_key(
    key: Optional[str] = None,
    presses: int = 1,
    interval: float = 0.05,
    **kwargs
) -> Dict[str, Any]:
    """Press an individual keyboard key (e.g. 'enter', 'esc', 'tab', 'backspace', 'space', 'down')."""
    try:
        target_key = key if key is not None else kwargs.get("name", kwargs.get("key_name", kwargs.get("k", "enter")))
        norm = _normalize_key(str(target_key))
        pyautogui.press(norm, presses=int(presses), interval=float(interval))
        return {"success": True, "message": f"Pressed key '{norm}' {presses} time(s)"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def scroll_screen(steps: int = 5, **kwargs) -> Dict[str, Any]:
    """Scroll vertically (positive = up, negative = down)."""
    try:
        val = int(steps)
        pyautogui.scroll(val * 100)
        direction = "up" if val > 0 else "down"
        return {"success": True, "message": f"Scrolled {direction} {abs(val)} step(s)"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_clipboard() -> Dict[str, Any]:
    """Read current text from clipboard."""
    try:
        content = pyperclip.paste()
        return {"success": True, "content": content}
    except Exception as e:
        return {"success": False, "error": str(e)}


def set_clipboard(content: str, **kwargs) -> Dict[str, Any]:
    """Write text to clipboard."""
    try:
        pyperclip.copy(str(content))
        return {"success": True, "message": "Copied to clipboard"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- High-Level Application Automation ---

def send_whatsapp_message(
    contact: str,
    message: str,
    phone_number: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Automate sending a WhatsApp message to a contact or phone number.
    Uses WhatsApp protocol or desktop app automation to focus chat, paste message, and send.
    """
    try:
        clean_contact = str(contact).strip()
        clean_msg = str(message).strip()
        encoded_msg = urllib.parse.quote(clean_msg)

        # 1. If direct phone number is provided (or contact is a numeric phone number)
        digits_only = re.sub(r'[^\d+]', '', clean_contact if not phone_number else phone_number)
        if digits_only and (len(digits_only) >= 10):
            uri = f"whatsapp://send?phone={digits_only}&text={encoded_msg}"
            os.startfile(uri)
            time.sleep(1.5)
            pyautogui.press("enter")
            return {
                "success": True,
                "message": f"Opened WhatsApp chat with {digits_only} and prepared message.",
                "method": "protocol_direct"
            }

        # 2. Open WhatsApp desktop app or URI
        try:
            os.startfile("whatsapp:")
        except Exception:
            os.startfile("https://web.whatsapp.com")
        
        time.sleep(2.0)

        # 3. Focus search bar in WhatsApp (Ctrl + F or Ctrl + N)
        pyautogui.hotkey("ctrl", "f")
        time.sleep(0.3)
        
        # 4. Type contact name and press enter
        pyperclip.copy(clean_contact)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(1.0)
        pyautogui.press("enter")
        time.sleep(0.5)

        # 5. Type and send the message
        pyperclip.copy(clean_msg)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.2)
        pyautogui.press("enter")

        return {
            "success": True,
            "message": f"Sent WhatsApp message to '{clean_contact}': '{clean_msg}'",
            "contact": clean_contact
        }
    except Exception as e:
        logger.error(f"Error in send_whatsapp_message: {e}")
        return {"success": False, "error": str(e)}


COMMON_SHORTCUTS: Dict[str, List[str]] = {
    "copy": ["ctrl", "c"],
    "paste": ["ctrl", "v"],
    "cut": ["ctrl", "x"],
    "select_all": ["ctrl", "a"],
    "save": ["ctrl", "s"],
    "undo": ["ctrl", "z"],
    "redo": ["ctrl", "y"],
    "find": ["ctrl", "f"],
    "new_tab": ["ctrl", "t"],
    "close_tab": ["ctrl", "w"],
    "reopen_tab": ["ctrl", "shift", "t"],
    "switch_tab": ["ctrl", "tab"],
    "zoom_in": ["ctrl", "+"],
    "zoom_out": ["ctrl", "-"],
    "reset_zoom": ["ctrl", "0"],
    "refresh": ["f5"],
    "hard_refresh": ["ctrl", "f5"],
    "show_desktop": ["win", "d"],
    "file_explorer": ["win", "e"],
    "settings": ["win", "i"],
    "task_manager": ["ctrl", "shift", "esc"],
    "lock_screen": ["win", "l"],
}


def press_shortcut(action: str, **kwargs) -> Dict[str, Any]:
    """
    Execute a common everyday keyboard shortcut by name (e.g. 'copy', 'paste', 'select_all', 'save', 'undo', 'redo', 'new_tab', 'close_tab', 'show_desktop', 'task_manager').
    """
    act = str(action).strip().lower().replace(" ", "_").replace("-", "_")
    if act not in COMMON_SHORTCUTS:
        return {
            "success": False,
            "error": f"Unknown shortcut '{action}'. Supported shortcuts: {', '.join(sorted(COMMON_SHORTCUTS.keys()))}"
        }
    keys = COMMON_SHORTCUTS[act]
    try:
        pyautogui.hotkey(*keys)
        return {"success": True, "action": act, "keys": keys, "message": f"Executed shortcut '{act}' ({'+'.join(keys)})"}
    except Exception as e:
        logger.error(f"Error pressing shortcut {act}: {e}")
        return {"success": False, "error": str(e)}


def send_telegram_message(
    recipient: str,
    message: str,
    **kwargs
) -> Dict[str, Any]:
    """
    Automate sending a message via Telegram Desktop or Web.
    Opens Telegram URI tg://resolve?domain=<username> or web.telegram.org.
    """
    try:
        clean_user = str(recipient).strip().lstrip("@")
        clean_msg = str(message).strip()
        if not clean_user:
            return {"success": False, "error": "No recipient specified for Telegram message"}

        try:
            uri = f"tg://resolve?domain={clean_user}"
            os.startfile(uri)
            time.sleep(1.5)
            pyperclip.copy(clean_msg)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.2)
            pyautogui.press("enter")
            return {
                "success": True,
                "message": f"Opened Telegram chat with @{clean_user} and sent message",
                "recipient": clean_user,
                "method": "desktop_protocol"
            }
        except Exception:
            web_url = f"https://t.me/{clean_user}"
            os.startfile(web_url)
            return {
                "success": True,
                "message": f"Opened Telegram web link for @{clean_user}",
                "recipient": clean_user,
                "method": "web_fallback"
            }
    except Exception as e:
        logger.error(f"Error sending Telegram message: {e}")
        return {"success": False, "error": str(e)}


def compose_email(
    to: str,
    subject: str,
    body: str,
    use_web_gmail: bool = False,
    **kwargs
) -> Dict[str, Any]:
    """
    Prepare/open a pre-filled email draft using either default mail client (mailto:) or Web Gmail.
    """
    try:
        to_clean = str(to).strip()
        sub_clean = str(subject).strip()
        body_clean = str(body).strip()

        if use_web_gmail or kwargs.get("gmail"):
            params = urllib.parse.urlencode({
                "view": "cm",
                "fs": "1",
                "to": to_clean,
                "su": sub_clean,
                "body": body_clean
            })
            url = f"https://mail.google.com/mail/?{params}"
            os.startfile(url)
            return {"success": True, "message": f"Opened Gmail web compose draft to {to_clean}", "service": "gmail"}
        else:
            params = urllib.parse.urlencode({
                "subject": sub_clean,
                "body": body_clean
            })
            uri = f"mailto:{to_clean}?{params}"
            os.startfile(uri)
            return {"success": True, "message": f"Opened default email client draft to {to_clean}", "service": "mailto"}
    except Exception as e:
        logger.error(f"Error composing email: {e}")
        return {"success": False, "error": str(e)}


# --- Registration ---

def register_gui_tools(bridge: Any) -> None:
    """Register all GUI automation tools into MCP bridge."""
    bridge.register_manual_tool(
        name="click_mouse",
        description="Click mouse at given coordinates or current cursor position (left, right, or double click)",
        input_schema={
            "type": "object",
            "properties": {
                "x": {"type": "integer", "description": "Optional X coordinate"},
                "y": {"type": "integer", "description": "Optional Y coordinate"},
                "clicks": {"type": "integer", "default": 1, "description": "Number of clicks (1 for single, 2 for double)"},
                "button": {"type": "string", "enum": ["left", "right", "middle"], "default": "left"}
            }
        },
        handler=click_mouse,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="double_click_mouse",
        description="Double-click mouse at current position or specified (x, y) coordinates",
        input_schema={
            "type": "object",
            "properties": {
                "x": {"type": "integer", "description": "Optional X coordinate"},
                "y": {"type": "integer", "description": "Optional Y coordinate"}
            }
        },
        handler=double_click_mouse,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="right_click_mouse",
        description="Right-click mouse at current position or specified (x, y) coordinates",
        input_schema={
            "type": "object",
            "properties": {
                "x": {"type": "integer", "description": "Optional X coordinate"},
                "y": {"type": "integer", "description": "Optional Y coordinate"}
            }
        },
        handler=right_click_mouse,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="move_mouse",
        description="Move mouse cursor to (x, y) coordinates",
        input_schema={
            "type": "object",
            "properties": {
                "x": {"type": "integer", "description": "X coordinate"},
                "y": {"type": "integer", "description": "Y coordinate"},
                "duration": {"type": "number", "default": 0.2, "description": "Movement duration in seconds"}
            },
            "required": ["x", "y"]
        },
        handler=move_mouse,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="drag_mouse",
        description="Drag mouse cursor from start coordinates to end coordinates",
        input_schema={
            "type": "object",
            "properties": {
                "start_x": {"type": "integer", "description": "Start X coordinate"},
                "start_y": {"type": "integer", "description": "Start Y coordinate"},
                "end_x": {"type": "integer", "description": "End X coordinate"},
                "end_y": {"type": "integer", "description": "End Y coordinate"},
                "duration": {"type": "number", "default": 0.5},
                "button": {"type": "string", "enum": ["left", "right", "middle"], "default": "left"}
            },
            "required": ["start_x", "start_y", "end_x", "end_y"]
        },
        handler=drag_mouse,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="get_mouse_position",
        description="Get the current mouse cursor (x, y) position and screen dimensions",
        input_schema={"type": "object", "properties": {}},
        handler=get_mouse_position,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="type_text",
        description="Type or paste text into the currently focused application window",
        input_schema={
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text or message to type"},
                "press_enter": {"type": "boolean", "default": False, "description": "Whether to press Enter after typing"},
                "use_clipboard": {"type": "boolean", "default": False, "description": "Fast paste via clipboard for large text or Unicode"}
            },
            "required": ["text"]
        },
        handler=type_text,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="press_hotkey",
        description="Trigger a keyboard shortcut combination (e.g. ['ctrl', 'c'], 'ctrl+k', ['alt', 'tab'], 'win+d')",
        input_schema={
            "type": "object",
            "properties": {
                "keys": {
                    "description": "List of key names (e.g. ['ctrl', 'k']) or combination string ('ctrl+k')",
                }
            }
        },
        handler=press_hotkey,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="press_key",
        description="Press an individual keyboard key (e.g. 'enter', 'esc', 'tab', 'space', 'backspace', 'down', 'up')",
        input_schema={
            "type": "object",
            "properties": {
                "key": {"type": "string", "description": "Key name (e.g. 'enter', 'esc', 'tab', 'space', 'win')"},
                "presses": {"type": "integer", "default": 1, "description": "Number of times to press the key"}
            },
            "required": ["key"]
        },
        handler=press_key,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="scroll_screen",
        description="Scroll page up or down (positive = up, negative = down)",
        input_schema={
            "type": "object",
            "properties": {"steps": {"type": "integer", "description": "Number of scroll ticks"}},
            "required": ["steps"]
        },
        handler=scroll_screen,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="get_clipboard",
        description="Read the current text from system clipboard",
        input_schema={"type": "object", "properties": {}},
        handler=get_clipboard,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="set_clipboard",
        description="Copy text to system clipboard",
        input_schema={
            "type": "object",
            "properties": {"content": {"type": "string"}},
            "required": ["content"]
        },
        handler=set_clipboard,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="send_whatsapp_message",
        description="Automate opening WhatsApp and sending a message to a contact or phone number",
        input_schema={
            "type": "object",
            "properties": {
                "contact": {"type": "string", "description": "Contact name or phone number"},
                "message": {"type": "string", "description": "Message content to send"}
            },
            "required": ["contact", "message"]
        },
        handler=send_whatsapp_message,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="press_shortcut",
        description="Execute a common everyday keyboard shortcut by name (e.g. 'copy', 'paste', 'select_all', 'save', 'undo', 'redo', 'find', 'new_tab', 'close_tab', 'show_desktop', 'task_manager')",
        input_schema={
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "Shortcut name (e.g. 'copy', 'paste', 'select_all', 'save', 'undo', 'redo', 'find', 'new_tab', 'close_tab', 'reopen_tab', 'switch_tab', 'show_desktop', 'file_explorer', 'task_manager', 'lock_screen')"
                }
            },
            "required": ["action"]
        },
        handler=press_shortcut,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="send_telegram_message",
        description="Automate sending a message via Telegram Desktop or Web link to a user handle",
        input_schema={
            "type": "object",
            "properties": {
                "recipient": {"type": "string", "description": "Telegram username without or with @ (e.g. 'john_doe')"},
                "message": {"type": "string", "description": "Message content to send"}
            },
            "required": ["recipient", "message"]
        },
        handler=send_telegram_message,
        server_name="gui"
    )
    bridge.register_manual_tool(
        name="compose_email",
        description="Prepare and open an email draft to a recipient with subject and body (via default Windows mail client or Web Gmail)",
        input_schema={
            "type": "object",
            "properties": {
                "to": {"type": "string", "description": "Recipient email address"},
                "subject": {"type": "string", "description": "Email subject line"},
                "body": {"type": "string", "description": "Email body content"},
                "use_web_gmail": {"type": "boolean", "default": False, "description": "Whether to open in Gmail web browser instead of system default mail client"}
            },
            "required": ["to", "subject", "body"]
        },
        handler=compose_email,
        server_name="gui"
    )
