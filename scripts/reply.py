#!/usr/bin/env python3
"""Reply to a Gmail message.

Usage:
    python3 reply.py --id MESSAGE_ID --body "Reply text" [--reply-all] [--attach FILE...] [--pretty]
"""

import argparse
import json
import sys
import base64
from email.message import EmailMessage
from pathlib import Path
import mimetypes

sys.path.insert(0, str(Path(__file__).parent))
from auth import get_gmail_service


def reply_to_message(message_id, body, reply_all=False, attachments=None):
    """Reply to a specific message within its thread."""
    service = get_gmail_service()

    # Get original message
    original = service.users().messages().get(
        userId="me", id=message_id, format="metadata",
        metadataHeaders=["From", "To", "Cc", "Subject", "Message-ID"],
    ).execute()

    headers = {h["name"].lower(): h["value"] for h in original["payload"]["headers"]}
    thread_id = original["threadId"]

    # Get sender email
    profile = service.users().getProfile(userId="me").execute()
    me = profile["emailAddress"]

    # Determine recipients
    reply_to = headers.get("from", "")
    subject = headers.get("subject", "")
    if not subject.lower().startswith("re:"):
        subject = f"Re: {subject}"

    msg = EmailMessage()
    msg["From"] = me
    msg["To"] = reply_to
    msg["Subject"] = subject

    if reply_all:
        # Add original To and Cc, excluding ourselves
        all_recipients = set()
        for field in ["to", "cc"]:
            val = headers.get(field, "")
            if val:
                for addr in val.split(","):
                    addr = addr.strip()
                    if me.lower() not in addr.lower():
                        all_recipients.add(addr)
        # Original sender already in To
        if all_recipients:
            msg["Cc"] = ", ".join(all_recipients)

    # Threading headers
    original_msg_id = headers.get("message-id", "")
    if original_msg_id:
        msg["In-Reply-To"] = original_msg_id
        msg["References"] = original_msg_id

    msg.set_content(body)

    # Attachments
    if attachments:
        for filepath in attachments:
            path = Path(filepath)
            if not path.exists():
                print(f"WARNING: Attachment not found: {filepath}", file=sys.stderr)
                continue
            mime_type, _ = mimetypes.guess_type(str(path))
            if mime_type is None:
                mime_type = "application/octet-stream"
            maintype, subtype = mime_type.split("/", 1)
            with open(path, "rb") as f:
                msg.add_attachment(f.read(), maintype=maintype, subtype=subtype, filename=path.name)

    encoded = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    result = service.users().messages().send(
        userId="me", body={"raw": encoded, "threadId": thread_id}
    ).execute()

    return {
        "status": "replied",
        "id": result["id"],
        "threadId": result["threadId"],
        "to": reply_to,
        "subject": subject,
        "replyAll": reply_all,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reply to a Gmail message")
    parser.add_argument("--id", required=True, help="Message ID to reply to")
    parser.add_argument("--body", required=True, help="Reply body text")
    parser.add_argument("--reply-all", action="store_true", help="Reply to all recipients")
    parser.add_argument("--attach", nargs="+", help="File paths to attach")
    parser.add_argument("--pretty", action="store_true", help="Pretty print JSON")
    args = parser.parse_args()

    result = reply_to_message(args.id, args.body, args.reply_all, args.attach)
    print(json.dumps(result, indent=2 if args.pretty else None, ensure_ascii=False))
