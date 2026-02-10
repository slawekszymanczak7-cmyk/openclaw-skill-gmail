# 📧 Gmail & Calendar Skill for OpenClaw

Access Gmail and Google Calendar using **your own GCP OAuth2 credentials**. No shared third-party OAuth apps — your credentials, your control.

Built for [OpenClaw](https://github.com/openclaw/openclaw).

## Why?

Shared OAuth clients (like those in third-party CLIs) can get your account suspended. This skill uses your own GCP project, so Google sees it as a legitimate first-party app.

## Features

- **Search emails** — full Gmail query syntax
- **Send emails** — with CC/BCC, attachments, threading
- **Reply** — reply / reply-all with proper threading
- **Modify** — mark read/unread, archive, trash, star, label (batch supported)
- **Drafts** — create, list, send, delete
- **Calendar** — upcoming events with attendees and meet links
- **Labels** — list all labels

## Installation

1. Clone into your OpenClaw workspace skills folder:

```bash
cd ~/.openclaw/workspace/skills
git clone https://github.com/zhiyuanw0/openclaw-skill-gmail.git gmail
```

2. Install dependencies:

```bash
pip3 install -r gmail/requirements.txt
```

3. Set up GCP OAuth (one-time):
   - Go to [console.cloud.google.com](https://console.cloud.google.com)
   - Create a project
   - Enable **Gmail API** and **Google Calendar API**
   - OAuth consent screen → External → add your email as test user
   - Create credentials → OAuth client ID → **Desktop app**
   - Download JSON, save as `~/.openclaw/gmail-credentials.json`

4. Authenticate (opens browser):

```bash
python3 gmail/scripts/auth.py
```

5. Start a new OpenClaw session — the skill will be picked up automatically.

## Scripts

All scripts output JSON. Use `--pretty` for readable output.

### Search emails

```bash
python3 scripts/search.py -q "is:unread newer_than:1d" -n 10 --pretty
python3 scripts/search.py -q "from:alice@example.com" --full  # include body
```

### Send email

```bash
python3 scripts/send.py --to "alice@example.com" --subject "Hello" --body "Message"
python3 scripts/send.py --to "bob@example.com" --subject "Doc" --body "See attached" --attach file.pdf
```

### Reply

```bash
python3 scripts/reply.py --id MESSAGE_ID --body "Thanks!"
python3 scripts/reply.py --id MESSAGE_ID --body "Noted" --reply-all
```

### Modify messages

```bash
python3 scripts/modify.py --id MSG_ID --mark-read
python3 scripts/modify.py --id MSG_ID --archive
python3 scripts/modify.py --id MSG_ID --trash
python3 scripts/modify.py --ids ID1 ID2 ID3 --mark-read  # batch
```

### Drafts

```bash
python3 scripts/drafts.py list --pretty
python3 scripts/drafts.py create --to "alice@example.com" --subject "Draft" --body "WIP"
python3 scripts/drafts.py send --draft-id DRAFT_ID
python3 scripts/drafts.py delete --draft-id DRAFT_ID
```

### Calendar events

```bash
python3 scripts/calendar_events.py --pretty
python3 scripts/calendar_events.py -n 20 --days 7
```

### List labels

```bash
python3 scripts/labels.py --pretty
```

## Security

- **Your own OAuth app** — no shared credentials, no suspension risk
- Token stored at `~/.openclaw/gmail-token.json` (600 permissions, auto-refreshes)
- Credentials at `~/.openclaw/gmail-credentials.json`
- Scopes: `gmail.modify`, `gmail.send`, `calendar.readonly`
- No secrets in code — everything reads from local credential files

## License

MIT
