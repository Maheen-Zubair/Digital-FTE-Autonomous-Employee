# Log Entry Contract

All log entries are stored in daily JSON files at `/Logs/YYYY-MM-DD.json`.

## File Format

Each file contains a JSON array of log entry objects:

```json
[
  { "timestamp": "...", "action_id": "...", ... },
  { "timestamp": "...", "action_id": "...", ... }
]
```

New entries are appended to the array. Files are never overwritten or truncated.

## Log Entry Schema

```json
{
  "timestamp": "2026-02-10T14:30:00Z",
  "action_id": "approval-20260210-001",
  "event": "approval_created",
  "requesting_skill": "message-triage-reply",
  "action_type": "external_reply",
  "channel": "gmail",
  "recipient": "john@example.com",
  "sensitivity_flags": ["external", "financial"],
  "approval_status": "pending",
  "outcome": "success",
  "details": "Draft reply created for invoice request from John Smith"
}
```

## Required Fields

| Field | Type | Values |
|---|---|---|
| `timestamp` | string | ISO 8601 with timezone |
| `action_id` | string | Reference to message/approval ID |
| `event` | string | `watcher_event`, `approval_created`, `reply_sent`, `error`, `system` |
| `requesting_skill` | string | Skill name or `system` |
| `action_type` | string | From action-types.md or `system_event` |
| `channel` | string | `gmail`, `whatsapp`, `system` |
| `outcome` | string | `success`, `failure`, `skipped` |

## Optional Fields

| Field | Type |
|---|---|
| `recipient` | string |
| `sensitivity_flags` | array of strings |
| `approval_status` | string |
| `details` | string |

## Error Log Entry

For system errors, use `event: "error"` and include error details:

```json
{
  "timestamp": "2026-02-10T14:30:00Z",
  "action_id": "system",
  "event": "error",
  "requesting_skill": "system",
  "action_type": "system_event",
  "channel": "system",
  "outcome": "failure",
  "details": "Gmail watcher: API returned 403 Forbidden",
  "severity": "critical"
}
```
