---
name: mcp-action-skill
description: >
  The Action Layer for the Digital FTE. This skill teaches the AI how to safely
  execute external actions through Model Context Protocol (MCP) servers — sending
  emails, posting to social media, interacting with APIs, and more. This skill
  should be used when a task in tasks.md requires an external action, when a file
  is moved to /Approved/ for execution, or when any plan step requires
  interaction with an external system via MCP tooling. Every action is
  security-checked, HITL-gated for sensitive operations, and fully audited in
  /Logs/.
version: 1.0.0
---

# MCP Action Skill

## Purpose

Serve as the single execution gateway for all external actions in the Digital
FTE pipeline. When any skill, orchestrator, or plan step needs to interact with
the outside world — send an email, publish a post, query a map, process a
payment — this skill verifies the MCP tool is available, enforces security and
HITL checks, prepares the payload, executes the call, and logs the result.

No external action is executed without passing through this skill.

## Trigger Conditions

Invoke this skill when:
- A `plan.md` or `tasks.md` step requires an external action (e.g., "send
  invoice email", "publish LinkedIn post", "query Google Maps")
- A file is moved to `/Approved/` and the approved action requires MCP execution
- The orchestrator detects an approved action that references an MCP tool
- The user explicitly asks to execute an action via an MCP server

---

## Workflow (The Action Loop)

Execute these steps in strict order. No step may be skipped.

### Step 1: Identify Required Action

Parse the triggering context to determine:

| Field | Source | Example |
|---|---|---|
| `task_id` | From `tasks.md` task reference or approval file | `T015` |
| `action_description` | Human-readable summary of the action | "Send January invoice to john@example.com" |
| `target_mcp_tool` | The specific MCP tool needed | `email-mcp:send_email` |
| `target_system` | The external system being called | `Gmail`, `LinkedIn`, `Google Maps` |
| `recipient` | Who/what receives the action (if applicable) | `john@example.com` |

**If the triggering context does not specify an MCP tool**: Scan the action
description against the MCP Tool Registry in
[references/mcp-tool-registry.md](./references/mcp-tool-registry.md) to
identify the appropriate tool.

**If no matching tool exists**: Halt. Log an error: "No MCP tool available for
action: [description]. Manual execution required." Write a notification to
`/Needs_Action/`.

### Step 2: Verify Tooling

Confirm the required MCP server is configured and available.

**2a. Check MCP Configuration**

Locate the MCP configuration file. Search in order:
1. `.claude/mcp.json` (project-level)
2. `~/.claude/mcp.json` (user-level)

Verify:
- The target MCP server is listed in the configuration
- The server entry has valid connection details (command, args, or URL)
- Environment variable references (e.g., `${EMAIL_API_KEY}`) point to
  keys defined in `.env` — do NOT resolve or log the actual values

**2b. Verify Tool Availability**

Confirm the specific tool exists on the server by checking against the
MCP Tool Registry in [references/mcp-tool-registry.md](./references/mcp-tool-registry.md).

**On failure**:
- If the MCP server is not configured: Log error with severity `critical`.
  Write notification to `/Needs_Action/`: "SYSTEM: MCP server [name] not
  configured. Add it to mcp.json before retrying."
- If the tool is not found on the server: Log error with severity `high`.
  Suggest the correct tool name from the registry if a close match exists.

### Step 3: Security & HITL Check

Determine whether the action requires human approval before execution.

**3a. Classify Sensitivity**

Load the action types from the `approval-request-requester` skill's
[references/action-types.md](../approval-request-requester/references/action-types.md).

Classify the action by matching against:
1. The action type categories (financial, legal, external, destructive, etc.)
2. The keyword triggers (payment, invoice, delete, contract, etc.)
3. The sensitivity rules below:

| Action Category | Sensitivity | HITL Required |
|---|---|---|
| Send email to known contact | `external` | Yes (v1 policy) |
| Send email to new/unknown contact | `external`, `reputational` | Yes — always |
| Process payment or invoice | `financial`, `external` | Yes — always |
| Publish social media post | `external`, `reputational` | Yes — always |
| Query/read-only API call (maps, search) | none | No |
| Delete or modify external data | `destructive`, `external` | Yes — always |
| Internal logging or status checks | none | No |

**3b. Verify Approval Status**

For sensitive actions (HITL required):
1. Check if a corresponding approval file exists in `/Approved/`
2. The approval file MUST reference the same `task_id` or `action_id`
3. Read the approval file to check for owner edits in the "Proposed Action"
   section — if the owner modified the action, use the **edited version**

**If no approval file exists in `/Approved/`**:
- Check `/Pending_Approval/` — if found, the action is still awaiting approval.
  Log: "Action [task_id] awaiting approval. Halting execution."
- If not found anywhere, invoke the `approval-request-requester` skill to
  create the approval request. Halt execution.

**For non-sensitive actions** (read-only queries): Proceed directly to Step 4.

**3c. Secret Safety Check**

Before proceeding, verify the payload will NOT contain:
- API keys, tokens, or passwords in plaintext
- Personal identification numbers (SSN, national IDs)
- Credit card numbers or full bank account details
- OAuth tokens or refresh tokens

Credentials MUST be referenced via environment variables (e.g., `${API_KEY}`)
in the MCP server configuration — never passed in the action payload itself.

### Step 4: Payload Preparation

Draft the specific MCP tool call parameters.

**4a. Build the Payload**

Construct the tool call based on the MCP tool's expected input schema.

Example for `email-mcp:send_email`:
```json
{
  "tool": "send_email",
  "arguments": {
    "to": "john@example.com",
    "subject": "January Invoice — [Company Name]",
    "body": "Hi John,\n\nPlease find the January invoice attached...",
    "attachments": ["invoices/january-2026.pdf"]
  }
}
```

**4b. Cross-Reference with Task Goal**

Load `tasks.md` (or the relevant spec) and verify:
1. The payload matches the task's stated objective
2. The recipient matches the task's target
3. The content aligns with Company_Handbook.md tone and policies
4. No scope creep — the payload does exactly what was approved, nothing more

**4c. Redact Secrets from Payload Log**

Before logging the payload (in Step 5), create a redacted copy:
- Replace any email body longer than 200 chars with `[body: NNN chars]`
- Replace attachment file contents with `[attachment: filename]`
- NEVER log API keys, tokens, or auth headers

### Step 5: Execution & Audit

**5a. Execute the MCP Action**

Invoke the MCP tool with the prepared payload.

Capture:
- `start_time`: ISO 8601 timestamp before execution
- `response`: The tool's return value
- `end_time`: ISO 8601 timestamp after execution
- `status`: `success` or `failure`
- `error_message`: If failed, the error details

**5b. Handle Execution Result**

On **success**:
1. Log the action to `/Logs/YYYY-MM-DD.json` (see Log Entry below)
2. If the action was triggered by an approval file, move it from `/Approved/`
   to `/Done/`
3. Output a confirmation summary

On **failure**:
1. Log the error to `/Logs/YYYY-MM-DD.json` with appropriate severity
2. MUST NOT retry the action (per Company_Handbook.md Error Protocols)
3. Write a notification to `/Needs_Action/`: "SYSTEM: MCP action failed —
   [tool]:[action] returned [error]. Manual intervention required."
4. Leave the approval file in `/Approved/` (owner decides next step)

**5c. Write Log Entry**

Append to `/Logs/YYYY-MM-DD.json` per the log-entry-contract:

```json
{
  "timestamp": "2026-02-11T09:30:00Z",
  "action_id": "mcp-20260211-001",
  "event": "mcp_action_executed",
  "requesting_skill": "mcp-action-skill",
  "action_type": "external_reply",
  "channel": "gmail",
  "recipient": "john@example.com",
  "sensitivity_flags": ["financial", "external"],
  "approval_status": "approved",
  "outcome": "success",
  "details": "Sent January invoice email via email-mcp:send_email. Task: T015.",
  "task_id": "T015",
  "mcp_tool": "email-mcp:send_email",
  "execution_ms": 1250
}
```

**Required log fields** (in addition to standard log-entry-contract fields):
- `task_id`: The task from tasks.md that triggered this action
- `mcp_tool`: The MCP server and tool used (format: `server:tool`)
- `execution_ms`: Execution time in milliseconds

Output a summary:

```
MCP Action Executed:
  Task: [task_id]
  Tool: [server:tool]
  Target: [recipient/system]
  Status: [success/failure]
  Log: /Logs/YYYY-MM-DD.json
```

---

## Quality Criteria

Every MCP action MUST satisfy ALL of the following:

| # | Criterion | Check |
|---|---|---|
| 1 | **No Secrets** | API keys, tokens, passwords, and credentials MUST NOT appear in log entries, payload logs, vault files, or error messages. Credentials exist only in `.env` and MCP server config. |
| 2 | **Traceability** | Every action MUST reference a specific `task_id` from `tasks.md` or an `action_id` from an approval file. No orphaned actions. |
| 3 | **Human-in-the-Loop** | Payments, external emails, public posts, and any destructive action MUST have a corresponding approved file in `/Approved/` before execution. Read-only queries are exempt. |
| 4 | **Payload Verification** | The tool call parameters MUST match the task goal and the approved action. No scope creep — execute exactly what was approved. |
| 5 | **Audit Completeness** | Every execution (success or failure) produces a log entry in `/Logs/` with timestamp, action type, recipient, outcome, and task_id. |
| 6 | **Fail-Safe** | On failure, MUST NOT retry. Log the error, notify via `/Needs_Action/`, and halt. |
| 7 | **Handbook Compliance** | Outbound content (emails, posts) MUST comply with Company_Handbook.md tone, forbidden phrases, and channel protocols. |

---

## Example: Processing an Approved Invoice Email

This example walks through the complete action loop for sending an invoice
email that was approved by the owner.

### Trigger

The owner moves `approval-20260211-001.md` from `/Pending_Approval/` to
`/Approved/`. The approval file contains:

```yaml
---
id: approval-20260211-001
action_type: financial_commitment
requesting_skill: message-triage-reply
original_message_id: msg-20260211-004
status: approved
---
Proposed Action: Send the January invoice to john@example.com with subject
"January Invoice — Net 30" and body acknowledging his request.
Task Reference: T015
```

### Step 1: Identify Required Action

| Field | Value |
|---|---|
| `task_id` | `T015` |
| `action_description` | Send January invoice email to john@example.com |
| `target_mcp_tool` | `email-mcp:send_email` |
| `target_system` | Gmail |
| `recipient` | `john@example.com` |

### Step 2: Verify Tooling

```
Check .claude/mcp.json → "email-mcp" server found
  command: "npx"
  args: ["-y", "@anthropic/email-mcp"]
  env: { "GMAIL_API_KEY": "${GMAIL_API_KEY}" }
Verify tool: send_email → listed in MCP Tool Registry
Result: PASS — tooling verified
```

### Step 3: Security & HITL Check

```
Sensitivity classification:
  - Action type: financial_commitment → flags: [financial, external]
  - Keywords found: "invoice" → confirms financial
  - HITL required: YES

Approval verification:
  - File found: /Approved/approval-20260211-001.md
  - Status: approved
  - Owner edits: None (original action unchanged)
  Result: PASS — approved by owner

Secret safety check:
  - Payload contains: recipient email, subject, body text
  - No API keys, tokens, or credentials in payload
  Result: PASS — no secrets in payload
```

### Step 4: Payload Preparation

```json
{
  "tool": "send_email",
  "arguments": {
    "to": "john@example.com",
    "subject": "January Invoice — Net 30",
    "body": "Hi John,\n\nThank you for reaching out. Please find the January invoice attached.\n\nPayment terms: Net 30 from invoice date. Payment methods accepted: bank transfer or PayPal.\n\nI'll send the payment details via invoice.\n\nPlease don't hesitate to reach out if you have any questions.\n\nBest regards,\n[Owner Name]",
    "attachments": ["invoices/january-2026.pdf"]
  }
}
```

Cross-reference with T015: "Send January invoice to requesting client" — MATCH.
Handbook compliance: Professional tone, no forbidden phrases, sign-off present,
no pricing disclosed (terms only), Net 30 per Financial policy — PASS.

### Step 5: Execution & Audit

```
Execute: email-mcp:send_email
  Start: 2026-02-11T09:30:00.000Z
  End:   2026-02-11T09:30:01.250Z
  Status: success
  Response: { "message_id": "msg-sent-abc123", "status": "sent" }
```

Log entry written to `/Logs/2026-02-11.json`:

```json
{
  "timestamp": "2026-02-11T09:30:01.250Z",
  "action_id": "mcp-20260211-001",
  "event": "mcp_action_executed",
  "requesting_skill": "mcp-action-skill",
  "action_type": "financial_commitment",
  "channel": "gmail",
  "recipient": "john@example.com",
  "sensitivity_flags": ["financial", "external"],
  "approval_status": "approved",
  "outcome": "success",
  "details": "Sent January invoice email via email-mcp:send_email. Task: T015.",
  "task_id": "T015",
  "mcp_tool": "email-mcp:send_email",
  "execution_ms": 1250
}
```

Approval file moved: `/Approved/approval-20260211-001.md` → `/Done/approval-20260211-001.md`

Output:
```
MCP Action Executed:
  Task: T015
  Tool: email-mcp:send_email
  Target: john@example.com
  Status: success
  Log: /Logs/2026-02-11.json
```

---

## Error Handling

| Condition | Action |
|---|---|
| MCP server not in mcp.json | Log `critical` error, write notification to `/Needs_Action/`, halt |
| MCP tool not found on server | Log `high` error, suggest closest match from registry, halt |
| No approval file for sensitive action | Invoke `approval-request-requester` to create one, halt execution |
| Approval file exists but status is not `approved` | Log info, halt execution, wait for owner |
| Payload contains secrets | Refuse to execute, log `critical` error, strip secrets, notify owner |
| MCP tool call fails (API error) | Log the error, MUST NOT retry, notify via `/Needs_Action/`, leave approval file in `/Approved/` |
| Payload does not match task goal | Refuse to execute, log `warning`, flag discrepancy for owner review |
| Owner edited the approved action | Use the edited version, log that owner modifications were applied |

---

## Supported MCP Servers

For the full registry of known MCP tools and their capabilities, load
[references/mcp-tool-registry.md](./references/mcp-tool-registry.md).

Common servers used by the Digital FTE:

| Server | Purpose | Example Tools |
|---|---|---|
| `email-mcp` | Send/read emails via Gmail API | `send_email`, `read_inbox`, `search_emails` |
| `browser-mcp` | Web browsing and scraping | `navigate`, `screenshot`, `extract_text` |
| `google-maps-mcp` | Location and directions queries | `geocode`, `directions`, `places_search` |
| `calendar-mcp` | Calendar management | `create_event`, `list_events`, `update_event` |
| `social-mcp` | Social media publishing | `post_linkedin`, `post_twitter`, `schedule_post` |

---

## File References

| Resource | Path | Purpose |
|---|---|---|
| MCP Tool Registry | `references/mcp-tool-registry.md` | Known MCP servers, tools, and input schemas |
| Execution Scaffold | `assets/execution-log-scaffold.md` | Template for structured execution reports |
| Action Types | `../approval-request-requester/references/action-types.md` | Sensitivity classification and keyword triggers |
| Log Entry Contract | `specs/001-bronze-tier/contracts/log-entry-contract.md` | Required fields for `/Logs/` entries |
| Company Handbook | `Company_Handbook.md` (project root) | Tone, policies, and error protocols |

---

## Folder Convention

```
/Approved/           ← Owner-approved actions ready for MCP execution (INPUT)
/Done/               ← Successfully executed actions archived here (OUTPUT)
/Needs_Action/       ← Error notifications written here on failure (OUTPUT)
/Logs/               ← JSON audit entries for every execution (OUTPUT)
/Pending_Approval/   ← Actions awaiting owner decision (via approval-request-requester)
```
