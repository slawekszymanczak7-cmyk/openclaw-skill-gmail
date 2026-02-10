#!/usr/bin/env python3
"""Modify Gmail messages — mark read/unread, archive, trash, star, label.

Usage:
    python3 modify.py --id MESSAGE_ID --mark-read
    python3 modify.py --id MESSAGE_ID --archive
    python3 modify.py --id MESSAGE_ID --trash
    python3 modify.py --id MESSAGE_ID --star
    python3 modify.py --id MESSAGE_ID --unstar
    python3 modify.py --id MESSAGE_ID --add-labels LABEL1 LABEL2
    python3 modify.py --id MESSAGE_ID --remove-labels LABEL1 LABEL2
    python3 modify.py --ids ID1 ID2 ID3 --mark-read  (batch)
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from auth import get_gmail_service


def modify_message(service, message_id, add_labels=None, remove_labels=None):
    """Modify labels on a single message."""
    body = {}
    if add_labels:
        body["addLabelIds"] = add_labels
    if remove_labels:
        body["removeLabelIds"] = remove_labels

    result = service.users().messages().modify(
        userId="me", id=message_id, body=body
    ).execute()

    return {
        "id": result["id"],
        "labels": result.get("labelIds", []),
    }


def trash_message(service, message_id):
    """Move message to trash."""
    service.users().messages().trash(userId="me", id=message_id).execute()
    return {"id": message_id, "status": "trashed"}


def untrash_message(service, message_id):
    """Remove message from trash."""
    service.users().messages().untrash(userId="me", id=message_id).execute()
    return {"id": message_id, "status": "untrashed"}


def process_messages(message_ids, action, add_labels=None, remove_labels=None):
    """Process one or more messages."""
    service = get_gmail_service()
    results = []

    for msg_id in message_ids:
        if action == "trash":
            results.append(trash_message(service, msg_id))
        elif action == "untrash":
            results.append(untrash_message(service, msg_id))
        else:
            results.append(modify_message(service, msg_id, add_labels, remove_labels))

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Modify Gmail messages")
    
    # Message selection
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--id", help="Single message ID")
    group.add_argument("--ids", nargs="+", help="Multiple message IDs (batch)")
    
    # Actions
    parser.add_argument("--mark-read", action="store_true", help="Mark as read")
    parser.add_argument("--mark-unread", action="store_true", help="Mark as unread")
    parser.add_argument("--archive", action="store_true", help="Remove from inbox")
    parser.add_argument("--unarchive", action="store_true", help="Move back to inbox")
    parser.add_argument("--trash", action="store_true", help="Move to trash")
    parser.add_argument("--untrash", action="store_true", help="Remove from trash")
    parser.add_argument("--star", action="store_true", help="Add star")
    parser.add_argument("--unstar", action="store_true", help="Remove star")
    parser.add_argument("--add-labels", nargs="+", help="Labels to add")
    parser.add_argument("--remove-labels", nargs="+", help="Labels to remove")
    parser.add_argument("--pretty", action="store_true", help="Pretty print JSON")
    
    args = parser.parse_args()
    
    message_ids = [args.id] if args.id else args.ids
    add_labels = list(args.add_labels or [])
    remove_labels = list(args.remove_labels or [])
    
    # Map flags to label changes
    if args.mark_read:
        remove_labels.append("UNREAD")
    if args.mark_unread:
        add_labels.append("UNREAD")
    if args.archive:
        remove_labels.append("INBOX")
    if args.unarchive:
        add_labels.append("INBOX")
    if args.star:
        add_labels.append("STARRED")
    if args.unstar:
        remove_labels.append("STARRED")
    
    # Determine action type
    if args.trash:
        action = "trash"
    elif args.untrash:
        action = "untrash"
    else:
        action = "modify"
        if not add_labels and not remove_labels:
            print("ERROR: No action specified. Use --mark-read, --archive, --trash, etc.", file=sys.stderr)
            sys.exit(1)
    
    results = process_messages(message_ids, action, add_labels, remove_labels)
    print(json.dumps(results, indent=2 if args.pretty else None, ensure_ascii=False))
