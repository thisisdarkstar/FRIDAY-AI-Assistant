"""
FRIDAY Email Reader Tools
Connects to IMAP or local .eml email archives to inspect inbox, read unread messages, search emails, and get full email content.
"""

import email
import email.header
import email.policy
import imaplib
import logging
import os
import re
from datetime import datetime
from typing import Any, Dict, List, Optional
from backend.tools.mcp_bridge import MCPBridge

logger = logging.getLogger(__name__)

LOCAL_EMAILS_DIR = os.environ.get("FRIDAY_LOCAL_EMAILS_DIR", os.path.join("data", "emails"))


def _decode_header(raw_header: Optional[str]) -> str:
    """Decode RFC 2047 MIME encoded headers into readable unicode."""
    if not raw_header:
        return ""
    try:
        decoded_parts = email.header.decode_header(raw_header)
        result = []
        for text, encoding in decoded_parts:
            if isinstance(text, bytes):
                result.append(text.decode(encoding or "utf-8", errors="replace"))
            else:
                result.append(str(text))
        return " ".join(result).strip()
    except Exception:
        return str(raw_header).strip()


def _extract_body_and_attachments(msg: email.message.Message) -> Dict[str, Any]:
    """Extract plain text body (or clean HTML) and attachment names from an email Message object."""
    body_text = ""
    html_text = ""
    attachments = []

    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition", ""))
            filename = part.get_filename()

            if filename:
                dec_fn = _decode_header(filename)
                attachments.append({
                    "filename": dec_fn,
                    "content_type": content_type,
                    "size_bytes": len(part.get_payload(decode=True) or b"")
                })
                continue

            if "attachment" in content_disposition.lower():
                continue

            try:
                payload = part.get_payload(decode=True)
                if not payload:
                    continue
                charset = part.get_content_charset() or "utf-8"
                decoded_str = payload.decode(charset, errors="replace")

                if content_type == "text/plain" and not body_text:
                    body_text = decoded_str
                elif content_type == "text/html" and not html_text:
                    html_text = decoded_str
            except Exception:
                pass
    else:
        try:
            payload = msg.get_payload(decode=True)
            if payload:
                charset = msg.get_content_charset() or "utf-8"
                body_text = payload.decode(charset, errors="replace")
        except Exception:
            body_text = str(msg.get_payload() or "")

    final_text = body_text.strip()
    if not final_text and html_text:
        # Strip simple HTML tags for readable snippet/body
        clean = re.sub(r'<style.*?</style>', '', html_text, flags=re.DOTALL | re.IGNORECASE)
        clean = re.sub(r'<script.*?</script>', '', clean, flags=re.DOTALL | re.IGNORECASE)
        clean = re.sub(r'<[^>]+>', ' ', clean)
        clean = re.sub(r'\s+', ' ', clean).strip()
        final_text = clean

    return {
        "body": final_text,
        "snippet": final_text[:200] + ("..." if len(final_text) > 200 else ""),
        "attachments": attachments
    }


def _read_local_eml_files(folder_path: str, limit: int = 10, query: Optional[str] = None) -> List[Dict[str, Any]]:
    """Scan directory for .eml files and parse summaries."""
    if not os.path.exists(folder_path):
        return []

    emails = []
    q_lower = query.lower() if query else None

    for fname in sorted(os.listdir(folder_path), reverse=True):
        if not fname.lower().endswith(".eml"):
            continue
        fpath = os.path.join(folder_path, fname)
        try:
            with open(fpath, "rb") as f:
                msg = email.message_from_binary_file(f, policy=email.policy.default)

            subject = _decode_header(msg.get("Subject", "No Subject"))
            sender = _decode_header(msg.get("From", "Unknown"))
            to = _decode_header(msg.get("To", ""))
            date_str = str(msg.get("Date", ""))
            body_info = _extract_body_and_attachments(msg)

            if q_lower:
                match = (
                    q_lower in subject.lower() or
                    q_lower in sender.lower() or
                    q_lower in body_info["body"].lower()
                )
                if not match:
                    continue

            emails.append({
                "id": fname,
                "file_path": fpath,
                "subject": subject,
                "from": sender,
                "to": to,
                "date": date_str,
                "snippet": body_info["snippet"],
                "has_attachments": len(body_info["attachments"]) > 0,
                "attachment_count": len(body_info["attachments"])
            })

            if len(emails) >= limit:
                break
        except Exception as e:
            logger.debug(f"Failed to parse eml file {fname}: {e}")

    return emails


def read_emails(
    folder: str = "INBOX",
    limit: int = 10,
    unread_only: bool = False,
    query: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Fetch and read emails from an IMAP server or local email archive.
    If IMAP credentials (IMAP_SERVER, IMAP_USERNAME, IMAP_PASSWORD) are set, connects live.
    Otherwise checks local .eml directory.
    """
    imap_server = os.environ.get("IMAP_SERVER")
    imap_user = os.environ.get("IMAP_USERNAME")
    imap_pass = os.environ.get("IMAP_PASSWORD")
    imap_port = int(os.environ.get("IMAP_PORT", 993))
    use_ssl = os.environ.get("IMAP_SSL", "true").lower() in ("true", "1", "yes")

    # 1. Live IMAP Fetch if configured
    if imap_server and imap_user and imap_pass:
        try:
            if use_ssl:
                client = imaplib.IMAP4_SSL(imap_server, imap_port)
            else:
                client = imaplib.IMAP4(imap_server, imap_port)

            client.login(imap_user, imap_pass)
            status, _ = client.select(folder, readonly=True)
            if status != "OK":
                return {
                    "success": False,
                    "verified": False,
                    "error": f"Failed to select mail folder '{folder}'",
                    "error_code": "FOLDER_NOT_FOUND"
                }

            search_criteria = "UNSEEN" if unread_only else "ALL"
            if query:
                search_criteria = f'(OR (SUBJECT "{query}") (FROM "{query}"))'

            status, data = client.search(None, search_criteria)
            if status != "OK" or not data or not data[0]:
                client.logout()
                return {
                    "success": True,
                    "verified": True,
                    "count": 0,
                    "emails": [],
                    "message": f"No emails found in {folder} matching criteria."
                }

            msg_ids = data[0].split()
            # Most recent first
            msg_ids = msg_ids[::-1][:max(1, limit)]

            emails = []
            for mid in msg_ids:
                status, msg_data = client.fetch(mid, "(RFC822.HEADER BODY.PEEK[])")
                if status != "OK":
                    continue
                raw_email = None
                for part in msg_data:
                    if isinstance(part, tuple) and len(part) > 1:
                        raw_email = part[1]
                        break
                if not raw_email:
                    continue

                msg = email.message_from_bytes(raw_email, policy=email.policy.default)
                subject = _decode_header(msg.get("Subject", "No Subject"))
                sender = _decode_header(msg.get("From", "Unknown"))
                to = _decode_header(msg.get("To", ""))
                date_str = str(msg.get("Date", ""))
                body_info = _extract_body_and_attachments(msg)

                emails.append({
                    "id": mid.decode("utf-8", errors="replace"),
                    "subject": subject,
                    "from": sender,
                    "to": to,
                    "date": date_str,
                    "snippet": body_info["snippet"],
                    "has_attachments": len(body_info["attachments"]) > 0,
                    "attachment_count": len(body_info["attachments"])
                })

            client.logout()
            return {
                "success": True,
                "verified": True,
                "source": "imap",
                "folder": folder,
                "count": len(emails),
                "emails": emails,
                "data": emails,
                "message": f"Retrieved {len(emails)} emails from {folder}"
            }
        except Exception as e:
            logger.error(f"IMAP fetch error: {e}")
            return {
                "success": False,
                "verified": False,
                "error": f"IMAP connection failed: {e}",
                "error_code": "IMAP_ERROR"
            }

    # 2. Local .eml archive fallback
    local_emails = _read_local_eml_files(LOCAL_EMAILS_DIR, limit=limit, query=query)
    if local_emails:
        return {
            "success": True,
            "verified": True,
            "source": "local_archive",
            "folder": LOCAL_EMAILS_DIR,
            "count": len(local_emails),
            "emails": local_emails,
            "data": local_emails,
            "message": f"Found {len(local_emails)} emails in local archive ({LOCAL_EMAILS_DIR})"
        }

    return {
        "success": True,
        "verified": True,
        "source": "none",
        "count": 0,
        "emails": [],
        "data": [],
        "message": "No IMAP credentials configured and no local emails in data/emails. Set IMAP_SERVER, IMAP_USERNAME, and IMAP_PASSWORD in your environment to read live email."
    }


def get_email_details(
    email_id: str,
    folder: str = "INBOX",
    file_path: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Retrieve full content, body, and attachment metadata for a specific email.
    """
    # 1. Local file if specified or found
    target_path = file_path
    if not target_path and os.path.exists(os.path.join(LOCAL_EMAILS_DIR, email_id)):
        target_path = os.path.join(LOCAL_EMAILS_DIR, email_id)

    if target_path and os.path.exists(target_path):
        try:
            with open(target_path, "rb") as f:
                msg = email.message_from_binary_file(f, policy=email.policy.default)
            subject = _decode_header(msg.get("Subject", "No Subject"))
            sender = _decode_header(msg.get("From", "Unknown"))
            to = _decode_header(msg.get("To", ""))
            cc = _decode_header(msg.get("Cc", ""))
            date_str = str(msg.get("Date", ""))
            body_info = _extract_body_and_attachments(msg)

            return {
                "success": True,
                "verified": True,
                "id": email_id,
                "subject": subject,
                "from": sender,
                "to": to,
                "cc": cc,
                "date": date_str,
                "body": body_info["body"],
                "attachments": body_info["attachments"],
                "data": {
                    "subject": subject,
                    "from": sender,
                    "to": to,
                    "date": date_str,
                    "body": body_info["body"],
                    "attachments": body_info["attachments"]
                },
                "message": f"Retrieved email '{subject}' from {sender}"
            }
        except Exception as e:
            return {"success": False, "verified": False, "error": str(e), "error_code": "FILE_READ_ERROR"}

    # 2. Live IMAP fetch if credentials exist
    imap_server = os.environ.get("IMAP_SERVER")
    imap_user = os.environ.get("IMAP_USERNAME")
    imap_pass = os.environ.get("IMAP_PASSWORD")
    imap_port = int(os.environ.get("IMAP_PORT", 993))
    use_ssl = os.environ.get("IMAP_SSL", "true").lower() in ("true", "1", "yes")

    if imap_server and imap_user and imap_pass:
        try:
            client = imaplib.IMAP4_SSL(imap_server, imap_port) if use_ssl else imaplib.IMAP4(imap_server, imap_port)
            client.login(imap_user, imap_pass)
            client.select(folder, readonly=True)

            status, msg_data = client.fetch(email_id.encode("utf-8"), "(RFC822)")
            if status != "OK" or not msg_data:
                client.logout()
                return {"success": False, "verified": False, "error": f"Email ID {email_id} not found in {folder}", "error_code": "NOT_FOUND"}

            raw_email = None
            for part in msg_data:
                if isinstance(part, tuple) and len(part) > 1:
                    raw_email = part[1]
                    break

            client.logout()
            if not raw_email:
                return {"success": False, "verified": False, "error": "Empty message content returned from IMAP", "error_code": "EMPTY_PAYLOAD"}

            msg = email.message_from_bytes(raw_email, policy=email.policy.default)
            subject = _decode_header(msg.get("Subject", "No Subject"))
            sender = _decode_header(msg.get("From", "Unknown"))
            to = _decode_header(msg.get("To", ""))
            cc = _decode_header(msg.get("Cc", ""))
            date_str = str(msg.get("Date", ""))
            body_info = _extract_body_and_attachments(msg)

            return {
                "success": True,
                "verified": True,
                "id": email_id,
                "subject": subject,
                "from": sender,
                "to": to,
                "cc": cc,
                "date": date_str,
                "body": body_info["body"],
                "attachments": body_info["attachments"],
                "data": {
                    "subject": subject,
                    "from": sender,
                    "to": to,
                    "date": date_str,
                    "body": body_info["body"],
                    "attachments": body_info["attachments"]
                },
                "message": f"Retrieved email '{subject}' from {sender}"
            }
        except Exception as e:
            return {"success": False, "verified": False, "error": str(e), "error_code": "IMAP_ERROR"}

    return {
        "success": False,
        "verified": False,
        "error": f"Could not find email '{email_id}'. No active IMAP session or local file matching.",
        "error_code": "NOT_FOUND"
    }


def register_email_tools(bridge: MCPBridge) -> None:
    """Register email reading tools with the MCP bridge."""
    bridge.register_manual_tool(
        name="read_emails",
        description="Read recent emails from INBOX or custom folder via IMAP or local email archive (.eml)",
        input_schema={
            "type": "object",
            "properties": {
                "folder": {"type": "string", "default": "INBOX", "description": "Email folder to read"},
                "limit": {"type": "integer", "default": 10, "description": "Maximum number of emails to retrieve"},
                "unread_only": {"type": "boolean", "default": False, "description": "Only retrieve unread emails"},
                "query": {"type": "string", "description": "Optional search term for subject or sender"}
            }
        },
        handler=read_emails,
        verification_strategy="generic"
    )

    bridge.register_manual_tool(
        name="get_email_details",
        description="Retrieve full body text, headers, and attachment list for a specific email by ID or file path",
        input_schema={
            "type": "object",
            "properties": {
                "email_id": {"type": "string", "description": "IMAP message ID or local .eml filename"},
                "folder": {"type": "string", "default": "INBOX", "description": "IMAP folder if fetching via IMAP"},
                "file_path": {"type": "string", "description": "Direct file path to a .eml file"}
            },
            "required": ["email_id"]
        },
        handler=get_email_details,
        verification_strategy="generic"
    )
