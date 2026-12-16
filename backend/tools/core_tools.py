"""
FRIDAY Core Assistant Tools
Exposes reversible action undo, learned behavioral rules, and active window inspection.
"""

import re
from typing import Any, Dict, List

from backend.core.undo import undo_last, list_undo_history
from backend.memory.learned_rules import add_rule, list_rules, delete_rule
from backend.memory.store import memory_store
from backend.utils.window_context import get_foreground_window_info


def undo_last_action() -> Dict[str, Any]:
    """Undo the most recent reversible OS or file action (volume, brightness, mute, move, rename)."""
    return undo_last()


def get_undo_history() -> Dict[str, Any]:
    """List recent reversible actions currently on the undo stack."""
    items = list_undo_history()
    return {"success": True, "count": len(items), "history": items}


def add_learned_rule(rule: str, category: str = "general") -> Dict[str, Any]:
    """Teach FRIDAY a permanent behavioral rule or preference (e.g. 'Always open links in Chrome')."""
    return add_rule(rule_text=rule, category=category)


def list_learned_rules(active_only: bool = True) -> Dict[str, Any]:
    """List learned behavioral rules currently stored for FRIDAY."""
    rules = list_rules(active_only=active_only)
    return {"success": True, "count": len(rules), "rules": rules}


def remove_learned_rule(rule_id_or_text: str) -> Dict[str, Any]:
    """Delete a learned behavioral rule by ID or exact rule text."""
    return delete_rule(rule_id_or_text)


def get_active_window_info() -> Dict[str, Any]:
    """Get the title, process name, and coordinates of the currently focused Windows window."""
    info = get_foreground_window_info()
    return {"success": True, **info}


_INTERNAL_PREF_KEYS = frozenset({
    "active_provider", "active_model", "active_voice", "custom_providers",
})


def _strip_leading_phrase(text: str) -> str:
    cleaned = re.sub(r"^(?:that\s+)+", "", (text or "").strip(), flags=re.IGNORECASE).strip()
    return cleaned


def remember_fact(fact: str, category: str = "general") -> Dict[str, Any]:
    """Save a persistent user fact or episodic memory into FRIDAY's SQLite + vector store."""
    clean_fact = _strip_leading_phrase(fact)
    if not clean_fact:
        return {"success": False, "error": "Please specify what you want me to remember."}
    clean_cat = (category or "general").strip().lower() or "general"
    fact_id = memory_store.add_fact(clean_fact, category=clean_cat)
    if not fact_id:
        return {"success": False, "error": "Could not store that memory."}
    return {
        "success": True,
        "fact_id": fact_id,
        "fact": clean_fact,
        "category": clean_cat,
        "message": f"Got it, I'll remember that: {clean_fact}",
    }


def _is_safe_user_pref_key(key: str) -> bool:
    low = (key or "").strip().lower()
    if not low or low in _INTERNAL_PREF_KEYS:
        return False
    return not any(tok in low for tok in ("key", "token", "secret", "password", "auth"))


def _is_meta_recall_query(text: str) -> bool:
    low = (text or "").strip().lower()
    return bool(re.match(
        r"^(?:(?:hey|ok|okay)\s+friday[\s,]+)?(?:what\s+do\s+you\s+remember|do\s+you\s+remember|"
        r"recall\b|search\s+(?:my\s+)?memor|forget\s+(?:that\s+)?)",
        low,
    ))


def recall_memory(query: str = "", limit: int = 5) -> Dict[str, Any]:
    """Search long-term facts, learned rules, safe user profile prefs, and past conversations."""
    clean_q = (query or "").strip()
    bounded_limit = max(1, min(int(limit or 5), 10))
    broad_tokens = {"", "all", "everything", "anything", "about me", "memories", "memory", "what you know", "know about me"}
    is_broad = clean_q.lower().rstrip("?.! ") in broad_tokens
    terms = memory_store._extract_memory_search_terms(clean_q) if not is_broad else []

    if is_broad:
        facts = memory_store.list_facts(limit=bounded_limit)
    else:
        facts = memory_store.search_memories(clean_q, limit=bounded_limit)

    all_rules = list_rules(active_only=True)
    if is_broad:
        matched_rules = all_rules[:bounded_limit]
    elif terms:
        matched_rules = [
            r for r in all_rules
            if any(t in str(r.get("rule") or "").lower() for t in terms)
        ][:bounded_limit]
    else:
        matched_rules = []

    matched_prefs: Dict[str, Any] = {}
    try:
        for k, v in (memory_store.get_all_preferences() or {}).items():
            if not _is_safe_user_pref_key(k):
                continue
            kv_low = f"{k} {v}".lower()
            if is_broad or (terms and any(t in kv_low for t in terms)):
                matched_prefs[k] = v
    except Exception:
        pass

    history_matches: List[Dict[str, str]] = []
    if not is_broad:
        raw_hist = memory_store.search_conversation_history(clean_q, limit=bounded_limit + 2)
        for h in raw_hist:
            c = (h.get("content") or "").strip()
            if not c or _is_meta_recall_query(c):
                continue
            # Prefer user statements or grounded assistant answers; strip trailing pending-action tags
            c_clean = re.sub(r"\s*\[Pending action:.*?\]\s*$", "", c).strip()
            if c_clean:
                history_matches.append({"role": h.get("role", "user"), "content": c_clean, "timestamp": h.get("timestamp", "")})
            if len(history_matches) >= min(3, bounded_limit):
                break

    total_hits = len(facts) + len(matched_rules) + len(matched_prefs) + len(history_matches)
    if total_hits == 0:
        msg = "I don't have any saved memory matching that yet." if clean_q else "I don't have any saved memories yet."
    else:
        snippets: List[str] = []
        for f in facts[:3]:
            c = str(f.get("content") or "").strip()
            if c:
                snippets.append(c)
        for r in matched_rules[:2]:
            rule_txt = str(r.get("rule") or "").strip()
            if rule_txt and rule_txt not in snippets:
                snippets.append(rule_txt)
        if not snippets and matched_prefs:
            for k, v in list(matched_prefs.items())[:2]:
                snippets.append(f"your {k.replace('_', ' ')} is {v}")
        if not snippets and history_matches:
            for hm in reversed(history_matches):
                if hm.get("role") == "user":
                    snippets.append(f"you mentioned earlier: {hm['content']}")
                    break
            if not snippets:
                snippets.append(history_matches[-1]["content"])
        joined = "; ".join(snippets[:3])
        msg = f"From memory: {joined}" if snippets else "Found matching memories."

    return {
        "success": True,
        "count": total_hits,
        "facts": facts,
        "rules": matched_rules,
        "preferences": matched_prefs,
        "history": history_matches,
        "message": msg,
    }


def forget_memory(query: str) -> Dict[str, Any]:
    """Delete saved long-term memory facts matching a phrase or ID."""
    clean_q = _strip_leading_phrase(query)
    if not clean_q:
        return {"success": False, "error": "Please specify which memory you want me to forget."}
    deleted = memory_store.delete_facts_matching(clean_q)
    if deleted > 0:
        msg = f"I've removed {deleted} saved memory item{'s' if deleted != 1 else ''} matching '{clean_q}'."
    else:
        msg = f"I couldn't find any saved memory matching '{clean_q}'."
    return {"success": True, "deleted": deleted, "message": msg}


def register_core_tools(bridge: Any) -> None:
    """Register undo, learned rules, and active window tools."""
    bridge.register_manual_tool(
        name="undo_last_action",
        description="Reverse the most recent reversible OS or file action (volume, brightness, mute, file move, or rename).",
        input_schema={"type": "object", "properties": {}},
        handler=undo_last_action,
        server_name="core",
    )
    bridge.register_manual_tool(
        name="add_learned_rule",
        description="Save a persistent behavioral rule or user preference so FRIDAY follows it in all future conversations.",
        input_schema={
            "type": "object",
            "properties": {
                "rule": {"type": "string", "description": "The rule to remember, e.g. 'Always keep answers under 2 sentences'."},
                "category": {"type": "string", "description": "Optional category (general, browser, style, files)."},
            },
            "required": ["rule"],
        },
        handler=add_learned_rule,
        server_name="core",
    )
    bridge.register_manual_tool(
        name="list_learned_rules",
        description="List all active learned behavioral rules.",
        input_schema={"type": "object", "properties": {}},
        handler=list_learned_rules,
        server_name="core",
    )
    bridge.register_manual_tool(
        name="remove_learned_rule",
        description="Remove a learned behavioral rule by its ID or exact text.",
        input_schema={
            "type": "object",
            "properties": {
                "rule_id_or_text": {"type": "string", "description": "Rule ID or exact rule text to remove."},
            },
            "required": ["rule_id_or_text"],
        },
        handler=remove_learned_rule,
        server_name="core",
    )
    bridge.register_manual_tool(
        name="get_active_window_info",
        description="Inspect the currently focused Windows application window (title, process name, coordinates).",
        input_schema={"type": "object", "properties": {}},
        handler=get_active_window_info,
        server_name="core",
    )
    bridge.register_manual_tool(
        name="remember_fact",
        description="Store a persistent fact, personal detail, or project note into long-term memory so FRIDAY recalls it later.",
        input_schema={
            "type": "object",
            "properties": {
                "fact": {"type": "string", "description": "The fact or detail to remember, e.g. 'My server IP is 10.0.0.5'."},
                "category": {"type": "string", "description": "Optional category (general, work, preference, contact, project)."},
            },
            "required": ["fact"],
        },
        handler=remember_fact,
        server_name="core",
    )
    bridge.register_manual_tool(
        name="recall_memory",
        description="Search FRIDAY's long-term memory facts, learned preferences, and past conversations for a topic.",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Topic or question to look up in memory (leave empty to list recent memories)."},
                "limit": {"type": "integer", "description": "Maximum number of memories to return (default 5)."},
            },
        },
        handler=recall_memory,
        server_name="core",
    )
    bridge.register_manual_tool(
        name="forget_memory",
        description="Delete a saved fact from long-term memory matching the specified phrase or ID.",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Phrase, keywords, or memory ID to forget."},
            },
            "required": ["query"],
        },
        handler=forget_memory,
        server_name="core",
    )
