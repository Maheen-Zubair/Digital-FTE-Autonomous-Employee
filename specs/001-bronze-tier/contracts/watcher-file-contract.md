# Watcher File Contract

Every file created by a watcher in `/Needs_Action/` MUST conform to this contract.

## Filename

```
msg-YYYYMMDD-NNN.md
```
- `YYYYMMDD` = date the email was received
- `NNN` = three-digit incrementing counter (001, 002, ...)

## Format

```markdown
---
id: msg-YYYYMMDD-NNN
channel: gmail
sender: sender@example.com
sender_name: Sender Name
received: 2026-02-10T10:30:00Z
subject: "Email subject line"
thread_id: gmail-thread-id
priority: normal
attachments:
  - filename: document.pdf
    type: application/pdf
---

Email body content here, preserving original formatting.
Multiple paragraphs separated by blank lines.
```

## Required Fields

| Field | Type | Validation |
|---|---|---|
| `id` | string | Must match filename without `.md` extension |
| `channel` | string | Must be `gmail` (Bronze Tier) |
| `sender` | string | Valid email address |
| `received` | string | ISO 8601 datetime with timezone |

## Optional Fields

| Field | Type | Default |
|---|---|---|
| `sender_name` | string | Extracted from email headers or empty |
| `subject` | string | `"(no subject)"` if missing |
| `thread_id` | string | Gmail thread ID |
| `priority` | string | `normal` |
| `attachments` | array | Empty array if no attachments |

## Body

Everything below the closing `---` is the raw email body content. HTML emails MUST be converted to plain text or Markdown. Signature blocks SHOULD be preserved.
