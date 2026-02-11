# Digital FTE — CEO Dashboard

> Last updated: {{LAST_UPDATED}}

---

## Folder Status

| Folder | Count | Status |
|---|---|---|
| /Inbox/ | {{COUNT_INBOX}} | {{STATUS_INBOX}} |
| /Needs_Action/ | {{COUNT_NEEDS_ACTION}} | {{STATUS_NEEDS_ACTION}} |
| /Pending_Approval/ | {{COUNT_PENDING_APPROVAL}} | {{STATUS_PENDING_APPROVAL}} |
| /Approved/ | {{COUNT_APPROVED}} | {{STATUS_APPROVED}} |
| /Rejected/ | {{COUNT_REJECTED}} | {{STATUS_REJECTED}} |
| /Done/ | {{COUNT_DONE}} | {{STATUS_DONE}} |
| /Logs/ | {{COUNT_LOGS}} | {{STATUS_LOGS}} |

**Summary**: {{SUMMARY_LINE}}

---

## Recent Activity

| # | Timestamp | Event | Action ID | Outcome |
|---|---|---|---|---|
{{RECENT_ACTIVITY_ROWS}}

---

## System Health

| Component | Status | Last Run | Details |
|---|---|---|---|
| Gmail Watcher | {{WATCHER_STATUS}} | {{WATCHER_LAST_RUN}} | {{WATCHER_DETAILS}} |
| Errors (24h) | {{ERROR_STATUS}} | — | {{ERROR_COUNT}} errors in last 24 hours |

---

## Quick Actions

- **Process messages**: Invoke `message-triage-reply` skill to triage files in `/Needs_Action/`
- **Review approvals**: Open `/Pending_Approval/` to review draft replies
- **Refresh dashboard**: Invoke `dashboard-update` skill to refresh this view
