"""
File System Watcher — Digital FTE Silver Tier
==============================================
Monitors the /Inbox/ folder for new .md files and moves them to
/Needs_Action/ following the watcher file contract.

This is the second "sense" for the Digital FTE — it enables manual
file-drop workflows (e.g., WhatsApp exports, manual message entry,
or integrations that write directly to /Inbox/).

Usage:
    python fs_watcher.py              # Normal run (single scan)
    python fs_watcher.py --poll       # Continuous polling (every 60s)
    python fs_watcher.py --dry-run    # Preview without moving files

Constitution compliance:
    - Local-first: monitors local vault folders only
    - HITL: watcher only moves to /Needs_Action/, never sends
    - Security: no credentials needed (local filesystem only)
    - Accountability: 100% JSON logging in /Logs/
"""

import argparse
import datetime
import json
import re
import shutil
import sys
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent  # watchers/filesystem/ -> project root

INBOX_DIR = PROJECT_ROOT / "Inbox"
NEEDS_ACTION_DIR = PROJECT_ROOT / "Needs_Action"
LOGS_DIR = PROJECT_ROOT / "Logs"

POLL_INTERVAL_SECONDS = 60
IGNORED_FILES = {".gitkeep", ".DS_Store", "Thumbs.db"}


# ---------------------------------------------------------------------------
# Logging (same pattern as gmail_watcher.py)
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
    """Append a log entry to today's /Logs/YYYY-MM-DD.json."""
    log_path = _get_log_path()
    entries = _load_log_entries(log_path)

    entry = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "action_id": action_id,
        "event": event,
        "requesting_skill": "system",
        "action_type": kwargs.get("action_type", "system_event"),
        "channel": "filesystem",
        "outcome": outcome,
        "details": details,
    }

    for key in ("severity", "sensitivity_flags", "approval_status"):
        if key in kwargs:
            entry[key] = kwargs[key]

    entries.append(entry)
    _save_log_entries(log_path, entries)


# ---------------------------------------------------------------------------
# YAML Validation
# ---------------------------------------------------------------------------

def _validate_frontmatter(filepath):
    """Check if a .md file has valid YAML frontmatter with required fields.

    Required fields per watcher-file-contract.md:
        id, channel, sender, received

    Returns (is_valid, missing_fields) tuple.
    """
    try:
        text = filepath.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return False, ["unreadable"]

    if not text.startswith("---"):
        return False, ["no-frontmatter"]

    # Extract frontmatter
    parts = text.split("---", 2)
    if len(parts) < 3:
        return False, ["malformed-frontmatter"]

    frontmatter = parts[1]
    required = {"id", "channel", "sender", "received"}
    found = set()

    for line in frontmatter.splitlines():
        match = re.match(r"^(\w+):", line)
        if match:
            found.add(match.group(1))

    missing = required - found
    return len(missing) == 0, list(missing)


# ---------------------------------------------------------------------------
# Core Logic
# ---------------------------------------------------------------------------

def scan_inbox(dry_run=False):
    """Scan /Inbox/ for .md files and move valid ones to /Needs_Action/.

    Returns (moved_count, skipped_count, error_count) tuple.
    """
    if not INBOX_DIR.exists():
        INBOX_DIR.mkdir(parents=True, exist_ok=True)
        return 0, 0, 0

    NEEDS_ACTION_DIR.mkdir(parents=True, exist_ok=True)

    md_files = [
        f for f in INBOX_DIR.iterdir()
        if f.is_file()
        and f.suffix == ".md"
        and f.name not in IGNORED_FILES
    ]

    if not md_files:
        return 0, 0, 0

    moved_count = 0
    skipped_count = 0
    error_count = 0

    for filepath in sorted(md_files):
        # Validate frontmatter
        is_valid, missing = _validate_frontmatter(filepath)

        if not is_valid:
            skipped_count += 1
            log_event(
                action_id=f"fs-skip-{filepath.name}",
                event="watcher_event",
                outcome="warning",
                details=(
                    f"File {filepath.name} skipped: "
                    f"invalid frontmatter (missing: {', '.join(missing)}). "
                    f"File remains in /Inbox/ for manual review."
                ),
                action_type="malformed_file_skip",
            )
            print(f"  SKIP: {filepath.name} (missing: {', '.join(missing)})")
            continue

        # Check for name collision in /Needs_Action/
        dest = NEEDS_ACTION_DIR / filepath.name
        if dest.exists():
            skipped_count += 1
            print(f"  SKIP: {filepath.name} (already exists in /Needs_Action/)")
            continue

        if dry_run:
            print(f"  [DRY RUN] Would move: {filepath.name} -> /Needs_Action/")
            moved_count += 1
            continue

        # Move file
        try:
            shutil.move(str(filepath), str(dest))
            moved_count += 1
            print(f"  Moved: {filepath.name} -> /Needs_Action/")

            log_event(
                action_id=f"fs-{filepath.stem}",
                event="watcher_event",
                outcome="success",
                details=(
                    f"File {filepath.name} moved from /Inbox/ to /Needs_Action/. "
                    f"Ready for processing."
                ),
            )
        except OSError as e:
            error_count += 1
            log_event(
                action_id=f"fs-error-{filepath.name}",
                event="error",
                outcome="failure",
                details=f"Failed to move {filepath.name}: {e}",
                severity="high",
            )
            print(f"  ERROR: {filepath.name} — {e}")

    return moved_count, skipped_count, error_count


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    """Orchestrate the File System watcher."""
    parser = argparse.ArgumentParser(
        description="File System Watcher — Digital FTE Silver Tier"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview file movements without actually moving",
    )
    parser.add_argument(
        "--poll",
        action="store_true",
        help=f"Continuous polling mode (every {POLL_INTERVAL_SECONDS}s)",
    )
    args = parser.parse_args()

    print("File System Watcher starting...")
    print(f"  Inbox:        {INBOX_DIR}")
    print(f"  Needs Action: {NEEDS_ACTION_DIR}")

    if args.poll:
        print(f"  Mode: Continuous polling (every {POLL_INTERVAL_SECONDS}s)")
        print("  Press Ctrl+C to stop.\n")

        try:
            while True:
                moved, skipped, errors = scan_inbox(dry_run=args.dry_run)
                if moved or skipped or errors:
                    print(
                        f"  [{datetime.datetime.now().strftime('%H:%M:%S')}] "
                        f"Moved: {moved}, Skipped: {skipped}, Errors: {errors}"
                    )
                time.sleep(POLL_INTERVAL_SECONDS)
        except KeyboardInterrupt:
            print("\nFile System Watcher stopped.")
            log_event(
                "fs-watcher-stop", "watcher_event", "success",
                "File System Watcher stopped by user (Ctrl+C)"
            )
    else:
        moved, skipped, errors = scan_inbox(dry_run=args.dry_run)
        summary = (
            f"Moved {moved} file(s), "
            f"{skipped} skipped, "
            f"{errors} error(s)"
        )
        print(f"\n{summary}")

        if not args.dry_run:
            log_event(
                "fs-watcher-scan", "watcher_event", "success",
                f"File System Watcher completed: {summary}",
            )


if __name__ == "__main__":
    main()
