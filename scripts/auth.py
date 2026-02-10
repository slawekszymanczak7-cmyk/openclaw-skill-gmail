#!/usr/bin/env python3
"""Gmail OAuth2 authentication helper.

Usage:
    # First run (interactive - opens browser):
    python3 auth.py --credentials /path/to/credentials.json

    # Subsequent runs use cached token automatically.

Token is stored at ~/.openclaw/gmail-token.json
Credentials expected at ~/.openclaw/gmail-credentials.json (or pass --credentials)
"""

import os
import sys
import json
import argparse
from pathlib import Path

TOKEN_PATH = os.path.expanduser("~/.openclaw/gmail-token.json")
CREDENTIALS_PATH = os.path.expanduser("~/.openclaw/gmail-credentials.json")

# Full Gmail access + Calendar read
SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/calendar.readonly",
]


def get_credentials(credentials_path=None):
    """Get valid OAuth2 credentials, refreshing or re-authenticating as needed."""
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError:
        print("ERROR: Missing dependencies. Run: pip3 install google-api-python-client google-auth-httplib2 google-auth-oauthlib", file=sys.stderr)
        sys.exit(1)

    creds_file = credentials_path or CREDENTIALS_PATH
    creds = None

    # Load existing token
    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    # Refresh or re-authenticate
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(creds_file):
                print(f"ERROR: Credentials file not found at {creds_file}", file=sys.stderr)
                print("Download from GCP Console > APIs & Services > Credentials > OAuth 2.0 Client", file=sys.stderr)
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(creds_file, SCOPES)
            creds = flow.run_local_server(port=0)

        # Save token
        with open(TOKEN_PATH, "w") as f:
            f.write(creds.to_json())
        os.chmod(TOKEN_PATH, 0o600)

    return creds


def get_gmail_service(credentials_path=None):
    """Return an authenticated Gmail API service."""
    from googleapiclient.discovery import build
    creds = get_credentials(credentials_path)
    return build("gmail", "v1", credentials=creds)


def get_calendar_service(credentials_path=None):
    """Return an authenticated Calendar API service."""
    from googleapiclient.discovery import build
    creds = get_credentials(credentials_path)
    return build("calendar", "v3", credentials=creds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Authenticate with Gmail OAuth2")
    parser.add_argument("--credentials", help="Path to OAuth credentials JSON")
    args = parser.parse_args()

    creds = get_credentials(args.credentials)
    
    # Verify by getting user profile
    from googleapiclient.discovery import build
    service = build("gmail", "v1", credentials=creds)
    profile = service.users().getProfile(userId="me").execute()
    print(json.dumps({
        "status": "authenticated",
        "email": profile["emailAddress"],
        "messagesTotal": profile.get("messagesTotal"),
        "threadsTotal": profile.get("threadsTotal"),
        "token_path": TOKEN_PATH,
    }, indent=2))
