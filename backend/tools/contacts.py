"""
FRIDAY Contacts Directory & Contact Resolver
Local contacts store supporting fuzzy matching, aliases ("mom", "sam"), phone, email, and telegram handle resolution.
"""

import json
import logging
import os
import threading
import uuid
from typing import Any, Dict, List, Optional
from backend.tools.mcp_bridge import MCPBridge

logger = logging.getLogger(__name__)

CONTACTS_FILE = os.environ.get("FRIDAY_CONTACTS_FILE", os.path.join("data", "contacts.json"))
_contacts_lock = threading.Lock()


def _load_contacts_data() -> Dict[str, Dict[str, Any]]:
    """Load contacts dictionary from persistent JSON file."""
    if not os.path.exists(CONTACTS_FILE):
        return {}
    try:
        with open(CONTACTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception as e:
        logger.error(f"Error loading contacts from {CONTACTS_FILE}: {e}")
        return {}


def _save_contacts_data(contacts: Dict[str, Dict[str, Any]]) -> bool:
    """Atomically save contacts dictionary to persistent JSON file."""
    folder = os.path.dirname(os.path.abspath(CONTACTS_FILE))
    os.makedirs(folder, exist_ok=True)
    tmp_path = f"{CONTACTS_FILE}.tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(contacts, f, indent=2)
        if os.path.exists(CONTACTS_FILE):
            os.replace(tmp_path, CONTACTS_FILE)
        else:
            os.rename(tmp_path, CONTACTS_FILE)
        return True
    except Exception as e:
        logger.error(f"Error saving contacts to {CONTACTS_FILE}: {e}")
        return False


def resolve_contact(query: str) -> Optional[Dict[str, Any]]:
    """
    Search and resolve a contact by name, nickname, alias, phone, email, or telegram handle.
    Returns the best matching contact dictionary or None.
    """
    if not query:
        return None
    q = str(query).strip().lower().lstrip("@")
    if not q:
        return None

    with _contacts_lock:
        contacts = _load_contacts_data()

    # 1. Exact match on ID
    if q in contacts:
        return contacts[q]

    # 2. Exact match on name or alias
    for cid, c in contacts.items():
        c_name = str(c.get("name", "")).strip().lower()
        if c_name == q:
            return c
        aliases = [str(a).strip().lower() for a in c.get("aliases", []) if a]
        if q in aliases:
            return c
        if str(c.get("telegram", "")).strip().lower() == q:
            return c
        if str(c.get("email", "")).strip().lower() == q:
            return c

    # 3. Substring / Prefix match on name or alias
    for cid, c in contacts.items():
        c_name = str(c.get("name", "")).strip().lower()
        if q in c_name or c_name in q:
            return c
        aliases = [str(a).strip().lower() for a in c.get("aliases", []) if a]
        for a in aliases:
            if q in a or a in q:
                return c

    # 4. Digits match on phone number
    q_digits = "".join(ch for ch in q if ch.isdigit())
    if len(q_digits) >= 6:
        for cid, c in contacts.items():
            p_digits = "".join(ch for ch in str(c.get("phone", "")) if ch.isdigit())
            if q_digits in p_digits or p_digits in q_digits:
                return c

    return None


def add_contact(
    name: str,
    phone: Optional[str] = None,
    email: Optional[str] = None,
    telegram: Optional[str] = None,
    aliases: Optional[List[str]] = None,
    company: str = "",
    notes: str = "",
    **kwargs
) -> Dict[str, Any]:
    """Add a new contact to the address book."""
    if not name or not str(name).strip():
        return {
            "success": False,
            "verified": False,
            "error": "Contact name is required",
            "error_code": "INVALID_NAME"
        }

    clean_name = str(name).strip()
    clean_aliases = [str(a).strip() for a in (aliases or []) if str(a).strip()]

    with _contacts_lock:
        contacts = _load_contacts_data()

        # Check if already exists by exact name
        for cid, c in contacts.items():
            if str(c.get("name", "")).lower() == clean_name.lower():
                # Update existing
                c["phone"] = phone or c.get("phone")
                c["email"] = email or c.get("email")
                c["telegram"] = telegram or c.get("telegram")
                existing_aliases = set(c.get("aliases", []))
                existing_aliases.update(clean_aliases)
                c["aliases"] = sorted(list(existing_aliases))
                if company:
                    c["company"] = company
                if notes:
                    c["notes"] = notes
                _save_contacts_data(contacts)
                return {
                    "success": True,
                    "verified": True,
                    "message": f"Updated existing contact '{clean_name}'",
                    "contact": c,
                    "data": c
                }

        contact_id = f"ct_{uuid.uuid4().hex[:8]}"
        new_contact = {
            "id": contact_id,
            "name": clean_name,
            "phone": str(phone).strip() if phone else "",
            "email": str(email).strip() if email else "",
            "telegram": str(telegram).strip().lstrip("@") if telegram else "",
            "aliases": clean_aliases,
            "company": str(company).strip(),
            "notes": str(notes).strip()
        }
        contacts[contact_id] = new_contact
        _save_contacts_data(contacts)

    return {
        "success": True,
        "verified": True,
        "message": f"Added contact '{clean_name}' to address book",
        "contact": new_contact,
        "data": new_contact
    }


def search_contacts(query: str, **kwargs) -> Dict[str, Any]:
    """Search contacts by name, alias, phone, or email."""
    if not query:
        return list_contacts()

    q = str(query).strip().lower().lstrip("@")
    results = []
    with _contacts_lock:
        contacts = _load_contacts_data()

    for cid, c in contacts.items():
        name = str(c.get("name", "")).lower()
        email = str(c.get("email", "")).lower()
        telegram = str(c.get("telegram", "")).lower()
        phone = str(c.get("phone", ""))
        aliases = [str(a).lower() for a in c.get("aliases", [])]

        if q in name or q in email or q in telegram or q in phone or any(q in a for a in aliases):
            results.append(c)

    return {
        "success": True,
        "verified": True,
        "count": len(results),
        "contacts": results,
        "data": results,
        "message": f"Found {len(results)} contacts matching '{query}'"
    }


def get_contact(name_or_id: str, **kwargs) -> Dict[str, Any]:
    """Retrieve full details for a single contact by name, alias, or ID."""
    c = resolve_contact(name_or_id)
    if not c:
        return {
            "success": False,
            "verified": False,
            "error": f"Contact '{name_or_id}' not found",
            "error_code": "NOT_FOUND"
        }
    return {
        "success": True,
        "verified": True,
        "contact": c,
        "data": c,
        "message": f"Retrieved contact '{c['name']}'"
    }


def list_contacts(limit: int = 50, **kwargs) -> Dict[str, Any]:
    """List all contacts in the address book."""
    with _contacts_lock:
        contacts = _load_contacts_data()
    all_list = sorted(list(contacts.values()), key=lambda x: x.get("name", "").lower())[:max(1, limit)]
    return {
        "success": True,
        "verified": True,
        "count": len(all_list),
        "contacts": all_list,
        "data": all_list,
        "message": f"Retrieved {len(all_list)} contacts"
    }


def delete_contact(name_or_id: str, **kwargs) -> Dict[str, Any]:
    """Delete a contact by name, alias, or ID."""
    c = resolve_contact(name_or_id)
    if not c:
        return {
            "success": False,
            "verified": False,
            "error": f"Contact '{name_or_id}' not found",
            "error_code": "NOT_FOUND"
        }

    cid = c["id"]
    name = c["name"]
    with _contacts_lock:
        contacts = _load_contacts_data()
        if cid in contacts:
            del contacts[cid]
            _save_contacts_data(contacts)

    return {
        "success": True,
        "verified": True,
        "message": f"Deleted contact '{name}'",
        "data": {"id": cid, "name": name}
    }


def register_contacts_tools(bridge: MCPBridge) -> None:
    """Register all contacts tools with the MCP bridge."""
    bridge.register_manual_tool(
        name="search_contacts",
        description="Search contacts by name, nickname, phone number, email, or company",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search keyword for contact name, alias, email, or phone"}
            },
            "required": ["query"]
        },
        handler=search_contacts,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="get_contact",
        description="Get contact details (phone, email, telegram, notes) by name or ID",
        input_schema={
            "type": "object",
            "properties": {
                "name_or_id": {"type": "string", "description": "Contact name, nickname, or ID"}
            },
            "required": ["name_or_id"]
        },
        handler=get_contact,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="add_contact",
        description="Save or update a contact with phone, email, telegram handle, and aliases",
        input_schema={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Full name of the contact"},
                "phone": {"type": "string", "description": "Phone number with country code"},
                "email": {"type": "string", "description": "Email address"},
                "telegram": {"type": "string", "description": "Telegram username (without @)"},
                "aliases": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Nicknames or relationship terms (e.g. ['mom', 'sam'])"
                },
                "company": {"type": "string", "description": "Company or organization"},
                "notes": {"type": "string", "description": "Additional notes"}
            },
            "required": ["name"]
        },
        handler=add_contact,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="list_contacts",
        description="List all saved contacts in the address book",
        input_schema={
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "default": 50, "description": "Maximum contacts to list"}
            }
        },
        handler=list_contacts,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="delete_contact",
        description="Delete a contact from the address book",
        input_schema={
            "type": "object",
            "properties": {
                "name_or_id": {"type": "string", "description": "Name or ID of contact to remove"}
            },
            "required": ["name_or_id"]
        },
        handler=delete_contact,
        verification_strategy="generic"
    )
