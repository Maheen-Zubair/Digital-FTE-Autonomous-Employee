---
name: approval-request-requester
description: General-purpose HITL (Human-in-the-Loop) gate for sensitive actions. This skill should be used when any task involves financial commitments, legal matters, external-facing replies, destructive operations, access changes, or other sensitive actions. Instead of executing the action directly, it drafts a structured approval file in /Pending_Approval/ and waits for the owner to approve by moving the file to /Approved/.
---

# Approval Request Requester

## Purpose

Implement the Human-in-the-Loop (HITL) safety pattern for the Digital FTE. Before any sensitive action is executed, create a structured approval request file in `/Pending_Approval/`, then halt execution until the owner approves, rejects, or modifies the request.

This skill is a general-purpose gate — any skill or orchestrator in the Digital FTE can invoke it for any action type, not just message replies.

## Trigger Conditions

Invoke this skill when an action meets ANY of these criteria:

1. **Financial commitment** — invoicing, pricing, refunds, discounts, payment promises
2. **Legal / contractual** — NDAs, contracts, compliance statements, regulatory responses
3. **External-facing reply** — any outbound communication to non-owner recipients
4. **Data-destructive** — file deletion, database changes, account deactivation
5. **Access changes** — permission grants/revocations, credential rotation
6. **Purchase orders** — subscriptions, procurement, service bookings
7. **Public publishing** — blog posts, social media, press releases
8. **Uncertain safety** — the requesting skill is unsure whether the action is safe

For the full list of action types and keyword triggers, load [references/action-types.md](./references/action-types.md).

---

## Workflow

### Step 1: Detect Trigger

When another skill or the orchestrator needs to perform a sensitive action, it invokes this skill by providing:

| Required Input | Description |
|---|---|
| `action_type` | One of the keys from `references/action-types.md` (e.g., `financial_commitment`, `external_reply`) |
| `requesting_skill` | Name of the skill or process requesting approval |
| `proposed_action` | Clear description of what will happen if approved |
| `action_context` | Background information (original message, triggering event, etc.) |

| Optional Input | Description | Default |
|---|---|---|
| `original_message_id` | ID of the inbound message that triggered this action | `null` |
| `urgency` | `normal` or `urgent` | `normal` |
| `expiry_hours` | Hours before the request goes stale | `48` |

If the calling context does not explicitly provide an `action_type`, scan the proposed action text against the keyword triggers in [references/action-types.md](./references/action-types.md) to auto-detect the appropriate type.

### Step 2: Determine Sensitivity Flags

Load [references/action-types.md](./references/action-types.md).

1. Look up the `action_type` in the Action Categories table to get default sensitivity flags.
2. Scan the `proposed_action` and `action_context` text for supplementary keyword triggers.
3. Add any additional flags triggered by keywords.
4. If the requesting skill explicitly passes an `unsure` flag, include it.

### Step 3: Generate Approval ID

Generate the approval file ID using the format: `approval-YYYYMMDD-NNN`

- `YYYYMMDD` = current date
- `NNN` = three-digit incrementing counter

To determine `NNN`:
1. Glob `/Pending_Approval/approval-YYYYMMDD-*.md` to find existing files for today.
2. Also glob `/Approved/approval-YYYYMMDD-*.md`, `/Rejected/approval-YYYYMMDD-*.md`, and `/Done/approval-YYYYMMDD-*.md`.
3. Take the highest existing NNN across all four folders and increment by 1.
4. If none exist, start at `001`.

### Step 4: Fill Approval Scaffold

Load the template from [assets/approval-scaffold.md](./assets/approval-scaffold.md).

Fill all placeholders:

| Placeholder | Source |
|---|---|
| `{{APPROVAL_ID}}` | Generated in Step 3 |
| `{{ACTION_TYPE}}` | The action type key |
| `{{REQUESTING_SKILL}}` | Name of the invoking skill |
| `{{ORIGINAL_MESSAGE_ID}}` | From input, or `null` |
| `{{URGENCY}}` | `normal` or `urgent` |
| `{{EXPIRY_HOURS}}` | Hours until stale (default: 48) |
| `{{SENSITIVITY_FLAGS_YAML}}` | YAML list, e.g., `  - financial\n  - external` |
| `{{CREATED_ISO}}` | Current ISO 8601 timestamp |
| `{{ACTION_TYPE_DISPLAY}}` | Human-readable name (e.g., "Financial Commitment") |
| `{{URGENCY_DISPLAY}}` | "Normal" or "URGENT" |
| `{{EXPIRY_DISPLAY}}` | Human-readable expiry (e.g., "2026-02-12T10:00:00Z (48 hours)") |
| `{{ACTION_CONTEXT}}` | Background/context provided by the requesting skill |
| `{{PROPOSED_ACTION}}` | The exact action that will be taken if approved |
| `{{SENSITIVITY_SUMMARY}}` | Comma-separated flags (e.g., "Financial, External") |
| `{{SENSITIVITY_REASON}}` | Why each flag was applied |

### Step 5: Write to /Pending_Approval/

Write the filled template to `/Pending_Approval/` with filename: `approval-YYYYMMDD-NNN.md`

### Step 6: Notify

Output a clear notification to the caller:

```
APPROVAL REQUIRED
  ID: approval-YYYYMMDD-NNN
  Action: [brief description]
  Type: [action_type_display]
  Sensitivity: [flags]
  File: /Pending_Approval/approval-YYYYMMDD-NNN.md

  To Approve: Move the file to /Approved/
  To Reject:  Move the file to /Rejected/
  To Edit:    Modify the "Proposed Action" section, then move to /Approved/

  Waiting for owner decision...
```

### Step 7: Wait (Orchestrator Pattern)

After writing the approval file, **halt the triggering action**. Do not proceed with execution.

The orchestrator or polling loop should:
1. Periodically check if the file has moved from `/Pending_Approval/` to `/Approved/` or `/Rejected/`.
2. On **approval** (file found in `/Approved/`):
   - Read the file to check for owner edits in the "Proposed Action" or "Owner Notes" sections.
   - Append a changelog entry: `| [timestamp] | Approved | Moved to /Approved/ by owner |`
   - Proceed with the (potentially modified) action.
   - After execution, move the file to `/Done/`.
3. On **rejection** (file found in `/Rejected/`):
   - Log: "Action [approval_id] rejected by owner."
   - Append a changelog entry: `| [timestamp] | Rejected | Moved to /Rejected/ by owner |`
   - Do NOT execute the proposed action.
   - The file remains in `/Rejected/` for audit trail.
4. On **expiry** (file still in `/Pending_Approval/` after `expiry_hours`):
   - Log a warning: "Approval request [approval_id] expired after [N] hours."
   - Do NOT execute the proposed action.
   - Leave the file in `/Pending_Approval/` with a logged expiry note.

---

## Integration Protocol

Other skills invoke this skill by providing the required inputs. Example integration from the `message-triage-reply` skill:

```
Action Type:       external_reply
Requesting Skill:  message-triage-reply
Proposed Action:   Send the following reply to john@example.com:
                   "Hi John, I'll prepare the January invoice..."
Action Context:    Inbound message msg-20260209-001 from John Smith
                   requesting January invoice. Intent: invoice_request.
                   Sensitivity: financial + external.
Original Msg ID:   msg-20260209-001
Urgency:           normal
Expiry Hours:      48
```

---

## Folder Convention

```
/Pending_Approval/   Approval requests awaiting owner decision
/Approved/           Owner approved — orchestrator executes the action
/Rejected/           Owner rejected — action not taken, file kept for audit
/Done/               Approved action executed and completed
```

---

## Error Handling

| Condition | Action |
|---|---|
| Missing required input (`action_type`, `requesting_skill`, `proposed_action`) | Refuse to create approval file, log error with missing fields |
| Unknown `action_type` | Accept it, set sensitivity flag to `unsure`, log warning |
| Cannot determine NNN counter | Default to `001`, log warning |
| `/Pending_Approval/` folder missing | Create it, log warning |
| Approval file already exists with same ID | Increment NNN and retry |

---

## File References

| Resource | Path | Purpose |
|---|---|---|
| Action Types | `references/action-types.md` | Configurable action categories, keyword triggers, sensitivity flags |
| Approval Scaffold | `assets/approval-scaffold.md` | Template for approval request output files |
