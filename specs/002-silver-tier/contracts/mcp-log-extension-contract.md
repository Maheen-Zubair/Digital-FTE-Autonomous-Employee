# MCP Action Log Extension Contract

Extends the Bronze Tier log-entry-contract with additional fields for MCP action execution.

## Extended Fields

When `event` is `mcp_action_executed`, the following additional fields are REQUIRED:

| Field | Type | Description |
|---|---|---|
| `task_id` | string | Task or plan step that triggered the MCP action |
| `mcp_tool` | string | `server:tool` format (e.g., `email-mcp:send_email`) |
| `execution_ms` | integer | Execution time in milliseconds |

## Example

```json
{
  "timestamp": "2026-02-14T09:30:01.250Z",
  "action_id": "mcp-20260214-001",
  "event": "mcp_action_executed",
  "requesting_skill": "mcp-action-skill",
  "action_type": "external_reply",
  "channel": "gmail",
  "recipient": "john@example.com",
  "sensitivity_flags": ["financial", "external"],
  "approval_status": "approved",
  "outcome": "success",
  "details": "Sent January invoice email via email-mcp:send_email.",
  "task_id": "T015",
  "mcp_tool": "email-mcp:send_email",
  "execution_ms": 1250
}
```

## New Event Types

| Event | When |
|---|---|
| `mcp_action_executed` | After an MCP tool call completes (success or failure) |
| `plan_created` | After autonomous-planning-skill generates a plan |
| `post_drafted` | After linkedin-automation-skill creates a draft |
| `schedule_drafted` | After schedule-management-skill generates a config |
| `schedule_deployed` | After a schedule configuration is installed on the system |
| `briefing_generated` | After CEO Briefing is appended to Dashboard.md |

## Backward Compatibility

All Bronze Tier event types (`watcher_event`, `approval_created`, `reply_sent`, `error`, `system`) remain valid. Silver Tier events are additive — no existing fields or events are modified.
