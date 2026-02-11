# Implementation Plan: Bronze Tier Foundation

**Branch**: `001_Bronze_Tier` | **Date**: 2026-02-10 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-bronze-tier/spec.md`

## Summary

Build the foundational "Nerve Center" for the Digital FTE: a functional
CEO dashboard, a Gmail watcher script that converts emails into vault
files, and the end-to-end message pipeline connecting intake to human
approval. All components follow local-first architecture with Agent
Skills, JSON logging, and HITL safety gates.

## Technical Context

**Language/Version**: Python 3.11+ (Gmail watcher); Markdown (vault files, skills)
**Primary Dependencies**: `google-api-python-client`, `google-auth-oauthlib`, `python-dotenv`, `pyyaml`
**Storage**: Local filesystem (Obsidian vault) — Markdown + YAML frontmatter for messages, JSON for logs
**Testing**: Manual verification against acceptance scenarios; Python `unittest` for watcher
**Target Platform**: Windows 10/11 (primary development), cross-platform compatible
**Project Type**: Single project — Python scripts + Claude Code skills + Obsidian vault
**Performance Goals**: Watcher processes 50 emails per run in under 60 seconds
**Constraints**: Local-first, zero plaintext credentials, HITL for all external actions, no persistent daemon
**Scale/Scope**: Single user (CEO), single Gmail account, ~50 emails/day

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle                         | Status | Verification                                                                                                                   |
| --------------------------------- | ------ | ------------------------------------------------------------------------------------------------------------------------------ |
| I. Local-First & Privacy-Centric  | PASS   | All data in Obsidian vault. No external DB. Credentials in `.env` + `.gitignore`.                                              |
| II. Context7 Optimization         | PASS   | Gmail API patterns researched via Context7 `resolve-library-id` + `query-docs`.                                                |
| III. HITL (NON-NEGOTIABLE)        | PASS   | All replies route through `/Pending_Approval/`. No auto-send in Bronze Tier.                                                   |
| IV. Proactive Business Partnering | PASS   | Dashboard surfaces pending items and system health. Triage skill classifies intent.                                            |
| V. Accountability & Audit Trail   | PASS   | 100% JSON logging in `/Logs/`. Immutable `/Done/` and `/Rejected/` folders.                                                    |
| Skills-Based Implementation       | PASS   | All AI logic in `.claude/skills/engineering/`. Watcher is a Python script (not AI logic).                                      |
| Communication Style               | PASS   | All replies governed by `Company_Handbook.md` SMART rules.                                                                     |
| Security                          | PASS   | Zero plaintext credentials. OAuth2 tokens in `.gitignore`d files.                                                              |
| Folder Structure                  | PASS   | 7 folders per Constitution: `/Inbox/`, `/Needs_Action/`, `/Pending_Approval/`, `/Approved/`, `/Rejected/`, `/Done/`, `/Logs/`. |

**Gate result**: ALL PASS. Proceeding to implementation.

## Project Structure

### Documentation (this feature)

```text
specs/001-bronze-tier/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0: research findings
├── data-model.md        # Phase 1: entity definitions
├── quickstart.md        # Phase 1: setup guide
├── contracts/
│   ├── watcher-file-contract.md
│   └── log-entry-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md             # Phase 2 output (/sp.tasks)
```

### Source Code (repository root)

```text
watchers/
└── gmail/
    ├── gmail_watcher.py       # Gmail watcher script
    ├── requirements.txt       # Python dependencies
    ├── .processed_ids.json    # Deduplication state (gitignored)
    ├── credentials.json       # OAuth2 client config (gitignored)
    └── token.json             # OAuth2 tokens (gitignored)

.claude/skills/engineering/
├── message-triage-reply/      # Existing skill
│   ├── SKILL.md
│   ├── references/
│   └── assets/
├── approval-request-requester/ # Existing skill
│   ├── SKILL.md
│   ├── references/
│   └── assets/
└── dashboard-update/          # New skill (Bronze Tier)
    ├── SKILL.md
    └── assets/
        └── dashboard-template.md

Company_Handbook.md            # Rules of Engagement (exists)
Dashboard.md                   # CEO dashboard (to be populated)
.env                           # Environment variables (gitignored)
.gitignore                     # Must include credentials, tokens, .env
```

**Structure Decision**: Single project with Python scripts for watchers
and Claude Code skills for AI logic. No web framework needed — the
vault IS the interface.

## Architecture Decisions

### ADR-1: Nerve Center Structure

**Decision**: The Dashboard.md file is the single pane of glass for the
CEO. It is updated on-demand by a `dashboard-update` skill (not a
live plugin). Folder counts, recent logs, and system health are
rendered as static Markdown tables.

**Rationale**: No plugin dependencies. All logic in Agent Skills
(Constitution compliance). Works with vanilla Obsidian.

**Tradeoffs**: Dashboard is not live-updating — must be refreshed by
invoking the skill. Acceptable for Bronze Tier. Silver Tier may add
Obsidian Templater or Dataview for live updates.

### ADR-2: Watcher Logic — Python Sentinel

**Decision**: Gmail watcher is a standalone Python script
(`gmail_watcher.py`) that runs on-demand or via scheduled task. It
uses OAuth2 (read-only scope), processes unread emails, creates `.md`
files in `/Needs_Action/`, and tracks processed IDs in a local JSON
file for deduplication.

**Rationale**: Local-first, no persistent daemon (Bronze Tier
constraint), stateless between runs (state in `.processed_ids.json`),
minimal dependencies.

**Tradeoffs**: Not real-time — emails are picked up on next watcher
run. Acceptable for Bronze Tier. Silver Tier may add polling interval
or push notifications.

### ADR-3: Reusable Intelligence — Agent Skills

**Decision**: All AI logic is implemented as modular Agent Skills in
`.claude/skills/engineering/`. Three skills for Bronze Tier:
1. `message-triage-reply` (exists) — classifies intent, drafts replies
2. `approval-request-requester` (exists) — HITL gate for sensitive actions
3. `dashboard-update` (new) — updates Dashboard.md from vault state

**Rationale**: Constitution mandates skills-based implementation.
Skills are reusable across tiers. Progressive disclosure design
keeps context window lean.

### ADR-4: Context7 Protocol Integration

**Decision**: All code generation involving external libraries MUST use
Context7 MCP tools (`resolve-library-id`, `query-docs`) to verify API
patterns before implementation. This was followed for Gmail API
research (see `research.md`).

**Rationale**: Constitution Principle II. Prevents hallucinated APIs
and ensures code uses current, verified library patterns.

## Implementation Phases

### Phase 1: Vault Infrastructure (US4, partially US1)

**Goal**: Ensure vault structure, `.gitignore`, and base files are ready.

- Verify all 7 folders exist with `.gitkeep` files
- Create `.gitignore` with entries for credentials, tokens, `.env`, `.processed_ids.json`
- Populate `Dashboard.md` with initial static template (placeholder counts)
- Verify `Company_Handbook.md` is operational (already done)
- Verify Claude Code read/write accuracy (US4 acceptance scenarios)

**Deliverables**: `.gitignore`, `Dashboard.md` (template), vault structure verified

### Phase 2: Gmail Watcher Script (US2)

**Goal**: Build and test the Python Gmail watcher.

- Create `watchers/gmail/` directory structure
- Create `requirements.txt` with pinned dependencies
- Implement `gmail_watcher.py`:
  - OAuth2 authentication (read-only scope)
  - List unread emails via `users().messages().list()`
  - Fetch full message content via `users().messages().get()`
  - Extract: sender, sender_name, subject, received, thread_id, attachments metadata
  - Convert HTML body to plain text / Markdown
  - Generate YAML frontmatter per watcher file contract
  - Write `.md` files to `/Needs_Action/`
  - Track processed IDs in `.processed_ids.json`
  - Log all actions to `/Logs/YYYY-MM-DD.json`
  - Error handling: 403 → log critical + system notification; 500 → log high; no retries
- Test with 10 consecutive test emails (SC-002)

**Deliverables**: `gmail_watcher.py`, `requirements.txt`, tested against acceptance scenarios

### Phase 3: Dashboard Update Skill (US1)

**Goal**: Build the skill that populates Dashboard.md with live vault state.

- Create `.claude/skills/engineering/dashboard-update/`
- Implement `SKILL.md` with workflow:
  1. Count files in each vault folder
  2. Read latest entries from `/Logs/YYYY-MM-DD.json`
  3. Check system health (last watcher run time, error count)
  4. Fill dashboard template with current values
  5. Write updated `Dashboard.md`
- Create `assets/dashboard-template.md` with layout
- Test all US1 acceptance scenarios

**Deliverables**: `dashboard-update` skill, functional `Dashboard.md`

### Phase 4: End-to-End Pipeline (US3)

**Goal**: Validate the full pipeline works as a system.

- Send test email → run watcher → verify `/Needs_Action/` file
- Invoke message-triage-reply → verify `/Pending_Approval/` file
- Verify intent classification and handbook compliance
- Verify JSON log entries in `/Logs/`
- Invoke dashboard-update → verify Dashboard.md reflects state
- Test malformed file handling (skip with warning)
- Test error scenarios (missing handbook, API failure)
- Verify credential security scan (SC-006)

**Deliverables**: End-to-end test results, all acceptance scenarios verified

## Complexity Tracking

No Constitution violations. No complexity justifications needed.

## Risk Analysis

| Risk | Impact | Mitigation |
|---|---|---|
| Gmail OAuth2 consent screen approval delayed | Blocks US2 | Use test credentials in development; document setup in quickstart.md |
| Windows encoding issues in Python scripts | Medium | Use UTF-8 encoding explicitly; test with Unicode email content |
| Large email bodies exceed vault file size expectations | Low | Truncate body at 10,000 characters with `[truncated]` marker |
| Gmail API rate limiting (250 quota units/second) | Low | Bronze Tier processes on-demand; unlikely to hit limits |
