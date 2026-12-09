---
name: messaging_and_communication
description: Open WhatsApp, Telegram, or email and send a message to a contact or recipient.
triggers:
  - send whatsapp
  - whatsapp and
  - message on whatsapp
  - send a message
  - message to
  - telegram
  - send email
  - compose email
tools:
  - send_whatsapp_message
  - send_telegram_message
  - compose_email
escalate: true
---

1. For WhatsApp ("open WhatsApp and message X '...'" or "send a WhatsApp message to X"):
   - Call `send_whatsapp_message(contact="<name_or_number>", message="<exact_message>")` directly.
   - Do NOT separately call `launch_app` or `type_text` first; `send_whatsapp_message` already opens/focuses WhatsApp, searches the contact, and sends the message.
2. For Telegram:
   - Call `send_telegram_message(recipient="<username>", message="<exact_message>")`.
3. For Email:
   - Call `compose_email(to="<email_or_contact>", subject="<subject>", body="<body_text>")`.
4. Confirm to the user who the message was sent/drafted to and what text was used.
