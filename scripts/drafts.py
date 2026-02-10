#!/usr/bin/env python3
"""Manage Gmail drafts — create, list, send, delete.

Usage:
    python3 drafts.py list [--pretty]
    python3 drafts.py create --to "EMAIL" --subject "SUBJECT" --body "BODY" [--cc CC] [--attach FILE...]
    python3 drafts.py send --draft-id DRAFT_ID
    python3 drafts.py delete --draft-id DRAFT_ID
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


def list_drafts(max_results=20):
    """List all drafts."""
    service = get_gmail_service()
    results = service.users().drafts().list(userId="me", maxResults=max_results).execute()
    drafts = results.get("drafts", [])

    output = []
    for draft in drafts:
        detail = service.users().drafts().get(
            userId="me", id=draft["id"], format="metadata",
            metadataHeaders=["To", "Subject", "Date"],
        ).execute()
        headers = {h["name"].lower(): h["value"] for h in detail["message"]["payload"]["headers"]}
        output.append({
            "draftId": draft["id"],
            "messageId": detail["message"]["id"],
            "to": headers.get("to", ""),
            "subject": headers.get("subject", ""),
            "snippet": detail["message"].get("snippet", ""),
        })
    return output


def create_draft(to, subject, body, cc=None, attachments=None):
    """Create a new draft."""
    service = get_gmail_service()
    profile = service.users().getProfile(userId="me").execute()

    msg = EmailMessage()
    msg["From"] = profile["emailAddress"]
    msg["To"] = to
    msg["Subject"] = subject
    if cc:
        msg["Cc"] = cc
    msg.set_content(body)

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
    result = service.users().drafts().create(
        userId="me", body={"message": {"raw": encoded}}
    ).execute()

    return {
        "status": "created",
        "draftId": result["id"],
        "to": to,
        "subject": subject,
    }


def send_draft(draft_id):
    """Send an existing draft."""
    service = get_gmail_service()
    result = service.users().drafts().send(
        userId="me", body={"id": draft_id}
    ).execute()
    return {
        "status": "sent",
        "id": result["id"],
        "threadId": result["threadId"],
        "labels": result.get("labelIds", []),
    }


def delete_draft(draft_id):
    """Delete a draft."""
    service = get_gmail_service()
    service.users().drafts().delete(userId="me", id=draft_id).execute()
    return {"status": "deleted", "draftId": draft_id}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Manage Gmail drafts")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # list
    list_parser = subparsers.add_parser("list", help="List drafts")
    list_parser.add_argument("-n", "--max", type=int, default=20)
    list_parser.add_argument("--pretty", action="store_true")

    # create
    create_parser = subparsers.add_parser("create", help="Create a draft")
    create_parser.add_argument("--to", required=True)
    create_parser.add_argument("--subject", required=True)
    create_parser.add_argument("--body", required=True)
    create_parser.add_argument("--cc")
    create_parser.add_argument("--attach", nargs="+")
    create_parser.add_argument("--pretty", action="store_true")

    # send
    send_parser = subparsers.add_parser("send", help="Send a draft")
    send_parser.add_argument("--draft-id", required=True)
    send_parser.add_argument("--pretty", action="store_true")

    # delete
    del_parser = subparsers.add_parser("delete", help="Delete a draft")
    del_parser.add_argument("--draft-id", required=True)
    del_parser.add_argument("--pretty", action="store_true")

    args = parser.parse_args()
    pretty = getattr(args, "pretty", False)

    if args.command == "list":
        result = list_drafts(args.max)
    elif args.command == "create":
        result = create_draft(args.to, args.subject, args.body, args.cc, args.attach)
    elif args.command == "send":
        result = send_draft(args.draft_id)
    elif args.command == "delete":
        result = delete_draft(args.draft_id)

    print(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))
