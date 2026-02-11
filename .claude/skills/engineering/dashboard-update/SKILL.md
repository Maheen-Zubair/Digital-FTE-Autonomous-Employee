---
name: dashboard-update
description: Update the CEO Dashboard (Dashboard.md) with current vault folder counts, recent log entries, and system health status. This skill should be used when the user asks to refresh, update, or check the dashboard, or when any pipeline step completes and the dashboard needs to reflect the new state.
---

# Dashboard Update

## Purpose

Read the current state of the Obsidian vault — folder file counts, recent log entries, and system health indicators — and write an updated `Dashboard.md` to the repository root. This gives the CEO a single-pane-of-glass view of the Digital FTE's status.

## Trigger Conditions

Invoke this skill when:
- The user asks to refresh, update, or view the dashboard
- A pipeline step completes (watcher run, triage, approval)
- The user opens Obsidian and wants current status

---

## Workflow

### Step 1: Count Files in Vault Folders

For each of the 7 vault folders, count the number of `.md` files (excluding `.gitkeep`):

| Folder | Path |
|---|---|
| Inbox | `/Inbox/` |
| Needs Action | `/Needs_Action/` |
| Pending Approval | `/Pending_Approval/` |
| Approved | `/Approved/` |
| Rejected | `/Rejected/` |
| Done | `/Done/` |
| Logs | `/Logs/` |

For the Logs folder, count `.json` files instead of `.md` files.

Use Glob to list files: `<folder>/*.md` (or `<folder>/*.json` for Logs).

Exclude `.gitkeep` files from all counts.

For each folder, determine a status indicator:
- `0` files → status is empty
- `1+` files → status shows the count

### Step 2: Generate Summary Line

Based on the counts:
- If Needs Action + Pending Approval = 0 → "All clear — no pending items"
- If Needs Action > 0 → include "N items need action"
- If Pending Approval > 0 → include "N items awaiting approval"
- Combine into a single line like: "3 items need action | 1 item awaiting approval"

### Step 3: Read Recent Log Entries

Determine today's date and construct the log file path: `/Logs/YYYY-MM-DD.json`

1. Read the log file if it exists
2. Parse the JSON array of log entries
3. Take the last 10 entries (or fewer if less exist)
4. Sort in reverse chronological order (newest first)
5. Format each entry as a table row: `| # | timestamp | event | action_id | outcome |`

If no log file exists for today, check yesterday's date. If neither exists, display: "No recent activity logged."

### Step 4: Determine System Health

**Gmail Watcher Status**:
1. Search today's log entries (and yesterday's if needed) for events where `requesting_skill` is `system` or events with `event: watcher_event`
2. Find the most recent watcher event timestamp → this is "Last Run"
3. If a watcher event exists within the last 24 hours → status is "OK"
4. If no watcher event in the last 24 hours → status is "STALE"
5. If the most recent watcher-related event has `outcome: failure` → status is "ERROR"
6. If no watcher events found at all → status is "UNKNOWN — no watcher runs recorded"

**Error Count (24h)**:
1. Count all log entries from the last 24 hours where `event` is `error`
2. If 0 errors → status is "OK"
3. If 1+ errors → status is "WARNING" with count

### Step 5: Fill Dashboard Template

Read the template from `assets/dashboard-template.md` (relative to this skill's directory).

Fill all placeholders:

| Placeholder | Source |
|---|---|
| `{{LAST_UPDATED}}` | Current ISO 8601 timestamp |
| `{{COUNT_<FOLDER>}}` | File count from Step 1 |
| `{{STATUS_<FOLDER>}}` | Status indicator from Step 1 |
| `{{SUMMARY_LINE}}` | Generated in Step 2 |
| `{{RECENT_ACTIVITY_ROWS}}` | Formatted table rows from Step 3 |
| `{{WATCHER_STATUS}}` | OK, STALE, ERROR, or UNKNOWN from Step 4 |
| `{{WATCHER_LAST_RUN}}` | Timestamp or "Never" |
| `{{WATCHER_DETAILS}}` | Brief description |
| `{{ERROR_STATUS}}` | OK or WARNING from Step 4 |
| `{{ERROR_COUNT}}` | Number from Step 4 |

### Step 6: Write Dashboard.md

Write the filled template to `Dashboard.md` at the repository root.

Overwrite the existing file completely — the dashboard is regenerated on each update.

After writing, output a confirmation:

```
Dashboard updated: Dashboard.md
  Folders: [counts summary]
  Recent activity: [N] entries
  Watcher: [status]
  Errors (24h): [count]
```

---

## Error Handling

| Condition | Action |
|---|---|
| Vault folder missing | Report count as 0, log warning |
| Log file missing/empty | Display "No recent activity logged" |
| Log file malformed JSON | Skip log display, log warning, show "Log file unreadable" |
| Template file missing | Refuse to update, log error: "Dashboard template missing" |

---

## File References

| Resource | Path | Purpose |
|---|---|---|
| Dashboard Template | `assets/dashboard-template.md` | Layout template with placeholders |
| Output | `Dashboard.md` (repository root) | The CEO-facing dashboard file |
| Log Files | `/Logs/YYYY-MM-DD.json` | Source for recent activity and health |
