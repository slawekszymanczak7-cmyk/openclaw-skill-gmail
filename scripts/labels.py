#!/usr/bin/env python3
"""List Gmail labels.

Usage:
    python3 labels.py --pretty
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from auth import get_gmail_service


def list_labels():
    """List all Gmail labels."""
    service = get_gmail_service()
    results = service.users().labels().list(userId="me").execute()
    labels = results.get("labels", [])
    return [{"id": l["id"], "name": l["name"], "type": l.get("type")} for l in labels]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="List Gmail labels")
    parser.add_argument("--pretty", action="store_true", help="Pretty print JSON")
    args = parser.parse_args()
    
    labels = list_labels()
    print(json.dumps(labels, indent=2 if args.pretty else None, ensure_ascii=False))
