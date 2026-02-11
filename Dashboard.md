# Digital FTE — CEO Dashboard

> Last updated: 2026-02-10T13:00:00Z

---

## Folder Status

| Folder             | Count | Status                   |
| ------------------ | ----- | ------------------------ |
| /Inbox/            | 0     | Empty                    |
| /Needs_Action/     | 6     | 6 items need action      |
| /Pending_Approval/ | 1     | 1 item awaiting approval |
| /Approved/         | 0     | Empty                    |
| /Rejected/         | 0     | Empty                    |
| /Done/             | 2     | 2 completed              |
| /Logs/             | 1     | 1 log file               |

**Summary**: 6 items need action | 1 item awaiting approval

---

## Recent Activity

| # | Timestamp | Event | Action ID | Outcome |
|---|---|---|---|---|
| 1 | 2026-02-10T11:00:00Z | watcher_event | msg-20260210-003 | success |
| 2 | 2026-02-10T10:30:00Z | watcher_event | msg-20260210-002 | success |
| 3 | 2026-02-10T09:20:00Z | approval_created | reply-20260210-001 | success |
| 4 | 2026-02-10T09:15:00Z | watcher_event | msg-20260210-001 | success |
| 5 | 2026-02-10T09:00:00Z | watcher_event | system | success |

---

## System Health

| Component | Status | Last Run | Details |
|---|---|---|---|
| Gmail Watcher | OK | 2026-02-10T11:00:00Z | Last run completed successfully |
| Errors (24h) | OK | — | 0 errors in last 24 hours |

---

## Quick Actions

- **Process messages**: Invoke `message-triage-reply` skill to triage files in `/Needs_Action/`
- **Review approvals**: Open `/Pending_Approval/` to review draft replies
- **Refresh dashboard**: Invoke `dashboard-update` skill to refresh this view
