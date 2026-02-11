# Quickstart: Bronze Tier Foundation

## Prerequisites

1. **Python 3.11+** installed
2. **Obsidian** installed with vault pointing to this repository
3. **Google Cloud project** with Gmail API enabled
4. **OAuth2 credentials** downloaded as `credentials.json`

## Step 1: Install Python Dependencies

```bash
pip install google-api-python-client google-auth-oauthlib google-auth-httplib2 python-dotenv pyyaml
```

## Step 2: Configure Environment

Create a `.env` file in the project root (already in `.gitignore`):

```
GMAIL_WATCH_ADDRESS=your-email@gmail.com
```

## Step 3: Set Up Gmail OAuth2

Place your `credentials.json` in `watchers/gmail/`. On first run, the watcher will open a browser for OAuth2 consent. The resulting `token.json` is saved automatically.

## Step 4: Verify Vault Structure

Confirm these folders exist (they should already):

```
/Inbox/
/Needs_Action/
/Pending_Approval/
/Approved/
/Rejected/
/Done/
/Logs/
```

## Step 5: Run the Gmail Watcher

```bash
python watchers/gmail/gmail_watcher.py
```

Expected output: new `.md` files in `/Needs_Action/` for each unread email.

## Step 6: Process Messages

Invoke the message-triage-reply skill in Claude Code to process files in `/Needs_Action/`.

## Step 7: Review Dashboard

Open `Dashboard.md` in Obsidian to see folder counts, recent logs, and system health.

## Step 8: Approve or Reject

Review draft replies in `/Pending_Approval/`. Move to `/Approved/` or `/Rejected/`.

## Verification Checklist

- [ ] Gmail watcher creates valid `.md` files in `/Needs_Action/`
- [ ] No credentials are stored in any vault `.md` or `.json` file
- [ ] Log entries appear in `/Logs/YYYY-MM-DD.json`
- [ ] Dashboard shows accurate folder counts
- [ ] Draft replies in `/Pending_Approval/` follow Company Handbook tone
