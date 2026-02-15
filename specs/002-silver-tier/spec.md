# Feature Specification: Silver Tier — Functional Assistant

**Feature Branch**: `002_Silver_Tier`
**Created**: 2026-02-14
**Status**: Draft
**Input**: User description: "Evolve the Digital FTE from perception-only (Bronze) into a proactive Action-Oriented assistant with autonomous reasoning, business marketing automation, and secure external tool execution using HITL safety."

---

## User Scenarios & Testing

### User Story 1 — Autonomous Planning from Triggers (Priority: P1)

When a new file lands in `/Needs_Action/`, the Digital FTE reads it, classifies its complexity, and autonomously generates a structured `Plan.md` in `/Plans/` with reasoning, decomposed steps, tool assignments, and HITL safety checkpoints — without any manual intervention.

**Why this priority**: This is the core "reasoning engine" that transforms the Digital FTE from a passive system into an active one. Without autonomous planning, every trigger requires the owner to manually decide what to do. This is the foundation all other Silver Tier capabilities build upon.

**Independent Test**: Place a test message file in `/Needs_Action/` with a known intent (e.g., invoice request). Verify a correctly structured `plan-YYYYMMDD-NNN.md` appears in `/Plans/` with objective, decomposed steps, tool assignments, HITL checkpoints, and risk assessment. Verify a log entry is written to `/Logs/`.

**Acceptance Scenarios**:

1. **Given** a new Gmail message file `msg-20260214-001.md` in `/Needs_Action/` with intent `invoice_request`, **When** the autonomous-planning-skill is invoked, **Then** a `plan-20260214-001.md` file appears in `/Plans/` containing: an objective sentence, success evals, ≥3 atomic steps with executors and dependencies, sensitivity flags, HITL checkpoints before every external/financial step, and a risk score.

2. **Given** a simple social message in `/Needs_Action/` (e.g., "Let's grab coffee"), **When** the planning skill assesses complexity, **Then** it classifies it as `Simple`, redirects to `message-triage-reply` instead of creating a plan, and logs the routing decision.

3. **Given** a malformed file in `/Needs_Action/` with missing YAML `id` field, **When** the planning skill reads it, **Then** it skips the file, logs a warning with severity `warning` in `/Logs/`, and continues processing other files.

4. **Given** `Company_Handbook.md` is missing, **When** the planning skill is invoked, **Then** it creates a minimal plan with a single step "Populate Company_Handbook.md", logs a `critical` error, and does NOT generate substantive plans.

---

### User Story 2 — LinkedIn Sales Content Engine (Priority: P2)

The Digital FTE autonomously researches trending industry topics using sources defined in `Company_Handbook.md`, connects them to the owner's core services, and drafts 3 high-quality, sales-focused LinkedIn post drafts per week (Monday, Wednesday, Friday). Every draft routes through `/Pending_Approval/` for owner review before publishing.

**Why this priority**: Consistent LinkedIn presence drives inbound sales. Manual content creation is time-consuming and inconsistent. Automating research + drafting frees the owner to focus on review and relationship-building while maintaining a professional cadence.

**Independent Test**: Invoke the linkedin-automation-skill on a Wednesday. Verify a properly formatted post draft appears in `/Pending_Approval/` with: a scroll-stopping hook, value-driven body (150-300 words), clear CTA, 3-5 CamelCase hashtags, a suggested posting time, and compliance with Company_Handbook.md tone rules. Verify the post contains no forbidden phrases, no direct sales pitches, and no fabricated statistics.

**Acceptance Scenarios**:

1. **Given** it is Monday and no LinkedIn posts exist for the current week, **When** the linkedin-automation-skill is invoked, **Then** a draft post file `linkedin-YYYYMMDD-NNN.md` appears in `/Pending_Approval/` with trending topic, business angle, post content (150-300 words), 3-5 hashtags, and suggested posting time of Monday 8:00-10:00 AM.

2. **Given** 3 LinkedIn posts already exist for the current week (Mon-Sun), **When** the skill is invoked again, **Then** it reports "Weekly LinkedIn cadence met (3/3 posts)" and does NOT create a fourth draft.

3. **Given** `Company_Handbook.md` has `TODO(OWNER)` in the Company Identity section, **When** a post is drafted, **Then** the post uses generic professional language (e.g., "our team") and includes a warning note: "Company Identity not yet configured."

4. **Given** WebSearch is unavailable, **When** the skill attempts topic research, **Then** it falls back to user-provided topics or general industry themes from `references/industry-sources.md` and logs the fallback.

---

### User Story 3 — MCP Action Execution Layer (Priority: P3)

The Digital FTE can execute external actions (sending emails, publishing posts, querying APIs) through at least one configured MCP server. Every sensitive action passes through the HITL gate — the `mcp-action-skill` verifies approval exists in `/Approved/` before executing, and fully logs the result to `/Logs/`.

**Why this priority**: Without an action layer, the Digital FTE can plan and draft but never execute. MCP servers give the AI "hands" to interact with the outside world. This capability, combined with HITL, creates a safe execution pipeline: plan → approve → act → audit.

**Independent Test**: Configure `email-mcp` in `mcp.json` with test credentials. Place a mock approval file in `/Approved/` referencing a "send email" action. Invoke the mcp-action-skill. Verify the email is sent, the approval file moves to `/Done/`, and a log entry with `mcp_tool`, `execution_ms`, and `task_id` is written to `/Logs/`.

**Acceptance Scenarios**:

1. **Given** an approval file `approval-20260214-001.md` exists in `/Approved/` referencing `email-mcp:send_email` for `john@example.com`, **When** the mcp-action-skill processes it, **Then** the email is sent, the approval file moves to `/Done/`, and a log entry with `event: mcp_action_executed`, `outcome: success`, and `execution_ms` is written to `/Logs/YYYY-MM-DD.json`.

2. **Given** a sensitive action (send email) has NO approval file in `/Approved/`, **When** the mcp-action-skill is invoked, **Then** it halts execution, invokes the `approval-request-requester` to create the approval request in `/Pending_Approval/`, and logs the halt.

3. **Given** the target MCP server (`email-mcp`) is not configured in `mcp.json`, **When** the skill checks tooling, **Then** it logs a `critical` error, writes a notification to `/Needs_Action/` ("SYSTEM: MCP server email-mcp not configured"), and halts.

4. **Given** an MCP tool call fails (e.g., Gmail API 500 error), **When** the failure occurs, **Then** the skill does NOT retry, logs the error with severity `high`, writes a failure notification to `/Needs_Action/`, and leaves the approval file in `/Approved/` for owner decision.

---

### User Story 4 — Scheduled Autonomous Cadence (Priority: P4)

The Digital FTE operates on an autonomous cadence using the system scheduler (Task Scheduler on Windows, cron on Linux/Mac). Watchers poll for new messages, the dashboard refreshes periodically, LinkedIn posts draft on schedule, and the Monday Morning CEO Briefing generates weekly — all without manual intervention. Every schedule change routes through `/Pending_Approval/` before deployment.

**Why this priority**: Without scheduling, every action requires the owner to manually invoke skills. Scheduling transforms the Digital FTE from an on-demand tool into a true autonomous employee with a heartbeat. This is the final piece that enables 24/7 operation.

**Independent Test**: Generate a schedule configuration for the Windows platform. Verify it contains Task Scheduler PowerShell commands for: Gmail watcher (every 15 min during business hours), dashboard refresh (every 30 min), LinkedIn posting (Mon/Wed/Fri at 9 AM), and CEO Briefing (Sunday 23:59). Verify no two heavy tasks overlap. Verify the schedule file routes through `/Pending_Approval/`.

**Acceptance Scenarios**:

1. **Given** the system is Windows and a full schedule is requested, **When** the schedule-management-skill is invoked, **Then** it generates PowerShell `Register-ScheduledTask` commands for all recurring tasks with correct environment variable references (`$VAULT_PATH`, `$PYTHON_PATH`), no hardcoded paths, and `-RestartCount 0` (no retries).

2. **Given** two heavy tasks (LinkedIn post drafting and CEO Briefing) are scheduled within 5 minutes of each other, **When** the overlap analysis runs, **Then** it detects the conflict and staggers the lower-priority task by ≥5 minutes.

3. **Given** the Gmail watcher is scheduled every 15 min during business hours, **When** SLA compliance is checked against the 4-hour Gmail response SLA, **Then** it confirms compliance (worst-case 15 min detection delay << 4 hour SLA).

4. **Given** the owner approves the schedule configuration, **When** deployment runs, **Then** the scheduled tasks are installed on the system, verified via `Get-ScheduledTask`, the approval file moves to `/Done/`, and the deployment is logged.

---

### Edge Cases

- What happens when `/Plans/` folder does not exist? → Skill creates it automatically and logs `info`.
- What happens when two triggers arrive simultaneously for the same sender? → Each generates an independent plan; duplicate detection checks `/Plans/` for existing plans with the same `source_message_id`.
- What happens when the owner edits an action in `/Approved/` before the MCP skill processes it? → The MCP skill reads and uses the **edited version**, logging that owner modifications were applied.
- What happens when `Company_Handbook.md` has TODO placeholders in Company Identity? → Skills draft with generic language and include a warning note — they do NOT fabricate company identity.
- What happens when a scheduled task's target script is deleted or moved? → Verification step catches missing scripts, logs `critical`, excludes from schedule, and notifies owner.
- What happens when an MCP action payload accidentally contains a secret? → The secret safety check in Step 3c refuses execution, logs `critical`, and notifies owner. No secret is transmitted.

---

## Requirements

### Functional Requirements

- **FR-001**: System MUST autonomously generate a structured `Plan.md` file in `/Plans/` for every non-simple trigger detected in `/Needs_Action/`, containing: objective, success evals, atomic steps with executors and dependencies, sensitivity flags, HITL checkpoints, and risk assessment. Plan execution is manual — the owner reads the plan and invokes skills per step; automated orchestration is deferred to Gold Tier.
- **FR-002**: System MUST classify trigger complexity as Simple, Medium, or Complex. Simple triggers MUST be redirected to `message-triage-reply` without plan creation. Medium and Complex triggers MUST generate full plans.
- **FR-003**: System MUST generate 3 LinkedIn post drafts per week on the Monday/Wednesday/Friday cadence, each based on a trending industry topic sourced from the configurable industry-sources list.
- **FR-004**: Every LinkedIn post draft MUST comply with Company_Handbook.md tone rules, contain 150-300 words, include 3-5 CamelCase hashtags, and contain zero forbidden phrases, zero direct sales pitches, and zero fabricated statistics.
- **FR-005**: System MUST configure and execute external actions through at least one MCP server (e.g., `email-mcp`). The MCP tool registry MUST list available servers, tools, and input schemas.
- **FR-006**: Every MCP action execution MUST be verified against: (a) MCP server availability in `mcp.json`, (b) tool existence in the registry, (c) approval status in `/Approved/` for sensitive actions, and (d) absence of secrets in the payload.
- **FR-007**: System MUST enforce the HITL safety gate for ALL sensitive actions. Zero percent of actions flagged as `financial`, `legal`, `external`, `destructive`, `reputational`, or `unsure` shall execute without a corresponding approved file in `/Approved/`.
- **FR-008**: System MUST generate platform-appropriate scheduler configurations (PowerShell/Task Scheduler for Windows, cron for Linux/Mac) for all recurring tasks, with staggered timing to prevent overlap, environment variable paths (no hardcoded paths), and zero-retry error recovery.
- **FR-009**: Every action taken by the AI MUST produce a JSON log entry in `/Logs/YYYY-MM-DD.json` containing at minimum: `timestamp`, `action_id`, `event`, `requesting_skill`, `action_type`, `channel`, `sensitivity_flags`, `approval_status`, `outcome`, and `details`.
- **FR-010**: All functionality MUST be implemented as modular Agent Skills under `.claude/skills/engineering/` with SKILL.md containing YAML frontmatter (`name`, `description`) and following the progressive disclosure pattern.
- **FR-011**: All business data, plans, drafts, and reasoning artifacts MUST remain within the local Obsidian vault. No vault data shall be transmitted to external services except through explicitly approved MCP actions.
- **FR-012**: API keys, tokens, and secrets MUST be stored exclusively in environment variables or `.env` files. Zero secrets shall appear in vault Markdown files, log entries, or approval files.
- **FR-013**: The Monday Morning CEO Briefing MUST aggregate the prior week's activity (messages received, replies sent, approvals, rejections, LinkedIn posts, errors) into a structured summary in `Dashboard.md`, ready by Monday 9:00 AM.
- **FR-014**: System MUST refuse to draft plans, replies, or posts when `Company_Handbook.md` is missing or empty, logging a `critical` error and halting the affected workflow.

### Key Entities

- **Plan**: A structured reasoning artifact (`plan-YYYYMMDD-NNN.md`) in `/Plans/` containing objective, steps, tool assignments, HITL checkpoints, and risk assessment. Created from triggers in `/Needs_Action/`.
- **LinkedIn Post Draft**: A content artifact (`linkedin-YYYYMMDD-NNN.md`) in `/Pending_Approval/` containing hook, body, CTA, hashtags, and posting schedule. Created 3x per week.
- **MCP Action**: An external action executed through an MCP server tool. Verified against the tool registry, HITL-gated for sensitive actions, and fully logged.
- **Schedule Configuration**: A platform-specific scheduler setup (`schedule-YYYYMMDD-NNN.md`) defining recurring task timings. Routes through `/Pending_Approval/` before deployment.
- **Audit Log Entry**: A JSON object in `/Logs/YYYY-MM-DD.json` recording every action with timestamp, outcome, sensitivity flags, and approval status.

---

## Success Criteria

### Measurable Outcomes

- **SC-001**: 100% of non-simple triggers detected in `/Needs_Action/` result in the autonomous creation of a structured `Plan.md` in `/Plans/` within 60 seconds of skill invocation.
- **SC-002**: The system generates exactly 3 LinkedIn post drafts per week (Monday, Wednesday, Friday), each scoring ≥8/10 on the Quality Criteria checklist defined in the linkedin-automation-skill.
- **SC-003**: At least one external MCP server is configured and can successfully execute a test action (e.g., draft email) end-to-end through the plan → approve → act → log pipeline.
- **SC-004**: 0% of actions flagged as sensitive (financial, legal, external, destructive, reputational) execute without a corresponding file present in `/Approved/`. Verified by audit log cross-reference.
- **SC-005**: Watchers, dashboard refresh, and LinkedIn post generation run autonomously on the defined schedule for 7 consecutive days without manual trigger, as verified by continuous log entries in `/Logs/`.
- **SC-006**: 100% of AI-initiated actions produce a JSON log entry in `/Logs/YYYY-MM-DD.json` with all required fields (timestamp, action_id, event, outcome, etc.). Zero orphaned actions (actions without log entries).
- **SC-007**: The Monday Morning CEO Briefing is autonomously generated by Sunday 23:59, containing a complete weekly summary of messages, actions, approvals, rejections, and errors — ready for owner review on Monday morning.

---

## Assumptions

- The owner has (or will obtain) Gmail API credentials and store them in `.env` before MCP testing.
- The owner's machine is Windows (MSYS_NT-10.0-19045), so Task Scheduler is the primary scheduling platform.
- The `/Plans/` folder is an approved extension to the constitutional folder structure. A constitutional amendment (v1.2.0) or ADR is recommended to formalize this.
- The existing Silver Tier skills (`autonomous-planning-skill`, `linkedin-automation-skill`, `mcp-action-skill`, `schedule-management-skill`) are the implementation foundation — this spec defines what they must deliver, not how they are internally structured.
- WhatsApp watcher is deferred to Gold Tier; Silver Tier focuses on Gmail + LinkedIn.
- The `email-mcp` server is the target for US3 (MCP Action Layer); additional MCP servers are future scope.

---

## Non-Goals (Gold Tier Scope)

- Managing LinkedIn comment replies or engagement tracking (Silver is strictly post creation)
- Integration with Odoo accounting or secondary social platforms (Facebook, Instagram, X)
- Multi-step autonomous loops without human checkpoints at each sensitive step (Ralph Wiggum fully autonomous mode)
- WhatsApp watcher implementation
- Auto-send approved replies without human moving files to `/Approved/`
- Automated plan execution orchestration (reading `/Plans/` and auto-executing steps) — owner manually invokes skills per step in Silver Tier

---

## Clarifications

### Session 2026-02-14
- Q: Does Silver Tier include plan execution orchestration, or is plan creation the deliverable? → A: Plan creation only. The owner reads plans and manually invokes skills for each step. Full orchestration (auto-executing plan steps with HITL pauses) is deferred to Gold Tier.
