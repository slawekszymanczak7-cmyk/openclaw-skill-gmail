#!/usr/bin/env python3
"""Send an email via Gmail API.

Usage:
    python3 send.py --to "alice@example.com" --subject "Hello" --body "Message body"
    python3 send.py --to "alice@example.com" --subject "Re: thread" --body "Reply" --thread-id 18d...
    python3 send.py --to "alice@example.com" --subject "Doc" --body "See attached" --attach /path/to/file.pdf
"""

import argparse
import json
import sys
import base64
import mimetypes
from email.message import EmailMessage
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from auth import get_gmail_service


def send_email(to, subject, body, cc=None, bcc=None, thread_id=None, attachments=None, reply_to_message_id=None):
    """Send an email and return the sent message metadata."""
    service = get_gmail_service()
    
    # Get sender email
    profile = service.users().getProfile(userId="me").execute()
    sender = profile["emailAddress"]
    
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = to
    msg["Subject"] = subject
    
    if cc:
        msg["Cc"] = cc
    if bcc:
        msg["Bcc"] = bcc
    if reply_to_message_id:
        msg["In-Reply-To"] = reply_to_message_id
        msg["References"] = reply_to_message_id
    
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
    
    send_body = {"raw": encoded}
    if thread_id:
        send_body["threadId"] = thread_id
    
    result = service.users().messages().send(userId="me", body=send_body).execute()
    
    return {
        "status": "sent",
        "id": result["id"],
        "threadId": result["threadId"],
        "to": to,
        "subject": subject,
        "from": sender,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Send email via Gmail API")
    parser.add_argument("--to", required=True, help="Recipient email")
    parser.add_argument("--subject", required=True, help="Email subject")
    parser.add_argument("--body", required=True, help="Email body text")
    parser.add_argument("--cc", help="CC recipients")
    parser.add_argument("--bcc", help="BCC recipients")
    parser.add_argument("--thread-id", help="Thread ID for replies")
    parser.add_argument("--reply-to", help="Message-ID header for threading")
    parser.add_argument("--attach", nargs="+", help="File paths to attach")
    parser.add_argument("--pretty", action="store_true", help="Pretty print JSON")
    args = parser.parse_args()
    
    result = send_email(
        to=args.to,
        subject=args.subject,
        body=args.body,
        cc=args.cc,
        bcc=args.bcc,
        thread_id=args.thread_id,
        reply_to_message_id=args.reply_to,
        attachments=args.attach,
    )
    print(json.dumps(result, indent=2 if args.pretty else None, ensure_ascii=False))
