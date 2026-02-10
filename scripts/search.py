#!/usr/bin/env python3
"""Search Gmail messages.

Usage:
    python3 search.py -q "is:unread" -n 10 --pretty
    python3 search.py -q "from:alice@example.com newer_than:1d"
    python3 search.py -q "subject:invoice has:attachment"
    python3 search.py -q "in:inbox is:unread" --full
"""

import argparse
import json
import sys
import base64
from email.utils import parseaddr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from auth import get_gmail_service


def decode_body(payload):
    """Extract plain text body from message payload."""
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")
    
    parts = payload.get("parts", [])
    for part in parts:
        if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
            return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
        # Recurse into multipart
        if part.get("parts"):
            result = decode_body(part)
            if result:
                return result
    return None


def get_header(headers, name):
    """Get a header value by name."""
    for h in headers:
        if h["name"].lower() == name.lower():
            return h["value"]
    return None


def search_messages(query, max_results=10, include_body=False):
    """Search Gmail and return message details."""
    service = get_gmail_service()
    
    results = service.users().messages().list(
        userId="me",
        q=query,
        maxResults=max_results,
    ).execute()
    
    messages = results.get("messages", [])
    if not messages:
        return []
    
    output = []
    for msg_ref in messages:
        msg = service.users().messages().get(
            userId="me",
            id=msg_ref["id"],
            format="full" if include_body else "metadata",
            metadataHeaders=["From", "To", "Subject", "Date"] if not include_body else None,
        ).execute()
        
        headers = msg.get("payload", {}).get("headers", [])
        
        entry = {
            "id": msg["id"],
            "threadId": msg["threadId"],
            "snippet": msg.get("snippet", ""),
            "from": get_header(headers, "From") or "",
            "to": get_header(headers, "To") or "",
            "subject": get_header(headers, "Subject") or "",
            "date": get_header(headers, "Date") or "",
            "labels": msg.get("labelIds", []),
            "unread": "UNREAD" in msg.get("labelIds", []),
        }
        
        if include_body:
            body = decode_body(msg.get("payload", {}))
            if body:
                # Truncate very long bodies
                entry["body"] = body[:5000] if len(body) > 5000 else body
        
        output.append(entry)
    
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Search Gmail messages")
    parser.add_argument("-q", "--query", required=True, help="Gmail search query")
    parser.add_argument("-n", "--max", type=int, default=10, help="Max results (default: 10)")
    parser.add_argument("--full", action="store_true", help="Include message body")
    parser.add_argument("--pretty", action="store_true", help="Pretty print JSON")
    args = parser.parse_args()
    
    results = search_messages(args.query, args.max, args.full)
    print(json.dumps(results, indent=2 if args.pretty else None, ensure_ascii=False))
