# Digital FTE — CEO Dashboard

> Last updated: 2026-02-14T17:10:00Z

---

## Folder Status

| Folder             | Count | Status                   |
| ------------------ | ----- | ------------------------ |
| /Inbox/            | 0     | Empty                    |
| /Needs_Action/     | 17    | 17 items need action     |
| /Pending_Approval/ | 2     | 2 items awaiting approval |
| /Approved/         | 0     | Empty                    |
| /Rejected/         | 0     | Empty                    |
| /Done/             | 1     | 1 completed              |
| /Plans/            | 3     | 3 active plans           |
| /Logs/             | 2     | 2 log files              |

**Summary**: 17 items need action | 2 items awaiting approval | 3 plans active

---

## Recent Activity

| # | Timestamp | Event | Action ID | Outcome |
|---|---|---|---|---|
| 1 | 2026-02-14T17:05:00Z | dashboard_refreshed | sched-dashboard-run-001 | success |
| 2 | 2026-02-14T17:00:00Z | watcher_event | sched-gmail-watcher-run-001 | success |
| 3 | 2026-02-14T16:30:00Z | schedule_deployed | schedule-deploy-20260214-001 | success |
| 4 | 2026-02-14T16:05:00Z | mcp_action_executed | security-20260214-001 | refused |
| 5 | 2026-02-14T16:04:00Z | mcp_action_executed | error-20260214-002 | failure |
| 6 | 2026-02-14T16:03:00Z | mcp_action_executed | error-20260214-001 | failure |
| 7 | 2026-02-14T16:02:00Z | mcp_action_executed | halt-20260214-001 | halted |
| 8 | 2026-02-14T16:01:00Z | mcp_action_executed | mcp-20260214-001 | success |
| 9 | 2026-02-14T15:20:00Z | schedule_drafted | schedule-20260214-001 | success |
| 10 | 2026-02-14T15:10:00Z | post_drafted | linkedin-20260214-001 | success |

---

## System Health

| Component | Status | Last Run | Details |
|---|---|---|---|
| Gmail Watcher | OK | 2026-02-14T17:00:00Z | Scheduled polling at 17:00 — 0 new messages |
| Scheduled Tasks | OK | 2026-02-14T16:30:00Z | 10 tasks deployed via Task Scheduler |
| Errors (24h) | WARNING | — | 3 errors in last 24 hours (2 MCP failures, 1 security refusal — all test scenarios) |

---

## Weekly Summary (2026-02-08 to 2026-02-14)

| Metric | Count |
|---|---|
| Messages received | 4 |
| Replies drafted | 0 |
| Replies approved & sent | 1 |
| Replies rejected | 0 |
| Replies pending | 2 |
| Plans created | 3 |
| Plans skipped (simple) | 3 |
| LinkedIn posts drafted | 1 |
| Errors logged | 3 |
| Avg response time | N/A |

**Coverage**: Based on 2/7 days of log data (2026-02-11, 2026-02-14)

**Highlights**:
- 3 autonomous plans created (invoice request, handbook-missing guard, Gmail API 403 resolution)
- 3 messages routed to triage as simple (social greetings, newsletter)
- 1 LinkedIn post drafted (AI Agents in Business Operations — pending approval)
- 10 scheduled tasks deployed to Windows Task Scheduler
- 1 successful MCP email send (invoice to john@example.com)
- 1 MCP action halted — missing approval enforcement working correctly
- 1 credential leak prevented — secret safety check blocked api_key transmission

---

## Quick Actions

- **Process messages**: Invoke `message-triage-reply` skill to triage files in `/Needs_Action/`
- **Review approvals**: Open `/Pending_Approval/` to review draft replies (LinkedIn post + schedule config)
- **Review plans**: Open `/Plans/` to review autonomous plans
- **Refresh dashboard**: Invoke `dashboard-update` skill to refresh this view
