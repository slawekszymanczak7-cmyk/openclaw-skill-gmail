#!/usr/bin/env python3
"""Fetch upcoming Google Calendar events.

Usage:
    python3 calendar_events.py --pretty
    python3 calendar_events.py -n 20 --days 7
"""

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from auth import get_calendar_service


def get_events(max_results=10, days_ahead=3):
    """Fetch upcoming calendar events."""
    service = get_calendar_service()
    
    now = datetime.now(timezone.utc)
    time_max = now + timedelta(days=days_ahead)
    
    results = service.events().list(
        calendarId="primary",
        timeMin=now.isoformat(),
        timeMax=time_max.isoformat(),
        maxResults=max_results,
        singleEvents=True,
        orderBy="startTime",
    ).execute()
    
    events = results.get("items", [])
    output = []
    
    for event in events:
        start = event.get("start", {})
        end = event.get("end", {})
        
        entry = {
            "id": event.get("id"),
            "summary": event.get("summary", "(no title)"),
            "start": start.get("dateTime", start.get("date")),
            "end": end.get("dateTime", end.get("date")),
            "location": event.get("location"),
            "description": event.get("description", "")[:500] if event.get("description") else None,
            "status": event.get("status"),
            "attendees": [
                {"email": a.get("email"), "status": a.get("responseStatus")}
                for a in event.get("attendees", [])
            ] if event.get("attendees") else None,
            "hangoutLink": event.get("hangoutLink"),
            "htmlLink": event.get("htmlLink"),
        }
        
        # Remove None values
        entry = {k: v for k, v in entry.items() if v is not None}
        output.append(entry)
    
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch upcoming calendar events")
    parser.add_argument("-n", "--max", type=int, default=10, help="Max events (default: 10)")
    parser.add_argument("--days", type=int, default=3, help="Days ahead to look (default: 3)")
    parser.add_argument("--pretty", action="store_true", help="Pretty print JSON")
    args = parser.parse_args()
    
    events = get_events(args.max, args.days)
    print(json.dumps(events, indent=2 if args.pretty else None, ensure_ascii=False))
