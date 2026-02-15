# Implementation Plan: Silver Tier — Functional Assistant

**Branch**: `002_Silver_Tier` | **Date**: 2026-02-14 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-silver-tier/spec.md`

## Summary

Evolve the Digital FTE from Bronze (perception-only) to Silver (action-oriented) by wiring four existing Agent Skills — autonomous planning, LinkedIn content generation, MCP action execution, and scheduled automation — into a cohesive system. The owner manually executes plan steps (HITL), MCP servers enable external actions, and Windows Task Scheduler provides the autonomous heartbeat. All actions are logged to `/Logs/` and route through `/Pending_Approval/`.

## Technical Context

**Language/Version**: Python 3.11+ (watchers, scheduling scripts); Markdown + YAML (vault files, skills); PowerShell 5.1+ (Task Scheduler commands)
**Primary Dependencies**: `google-api-python-client`, `google-auth-oauthlib`, `python-dotenv`, `pyyaml` (from Bronze); MCP SDK (`@anthropic/email-mcp` via npx)
**Storage**: Local filesystem (Obsidian vault) — Markdown + YAML frontmatter for all artifacts, JSON for logs
**Testing**: Manual verification against acceptance scenarios; skill invocation tests; end-to-end pipeline tests
**Target Platform**: Windows 10/11 (Task Scheduler primary); cross-platform compatible for cron
**Project Type**: Single project — Claude Code Agent Skills + Python scripts + Obsidian vault
**Performance Goals**: Plan generation within 60 seconds (SC-001); 3 LinkedIn posts per week (SC-002)
**Constraints**: Local-first, zero plaintext credentials, HITL for all external actions, manual plan execution (no orchestrator), checkpoint pattern
**Scale/Scope**: Single user (CEO), single Gmail account, 1 LinkedIn profile, ~50 emails/day, 3 posts/week

## Constitution Check

*GATE: Must pass before implementation. Re-checked post-design.*

| Principle | Status | Verification |
|---|---|---|
| I. Local-First & Privacy-Centric | PASS | All plans, drafts, schedules, and logs in local vault. No external DB. MCP actions only on explicit approval. |
| II. Context7 Optimization | PASS | MCP SDK patterns researched via Context7 (`/modelcontextprotocol/python-sdk`). See `research.md`. |
| III. HITL (NON-NEGOTIABLE) | PASS | All external actions route through `/Pending_Approval/`. Plans are manual execution. Zero bypass paths. |
| IV. Proactive Business Partnering | PASS | Autonomous planning identifies bottlenecks. LinkedIn skill generates sales content. CEO Briefing surfaces weekly insights. |
| V. Accountability & Audit Trail | PASS | 100% JSON logging in `/Logs/`. MCP log extension adds `task_id`, `mcp_tool`, `execution_ms`. Immutable `/Done/` and `/Rejected/`. |
| Skills-Based Implementation | PASS | All 4 new capabilities are Agent Skills in `.claude/skills/engineering/`. Zero inline ad-hoc logic. |
| Communication Style | PASS | LinkedIn posts comply with Company_Handbook.md. All drafts follow channel protocols. |
| Security | PASS | Zero plaintext credentials. MCP server env vars reference `.env`. Secret safety check in mcp-action-skill. |
| Folder Structure | **NEEDS AMENDMENT** | `/Plans/` is a new 8th folder. Constitution v1.1.0 lists 7 folders. Requires v1.2.0 amendment (ADR-5). |

**Gate result**: 8 PASS, 1 NEEDS AMENDMENT (non-blocking — amendment is Phase 1 deliverable).

## Project Structure

### Documentation (this feature)

```text
specs/002-silver-tier/
├── plan.md                           # This file
├── spec.md                           # Feature specification
├── research.md                       # Phase 0: research findings
├── data-model.md                     # Phase 1: entity definitions
├── quickstart.md                     # Phase 1: setup guide
├── contracts/
│   ├── plan-file-contract.md         # Plan.md file format
│   ├── linkedin-draft-contract.md    # LinkedIn draft file format
│   └── mcp-log-extension-contract.md # Extended log entry fields
├── checklists/
│   └── requirements.md               # Spec quality checklist
└── tasks.md                          # Phase 2 output (/sp.tasks)
```

### Source Code (repository root)

```text
.claude/skills/engineering/
├── autonomous-planning-skill/        # Silver: reasoning engine
│   ├── SKILL.md
│   ├── references/
│   │   └── decomposition-patterns.md
│   └── assets/
│       └── plan-scaffold.md
├── linkedin-automation-skill/        # Silver: content engine
│   ├── SKILL.md
│   ├── references/
│   │   ├── industry-sources.md
│   │   └── content-guidelines.md
│   └── assets/
│       └── post-scaffold.md
├── mcp-action-skill/                 # Silver: action layer
│   ├── SKILL.md
│   └── references/
│       └── mcp-tool-registry.md
├── schedule-management-skill/        # Silver: scheduling
│   ├── SKILL.md
│   ├── references/
│   │   └── schedule-registry.md
│   └── assets/
│       └── schedule-scaffold.md
├── message-triage-reply/             # Bronze (existing)
├── approval-request-requester/       # Bronze (existing)
└── dashboard-update/                 # Bronze (existing, extended for CEO Briefing)

Plans/                                # NEW: reasoning artifacts
.claude/mcp.json                      # MCP server configuration
.env                                  # Environment variables (gitignored)
```

**Structure Decision**: Skills-based architecture with Claude Code Agent Skills for all AI logic. No new Python scripts beyond Bronze Tier watchers. MCP servers provide external action capability. Task Scheduler provides the heartbeat.

## Architecture Decisions

### ADR-5: /Plans/ Folder — Constitutional Amendment

**Decision**: Add `/Plans/` as the 8th canonical vault folder. Amend Constitution v1.1.0 → v1.2.0 (MINOR bump — new folder, no principle changes).

**Rationale**: Plans are distinct from approval-gated actions (`/Pending_Approval/`). They are reasoning artifacts that the owner reads to understand what the AI recommends. Storing them in their own folder enables clear separation of concerns and easy scanning.

**Tradeoffs**: Adds one more folder to maintain. Acceptable — the alternative (overloading `/Needs_Action/` or `/Pending_Approval/`) creates confusion between "things needing action" and "reasoning about what actions to take."

### ADR-6: Manual Plan Execution Model

**Decision**: Plans are documentation artifacts. The owner reads `/Plans/` and manually invokes skills per step. No automated orchestrator in Silver Tier.

**Rationale**: From `/sp.clarify` session (2026-02-14): Silver Tier non-goal explicitly excludes automated orchestration. Manual execution maximizes HITL safety. Trust is earned incrementally — Gold Tier adds orchestration after Silver proves reliable.

**Tradeoffs**: Owner must manually trigger each step, which is slower. Acceptable for Silver Tier — the AI's value is in reasoning and decomposition, not autonomous execution.

### ADR-7: MCP Gateway Pattern

**Decision**: `mcp-action-skill` is the single execution gateway for ALL external MCP actions. No skill may call an MCP tool directly — all calls route through this gateway.

**Rationale**: Centralizes security checks (secret detection, approval verification, tool availability), audit logging, and error handling. Prevents any skill from bypassing HITL or logging requirements.

**Tradeoffs**: Slight indirection for simple actions. Acceptable — consistency and safety are paramount in v1.

### ADR-8: Windows Task Scheduler Primary

**Decision**: Use Windows Task Scheduler via PowerShell `Register-ScheduledTask` for all recurring schedules. Generate cron equivalents for cross-platform documentation.

**Rationale**: Owner's machine is Windows (MSYS_NT-10.0-19045). Task Scheduler is native, reliable, and requires no additional dependencies. `-RestartCount 0` enforces the no-retry policy from Company_Handbook.md.

**Tradeoffs**: Not portable to Linux/Mac without cron fallback. `schedule-management-skill` generates both formats, so migration is trivial.

## Requirement → Component Mapping

| FR | Component | Phase |
|---|---|---|
| FR-001 | `autonomous-planning-skill` | 2 |
| FR-002 | `autonomous-planning-skill` (complexity classifier) | 2 |
| FR-003 | `linkedin-automation-skill` | 3 |
| FR-004 | `linkedin-automation-skill` + `Company_Handbook.md` | 3 |
| FR-005 | `mcp-action-skill` + `email-mcp` in `mcp.json` | 4 |
| FR-006 | `mcp-action-skill` (verification workflow) | 4 |
| FR-007 | `approval-request-requester` + `mcp-action-skill` | 4 |
| FR-008 | `schedule-management-skill` | 5 |
| FR-009 | All skills (log per `mcp-log-extension-contract.md`) | 2-6 |
| FR-010 | All skills (SKILL.md with YAML frontmatter) | 2 |
| FR-011 | Vault-only storage (architectural constraint) | 1 |
| FR-012 | `.env` + `.gitignore` + secret safety check | 1, 4 |
| FR-013 | `dashboard-update` skill (weekly briefing extension) | 6 |
| FR-014 | All skills (handbook guard check) | 2-6 |

## Implementation Phases

### Phase 1: Foundation & Constitutional Amendment

**Goal**: Prepare the vault infrastructure for Silver Tier capabilities.

- Create `/Plans/` folder with `.gitkeep`
- Amend Constitution v1.1.0 → v1.2.0: add `/Plans/` to §Constraints §Folder Structure
- Add `VAULT_PATH`, `PYTHON_PATH`, `LOG_PATH` to `.env`
- Update `.gitignore` for any new Silver Tier artifacts
- Configure `email-mcp` in `.claude/mcp.json`
- Verify all 7 skills exist with valid SKILL.md frontmatter
- Validate Silver Tier contracts (plan-file, linkedin-draft, mcp-log-extension)

**Deliverables**: Constitution v1.2.0, `/Plans/` folder, `.env` updated, `mcp.json` configured

**Checkpoint**: Owner reviews amended constitution and MCP config before proceeding.

---

### Phase 2: Reasoning Layer — Autonomous Planning (US1)

**Goal**: Validate and wire the `autonomous-planning-skill` to produce plans from triggers.

- Test skill with a known `invoice_request` message → verify `plan-YYYYMMDD-NNN.md` in `/Plans/`
- Test complexity classification: simple message → verify redirect to `message-triage-reply`
- Test malformed file handling → verify skip + warning log
- Test handbook-missing guard → verify minimal plan + critical error log
- Verify plan file conforms to `plan-file-contract.md`
- Verify log entries conform to `mcp-log-extension-contract.md` (event: `plan_created`)
- Test with 3+ diverse messages (different intents, complexities)

**Deliverables**: Validated autonomous planning, test results for all US1 acceptance scenarios

**Checkpoint**: Owner reviews sample plans before proceeding.

---

### Phase 3: Content Engine — LinkedIn Automation (US2)

**Goal**: Validate and wire the `linkedin-automation-skill` to produce post drafts.

- Invoke skill → verify draft in `/Pending_Approval/` with correct format
- Verify post meets quality criteria (150-300 words, 3-5 hashtags, no forbidden phrases)
- Test cadence logic: invoke after 3 posts exist → verify "cadence met" response
- Test Company Identity TODO fallback → verify generic language + warning note
- Test WebSearch fallback → verify industry-sources.md themes used
- Verify draft file conforms to `linkedin-draft-contract.md`
- Verify log entries (event: `post_drafted`)

**Deliverables**: Validated LinkedIn drafting, test results for all US2 acceptance scenarios

**Checkpoint**: Owner reviews sample posts before proceeding.

---

### Phase 4: Action Layer — MCP Integration (US3)

**Goal**: Configure `email-mcp` and validate the `mcp-action-skill` execution pipeline.

- Verify `email-mcp` responds to tool discovery (list available tools)
- Test with mock approval file in `/Approved/` → verify MCP action executes
- Test missing approval → verify halt + approval request creation
- Test missing MCP server → verify critical error + notification
- Test MCP failure (API error) → verify no retry + error log + notification
- Test secret safety check → verify payload contains zero credentials
- Verify approval file moves to `/Done/` on success
- Verify log entries include `task_id`, `mcp_tool`, `execution_ms`

**Deliverables**: Working email-mcp integration, test results for all US3 acceptance scenarios

**Checkpoint**: Owner reviews MCP config and test results. Owner performs first live email send via approve flow.

---

### Phase 5: Scheduling Layer — Autonomous Cadence (US4)

**Goal**: Generate and deploy scheduled tasks for autonomous operation.

- Invoke `schedule-management-skill` → verify schedule config in `/Pending_Approval/`
- Verify PowerShell commands use environment variables (no hardcoded paths)
- Verify overlap analysis detects and resolves conflicts
- Verify SLA compliance check passes
- Approve schedule → deploy to Windows Task Scheduler
- Verify tasks installed via `Get-ScheduledTask -TaskName "DigitalFTE-*"`
- Run for 24 hours → verify log entries appear autonomously

**Deliverables**: Deployed schedule, test results for all US4 acceptance scenarios

**Checkpoint**: Owner approves schedule config before deployment. Owner monitors first 24 hours.

---

### Phase 6: CEO Briefing — Weekly Summary (SC-007)

**Goal**: Extend `dashboard-update` skill to generate the Monday Morning CEO Briefing.

- Add `--weekly-briefing` mode to `dashboard-update` SKILL.md
- Aggregate prior week's `/Logs/` files into summary metrics
- Generate "Weekly Summary" section in `Dashboard.md` with:
  - Messages received/replied/pending counts
  - Approvals and rejections
  - LinkedIn posts drafted/published
  - Errors logged
  - Average response time
- Schedule briefing generation for Sunday 23:59 (via Phase 5 schedule)
- Test with a week of accumulated log data
- Verify log entry (event: `briefing_generated`)

**Deliverables**: Working CEO Briefing, `Dashboard.md` with weekly summary section

**Checkpoint**: Owner reviews first briefing output.

---

### Phase 7: End-to-End Integration Test

**Goal**: Validate the complete Silver Tier pipeline works as a system.

- Send real email → watcher picks up → plan generated in `/Plans/` → owner reads
- Owner invokes skill per plan step → draft in `/Pending_Approval/`
- Owner approves → MCP action executes → email sent → file in `/Done/`
- Verify LinkedIn draft appears on schedule (Mon/Wed/Fri)
- Verify dashboard refreshes automatically
- Verify all actions produce log entries
- Cross-reference `/Logs/` against `/Approved/` to verify SC-004 (0% unapproved sensitive actions)
- Test for 7 consecutive days of autonomous operation (SC-005)

**Deliverables**: End-to-end test results, SC-001 through SC-007 verified

**Checkpoint**: Owner confirms all success criteria met.

---

### Phase 8: Security Audit & Final Validation

**Goal**: Verify credential safety and constitutional compliance.

- Scan entire vault for plaintext credentials (SC-002 from Constitution)
- Verify `.env` is gitignored
- Verify no secrets in `/Logs/`, `/Plans/`, `/Pending_Approval/`, or any `.md` file
- Verify MCP action payloads logged without credentials (redaction check)
- Re-run Constitution Check (all 9 items) post-implementation
- Update MEMORY.md with Silver Tier completion status
- Create final PHR summarizing implementation

**Deliverables**: Security audit report, Constitution re-check results, updated memory

**Checkpoint**: Owner signs off on security audit. Silver Tier declared complete.

## Complexity Tracking

| Item | Why Needed | Simpler Alternative Rejected Because |
|---|---|---|
| `/Plans/` folder (constitutional amendment) | Plans are architecturally distinct from approvals | Overloading `/Pending_Approval/` confuses reasoning vs. action-gating |
| MCP gateway pattern (ADR-7) | Centralizes security/audit for all external actions | Per-skill MCP calls would bypass HITL or logging |

## Risk Analysis

| Risk | Impact | Mitigation |
|---|---|---|
| `email-mcp` server unavailable or incompatible | Blocks US3 | Phase 4 checkpoint verifies tool discovery before integration work |
| Gmail OAuth2 scope expansion rejected | Blocks email sending | Document scope change in quickstart.md; owner authorizes in Google Cloud Console |
| Task Scheduler permissions insufficient | Blocks US4 | Run PowerShell as administrator; document in quickstart.md |
| LinkedIn post quality inconsistent | Degrades SC-002 | Quality criteria checklist (10 items) in linkedin-automation-skill; owner reviews every post |
| 7-day autonomous test reveals missed edge cases | Delays SC-005 | Phases 2-6 each have checkpoint reviews; issues caught incrementally |
| Constitution amendment creates governance overhead | Low | MINOR bump (v1.2.0) — only adds one folder; no principle changes |
