# Data Model: Silver Tier — Functional Assistant

**Feature**: 002-silver-tier | **Date**: 2026-02-14

Extends Bronze Tier data model with new entities for autonomous planning, LinkedIn content, MCP actions, and scheduling.

## New Entities

### Plan File

Represents a structured reasoning artifact generated from a trigger in `/Needs_Action/`.

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | Yes | `plan-YYYYMMDD-NNN` |
| `source_message_id` | string | Yes | Links to the trigger watcher file |
| `channel` | enum | Yes | `gmail`, `whatsapp`, `system` |
| `sender` | string | Yes | Who sent the triggering message |
| `sender_name` | string | No | Display name |
| `intent` | string | Yes | Classified intent key |
| `complexity` | enum | Yes | `simple`, `medium`, `complex` |
| `risk_score` | integer | Yes | Numeric risk score (0-15+) |
| `risk_level` | enum | Yes | `Low` (0-3), `Medium` (4-8), `High` (9+) |
| `objective` | string | Yes | Single sentence: what success looks like |
| `goal_alignment` | string | No | Business goal relevance (if Business_Goals.md exists) |
| `total_steps` | integer | Yes | Number of atomic steps |
| `sensitive_steps` | integer | Yes | Number of steps requiring HITL |
| `hitl_checkpoints` | integer | Yes | Number of explicit approval gates |
| `tools_required` | array | No | List of MCP tools needed |
| `created` | ISO 8601 | Yes | When the plan was generated |
| `sla_deadline` | ISO 8601 | No | Response deadline from handbook SLA |
| `status` | enum | Yes | `active`, `completed`, `blocked`, `stale` |

**Lifecycle**: Created in `/Plans/` by `autonomous-planning-skill`. Owner reads and manually invokes skills per step. Moves to `/Done/` when all steps completed. `blocked` if required MCP tool is unavailable.

**Identity**: `plan-YYYYMMDD-NNN` — date of creation + daily counter.

### LinkedIn Post Draft

Represents a content draft for LinkedIn, awaiting owner approval.

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | Yes | `linkedin-YYYYMMDD-NNN` |
| `trending_topic` | string | Yes | The identified trending topic |
| `topic_source` | string | Yes | Where the topic was found |
| `business_angle` | string | Yes | How the topic connects to owner's services |
| `sensitivity_flags` | array | Yes | Always `[reputational, external]` |
| `status` | enum | Yes | `pending_approval` |
| `created` | ISO 8601 | Yes | When the draft was generated |
| `suggested_day` | string | No | Recommended posting day |
| `suggested_time` | string | No | Recommended posting time |
| `word_count` | integer | Yes | Post body word count |

**Lifecycle**: Created in `/Pending_Approval/` by `linkedin-automation-skill`. Owner approves → `/Approved/` → published (manual or social-mcp) → `/Done/`. Or rejected → `/Rejected/`.

**Identity**: `linkedin-YYYYMMDD-NNN` — date of creation + daily counter.

### MCP Action Record

Extends the Bronze Tier Log Entry with MCP-specific execution fields.

| Field | Type | Required | Description |
|---|---|---|---|
| (all Bronze Log Entry fields) | — | Yes | Inherited from log-entry-contract.md |
| `task_id` | string | Yes | Task from plan that triggered the action |
| `mcp_tool` | string | Yes | `server:tool` format (e.g., `email-mcp:send_email`) |
| `execution_ms` | integer | Yes | Execution time in milliseconds |

**Storage**: Appended to existing `/Logs/YYYY-MM-DD.json` daily files.

### Schedule Configuration

Represents a platform-specific scheduler setup, routed through HITL.

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | Yes | `schedule-YYYYMMDD-NNN` |
| `platform` | enum | Yes | `windows`, `linux`, `mac` |
| `task_count` | integer | Yes | Number of recurring tasks |
| `sensitivity_flags` | array | Yes | `[system_configuration]` |
| `status` | enum | Yes | `pending_approval` |
| `created` | ISO 8601 | Yes | When the config was generated |

**Lifecycle**: Created in `/Pending_Approval/` by `schedule-management-skill`. Owner approves → `/Approved/` → deployed to system scheduler → `/Done/`.

**Identity**: `schedule-YYYYMMDD-NNN` — date of creation + daily counter.

## Extended State Transitions

```
Email arrives in Gmail
    ↓
Gmail Watcher runs (on schedule)
    ↓
Watcher File in /Needs_Action/
    ↓
autonomous-planning-skill assesses complexity
    ├── Simple → message-triage-reply → /Pending_Approval/ → [Owner] → /Approved/ or /Rejected/
    └── Medium/Complex → Plan.md in /Plans/
                              ↓
                         Owner reads plan
                              ↓
                         Owner invokes skills per step
                              ↓
                         draft actions → /Pending_Approval/
                              ↓
                         [Owner] → /Approved/ or /Rejected/
                              ↓
                         mcp-action-skill → executes MCP tool → /Done/
                              ↓
                         Log entry in /Logs/

LinkedIn Cadence (Mon/Wed/Fri scheduled)
    ↓
linkedin-automation-skill researches + drafts
    ↓
Post draft in /Pending_Approval/
    ↓
[Owner] → /Approved/ or /Rejected/
    ↓
Owner publishes (manual or social-mcp) → /Done/

CEO Briefing (Sunday 23:59 scheduled)
    ↓
dashboard-update --weekly-briefing
    ↓
Weekly summary appended to Dashboard.md
    ↓
Log entry in /Logs/
```

## Relationships

- One **Watcher File** → one **Plan File** (if non-simple) OR one **Approval File** (if simple)
- One **Plan File** → multiple **Approval Files** (one per HITL-gated step)
- One **Approval File** (approved) → one **MCP Action Record** (on execution)
- **LinkedIn Post Drafts** are created independently of Watcher Files (scheduled, not triggered)
- **Schedule Configurations** are created on-demand (not from triggers)
- All entities produce **Log Entries** on state transitions
