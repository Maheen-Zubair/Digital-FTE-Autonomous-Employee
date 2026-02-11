"""
Gmail Watcher — Digital FTE Bronze Tier
========================================
Connects to Gmail via OAuth2 (read-only scope), fetches unread emails,
and creates structured .md files in /Needs_Action/ following the
watcher file contract.

Usage:
    python gmail_watcher.py              # Normal run
    python gmail_watcher.py --dry-run    # Preview without writing files

Constitution compliance:
    - Local-first: all data in vault, no external DB
    - HITL: watcher only writes to /Needs_Action/, never sends
    - Security: OAuth2 tokens in .gitignored files, zero plaintext creds
    - Accountability: 100% JSON logging in /Logs/
"""

import argparse
import base64
import datetime
import json
import os
import re
import sys
from email.utils import parseaddr
from html.parser import HTMLParser
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent  # watchers/gmail/ → project root

CREDENTIALS_PATH = SCRIPT_DIR / "credentials.json"
TOKEN_PATH = SCRIPT_DIR / "token.json"
PROCESSED_IDS_PATH = SCRIPT_DIR / ".processed_ids.json"

NEEDS_ACTION_DIR = PROJECT_ROOT / "Needs_Action"
LOGS_DIR = PROJECT_ROOT / "Logs"

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
MAX_BODY_LENGTH = 10_000
GMAIL_QUERY = "is:unread"


# ---------------------------------------------------------------------------
# T015: OAuth2 Authentication
# ---------------------------------------------------------------------------

def authenticate():
    """Build and return an authenticated Gmail API service object.

    Loads credentials from credentials.json, refreshes or initiates
    OAuth2 flow as needed, and saves token.json for future runs.
    """
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError as e:
        print(f"ERROR: Missing dependency — {e}")
        print("Run: pip install -r requirements.txt")
        sys.exit(1)

    creds = None

    # Load existing token
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    # Refresh or run OAuth2 flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_PATH.exists():
                print(f"ERROR: credentials.json not found at {CREDENTIALS_PATH}")
                print("Download OAuth2 client credentials from Google Cloud Console.")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH), SCOPES
            )
            creds = flow.run_local_server(port=0)

        # Save token for next run
        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")

    # Load GMAIL_WATCH_ADDRESS from .env (informational)
    try:
        from dotenv import load_dotenv
        load_dotenv(PROJECT_ROOT / ".env")
    except ImportError:
        pass  # dotenv is optional for auth; address is informational

    service = build("gmail", "v1", credentials=creds)
    return service


# ---------------------------------------------------------------------------
# T016: Email Listing
# ---------------------------------------------------------------------------

def list_unread_messages(service):
    """Query Gmail for unread messages. Returns list of message stubs.

    Each stub has at minimum: {'id': str, 'threadId': str}.
    Handles pagination via nextPageToken.
    Returns empty list if inbox is empty.
    """
    messages = []
    page_token = None

    while True:
        kwargs = {"userId": "me", "q": GMAIL_QUERY}
        if page_token:
            kwargs["pageToken"] = page_token

        result = service.users().messages().list(**kwargs).execute()

        batch = result.get("messages", [])
        messages.extend(batch)

        page_token = result.get("nextPageToken")
        if not page_token:
            break

    return messages


# ---------------------------------------------------------------------------
# T017: Email Parsing
# ---------------------------------------------------------------------------

class _HTMLStripper(HTMLParser):
    """Minimal HTML-to-text converter."""

    def __init__(self):
        super().__init__()
        self._parts = []

    def handle_data(self, data):
        self._parts.append(data)

    def get_text(self):
        return "".join(self._parts)


def _strip_html(html_text):
    """Convert HTML to plain text."""
    stripper = _HTMLStripper()
    stripper.feed(html_text)
    return stripper.get_text()


def _decode_body(data):
    """Decode base64url-encoded body data to string."""
    if not data:
        return ""
    padded = data + "=" * (4 - len(data) % 4)
    try:
        return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")
    except Exception:
        return ""


def _extract_body(payload):
    """Recursively extract the best text body from a message payload.

    Prefers text/plain over text/html. Returns plain text string.
    """
    mime = payload.get("mimeType", "")
    body_data = payload.get("body", {}).get("data", "")

    # Simple single-part message
    if mime == "text/plain" and body_data:
        return _decode_body(body_data)

    if mime == "text/html" and body_data:
        return _strip_html(_decode_body(body_data))

    # Multipart: recurse into parts
    parts = payload.get("parts", [])
    plain_text = ""
    html_text = ""

    for part in parts:
        part_mime = part.get("mimeType", "")
        if part_mime == "text/plain":
            plain_text = _decode_body(part.get("body", {}).get("data", ""))
        elif part_mime == "text/html":
            html_text = _strip_html(
                _decode_body(part.get("body", {}).get("data", ""))
            )
        elif part_mime.startswith("multipart/"):
            # Nested multipart — recurse
            nested = _extract_body(part)
            if nested:
                plain_text = plain_text or nested

    return plain_text or html_text or ""


def _extract_attachments(payload):
    """Extract attachment metadata (filename + MIME type) without downloading."""
    attachments = []
    parts = payload.get("parts", [])

    for part in parts:
        filename = part.get("filename", "")
        if filename and part.get("body", {}).get("attachmentId"):
            attachments.append({
                "filename": filename,
                "type": part.get("mimeType", "application/octet-stream"),
            })
        # Recurse into nested parts
        if part.get("parts"):
            attachments.extend(_extract_attachments(part))

    return attachments


def _get_header(headers, name):
    """Get a specific header value by name (case-insensitive)."""
    name_lower = name.lower()
    for h in headers:
        if h.get("name", "").lower() == name_lower:
            return h.get("value", "")
    return ""


def _parse_sender(from_header):
    """Parse 'From' header into (name, email) tuple."""
    name, email = parseaddr(from_header)
    return name.strip(), email.strip()


def _parse_date(date_str, internal_date_ms):
    """Convert email date to ISO 8601. Falls back to internalDate."""
    if internal_date_ms:
        try:
            ts = int(internal_date_ms) / 1000
            dt = datetime.datetime.fromtimestamp(ts, tz=datetime.timezone.utc)
            return dt.isoformat()
        except (ValueError, OSError):
            pass
    # Fallback to current time
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def parse_message(service, msg_stub):
    """Fetch and parse a full Gmail message.

    Returns a dict with all fields needed for the watcher file contract,
    or None if the message cannot be parsed.
    """
    msg = service.users().messages().get(
        userId="me", id=msg_stub["id"], format="full"
    ).execute()

    payload = msg.get("payload", {})
    headers = payload.get("headers", [])

    from_header = _get_header(headers, "From")
    sender_name, sender_email = _parse_sender(from_header)

    subject = _get_header(headers, "Subject") or "(no subject)"
    date_header = _get_header(headers, "Date")
    received_iso = _parse_date(date_header, msg.get("internalDate"))

    thread_id = msg.get("threadId", "")

    # Extract body
    body = _extract_body(payload)
    if len(body) > MAX_BODY_LENGTH:
        body = body[:MAX_BODY_LENGTH] + "\n\n[truncated]"

    # Extract attachments metadata
    attachments = _extract_attachments(payload)

    return {
        "gmail_id": msg["id"],
        "thread_id": thread_id,
        "sender": sender_email,
        "sender_name": sender_name,
        "subject": subject,
        "received": received_iso,
        "body": body.strip(),
        "attachments": attachments,
    }


# ---------------------------------------------------------------------------
# T018: Watcher File Generation
# ---------------------------------------------------------------------------

def _next_file_counter(date_str):
    """Determine the next NNN counter for msg-YYYYMMDD-NNN.md files."""
    pattern = re.compile(rf"^msg-{date_str}-(\d{{3}})\.md$")
    max_n = 0

    if NEEDS_ACTION_DIR.exists():
        for f in NEEDS_ACTION_DIR.iterdir():
            m = pattern.match(f.name)
            if m:
                max_n = max(max_n, int(m.group(1)))

    return max_n + 1


def _yaml_escape(value):
    """Escape a string for YAML frontmatter."""
    if not value:
        return '""'
    if any(c in value for c in (':', '#', '"', "'", '\n', '{', '}', '[', ']')):
        escaped = value.replace('"', '\\"')
        return f'"{escaped}"'
    return f'"{value}"'


def generate_watcher_file(parsed_msg, counter, date_str):
    """Generate the .md file content per watcher file contract.

    Returns (filename, content) tuple.
    """
    file_id = f"msg-{date_str}-{counter:03d}"
    filename = f"{file_id}.md"

    # Build YAML frontmatter
    lines = [
        "---",
        f"id: {file_id}",
        "channel: gmail",
        f"sender: {parsed_msg['sender']}",
        f"sender_name: {_yaml_escape(parsed_msg['sender_name'])}",
        f"received: {parsed_msg['received']}",
        f"subject: {_yaml_escape(parsed_msg['subject'])}",
        f"thread_id: {parsed_msg['thread_id']}",
        "priority: normal",
    ]

    # Attachments
    if parsed_msg["attachments"]:
        lines.append("attachments:")
        for att in parsed_msg["attachments"]:
            lines.append(f"  - filename: {_yaml_escape(att['filename'])}")
            lines.append(f"    type: {att['type']}")
    else:
        lines.append("attachments: []")

    lines.append("---")
    lines.append("")
    lines.append(parsed_msg["body"])
    lines.append("")

    return filename, "\n".join(lines)


def write_watcher_file(filename, content):
    """Write the watcher .md file to /Needs_Action/ with UTF-8 encoding."""
    NEEDS_ACTION_DIR.mkdir(parents=True, exist_ok=True)
    filepath = NEEDS_ACTION_DIR / filename
    filepath.write_text(content, encoding="utf-8")
    return filepath


# ---------------------------------------------------------------------------
# T019: Deduplication
# ---------------------------------------------------------------------------

def load_processed_ids():
    """Load processed Gmail message IDs from .processed_ids.json.

    Returns a set of message ID strings.
    Creates an empty file if it doesn't exist.
    """
    if not PROCESSED_IDS_PATH.exists():
        return set()

    try:
        data = json.loads(PROCESSED_IDS_PATH.read_text(encoding="utf-8"))
        return {entry["message_id"] for entry in data if "message_id" in entry}
    except (json.JSONDecodeError, KeyError):
        return set()


def save_processed_id(gmail_id):
    """Append a newly processed message ID to .processed_ids.json."""
    entries = []
    if PROCESSED_IDS_PATH.exists():
        try:
            entries = json.loads(PROCESSED_IDS_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            entries = []

    entries.append({
        "message_id": gmail_id,
        "processed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    })

    PROCESSED_IDS_PATH.write_text(
        json.dumps(entries, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# T020: JSON Logging
# ---------------------------------------------------------------------------

def _get_log_path():
    """Get today's log file path: /Logs/YYYY-MM-DD.json."""
    today = datetime.date.today().isoformat()
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    return LOGS_DIR / f"{today}.json"


def _load_log_entries(log_path):
    """Load existing log entries from a daily log file."""
    if not log_path.exists():
        return []
    try:
        return json.loads(log_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def _save_log_entries(log_path, entries):
    """Write log entries to the daily log file."""
    log_path.write_text(
        json.dumps(entries, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def log_event(action_id, event, outcome, details, **kwargs):
    """Append a log entry to today's /Logs/YYYY-MM-DD.json.

    Follows the log-entry-contract schema.
    """
    log_path = _get_log_path()
    entries = _load_log_entries(log_path)

    entry = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "action_id": action_id,
        "event": event,
        "requesting_skill": "system",
        "action_type": kwargs.get("action_type", "system_event"),
        "channel": "gmail",
        "outcome": outcome,
        "details": details,
    }

    # Add optional fields
    for key in ("severity", "recipient", "sensitivity_flags", "approval_status"):
        if key in kwargs:
            entry[key] = kwargs[key]

    entries.append(entry)
    _save_log_entries(log_path, entries)


# ---------------------------------------------------------------------------
# T021: Error Handling
# ---------------------------------------------------------------------------

def handle_api_error(error):
    """Handle Gmail API errors per Company Handbook Error Protocols.

    - 403: log critical, create system notification
    - 500/network: log high severity
    - No retries.
    """
    from googleapiclient.errors import HttpError

    if isinstance(error, HttpError):
        status = error.resp.status

        if status == 403:
            log_event(
                action_id="system",
                event="error",
                outcome="failure",
                details=f"Gmail API 403 Forbidden — credentials may be expired or revoked: {error}",
                severity="critical",
            )
            _create_system_notification(
                "SYSTEM: API 403 error — credentials may be expired or revoked. "
                "Manual intervention required."
            )
            return "critical"

        elif status >= 500:
            log_event(
                action_id="system",
                event="error",
                outcome="failure",
                details=f"Gmail API {status} error: {error}",
                severity="high",
            )
            return "high"

        else:
            log_event(
                action_id="system",
                event="error",
                outcome="failure",
                details=f"Gmail API error ({status}): {error}",
                severity="high",
            )
            return "high"
    else:
        log_event(
            action_id="system",
            event="error",
            outcome="failure",
            details=f"Unexpected error: {error}",
            severity="high",
        )
        return "high"


def _create_system_notification(message):
    """Write a system notification file to /Needs_Action/."""
    now = datetime.datetime.now(datetime.timezone.utc)
    date_str = now.strftime("%Y%m%d")
    counter = _next_file_counter(date_str)
    file_id = f"msg-{date_str}-{counter:03d}"

    content = f"""---
id: {file_id}
channel: system
sender: system@digital-fte
sender_name: Digital FTE System
received: {now.isoformat()}
subject: "{message[:80]}"
priority: urgent
attachments: []
---

{message}
"""
    NEEDS_ACTION_DIR.mkdir(parents=True, exist_ok=True)
    filepath = NEEDS_ACTION_DIR / f"{file_id}.md"
    filepath.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# T022: Main Entry Point
# ---------------------------------------------------------------------------

def main():
    """Orchestrate the Gmail watcher pipeline.

    Flow: auth → list → deduplicate → parse → write → log
    """
    parser = argparse.ArgumentParser(
        description="Gmail Watcher — Digital FTE Bronze Tier"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview emails without writing files",
    )
    args = parser.parse_args()

    print("Gmail Watcher starting...")

    # Step 1: Authenticate
    try:
        service = authenticate()
    except Exception as e:
        print(f"ERROR: Authentication failed — {e}")
        log_event("system", "error", "failure", f"Auth failed: {e}", severity="critical")
        sys.exit(1)

    # Step 2: List unread messages
    try:
        message_stubs = list_unread_messages(service)
    except Exception as e:
        severity = handle_api_error(e)
        print(f"ERROR: Failed to list messages ({severity}) — {e}")
        sys.exit(1)

    if not message_stubs:
        print("No new messages.")
        log_event("system", "watcher_event", "success", "No new messages")
        return

    print(f"Found {len(message_stubs)} unread message(s).")

    # Step 3: Load dedup state
    processed_ids = load_processed_ids()

    # Step 4: Process each message
    today_str = datetime.date.today().strftime("%Y%m%d")
    counter = _next_file_counter(today_str)

    processed_count = 0
    skipped_count = 0
    error_count = 0

    for stub in message_stubs:
        gmail_id = stub["id"]

        # Dedup check
        if gmail_id in processed_ids:
            skipped_count += 1
            continue

        # Parse
        try:
            parsed = parse_message(service, stub)
        except Exception as e:
            error_count += 1
            handle_api_error(e)
            print(f"  ERROR parsing message {gmail_id}: {e}")
            continue

        if parsed is None:
            error_count += 1
            continue

        # Generate file
        filename, content = generate_watcher_file(parsed, counter, today_str)

        if args.dry_run:
            print(f"  [DRY RUN] Would write: {filename}")
            print(f"    From: {parsed['sender_name']} <{parsed['sender']}>")
            print(f"    Subject: {parsed['subject']}")
        else:
            # Write file
            try:
                filepath = write_watcher_file(filename, content)
                print(f"  Created: {filepath.name}")
            except Exception as e:
                error_count += 1
                log_event(
                    action_id=f"msg-{today_str}-{counter:03d}",
                    event="error",
                    outcome="failure",
                    details=f"Failed to write watcher file: {e}",
                    severity="high",
                )
                print(f"  ERROR writing file: {e}")
                continue

            # Log success
            log_event(
                action_id=f"msg-{today_str}-{counter:03d}",
                event="watcher_event",
                outcome="success",
                details=(
                    f"Email from {parsed['sender']} processed and "
                    f"written to /Needs_Action/"
                ),
            )

            # Save dedup
            save_processed_id(gmail_id)
            processed_ids.add(gmail_id)

        counter += 1
        processed_count += 1

    # Summary
    summary = (
        f"Processed {processed_count} new email(s), "
        f"{skipped_count} skipped (duplicates), "
        f"{error_count} error(s)"
    )
    print(f"\n{summary}")

    if not args.dry_run:
        log_event(
            action_id="system",
            event="watcher_event",
            outcome="success",
            details=f"Gmail watcher completed: {summary}",
        )


if __name__ == "__main__":
    main()
