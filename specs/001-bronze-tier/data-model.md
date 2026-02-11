# Data Model: Bronze Tier Foundation

**Feature**: Personal AI Employee Foundation (Bronze Tier)
**Date**: 2026-02-10

## Entities

### Watcher File (Inbound Message)

Represents an email captured by the Gmail watcher and stored in `/Needs_Action/`.

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | Yes | Unique ID: `msg-YYYYMMDD-NNN` |
| `channel` | enum | Yes | `gmail` (Bronze Tier only) |
| `sender` | string | Yes | Sender email address |
| `sender_name` | string | No | Display name of sender |
| `received` | ISO 8601 | Yes | When the email was received |
| `subject` | string | No | Email subject line |
| `thread_id` | string | No | Gmail thread ID for threading |
| `priority` | enum | No | `normal` or `urgent` |
| `attachments` | array | No | List of `{filename, type}` objects |

**Lifecycle**: Created in `/Needs_Action/` by watcher. Read by triage skill. Remains in `/Needs_Action/` until owner manually moves to `/Done/`.

### Approval File (Pending Action)

Represents a draft reply or sensitive action awaiting owner decision.

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | Yes | `reply-YYYYMMDD-NNN` or `approval-YYYYMMDD-NNN` |
| `original_message_id` | string | No | Links to the source watcher file |
| `channel` | enum | Yes | `gmail` or `whatsapp` |
| `recipient` | string | Yes | Who the reply is addressed to |
| `recipient_name` | string | No | Display name of recipient |
| `intent` | string | Yes | Classified intent key |
| `sensitivity_flags` | array | Yes | List of flags (e.g., `financial`, `external`) |
| `status` | enum | Yes | `pending_approval` |
| `created` | ISO 8601 | Yes | When the approval file was created |
| `requesting_skill` | string | Yes | Which skill created this file |
| `urgency` | enum | No | `normal` or `urgent` |
| `expiry_hours` | integer | No | Hours until stale (default: 48) |
| `owner_notes` | string | No | Editable field for owner comments |
| `approval_timestamp` | ISO 8601 | No | When approved (filled by orchestrator) |
| `approved_by` | string | No | Who approved (filled by orchestrator) |

**Lifecycle**: Created in `/Pending_Approval/` by skill. Owner moves to `/Approved/` (execute) or `/Rejected/` (audit trail). After execution, moves to `/Done/`.

### Log Entry

Represents a single action or event in the system telemetry.

| Field | Type | Required | Description |
|---|---|---|---|
| `timestamp` | ISO 8601 | Yes | When the event occurred |
| `action_id` | string | Yes | Reference to approval/message ID |
| `event` | enum | Yes | `reply_sent`, `approval_created`, `error`, `watcher_event` |
| `requesting_skill` | string | Yes | Which skill triggered the event |
| `action_type` | string | Yes | `external_reply`, `financial_commitment`, etc. |
| `channel` | enum | Yes | `gmail`, `whatsapp`, `system` |
| `recipient` | string | No | Who was affected |
| `sensitivity_flags` | array | No | Applicable sensitivity flags |
| `approval_status` | enum | No | `approved`, `rejected`, `pending`, `n/a` |
| `outcome` | enum | Yes | `success`, `failure`, `skipped` |
| `details` | string | No | Human-readable summary |

**Storage**: Daily JSON files at `/Logs/YYYY-MM-DD.json`, each containing an array of log entry objects. Append-only.

### Processed ID Record

Internal tracking for Gmail watcher deduplication.

| Field | Type | Description |
|---|---|---|
| `message_id` | string | Gmail message ID |
| `processed_at` | ISO 8601 | When the message was processed |

**Storage**: `watchers/gmail/.processed_ids.json` — JSON array. Not in vault.

## State Transitions

```
Email arrives in Gmail
    ↓
Gmail Watcher runs
    ↓
Watcher File created in /Needs_Action/
    ↓
message-triage-reply skill invoked
    ↓
Approval File created in /Pending_Approval/
    ↓
Owner reviews in Obsidian
    ├── Moves to /Approved/ → (Silver Tier: orchestrator sends reply → /Done/)
    └── Moves to /Rejected/ → stays for audit trail
```

## Relationships

- One **Watcher File** may produce one or more **Approval Files** (if multiple actions needed)
- Each **Approval File** references its source **Watcher File** via `original_message_id`
- Every state transition produces one or more **Log Entries**
- **Processed ID Records** are 1:1 with Gmail messages (deduplication)
