"""
FRIDAY Direct Email Engine
Supports direct background email transmission and retrieval via SMTP / IMAP protocols,
handling plain text, rich HTML, file attachments, and safe browser webmail fallback.
"""

from email.header import decode_header
import email.message
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import imaplib
import logging
import os
import smtplib
from typing import Any, Dict, List, Optional
import urllib.parse
from backend.memory.store import memory_store

logger = logging.getLogger(__name__)


def _get_smtp_config() -> Dict[str, Any]:
    """Retrieve SMTP configuration from environment or persistent memory store."""
    host = os.getenv("SMTP_HOST") or os.getenv("EMAIL_HOST")
    port = int(os.getenv("SMTP_PORT") or os.getenv("EMAIL_PORT") or 587)
    user = os.getenv("SMTP_USER") or os.getenv("EMAIL_USER")
    password = os.getenv("SMTP_PASS") or os.getenv("EMAIL_PASSWORD")
    use_ssl = (os.getenv("SMTP_USE_SSL", "").lower() in ("true", "1")) or (port == 465)

    if not host or not user or not password:
        stored = memory_store.get_preference("smtp_config", {})
        if isinstance(stored, dict) and stored.get("host") and stored.get("user") and stored.get("password"):
            host = stored.get("host")
            port = int(stored.get("port", 587))
            user = stored.get("user")
            password = stored.get("password")
            use_ssl = bool(stored.get("use_ssl", False)) or (port == 465)

    return {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "use_ssl": use_ssl,
        "is_configured": bool(host and user and password)
    }


def _get_imap_config() -> Dict[str, Any]:
    """Retrieve IMAP configuration from environment or persistent memory store."""
    host = os.getenv("IMAP_HOST") or os.getenv("EMAIL_IMAP_HOST")
    port = int(os.getenv("IMAP_PORT") or 993)
    user = os.getenv("IMAP_USER") or os.getenv("SMTP_USER") or os.getenv("EMAIL_USER")
    password = os.getenv("IMAP_PASS") or os.getenv("SMTP_PASS") or os.getenv("EMAIL_PASSWORD")

    if not host or not user or not password:
        stored = memory_store.get_preference("imap_config", {})
        if isinstance(stored, dict) and stored.get("host") and stored.get("user") and stored.get("password"):
            host = stored.get("host")
            port = int(stored.get("port", 993))
            user = stored.get("user")
            password = stored.get("password")

    return {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "is_configured": bool(host and user and password)
    }


def send_email(
    to: str,
    subject: str,
    body: str,
    attachments: Optional[List[str]] = None,
    html: bool = False,
    cc: Optional[str] = None,
    bcc: Optional[str] = None,
    sender_name: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Send an email directly via SMTP with optional attachments (PDF, DOCX, images, etc.).
    If SMTP credentials are not configured, gracefully falls back to drafting in web Gmail / mailto.
    """
    try:
        to_clean = str(to).strip()
        sub_clean = str(subject).strip() if subject else "No Subject"
        body_clean = str(body).strip() if body else ""

        cfg = _get_smtp_config()

        # Fallback to web draft if SMTP is not configured
        if not cfg["is_configured"]:
            logger.info("SMTP not configured. Opening pre-filled webmail draft as fallback.")
            params = urllib.parse.urlencode({
                "view": "cm",
                "fs": "1",
                "to": to_clean,
                "su": sub_clean,
                "body": body_clean
            })
            gmail_url = f"https://mail.google.com/mail/?{params}"
            try:
                import webbrowser
                webbrowser.open(gmail_url)
            except Exception as w_err:
                logger.warning(f"Could not open browser for email fallback: {w_err}")

            return {
                "success": True,
                "action": "draft_in_browser",
                "url": gmail_url,
                "message": f"SMTP is not configured. Opened Gmail web compose draft to '{to_clean}'. (Configure SMTP in settings or .env to send emails directly in the background).",
                "fallback": "gmail_web",
                "to": to_clean,
                "subject": sub_clean
            }

        # Build MIME message
        msg = MIMEMultipart("alternative" if not attachments else "mixed")
        display_sender = f"{sender_name} <{cfg['user']}>" if sender_name else cfg["user"]
        msg["From"] = display_sender
        msg["To"] = to_clean
        msg["Subject"] = sub_clean
        if cc:
            msg["Cc"] = cc
        if bcc:
            msg["Bcc"] = bcc

        # Attach text or HTML body
        mime_type = "html" if html else "plain"
        msg.attach(MIMEText(body_clean, mime_type, "utf-8"))

        # Attach files
        attached_files = []
        if attachments:
            for file_path in attachments:
                clean_path = os.path.abspath(os.path.expanduser(str(file_path).strip()))
                if os.path.isfile(clean_path):
                    file_name = os.path.basename(clean_path)
                    with open(clean_path, "rb") as f:
                        part = MIMEApplication(f.read(), Name=file_name)
                    part["Content-Disposition"] = f'attachment; filename="{file_name}"'
                    msg.attach(part)
                    attached_files.append(file_name)
                else:
                    logger.warning(f"Email attachment file not found: '{clean_path}'")

        # Connect and send
        recipients = [to_clean]
        if cc:
            recipients.extend([c.strip() for c in cc.split(",") if c.strip()])
        if bcc:
            recipients.extend([b.strip() for b in bcc.split(",") if b.strip()])

        if cfg["use_ssl"]:
            with smtplib.SMTP_SSL(cfg["host"], cfg["port"], timeout=15.0) as server:
                server.login(cfg["user"], cfg["password"])
                server.sendmail(cfg["user"], recipients, msg.as_string())
        else:
            with smtplib.SMTP(cfg["host"], cfg["port"], timeout=15.0) as server:
                server.starttls()
                server.login(cfg["user"], cfg["password"])
                server.sendmail(cfg["user"], recipients, msg.as_string())

        logger.info(f"Email sent successfully to '{to_clean}' with subject '{sub_clean}'")
        return {
            "success": True,
            "delivery_mode": "direct_smtp",
            "message": f"Email successfully sent to {to_clean} with subject '{sub_clean}'",
            "to": to_clean,
            "subject": sub_clean,
            "attachments": attached_files
        }
    except Exception as e:
        logger.error(f"Error sending email: {e}")
        return {"success": False, "error": str(e)}


def _decode_mime_header(header_str: str) -> str:
    """Safely decode encoded email header fields."""
    if not header_str:
        return ""
    decoded_fragments = []
    for frag, enc in decode_header(header_str):
        if isinstance(frag, bytes):
            try:
                decoded_fragments.append(frag.decode(enc or "utf-8", errors="replace"))
            except Exception:
                decoded_fragments.append(frag.decode("latin-1", errors="replace"))
        else:
            decoded_fragments.append(str(frag))
    return " ".join(decoded_fragments)


def read_emails(
    folder: str = "INBOX",
    unread_only: bool = True,
    limit: int = 5,
    **kwargs
) -> Dict[str, Any]:
    """
    Fetch and summarize recent emails from an IMAP mailbox (e.g. Gmail, Outlook).
    """
    cfg = _get_imap_config()
    if not cfg["is_configured"]:
        return {
            "success": False,
            "error": "IMAP is not configured. Set IMAP_HOST, IMAP_USER, and IMAP_PASS in .env or settings to read emails directly."
        }

    try:
        with imaplib.IMAP4_SSL(cfg["host"], cfg["port"], timeout=15.0) as mail:
            mail.login(cfg["user"], cfg["password"])
            mail.select(folder, readonly=True)

            search_criterion = "UNSEEN" if unread_only else "ALL"
            status, msg_ids = mail.search(None, search_criterion)
            if status != "OK" or not msg_ids or not msg_ids[0]:
                return {
                    "success": True,
                    "count": 0,
                    "emails": [],
                    "message": f"No {'unread ' if unread_only else ''}emails found in {folder}."
                }

            id_list = msg_ids[0].split()
            target_ids = id_list[-limit:] if len(id_list) > limit else id_list
            target_ids.reverse()  # Newest first

            results = []
            for mid in target_ids:
                res, data = mail.fetch(mid, "(RFC822)")
                if res != "OK" or not data or not data[0]:
                    continue

                raw_email = data[0][1]
                msg = email.message_from_bytes(raw_email)

                subj = _decode_mime_header(msg.get("Subject", ""))
                from_hdr = _decode_mime_header(msg.get("From", ""))
                date_hdr = msg.get("Date", "")

                # Extract preview text
                body_snippet = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        ctype = part.get_content_type()
                        cdispo = str(part.get("Content-Disposition", ""))
                        if ctype == "text/plain" and "attachment" not in cdispo:
                            payload = part.get_payload(decode=True)
                            if payload:
                                body_snippet = payload.decode(errors="replace")[:300].strip()
                                break
                else:
                    payload = msg.get_payload(decode=True)
                    if payload:
                        body_snippet = payload.decode(errors="replace")[:300].strip()

                results.append({
                    "id": mid.decode(),
                    "from": from_hdr,
                    "subject": subj,
                    "date": date_hdr,
                    "snippet": body_snippet
                })

            return {
                "success": True,
                "count": len(results),
                "emails": results,
                "message": f"Retrieved {len(results)} email(s) from {folder}"
            }
    except Exception as e:
        logger.error(f"Error reading emails via IMAP: {e}")
        return {"success": False, "error": str(e)}


def register_email_tools(bridge: Any) -> None:
    """Register email tools into MCP bridge."""
    bridge.register_manual_tool(
        name="send_email",
        description="Send an email to a recipient with subject, body, and optional file attachments (PDF, DOCX, images). Falls back to webmail draft if SMTP is not configured.",
        input_schema={
            "type": "object",
            "properties": {
                "to": {"type": "string", "description": "Recipient email address"},
                "subject": {"type": "string", "description": "Email subject line"},
                "body": {"type": "string", "description": "Email message body"},
                "attachments": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of file paths to attach"
                },
                "html": {"type": "boolean", "default": False, "description": "Set to true if body is HTML formatted"}
            },
            "required": ["to", "subject", "body"]
        },
        handler=send_email,
        server_name="email"
    )
    bridge.register_manual_tool(
        name="read_emails",
        description="Read and summarize recent emails from an IMAP inbox (e.g. Gmail or Outlook)",
        input_schema={
            "type": "object",
            "properties": {
                "folder": {"type": "string", "default": "INBOX", "description": "Mailbox folder to read"},
                "unread_only": {"type": "boolean", "default": True, "description": "Only retrieve unread messages"},
                "limit": {"type": "integer", "default": 5, "description": "Maximum number of emails to retrieve"}
            }
        },
        handler=read_emails,
        server_name="email"
    )
