# Tasks: Silver Tier — Functional Assistant

**Input**: Design documents from `/specs/002-silver-tier/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/
**Branch**: `002_Silver_Tier`
**Date**: 2026-02-14

**Tests**: Manual verification against acceptance scenarios. Each task has one testable acceptance criterion. No automated test suite — Silver Tier uses manual acceptance testing per plan.md.

**Organization**: Tasks are grouped into 8 phases matching plan.md implementation phases. Every phase ends with a **human-review checkpoint**. Tasks map to 4 user stories (US1-US4) and 7 success criteria (SC-001 through SC-007).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- All file paths are relative to repository root

## Path Conventions

- **Skills**: `.claude/skills/engineering/` (Agent Skill packages)
- **Vault folders**: `/Inbox/`, `/Needs_Action/`, `/Pending_Approval/`, `/Approved/`, `/Rejected/`, `/Done/`, `/Logs/`, `/Plans/`
- **Contracts**: `specs/002-silver-tier/contracts/`
- **Config**: `.env`, `.gitignore`, `.claude/mcp.json` at repository root
- **Constitution**: `.specify/memory/constitution.md`

---

## Phase 1: Setup (Foundation & Constitutional Amendment)

**Purpose**: Prepare the vault infrastructure for Silver Tier capabilities. Amend the constitution to recognize `/Plans/` as the 8th canonical folder. Configure MCP server access.

**Traces to**: FR-011, FR-012, ADR-5, plan.md Phase 1

- [x] T001 [P] Create `/Plans/` folder with `.gitkeep` file at repository root
  - **Criterion**: `ls Plans/.gitkeep` succeeds and the folder is visible in Obsidian vault
- [x] T002 [P] Amend `.specify/memory/constitution.md` from v1.1.0 to v1.2.0: add `/Plans/` to §Constraints §Folder Structure as the 8th canonical folder
  - **Criterion**: Constitution file contains `v1.2.0` in version field and `/Plans/` listed in the folder structure section
- [x] T003 [P] Add Silver Tier environment variables to `.env`: `VAULT_PATH`, `PYTHON_PATH`, `LOG_PATH` per `specs/002-silver-tier/quickstart.md`
  - **Criterion**: `.env` contains all 3 new variables with correct paths and no plaintext credentials
- [x] T004 [P] Update `.gitignore` to include Silver Tier artifacts: `Plans/*.md` exclusion removed (plans should be tracked), verify `.env` and `credentials.json` still ignored
  - **Criterion**: `git check-ignore .env` returns `.env`; `Plans/` folder is NOT ignored
- [x] T005 Configure `email-mcp` server in `.claude/mcp.json` per `specs/002-silver-tier/quickstart.md` §3 with `env` block referencing `GMAIL_API_KEY` from `.env`
  - **Criterion**: `.claude/mcp.json` contains valid JSON with `mcpServers.email-mcp` entry, `command: "npx"`, and env var reference (not hardcoded key)

**CHECKPOINT**: Owner reviews amended constitution (v1.2.0), `/Plans/` folder, `.env` variables, and MCP config. Confirm no credentials in tracked files. Approve before proceeding.

---

## Phase 2: Foundational (Skill Validation & Contract Verification)

**Purpose**: Verify all 7 skills exist with valid SKILL.md files and all Silver Tier contracts are well-formed. This gates all user story work.

**Traces to**: FR-010, FR-009, plan.md Phase 1

**CRITICAL**: No user story work can begin until this phase is complete.

- [x] T006 [P] Validate `autonomous-planning-skill` SKILL.md: verify YAML frontmatter has `name` and `description`, 7-step workflow present (Ingest → Context → Decompose → Tool Select → Safety → Write → Log), `assets/plan-scaffold.md` exists, `references/decomposition-patterns.md` exists — in `.claude/skills/engineering/autonomous-planning-skill/`
  - **Criterion**: SKILL.md parses valid YAML frontmatter with `name: autonomous-planning-skill`; all 7 workflow steps documented; both reference files exist
- [x] T007 [P] Validate `linkedin-automation-skill` SKILL.md: verify YAML frontmatter, 9-step workflow present, `assets/post-scaffold.md` exists, `references/industry-sources.md` and `references/content-guidelines.md` exist — in `.claude/skills/engineering/linkedin-automation-skill/`
  - **Criterion**: SKILL.md parses valid YAML frontmatter with `name: linkedin-automation-skill`; post scaffold template has all required sections per `linkedin-draft-contract.md`
- [x] T008 [P] Validate `mcp-action-skill` SKILL.md: verify YAML frontmatter, 5-step workflow present (Verify → Check Approval → Safety Scan → Execute → Log), `references/mcp-tool-registry.md` exists with at least `email-mcp` entry — in `.claude/skills/engineering/mcp-action-skill/`
  - **Criterion**: SKILL.md parses valid YAML frontmatter; mcp-tool-registry.md lists `email-mcp` with `send_email` tool and input schema
- [x] T009 [P] Validate `schedule-management-skill` SKILL.md: verify YAML frontmatter, 6-step workflow present, `assets/schedule-scaffold.md` exists, `references/schedule-registry.md` exists — in `.claude/skills/engineering/schedule-management-skill/`
  - **Criterion**: SKILL.md parses valid YAML frontmatter; schedule scaffold includes PowerShell `Register-ScheduledTask` template with env var placeholders
- [x] T010 [P] Validate Silver Tier contracts: verify `specs/002-silver-tier/contracts/plan-file-contract.md` defines filename format and 12+ required YAML fields; `linkedin-draft-contract.md` defines 8+ required fields and quality gates; `mcp-log-extension-contract.md` defines 3 extended fields and 6 new event types
  - **Criterion**: All 3 contract files exist and contain the specified minimum field counts with validation rules
- [x] T011 [P] Verify Bronze Tier skills still operational: `message-triage-reply` has 9-step workflow + 11 intents, `approval-request-requester` has 7-step workflow + 7 action categories, `dashboard-update` has template + SKILL.md — in `.claude/skills/engineering/`
  - **Criterion**: All 3 Bronze skill SKILL.md files parse valid YAML frontmatter and reference files exist at documented paths

**CHECKPOINT**: Owner confirms all 7 skills validated, 3 contracts verified, Bronze skills intact. Foundation is ready — user story implementation can now begin.

---

## Phase 3: User Story 1 — Autonomous Planning from Triggers (Priority: P1) MVP

**Goal**: Validate the `autonomous-planning-skill` produces correct plans from trigger files in `/Needs_Action/`. Plans must conform to `plan-file-contract.md` and log to `/Logs/`.

**Traces to**: FR-001, FR-002, FR-014, SC-001, SC-006

**Independent Test**: Place a test message in `/Needs_Action/` with intent `invoice_request`. Invoke `autonomous-planning-skill`. Verify `plan-YYYYMMDD-NNN.md` appears in `/Plans/` with all required sections and a log entry in `/Logs/`.

### Implementation for User Story 1

- [x] T012 [US1] Test autonomous-planning-skill with an `invoice_request` message: place `msg-20260214-001.md` (from existing `/Needs_Action/` test files) as input, invoke skill, verify `plan-YYYYMMDD-NNN.md` created in `/Plans/`
  - **Criterion**: Plan file exists in `/Plans/` with valid YAML frontmatter containing `id`, `source_message_id`, `intent: invoice_request`, `complexity: medium`, and `status: active`
- [x] T013 [US1] Test complexity classification — simple redirect: place a social message ("Let's grab coffee") in `/Needs_Action/`, invoke skill, verify it redirects to `message-triage-reply` WITHOUT creating a plan in `/Plans/`
  - **Criterion**: No new plan file created in `/Plans/`; log entry shows `event: plan_skipped` or routing to `message-triage-reply` with complexity `simple`
- [x] T014 [US1] Test malformed file handling: place a file in `/Needs_Action/` with missing YAML `id` field, invoke skill, verify it skips the file and logs a warning
  - **Criterion**: No plan created for malformed file; `/Logs/YYYY-MM-DD.json` contains entry with `severity: warning` referencing the malformed filename
- [x] T015 [US1] Test handbook-missing guard: temporarily rename `Company_Handbook.md`, invoke skill with a trigger file, verify minimal plan with single step "Populate Company_Handbook.md" and critical error log
  - **Criterion**: Plan has exactly 1 step referencing handbook population; log entry has `severity: critical`; restore `Company_Handbook.md` after test
- [x] T016 [US1] Verify plan file conforms to `plan-file-contract.md`: check plan from T012 has all required sections (Objective, Success Evals, Context, Steps, Dependencies, Tool Requirements, Risk Assessment, Timeline) and step format matches contract
  - **Criterion**: Plan file passes all validation rules in `specs/002-silver-tier/contracts/plan-file-contract.md` — 12+ YAML fields present, step format matches `- [ ] **Step N**: [verb] [deliverable]` with all 7 metadata lines
- [x] T017 [US1] Verify log entries conform to `mcp-log-extension-contract.md`: check `/Logs/` for `event: plan_created` entry from T012 with all required fields (`timestamp`, `action_id`, `event`, `requesting_skill`, `outcome`, `details`)
  - **Criterion**: Log entry for plan creation contains all Bronze log fields plus `details` referencing the plan file path and source message ID
- [x] T018 [US1] Test with 3+ diverse messages (different intents and complexities): place `meeting_request` (medium), `support_complaint` (complex), and `social` (simple) messages in `/Needs_Action/`, invoke skill for each, verify correct classification and plan generation
  - **Criterion**: 2 plan files created (meeting + support), 1 redirected to triage (social); each plan has correct `intent` and `complexity` in YAML frontmatter

**CHECKPOINT**: Owner reviews sample plans in `/Plans/`. Verify plans are readable, well-structured, and actionable. Approve before proceeding to LinkedIn content engine.

---

## Phase 4: User Story 2 — LinkedIn Sales Content Engine (Priority: P2)

**Goal**: Validate the `linkedin-automation-skill` produces properly formatted, handbook-compliant post drafts in `/Pending_Approval/`.

**Traces to**: FR-003, FR-004, FR-014, SC-002, SC-006

**Independent Test**: Invoke `linkedin-automation-skill`. Verify a draft appears in `/Pending_Approval/` conforming to `linkedin-draft-contract.md` with 150-300 words, 3-5 hashtags, and handbook-compliant tone.

### Implementation for User Story 2

- [x] T019 [US2] Invoke `linkedin-automation-skill` and verify draft creation: run the skill, verify a `linkedin-YYYYMMDD-NNN.md` file appears in `/Pending_Approval/` with valid YAML frontmatter
  - **Criterion**: Draft file exists in `/Pending_Approval/` with `id`, `trending_topic`, `business_angle`, `sensitivity_flags: [reputational, external]`, and `status: pending_approval`
- [x] T020 [US2] Verify post meets quality criteria: check draft from T019 for word count (150-300), hashtag count (3-5 CamelCase), zero forbidden phrases (per Company_Handbook.md), zero direct sales pitches, zero fabricated statistics, and professional tone
  - **Criterion**: Post body word count is 150-300; hashtag section contains 3-5 CamelCase tags; grep for forbidden phrases returns zero matches
- [x] T021 [US2] Test cadence logic: create 3 mock LinkedIn draft files in `/Pending_Approval/` dated within the current week (Mon/Wed/Fri), invoke skill, verify it reports "Weekly LinkedIn cadence met (3/3 posts)" and does NOT create a 4th
  - **Criterion**: Skill output contains "cadence met" message; no new file created in `/Pending_Approval/`; clean up mock files after test
- [x] T022 [US2] Test Company Identity TODO fallback: verify Company_Handbook.md has `TODO(OWNER)` in Company Identity section, invoke skill, verify post uses generic language ("our team") and includes warning note "Company Identity not yet configured"
  - **Criterion**: Draft post body contains no fabricated company name; warning note present in the draft file
- [x] T023 [US2] Test WebSearch fallback: invoke skill in a scenario where WebSearch is unavailable (or simulate), verify it falls back to `references/industry-sources.md` themes and logs the fallback
  - **Criterion**: Post topic is sourced from `industry-sources.md`; log entry mentions WebSearch fallback
- [x] T024 [US2] Verify draft file conforms to `linkedin-draft-contract.md`: check draft from T019 has all 6 body sections (Original Research, Draft Post, Hashtags, Posting Schedule, Quality Compliance, Action Required) and 8+ required YAML fields
  - **Criterion**: Draft file passes all validation rules in `specs/002-silver-tier/contracts/linkedin-draft-contract.md`
- [x] T025 [US2] Verify log entries for post drafting: check `/Logs/` for `event: post_drafted` entry with all required fields
  - **Criterion**: Log entry with `event: post_drafted`, `requesting_skill: linkedin-automation-skill`, `outcome: success`, and `details` referencing the draft file path

**CHECKPOINT**: Owner reviews sample LinkedIn posts in `/Pending_Approval/`. Verify posts are professional, on-brand, and would be publishable with minor edits. Approve before proceeding to MCP integration.

---

## Phase 5: User Story 3 — MCP Action Execution Layer (Priority: P3)

**Goal**: Configure `email-mcp` and validate the `mcp-action-skill` execution pipeline with HITL enforcement, secret safety, and full audit logging.

**Traces to**: FR-005, FR-006, FR-007, FR-012, SC-003, SC-004, SC-006

**Independent Test**: Verify `email-mcp` tool discovery. Place a mock approval file in `/Approved/`. Invoke `mcp-action-skill`. Verify action executes, file moves to `/Done/`, and log entry contains `task_id`, `mcp_tool`, `execution_ms`.

### Implementation for User Story 3

- [x] T026 [US3] Verify `email-mcp` responds to tool discovery: invoke the MCP server and list available tools, confirm `send_email` (or equivalent) is available
  - **Criterion**: MCP tool discovery returns a list containing at least one email-related tool with input schema
- [x] T027 [US3] Test with mock approval file: create `approval-20260214-001.md` in `/Approved/` referencing `email-mcp:send_email` for a test recipient, invoke `mcp-action-skill`, verify the action processes correctly
  - **Criterion**: Skill reads the approval file, identifies the MCP tool, and attempts execution (success or controlled test-mode response)
- [x] T028 [US3] Test missing approval enforcement: invoke `mcp-action-skill` for a sensitive action (send email) with NO approval file in `/Approved/`, verify it halts and creates an approval request in `/Pending_Approval/`
  - **Criterion**: Execution halts; new approval request file appears in `/Pending_Approval/` via `approval-request-requester`; log entry records the halt
- [x] T029 [US3] Test missing MCP server: temporarily remove `email-mcp` from `.claude/mcp.json`, invoke skill, verify critical error logged and notification written to `/Needs_Action/`
  - **Criterion**: Log entry with `severity: critical` referencing missing MCP server; notification file in `/Needs_Action/` with "SYSTEM:" prefix; restore mcp.json after test
- [x] T030 [US3] Test MCP failure (API error) handling: simulate or trigger an MCP tool failure, verify no retry occurs, error logged with severity `high`, and notification written to `/Needs_Action/`
  - **Criterion**: Zero retry attempts in log; error entry with `outcome: failure`; notification file created; approval file remains in `/Approved/` for owner decision
- [x] T031 [US3] Test secret safety check: craft an approval file with a payload containing a mock credential string (e.g., `api_key=sk-test123`), invoke skill, verify it refuses execution and logs critical error
  - **Criterion**: Execution refused; log entry with `severity: critical` mentioning secret detection; no MCP call made
- [x] T032 [US3] Verify approval file lifecycle: after successful MCP action (T027), verify the approval file moved from `/Approved/` to `/Done/`
  - **Criterion**: Original file absent from `/Approved/`; same file present in `/Done/` (filename match)
- [x] T033 [US3] Verify extended log entries: check log from T027 for `mcp-log-extension-contract.md` compliance — `event: mcp_action_executed` with `task_id`, `mcp_tool` (server:tool format), and `execution_ms` (integer)
  - **Criterion**: Log entry contains all 3 extended fields with correct types per contract

**CHECKPOINT**: Owner reviews MCP config, test results, and log entries. Owner performs first live email send via the approve flow (or confirms test-mode is acceptable for Silver Tier). Approve before proceeding to scheduling.

---

## Phase 6: User Story 4 — Scheduled Autonomous Cadence (Priority: P4)

**Goal**: Generate platform-appropriate schedule configurations and deploy recurring tasks for autonomous operation.

**Traces to**: FR-008, SC-005

**Independent Test**: Invoke `schedule-management-skill`. Verify schedule config in `/Pending_Approval/` with PowerShell commands for all recurring tasks. After approval, verify tasks installed via `Get-ScheduledTask`.

### Implementation for User Story 4

- [x] T034 [US4] Invoke `schedule-management-skill` for Windows platform: generate a full schedule configuration with recurring tasks for Gmail watcher (15 min), dashboard refresh (30 min), LinkedIn posting (Mon/Wed/Fri 9 AM), and CEO Briefing (Sunday 23:59)
  - **Criterion**: Schedule config file `schedule-YYYYMMDD-NNN.md` appears in `/Pending_Approval/` with 4+ recurring task definitions
- [x] T035 [US4] Verify PowerShell commands use environment variables: inspect schedule config from T034, confirm all paths reference `$env:VAULT_PATH`, `$env:PYTHON_PATH`, `$env:LOG_PATH` with zero hardcoded absolute paths
  - **Criterion**: Grep for hardcoded `C:\Users` in schedule file returns zero matches; all path references use `$env:` prefix
- [x] T036 [US4] Verify overlap analysis: check that no two heavy tasks (LinkedIn drafting, CEO Briefing, Gmail watcher) are scheduled within 5 minutes of each other
  - **Criterion**: Schedule config includes overlap analysis section showing no conflicts, or conflicts staggered by ≥5 minutes
- [x] T037 [US4] Verify SLA compliance check: confirm Gmail watcher frequency (15 min) satisfies the 4-hour Gmail response SLA from Company_Handbook.md
  - **Criterion**: Schedule config includes SLA compliance section confirming 15-min detection delay << 4-hour SLA
- [x] T038 [US4] Approve schedule and deploy to Windows Task Scheduler: move approved schedule config to `/Approved/`, run PowerShell `Register-ScheduledTask` commands to install tasks with `-RestartCount 0`
  - **Criterion**: PowerShell commands execute without error; `-RestartCount 0` present in each task registration
- [x] T039 [US4] Verify tasks installed on system: run `Get-ScheduledTask -TaskName "DigitalFTE-*"` and confirm all scheduled tasks appear with correct triggers and actions
  - **Criterion**: `Get-ScheduledTask` returns 4+ tasks with names starting `DigitalFTE-`; each has correct trigger interval
- [x] T040 [US4] Run 24-hour validation: monitor `/Logs/` for autonomous log entries over 24 hours, verify watcher and dashboard tasks fire on schedule
  - **Criterion**: `/Logs/` contains entries from at least 2 different scheduled tasks within a 24-hour window without manual intervention

**CHECKPOINT**: Owner approves schedule configuration before deployment. Owner monitors first 24 hours of autonomous operation. Approve before proceeding to CEO Briefing.

---

## Phase 7: CEO Briefing & Cross-Cutting Concerns (SC-007)

**Purpose**: Extend `dashboard-update` skill to generate the Monday Morning CEO Briefing. Verify audit logging completeness across all skills.

**Traces to**: FR-013, FR-009, SC-006, SC-007

- [x] T041 [P] Add `--weekly-briefing` mode to `dashboard-update` SKILL.md in `.claude/skills/engineering/dashboard-update/SKILL.md` with workflow: aggregate prior week's `/Logs/` files, compute summary metrics, append "Weekly Summary" section to `Dashboard.md`
  - **Criterion**: SKILL.md contains a documented `--weekly-briefing` mode with steps for aggregation, metric computation, and Dashboard.md update
- [x] T042 Implement weekly summary metrics in `dashboard-update` skill: messages received/replied/pending counts, approvals and rejections, LinkedIn posts drafted/published, errors logged, average response time — computed from `/Logs/` JSON entries
  - **Criterion**: When invoked with `--weekly-briefing`, the skill reads all `/Logs/YYYY-MM-DD.json` files from the prior 7 days and produces correct counts
- [x] T043 Generate "Weekly Summary" section in `Dashboard.md`: invoke the skill with test log data from a full week, verify the summary section appears with all 6 metric categories
  - **Criterion**: `Dashboard.md` contains a "Weekly Summary" section with: messages (received/replied/pending), approvals, rejections, LinkedIn posts, errors, and average response time
- [x] T044 Test CEO Briefing with accumulated log data: create 7 daily log files in `/Logs/` with diverse events (plan_created, post_drafted, mcp_action_executed, error), invoke `--weekly-briefing`, verify accurate aggregation
  - **Criterion**: Summary counts match manual count of events across all 7 test log files
- [x] T045 Verify `briefing_generated` log event: after T043, check `/Logs/` for `event: briefing_generated` entry with `requesting_skill: dashboard-update` and `outcome: success`
  - **Criterion**: Log entry exists with correct event type and all required Bronze log fields
- [x] T046 [P] Verify audit log completeness (FR-009): review log entries from Phases 3-6, confirm every skill invocation produced a log entry — zero orphaned actions
  - **Criterion**: Count of skill invocations across all tests equals count of log entries in `/Logs/`; no action without a corresponding log

**CHECKPOINT**: Owner reviews first CEO Briefing output in `Dashboard.md`. Verify it is readable, accurate, and actionable for Monday morning review. Approve before proceeding to end-to-end testing.

---

## Phase 8: End-to-End Integration & Security Audit

**Purpose**: Validate the complete Silver Tier pipeline works as a system. Verify credential safety and constitutional compliance. Declare Silver Tier complete.

**Traces to**: SC-001 through SC-007, FR-011, FR-012, plan.md Phases 7-8

### End-to-End Integration

- [x] T047 Send real email → watcher picks up → plan generated: send a test email to the monitored Gmail, run Gmail watcher, verify plan appears in `/Plans/` with correct `source_message_id` and `channel: gmail`
  - **Criterion**: Plan file in `/Plans/` traces back to the test email's message ID; log entry for `plan_created` exists
- [x] T048 Owner invokes skill per plan step → draft in `/Pending_Approval/` → approve → MCP action → `/Done/`: execute one full plan step from T047's plan through the complete pipeline
  - **Criterion**: Draft file moves through `/Pending_Approval/` → `/Approved/` → MCP execution → `/Done/`; all 3 transitions logged
- [x] T049 Verify LinkedIn draft appears on schedule: confirm that the scheduled LinkedIn task (from Phase 6) generates a draft in `/Pending_Approval/` on the correct day without manual invocation
  - **Criterion**: LinkedIn draft file exists in `/Pending_Approval/` with `created` timestamp matching a scheduled run (not manual)
- [x] T050 Verify dashboard refreshes automatically: confirm scheduled dashboard refresh updates `Dashboard.md` last-updated timestamp without manual invocation
  - **Criterion**: `Dashboard.md` last-updated timestamp is within 30 minutes of current time (matching refresh schedule)
- [x] T051 Cross-reference `/Logs/` against `/Approved/` for SC-004 compliance: scan all `mcp_action_executed` log entries, verify each has a corresponding approval file in `/Done/` (moved from `/Approved/`)
  - **Criterion**: 100% of sensitive action log entries have matching approval files; 0% unapproved sensitive actions

### Security Audit

- [x] T052 [P] Scan entire vault for plaintext credentials: search all `.md` and `.json` files for patterns matching API keys, tokens, passwords (regex: `(api[_-]?key|token|password|secret)\s*[:=]`)
  - **Criterion**: Zero matches for credential patterns in any vault file (excluding `.env` which is gitignored)
- [x] T053 [P] Verify `.env` is gitignored and contains no tracked copies: run `git check-ignore .env`, verify `.env` appears in `.gitignore`
  - **Criterion**: `git check-ignore .env` exits 0; `git ls-files .env` returns empty
- [x] T054 [P] Verify MCP action payloads logged without credentials: review all `mcp_action_executed` log entries for redacted or absent credential fields
  - **Criterion**: Zero log entries contain strings matching credential patterns (api_key, token, password values)
- [x] T055 Re-run Constitution Check post-implementation: verify all 9 items from plan.md Constitution Check now pass (including `/Plans/` folder amendment from T002)
  - **Criterion**: All 9 constitution items marked PASS; zero NEEDS AMENDMENT remaining
- [x] T056 Update `MEMORY.md` with Silver Tier completion status
  - **Criterion**: MEMORY.md reflects Silver Tier as DONE with task count, key decisions, and deferred items
- [x] T057 Create final PHR summarizing Silver Tier implementation in `history/prompts/002-silver-tier/`
  - **Criterion**: PHR file exists with correct stage (`green`), links to spec/plan/tasks, and outcome summary

**CHECKPOINT**: Owner signs off on security audit and end-to-end test results. All 7 success criteria (SC-001 through SC-007) verified. Silver Tier declared complete.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — can start immediately
- **Phase 2 (Foundational)**: Depends on Phase 1 — BLOCKS all user stories
- **Phase 3 (US1)**: Depends on Phase 2 — MVP, must complete first
- **Phase 4 (US2)**: Depends on Phase 2 — can run parallel with US1 (different skill, different folders)
- **Phase 5 (US3)**: Depends on Phase 2 + MCP config from Phase 1 (T005) — benefits from US1 plans as test data
- **Phase 6 (US4)**: Depends on Phases 3-5 — schedule needs all skills operational
- **Phase 7 (Briefing)**: Depends on Phases 3-6 — needs accumulated log data
- **Phase 8 (E2E + Security)**: Depends on all prior phases — validates the complete system

### User Story Dependencies

- **US1 (Autonomous Planning, P1)**: After Phase 2. No dependency on other stories. **Start here for MVP.**
- **US2 (LinkedIn Engine, P2)**: After Phase 2. Independent of US1 — can run in parallel.
- **US3 (MCP Actions, P3)**: After Phase 2. Benefits from US1 plan output as realistic test data.
- **US4 (Scheduling, P4)**: After US1-US3 are validated — schedule references all 3 skill types.

### Within Each User Story

- Validation tasks before integration tasks
- Contract conformance checks after initial feature tests
- Log verification as the final task in each story
- Story complete before moving to next priority (or parallel if staffed)

### Parallel Opportunities

**Phase 1**: T001, T002, T003, T004 all [P] — different files, no dependencies
**Phase 2**: T006, T007, T008, T009, T010, T011 all [P] — different skills, read-only validation
**Phase 3-4**: US1 and US2 can run in parallel (different skills, different output folders)
**Phase 7**: T041 and T046 are [P] — different files
**Phase 8**: T052, T053, T054 are [P] — independent security scans

---

## Success Criteria Traceability

| SC | Description | Verified By |
|---|---|---|
| SC-001 | 100% non-simple triggers → Plan.md within 60s | T012, T018, T047 |
| SC-002 | 3 LinkedIn posts/week, ≥8/10 quality | T019, T020, T024, T049 |
| SC-003 | ≥1 MCP server configured + end-to-end test | T026, T027, T048 |
| SC-004 | 0% unapproved sensitive actions | T028, T031, T051 |
| SC-005 | 7 days autonomous operation | T040, T049, T050 |
| SC-006 | 100% actions logged, zero orphans | T017, T025, T033, T045, T046 |
| SC-007 | Monday Morning CEO Briefing by Sunday 23:59 | T041-T045 |

---

## FR Traceability

| FR | Description | Verified By |
|---|---|---|
| FR-001 | Autonomous plan generation | T012, T016, T018 |
| FR-002 | Complexity classification | T013, T018 |
| FR-003 | 3 LinkedIn drafts/week | T019, T021 |
| FR-004 | Post quality compliance | T020, T024 |
| FR-005 | MCP server configuration | T005, T026 |
| FR-006 | MCP action verification | T027, T029, T031 |
| FR-007 | HITL safety gate enforcement | T028, T051 |
| FR-008 | Schedule generation | T034, T035, T036 |
| FR-009 | Audit logging for all actions | T017, T025, T033, T045, T046 |
| FR-010 | Skills-based implementation | T006-T009 |
| FR-011 | Local vault storage | T052 |
| FR-012 | Zero plaintext credentials | T003, T031, T052, T053, T054 |
| FR-013 | Monday Morning CEO Briefing | T041-T045 |
| FR-014 | Handbook-missing guard | T015, T022 |

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T005)
2. Complete Phase 2: Foundational (T006-T011)
3. Complete Phase 3: US1 — Autonomous Planning (T012-T018)
4. **STOP and VALIDATE**: Plans are generated correctly from triggers
5. This alone transforms the Digital FTE from passive to active reasoning

### Incremental Delivery

1. Setup + Foundational → Infrastructure ready
2. Add US1 (Planning) → Test independently → **MVP!**
3. Add US2 (LinkedIn) → Test independently → Content engine operational
4. Add US3 (MCP Actions) → Test independently → External actions enabled
5. Add US4 (Scheduling) → Test independently → Autonomous heartbeat
6. Add Briefing → CEO visibility into operations
7. E2E + Security → Silver Tier complete

### Parallel Execution (if staffed)

After Phase 2:
- **Track A**: US1 (Autonomous Planning) — T012-T018
- **Track B**: US2 (LinkedIn Engine) — T019-T025
- **Merge**: After both complete, proceed to US3 → US4 → Briefing → E2E

---

## Notes

- [P] tasks = different files, no dependencies on incomplete tasks
- [Story] label maps task to specific user story for traceability
- Each user story is independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate independently
- All skills already exist — Silver Tier validates and wires them, not creates them
- Manual execution model (ADR-6): plans are documentation, owner invokes skills per step
- MCP gateway pattern (ADR-7): all external actions route through `mcp-action-skill`
- Total estimated effort: ~57 tasks across 8 phases with 8 human checkpoints
