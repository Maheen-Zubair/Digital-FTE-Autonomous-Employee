---
name: autonomous-planning-skill
description: >
  Transform raw inputs from /Needs_Action/ (emails, WhatsApp messages, file
  drops) into structured, actionable Plan.md files following the SDD-RI
  reasoning loop. This skill should be used when a new file is detected in
  /Needs_Action/ that requires multi-step execution, when a complex business
  task needs decomposition into atomic steps, or when the orchestrator
  determines that a simple triage reply is insufficient and the task requires
  a full plan with tool selection, dependencies, and HITL checkpoints.
  Outputs structured plans to /Plans/ for execution tracking.
version: 1.0.0
---

# Autonomous Planning Skill

## Purpose

Bridge the gap between raw inbound messages and structured execution. When a
message in `/Needs_Action/` requires more than a simple reply — it needs
research, multi-step actions, tool calls, or coordination — this skill
decomposes it into a SMART plan with atomic checkboxes, explicit dependencies,
tool assignments, and HITL safety gates.

This is the "reasoning engine" of the Digital FTE: Perceive → Reason → Plan → Act.

## Trigger Conditions

Invoke this skill when:
- A file in `/Needs_Action/` requires multi-step execution (not just a reply)
- The `message-triage-reply` skill classifies a message as needing a plan
  (e.g., intent `invoice_request` with generation + approval + send steps)
- The user explicitly asks to create an execution plan for a task
- The orchestrator detects a complex action that cannot be handled by a single
  skill invocation
- A business task needs decomposition before execution begins

**When NOT to invoke** (use `message-triage-reply` instead):
- Simple acknowledgment replies ("Got it, will get back to you")
- Social or personal messages that need only a brief response
- Messages that require zero external actions

---

## Workflow (The Planning Loop)

Execute these steps in order for each trigger file.

### Step 1: Ingest

Read and analyze the trigger file from `/Needs_Action/`.

**1a. Parse the Trigger File**

Extract from the YAML frontmatter:
- `id` — message identifier (e.g., `msg-20260211-004`)
- `channel` — source channel (`gmail`, `whatsapp`, `system`)
- `sender` / `sender_name` — who sent the request
- `received` — when it was received
- `subject` — topic summary
- `priority` — `normal` or `urgent`

Extract from the body:
- **The core request** — what does the sender actually want?
- **Implicit requirements** — what must happen even if not explicitly stated?
- **Constraints** — deadlines, budgets, preferences mentioned
- **Attachments** — referenced files that affect the plan

**1b. Classify Complexity**

| Complexity | Criteria | Action |
|---|---|---|
| Simple | Single action, no dependencies, no tools needed | Redirect to `message-triage-reply` — do not create a plan |
| Medium | 2-5 steps, 1-2 tools, no financial/legal sensitivity | Create a plan, standard HITL at final step only |
| Complex | 6+ steps, multiple tools, financial/legal elements | Create a plan with HITL gates at each sensitive checkpoint |

**1c. Define the Objective**

Write a single clear sentence that states what success looks like:

```
Objective: [Verb] [deliverable] for [recipient] by [deadline/condition].
```

Example: "Generate and send the January invoice to john@example.com within
2 business days of the original request."

### Step 2: Context Alignment

Verify the request against governing documents.

**2a. Company Handbook Check**

Read `Company_Handbook.md` and verify:

| Check | Section | Question |
|---|---|---|
| Authority | §HITL Safety Gates | Does this action require approval? |
| Tone | §Communication Protocol | What channel protocol applies? |
| Policy | §Business Policies | Are there policy constraints (pricing, legal, refund)? |
| SLA | §Response Time Policy | What is the response deadline? |
| Forbidden | §Universal Communication Rules | Any forbidden phrases to avoid in outputs? |

**If Company_Handbook.md is missing**: Log `critical` error. Create a minimal
plan with a single step: "Populate Company_Handbook.md before proceeding."

**2b. Business Goals Check (Optional)**

If `Business_Goals.md` exists in the project root, read it to:
- Prioritize the task relative to current business objectives
- Identify if the task aligns with or conflicts with strategic goals
- Add a `goal_alignment` field to the plan metadata

**If Business_Goals.md is missing**: Skip this check. Log `info`:
"Business_Goals.md not found — planning without goal alignment."

**2c. Precedent Check**

Search `/Done/` and `/Plans/` for similar past tasks:
- Glob for plans with matching intent or sender
- If a precedent exists, reference it in the plan for consistency
- If a past plan for the same sender was rejected, note the reason

### Step 3: Task Decomposition

Break the objective into small, atomic, checkable steps.

**3a. Decomposition Rules**

Every step MUST be:
- **Atomic** — completes one discrete action (not "research and draft")
- **Verifiable** — has a clear done/not-done state (checkbox)
- **Independent where possible** — minimize unnecessary sequential dependencies
- **Assigned** — tagged with who/what executes it (skill, MCP tool, or owner)

**3b. Step Format**

Each step follows this structure:

```markdown
- [ ] **Step N**: [Action verb] [specific deliverable]
  - **Executor**: [skill-name | mcp-server:tool | owner]
  - **Input**: [What this step needs]
  - **Output**: [What this step produces]
  - **Depends on**: [Step M] or [none]
  - **Sensitivity**: [none | financial | legal | external | destructive]
  - **HITL**: [yes — requires /Approved/ | no]
  - **Time estimate**: [duration]
```

**3c. Standard Decomposition Patterns**

For common intents, use these pre-defined patterns as a starting point:

**Invoice Request Pattern**:
1. Identify client and billing details
2. Calculate invoice amount (line items, taxes, terms)
3. Generate invoice document (PDF)
4. Draft cover email with invoice attached
5. Route email + invoice to `/Pending_Approval/` (HITL)
6. On approval, send via `email-mcp:send_email`
7. Log the action

**Meeting Request Pattern**:
1. Check owner availability (calendar or stated preferences)
2. Propose 2-3 time slots to the requester
3. Route proposed times to `/Pending_Approval/` (HITL)
4. On approval, send via appropriate channel
5. On confirmation, create calendar event via `calendar-mcp:create_event`
6. Log the action

**Support Issue Pattern**:
1. Acknowledge receipt within SLA
2. Classify issue severity (Tier 1/2/3)
3. Search knowledge base for resolution
4. Draft resolution reply
5. Route to `/Pending_Approval/` (HITL)
6. On approval, send reply
7. Schedule follow-up check (2 business days)
8. Log the action

### Step 4: Tool Selection

Identify which MCP servers and tools each step requires.

**4a. Match Steps to Tools**

For each step that requires an external action, consult the MCP Tool Registry
at `../mcp-action-skill/references/mcp-tool-registry.md`.

Map each action to the specific tool:

| Action Type | MCP Server | Tool | Example |
|---|---|---|---|
| Send email | `email-mcp` | `send_email` | Invoice delivery |
| Read inbox | `email-mcp` | `search_emails` | Check for prior threads |
| Create calendar event | `calendar-mcp` | `create_event` | Schedule meeting |
| Search the web | `browser-mcp` | `navigate` + `extract_text` | Research a topic |
| Publish LinkedIn post | `social-mcp` | `post_linkedin` | Thought leadership |
| Get directions | `google-maps-mcp` | `directions` | Meeting location info |

**4b. Verify Tool Availability**

For each required tool:
1. Check if the MCP server is configured in `mcp.json`
2. If not configured, add a plan step: "Configure [server] in mcp.json"
3. Flag the plan as `blocked` until the tool is available

**4c. Tag Non-Tool Steps**

Steps that don't need MCP tools are tagged with their executor:
- `skill:message-triage-reply` — for drafting replies
- `skill:dashboard-update` — for refreshing the dashboard
- `skill:linkedin-automation-skill` — for drafting posts
- `owner` — for decisions, approvals, and manual actions
- `system` — for logging and file operations

### Step 5: Safety Review

Determine which steps require Human-in-the-Loop approval.

**5a. Classify Each Step**

Apply the sensitivity classification from
`../approval-request-requester/references/action-types.md`:

| Step Action | Sensitivity Flags | HITL Required |
|---|---|---|
| Send any external communication | `external` | Yes (v1 policy) |
| Financial commitment (invoice, payment) | `financial`, `external` | Yes — always |
| Legal document (NDA, contract) | `legal`, `external` | Yes — always |
| Delete files or data | `destructive` | Yes — always |
| Publish content publicly | `external`, `reputational` | Yes — always |
| Read-only operations (search, query) | none | No |
| Internal logging or file moves | none | No |
| Draft creation (no sending) | none | No |

**5b. Insert HITL Checkpoints**

For each sensitive step:
1. Add an explicit HITL checkpoint before the step
2. The checkpoint step reads: "Route [action] to `/Pending_Approval/` via
   `approval-request-requester`"
3. The sensitive step has `Depends on: [HITL checkpoint]`
4. Execution halts at the checkpoint until the owner approves

**5c. Calculate Risk Score**

Assign a plan-level risk score:

| Factor | Points |
|---|---|
| Each `financial` step | +3 |
| Each `legal` step | +3 |
| Each `external` step | +1 |
| Each `destructive` step | +5 |
| Each `reputational` step | +2 |
| Each step with no HITL | +0 |

| Risk Score | Level | Guidance |
|---|---|---|
| 0-3 | Low | Standard plan execution |
| 4-8 | Medium | Extra owner attention recommended |
| 9+ | High | Owner should review the full plan before any execution begins |

### Step 6: Write Plan Output

Generate the structured Plan.md file.

**6a. Fill Plan Template**

Load the plan scaffold from [assets/plan-scaffold.md](./assets/plan-scaffold.md).

Fill all placeholders and write to `/Plans/` with filename:
`plan-YYYYMMDD-NNN.md`

**If `/Plans/` folder does not exist**: Create it.

**6b. Plan File Structure**

The output Plan.md MUST contain these sections:

```markdown
---
YAML frontmatter (metadata)
---

## Objective
[Single sentence: what success looks like]

## Success Evals
[Measurable criteria that determine if the plan succeeded]

## Context
[Source message, sender, channel, handbook/goal alignment]

## Steps
[Numbered atomic checkboxes with full metadata]

## Dependencies
[Dependency graph or list]

## Tool Requirements
[MCP servers and tools needed]

## Risk Assessment
[Risk score and sensitive steps]

## Timeline
[Estimated total duration and SLA deadline]
```

**6c. Invoke Approval Gate (for High-Risk Plans)**

If the plan risk score is 9+, invoke `approval-request-requester`:

| Input | Value |
|---|---|
| `action_type` | `plan_approval` |
| `requesting_skill` | `autonomous-planning-skill` |
| `proposed_action` | The full plan summary |
| `action_context` | "Plan for [objective]. Risk score: [N]. [X] sensitive steps requiring HITL." |
| `urgency` | Match source message priority |
| `expiry_hours` | `48` |

For Low/Medium-risk plans, the plan is written directly to `/Plans/` and
individual HITL checkpoints handle safety at the step level.

### Step 7: Log

Log the plan creation to `/Logs/YYYY-MM-DD.json`:

```json
{
  "timestamp": "ISO-8601",
  "action_id": "plan-YYYYMMDD-NNN",
  "event": "plan_created",
  "requesting_skill": "autonomous-planning-skill",
  "action_type": "plan_creation",
  "channel": "system",
  "outcome": "success",
  "details": "Plan created for [objective]. Source: [message_id]. Steps: [N]. Risk: [level]. Output: /Plans/plan-YYYYMMDD-NNN.md"
}
```

Output a summary:

```
Plan created:
  ID: plan-YYYYMMDD-NNN
  Objective: [objective]
  Source: [message_id] from [sender]
  Steps: [N] total ([M] sensitive, [K] HITL checkpoints)
  Tools: [list of MCP servers needed]
  Risk: [Low/Medium/High] (score: [N])
  Timeline: [estimated duration]
  File: /Plans/plan-YYYYMMDD-NNN.md
```

---

## Quality Criteria (SMART Standards)

Every plan MUST satisfy ALL of the following:

| # | Criterion | Standard |
|---|---|---|
| 1 | **Specific** | Every step has a single verb, a defined deliverable, and an assigned executor |
| 2 | **Measurable** | Success Evals section defines concrete pass/fail criteria (not vague outcomes) |
| 3 | **Achievable** | All required tools are available (or flagged as blockers), time estimates are realistic |
| 4 | **Relevant** | Plan aligns with Company_Handbook.md policies and Business_Goals.md (if available) |
| 5 | **Time-bound** | Total timeline is stated, SLA deadline is noted, each step has a time estimate |
| 6 | **Objective stated** | Single clear sentence defining what success looks like |
| 7 | **Success Evals included** | At least 2 measurable evaluation criteria |
| 8 | **Dependencies explicit** | Every step states what it depends on (`none` or `Step N`) |
| 9 | **Atomic steps** | No step combines two actions — each is independently checkable |
| 10 | **HITL gates present** | Every sensitive step has an explicit approval checkpoint before it |
| 11 | **Traceable** | Plan references the source message ID and all output files |

---

## Example: WhatsApp Invoice Request → Plan

### Trigger File

`/Needs_Action/msg-20260211-018.md`:

```markdown
---
id: msg-20260211-018
channel: whatsapp
sender: +923001234567
sender_name: Ahmed Khan
received: 2026-02-11T14:30:00Z
subject: ""
priority: normal
attachments: []
---

Hey, can you send me the invoice for last month's consulting work?
Need it by Wednesday. Thanks!
```

### Generated Plan

`/Plans/plan-20260211-001.md`:

```markdown
---
id: plan-20260211-001
source_message_id: msg-20260211-018
channel: whatsapp
sender: "+923001234567"
sender_name: Ahmed Khan
intent: invoice_request
complexity: medium
risk_score: 7
risk_level: Medium
objective: "Generate and send the January consulting invoice to Ahmed Khan by Wednesday 2026-02-12"
created: 2026-02-11T14:35:00Z
status: active
---

## Objective

Generate and send the January consulting invoice to Ahmed Khan
(+923001234567) by Wednesday 2026-02-12, per his WhatsApp request.

## Success Evals

1. Invoice PDF generated with correct client name, period (January 2026),
   and amount matching consulting records
2. Invoice delivered to Ahmed Khan via his preferred channel (WhatsApp or
   email) before Wednesday 2026-02-12 EOD
3. Action fully logged in /Logs/ with financial + external sensitivity flags
4. Payment terms (Net 30) clearly stated on the invoice

## Context

- **Source**: msg-20260211-018 from Ahmed Khan via WhatsApp
- **Received**: 2026-02-11 at 14:30 UTC
- **Deadline**: Wednesday 2026-02-12 (1 business day)
- **Handbook alignment**: §Financial — Net 30, no discounts without approval,
  payment via bank transfer or PayPal, do not share bank details directly
- **Precedent**: No prior invoices to Ahmed Khan found in /Done/

## Steps

- [ ] **Step 1**: Identify client billing details for Ahmed Khan
  - **Executor**: owner
  - **Input**: Client name from message
  - **Output**: Billing address, email, company name, consulting rate
  - **Depends on**: none
  - **Sensitivity**: none
  - **HITL**: no
  - **Time estimate**: 5 minutes

- [ ] **Step 2**: Calculate January invoice amount (line items, hours, rate)
  - **Executor**: owner
  - **Input**: Consulting records for January 2026
  - **Output**: Line items, subtotal, tax (if applicable), total
  - **Depends on**: Step 1
  - **Sensitivity**: financial
  - **HITL**: no (calculation only, no external action)
  - **Time estimate**: 10 minutes

- [ ] **Step 3**: Generate invoice PDF with calculated amounts
  - **Executor**: skill:invoice-generator (or owner if skill unavailable)
  - **Input**: Client details (Step 1), amounts (Step 2)
  - **Output**: invoices/ahmed-khan-january-2026.pdf
  - **Depends on**: Step 2
  - **Sensitivity**: none
  - **HITL**: no (document creation, not sending)
  - **Time estimate**: 5 minutes

- [ ] **Step 4**: Draft cover message for invoice delivery
  - **Executor**: skill:message-triage-reply
  - **Input**: Invoice PDF (Step 3), channel (WhatsApp), handbook tone
  - **Output**: Draft message in /Pending_Approval/
  - **Depends on**: Step 3
  - **Sensitivity**: external, financial
  - **HITL**: no (draft only)
  - **Time estimate**: 2 minutes

- [ ] **Step 5**: HITL Checkpoint — Route invoice + cover message for approval
  - **Executor**: skill:approval-request-requester
  - **Input**: Draft message (Step 4), invoice PDF (Step 3)
  - **Output**: Approval file in /Pending_Approval/
  - **Depends on**: Step 4
  - **Sensitivity**: financial, external
  - **HITL**: yes — owner must approve before sending
  - **Time estimate**: Waiting for owner (target: same day)

- [ ] **Step 6**: Send invoice and cover message to Ahmed Khan
  - **Executor**: mcp-action-skill → email-mcp:send_email (or whatsapp-mcp)
  - **Input**: Approved message + invoice from /Approved/
  - **Output**: Sent confirmation
  - **Depends on**: Step 5 (must be approved)
  - **Sensitivity**: financial, external
  - **HITL**: no (approval already granted in Step 5)
  - **Time estimate**: 30 seconds

- [ ] **Step 7**: Acknowledge delivery to Ahmed Khan via WhatsApp
  - **Executor**: skill:message-triage-reply
  - **Input**: Delivery confirmation (Step 6)
  - **Output**: WhatsApp acknowledgment in /Pending_Approval/
  - **Depends on**: Step 6
  - **Sensitivity**: external
  - **HITL**: yes — route through /Pending_Approval/
  - **Time estimate**: 1 minute + approval wait

- [ ] **Step 8**: Log all actions and archive completed files
  - **Executor**: system
  - **Input**: All step outcomes
  - **Output**: Log entries in /Logs/, files moved to /Done/
  - **Depends on**: Step 7
  - **Sensitivity**: none
  - **HITL**: no
  - **Time estimate**: 1 minute

## Dependencies

```
Step 1 (client details)
  └─→ Step 2 (calculate amount)
       └─→ Step 3 (generate PDF)
            └─→ Step 4 (draft message)
                 └─→ Step 5 (HITL approval) ⚠ BLOCKS
                      └─→ Step 6 (send invoice)
                           └─→ Step 7 (acknowledge)
                                └─→ Step 8 (log & archive)
```

## Tool Requirements

| Step | MCP Server | Tool | Status |
|---|---|---|---|
| Step 6 | email-mcp | send_email | Verify in mcp.json |
| Step 7 | whatsapp-mcp (or email-mcp) | send_message | Verify in mcp.json |

## Risk Assessment

| Factor | Count | Points |
|---|---|---|
| Financial steps | 2 (Steps 2, 5) | +6 |
| External steps | 1 (Step 6) | +1 |
| **Total** | | **7 (Medium)** |

Owner attention recommended. HITL checkpoint at Step 5 covers the
primary risk (sending financial document externally).

## Timeline

| Phase | Steps | Estimate |
|---|---|---|
| Preparation | Steps 1-3 | 20 minutes (owner-dependent) |
| Drafting | Step 4 | 2 minutes |
| Approval | Step 5 | Variable (target: same day) |
| Execution | Steps 6-8 | 3 minutes |
| **Total** | | **~25 min active + approval wait** |
| **SLA deadline** | | Wednesday 2026-02-12 EOD |
```

---

## Error Handling

| Condition | Action |
|---|---|
| Trigger file missing required YAML fields | Create plan with available info, log warning, flag gaps for owner |
| Company_Handbook.md missing | Log `critical`, create minimal plan: "Populate handbook first" |
| Business_Goals.md missing | Skip goal alignment, log `info`, proceed with handbook only |
| MCP tool not configured | Add "Configure [tool]" as a blocking plan step, mark plan as `blocked` |
| Intent too vague to decompose | Create a 2-step plan: "Clarify requirements with sender" + "Re-plan after clarification" |
| Complexity classified as Simple | Redirect to `message-triage-reply`, do not create a plan |
| /Plans/ folder does not exist | Create it, log `info` |
| Duplicate plan for same message | Check `/Plans/` for existing plan with same `source_message_id`, skip if found |

---

## File References

| Resource | Path | Purpose |
|---|---|---|
| Plan Scaffold | `assets/plan-scaffold.md` | Template for plan output files |
| Decomposition Patterns | `references/decomposition-patterns.md` | Pre-defined step patterns for common intents |
| MCP Tool Registry | `../mcp-action-skill/references/mcp-tool-registry.md` | Available MCP tools for Step 4 |
| Action Types | `../approval-request-requester/references/action-types.md` | Sensitivity classification for Step 5 |
| Company Handbook | `Company_Handbook.md` (project root) | Policies, tone, SLAs |
| Business Goals | `Business_Goals.md` (project root, optional) | Strategic alignment |

---

## Folder Convention

```
/Needs_Action/       ← Trigger files read from here (INPUT)
/Plans/              ← Generated plan files written here (OUTPUT)
/Pending_Approval/   ← HITL checkpoints route sensitive steps here
/Approved/           ← Owner-approved actions ready for execution
/Done/               ← Completed plans and actions archived here
/Logs/               ← Audit entries for plan creation and execution
```
