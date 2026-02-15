# Plan File Contract

Every plan file created by `autonomous-planning-skill` in `/Plans/` MUST conform to this contract.

## Filename

```
plan-YYYYMMDD-NNN.md
```
- `YYYYMMDD` = date the plan was created
- `NNN` = three-digit daily counter (001, 002, ...)

## Format

Uses the plan scaffold template from `autonomous-planning-skill/assets/plan-scaffold.md`.

```markdown
---
id: plan-YYYYMMDD-NNN
source_message_id: msg-YYYYMMDD-NNN
channel: gmail
sender: "sender@example.com"
sender_name: Sender Name
intent: invoice_request
complexity: medium
risk_score: 7
risk_level: Medium
objective: "Generate and send invoice to sender by deadline"
total_steps: 8
sensitive_steps: 2
hitl_checkpoints: 2
tools_required:
  - email-mcp:send_email
created: 2026-02-14T10:00:00Z
sla_deadline: 2026-02-15T17:00:00Z
status: active
---

## Objective
[Single sentence]

## Success Evals
[Numbered list of measurable criteria]

## Context
[Source, deadline, handbook alignment, precedent]

## Steps
[Atomic checkboxes with executor, input, output, depends, sensitivity, HITL, time]

## Dependencies
[ASCII dependency graph]

## Tool Requirements
[Table of MCP tools needed per step]

## Risk Assessment
[Factor/count/points table]

## Timeline
[Phase/steps/estimate table with SLA deadline]
```

## Required YAML Fields

| Field | Type | Validation |
|---|---|---|
| `id` | string | Must match filename without `.md` |
| `source_message_id` | string | Must reference a file in `/Needs_Action/` |
| `channel` | enum | `gmail`, `whatsapp`, `system` |
| `sender` | string | From source message |
| `intent` | string | Valid intent key from taxonomy |
| `complexity` | enum | `medium` or `complex` (simple → no plan) |
| `risk_score` | integer | ≥0 |
| `risk_level` | enum | `Low`, `Medium`, `High` |
| `objective` | string | Single sentence |
| `total_steps` | integer | ≥1 |
| `status` | enum | `active`, `completed`, `blocked`, `stale` |
| `created` | string | ISO 8601 with timezone |

## Step Format

Each step in the Steps section MUST follow:

```markdown
- [ ] **Step N**: [Action verb] [specific deliverable]
  - **Executor**: [skill-name | mcp-server:tool | owner]
  - **Input**: [What this step needs]
  - **Output**: [What this step produces]
  - **Depends on**: [Step M] or [none]
  - **Sensitivity**: [none | financial | legal | external | destructive]
  - **HITL**: [yes | no]
  - **Time estimate**: [duration]
```

## Quality Checklist

Every plan MUST pass the embedded quality checklist before being written to `/Plans/`.
