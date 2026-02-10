---
name: gmail
description: Gmail and Google Calendar access via OAuth2. Search, read, send emails and check calendar events.
---

# Gmail & Calendar Skill

Access Gmail and Google Calendar using your own GCP OAuth2 credentials. No shared third-party OAuth apps.

## Setup (one-time)

1. Create a GCP project at https://console.cloud.google.com
2. Enable **Gmail API** and **Google Calendar API**
3. Create OAuth consent screen (External, add your email as test user)
4. Create credentials → OAuth client ID → **Desktop app**
5. Download JSON, save as `~/.openclaw/gmail-credentials.json`
6. Install dependencies: `pip3 install -r {baseDir}/requirements.txt`
7. Run auth (opens browser): `python3 {baseDir}/scripts/auth.py`

Token cached at `~/.openclaw/gmail-token.json` (auto-refreshes).

## Scripts

All scripts output JSON. Use `--pretty` for readable output.

### Search emails

```bash
python3 {baseDir}/scripts/search.py -q "QUERY" -n MAX [--full] [--pretty]
```

- `-q` — Gmail search query (same syntax as Gmail search bar)
- `-n` — Max results (default: 10)
- `--full` — Include message body (truncated to 5000 chars)
- Returns: id, threadId, from, to, subject, date, snippet, labels, unread

**Common queries:**
- `is:unread` — unread messages
- `is:unread newer_than:1d` — unread in last 24h
- `from:alice@example.com` — from specific sender
- `subject:invoice has:attachment` — subject + attachment filter
- `in:inbox is:unread -category:promotions` — inbox only, skip promos
- `newer_than:7d label:important` — important in last week

### Send email

```bash
python3 {baseDir}/scripts/send.py --to "EMAIL" --subject "SUBJECT" --body "BODY" [--cc CC] [--bcc BCC] [--thread-id ID] [--reply-to MSG_ID] [--attach FILE...] [--pretty]
```

- `--thread-id` — reply within a thread
- `--reply-to` — Message-ID header for proper threading
- `--attach` — one or more file paths

### Calendar events

```bash
python3 {baseDir}/scripts/calendar_events.py [-n MAX] [--days DAYS] [--pretty]
```

- `-n` — Max events (default: 10)
- `--days` — Days ahead (default: 3)
- Returns: summary, start, end, location, attendees, meet link

### Reply to a message

```bash
python3 {baseDir}/scripts/reply.py --id MESSAGE_ID --body "Reply text" [--reply-all] [--attach FILE...] [--pretty]
```

- `--id` — Message ID from search results
- `--reply-all` — Reply to all recipients (To + Cc)
- Automatically threads the reply, preserves subject with "Re:" prefix

### Modify messages

```bash
python3 {baseDir}/scripts/modify.py --id MESSAGE_ID [ACTION] [--pretty]
python3 {baseDir}/scripts/modify.py --ids ID1 ID2 ID3 [ACTION] [--pretty]
```

Actions (combinable):
- `--mark-read` / `--mark-unread`
- `--archive` / `--unarchive`
- `--trash` / `--untrash`
- `--star` / `--unstar`
- `--add-labels LABEL1 LABEL2`
- `--remove-labels LABEL1 LABEL2`

Supports batch: use `--ids` for multiple messages.

### Drafts

```bash
python3 {baseDir}/scripts/drafts.py list [--pretty]
python3 {baseDir}/scripts/drafts.py create --to "EMAIL" --subject "SUBJECT" --body "BODY" [--cc CC] [--attach FILE...]
python3 {baseDir}/scripts/drafts.py send --draft-id DRAFT_ID
python3 {baseDir}/scripts/drafts.py delete --draft-id DRAFT_ID
```

### List labels

```bash
python3 {baseDir}/scripts/labels.py [--pretty]
```

## Security

- OAuth credentials stored at `~/.openclaw/gmail-credentials.json` (your own GCP app)
- Token stored at `~/.openclaw/gmail-token.json` (600 permissions)
- No shared OAuth clients — your credentials, your control
- Scopes: `gmail.modify`, `gmail.send`, `calendar.readonly`

## Important

- **Always confirm with the user before sending emails** — never send without explicit approval
- Search/read operations are safe to run freely
- Calendar is read-only
