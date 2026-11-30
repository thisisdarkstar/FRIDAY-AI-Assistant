"""
FRIDAY Productivity Tools
Provides fast, safe math/expression calculation and persistent quick note-taking.
"""

import ast
import json
import logging
import math
import operator
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from backend.tools.mcp_bridge import MCPBridge

logger = logging.getLogger(__name__)

NOTES_MD_PATH = Path("data/notes.md")
NOTES_JSONL_PATH = Path("data/notes.jsonl")

_BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

_SAFE_FUNCS = {
    "abs": abs,
    "round": round,
    "min": min,
    "max": max,
    "pow": pow,
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
    "log10": math.log10,
    "ceil": math.ceil,
    "floor": math.floor,
}

_SAFE_CONSTS = {
    "pi": math.pi,
    "e": math.e,
}


def _eval_ast(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_ast(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.Name):
        key = node.id.lower()
        if key in _SAFE_CONSTS:
            return _SAFE_CONSTS[key]
        raise ValueError(f"Unknown symbol: {node.id}")
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_ast(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPS:
        left = _eval_ast(node.left)
        right = _eval_ast(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise ValueError("Exponent too large")
        return _BINARY_OPS[type(node.op)](left, right)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        fn_name = node.func.id.lower()
        if fn_name not in _SAFE_FUNCS or node.keywords:
            raise ValueError(f"Unsupported function: {node.func.id}")
        args = [_eval_ast(a) for a in node.args]
        return _SAFE_FUNCS[fn_name](*args)
    raise ValueError(f"Unsupported expression element: {type(node).__name__}")


def _normalize_math_expression(expr: str) -> str:
    """Convert natural math phrasing like '18% of 340' or '2^10' into Python arithmetic."""
    s = (expr or "").strip()
    s = s.replace(",", "").replace("×", "*").replace("÷", "/").replace("^", "**")
    # Convert "X% of Y" or "X percent of Y" -> ((X / 100) * Y)
    s = re.sub(
        r"(\d+(?:\.\d+)?)\s*(?:%|percent)\s+of\s+(\d+(?:\.\d+)?|\([^)]+\))",
        r"((\1 / 100.0) * \2)",
        s,
        flags=re.IGNORECASE,
    )
    # Convert standalone "X%" -> "(X / 100.0)"
    s = re.sub(r"(\d+(?:\.\d+)?)\s*%", r"(\1 / 100.0)", s)
    s = re.sub(r"\bplus\b", "+", s, flags=re.IGNORECASE)
    s = re.sub(r"\bminus\b", "-", s, flags=re.IGNORECASE)
    s = re.sub(r"\btimes\b", "*", s, flags=re.IGNORECASE)
    s = re.sub(r"\bdivided\s+by\b", "/", s, flags=re.IGNORECASE)
    return s.strip()


def calculate(expression: str = "", **kwargs) -> Dict[str, Any]:
    """Safely evaluate a mathematical or percentage expression."""
    raw = (expression or kwargs.get("expr") or kwargs.get("query") or "").strip()
    if not raw:
        return {"success": False, "error": "No expression provided."}
    try:
        normalized = _normalize_math_expression(raw)
        tree = ast.parse(normalized, mode="eval")
        result = _eval_ast(tree)
        if isinstance(result, float):
            if result.is_integer():
                formatted = str(int(result))
                result_val: Any = int(result)
            else:
                result_val = round(result, 8)
                formatted = f"{result_val:g}"
        else:
            result_val = result
            formatted = str(result)
        return {
            "success": True,
            "expression": raw,
            "result": result_val,
            "formatted": formatted,
            "message": f"{raw} = {formatted}",
        }
    except Exception as e:
        logger.warning(f"Calculation failed for '{raw}': {e}")
        return {"success": False, "expression": raw, "error": str(e)}


def take_note(
    content: Optional[str] = None,
    text: Optional[str] = None,
    title: Optional[str] = None,
    **kwargs,
) -> Dict[str, Any]:
    """Save a quick note to persistent local storage (data/notes.md & data/notes.jsonl)."""
    note_body = (content or text or kwargs.get("note") or kwargs.get("body") or "").strip()
    if not note_body:
        return {"success": False, "error": "Note content cannot be empty."}

    note_title = (title or "").strip()
    now = datetime.now()
    ts_iso = now.isoformat(timespec="seconds")
    ts_human = now.strftime("%Y-%m-%d %H:%M")

    try:
        NOTES_MD_PATH.parent.mkdir(parents=True, exist_ok=True)
        heading = f"### {ts_human}" + (f" — {note_title}" if note_title else "")
        md_entry = f"\n{heading}\n{note_body}\n"
        with open(NOTES_MD_PATH, "a", encoding="utf-8") as f:
            f.write(md_entry)

        record = {"timestamp": ts_iso, "title": note_title or None, "content": note_body}
        with open(NOTES_JSONL_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

        return {
            "success": True,
            "title": note_title or None,
            "content": note_body,
            "timestamp": ts_iso,
            "path": str(NOTES_MD_PATH),
            "message": f"Note saved: {note_body}",
        }
    except Exception as e:
        logger.error(f"Failed to save note: {e}")
        return {"success": False, "error": str(e)}


def list_notes(limit: int = 10) -> Dict[str, Any]:
    """Read the most recent saved notes from data/notes.jsonl."""
    if not NOTES_JSONL_PATH.exists():
        return {"success": True, "count": 0, "notes": [], "message": "You have no saved notes yet."}
    try:
        lines = [ln.strip() for ln in NOTES_JSONL_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
        entries = []
        for ln in lines[-max(1, int(limit)):]:
            try:
                entries.append(json.loads(ln))
            except Exception:
                pass
        entries.reverse()
        preview = "; ".join(e.get("content", "")[:60] for e in entries[:3])
        return {
            "success": True,
            "count": len(entries),
            "notes": entries,
            "message": f"You have {len(entries)} recent note(s): {preview}" if entries else "You have no saved notes yet.",
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def search_notes(query: str = "") -> Dict[str, Any]:
    """Search saved notes by keyword."""
    q = (query or "").strip().lower()
    if not q:
        return list_notes(limit=10)
    if not NOTES_JSONL_PATH.exists():
        return {"success": True, "count": 0, "notes": [], "message": "No notes found."}
    try:
        matches = []
        for ln in NOTES_JSONL_PATH.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            try:
                rec = json.loads(ln)
                hay = f"{rec.get('title') or ''} {rec.get('content') or ''}".lower()
                if q in hay:
                    matches.append(rec)
            except Exception:
                pass
        matches.reverse()
        return {
            "success": True,
            "count": len(matches),
            "notes": matches[:10],
            "message": f"Found {len(matches)} note(s) matching '{query}'." if matches else f"No notes found matching '{query}'.",
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def morning_brief(city: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """Compile a concise daily briefing: date/time, weather (if available), upcoming reminders, and recent notes."""
    now = datetime.now()
    parts = [f"Today is {now.strftime('%A, %B %d')}, and it is {now.strftime('%I:%M %p')}."]

    # 1. Weather summary
    try:
        from backend.tools.search import get_weather
        w = get_weather(city or "auto")
        if isinstance(w, dict) and w.get("success") and w.get("summary"):
            parts.append(w["summary"])
    except Exception:
        pass

    # 2. Active reminders / alarms
    try:
        from backend.tools.scheduler import assistant_scheduler
        rems = assistant_scheduler.list_reminders()
        if rems:
            names = ", ".join(r.get("message", "Reminder") for r in rems[:3])
            parts.append(f"You have {len(rems)} upcoming reminder(s): {names}.")
        else:
            parts.append("You have no upcoming reminders.")
    except Exception:
        pass

    # 3. Recent notes
    notes_res = list_notes(limit=3)
    if notes_res.get("count", 0) > 0:
        recent = "; ".join(n.get("content", "")[:50] for n in notes_res["notes"][:2])
        parts.append(f"Recent notes: {recent}.")

    brief_text = " ".join(parts)
    return {"success": True, "brief": brief_text, "message": brief_text}


def register_productivity_tools(bridge: MCPBridge) -> None:
    """Register calculator and quick-note tools with the MCP bridge."""
    bridge.register_manual_tool(
        name="calculate",
        description="Safely evaluate a math, arithmetic, or percentage expression (e.g. '18% of 340', '134 * 37')",
        input_schema={
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "Mathematical expression to evaluate"}
            },
            "required": ["expression"],
        },
        handler=calculate,
        server_name="productivity",
    )
    bridge.register_manual_tool(
        name="take_note",
        description="Save a quick text note to persistent local notes storage",
        input_schema={
            "type": "object",
            "properties": {
                "content": {"type": "string", "description": "Text content of the note"},
                "text": {"type": "string", "description": "Alias for content"},
                "title": {"type": "string", "description": "Optional note title"},
            },
        },
        handler=take_note,
        server_name="productivity",
    )
    bridge.register_manual_tool(
        name="list_notes",
        description="Read recent saved quick notes",
        input_schema={
            "type": "object",
            "properties": {"limit": {"type": "integer", "default": 10}},
        },
        handler=list_notes,
        server_name="productivity",
    )
    bridge.register_manual_tool(
        name="search_notes",
        description="Search saved notes by keyword",
        input_schema={
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
        handler=search_notes,
        server_name="productivity",
    )
    bridge.register_manual_tool(
        name="morning_brief",
        description="Generate a concise daily morning briefing with date/time, weather, reminders, and recent notes",
        input_schema={
            "type": "object",
            "properties": {"city": {"type": "string", "description": "Optional city for weather"}},
        },
        handler=morning_brief,
        server_name="productivity",
    )
