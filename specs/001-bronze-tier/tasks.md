# Tasks: Personal AI Employee Foundation (Bronze Tier)

**Input**: Design documents from `/specs/001-bronze-tier/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/
**Branch**: `001_Bronze_Tier`
**Date**: 2026-02-10

**Tests**: Manual verification against acceptance scenarios (no automated test suite — Bronze Tier uses manual acceptance testing per spec).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing. Every phase ends with a **human-review checkpoint** to prevent AI accidents (per user requirement).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- All file paths are relative to repository root

## Path Conventions

- **Watchers**: `watchers/gmail/` (Python scripts)
- **Skills**: `.claude/skills/engineering/` (Agent Skill packages)
- **Vault folders**: `/Inbox/`, `/Needs_Action/`, `/Pending_Approval/`, `/Approved/`, `/Rejected/`, `/Done/`, `/Logs/`
- **Contracts**: `specs/001-bronze-tier/contracts/`
- **Config**: `.env`, `.gitignore` at repository root

---

## Phase 1: Setup (Environment & Vault Infrastructure)

**Purpose**: Initialize the development environment, security configuration, and vault structure. All data stays local. Zero plaintext credentials.

- [x] T001 [P] Create `.gitignore` at repository root with entries for: `credentials.json`, `token.json`, `.processed_ids.json`, `.env`, `.obsidian/`, `__pycache__/`, `*.pyc`
- [x] T002 [P] Verify all 7 vault folders exist with `.gitkeep` files: `/Inbox/`, `/Needs_Action/`, `/Pending_Approval/`, `/Approved/`, `/Rejected/`, `/Done/`, `/Logs/`
- [x] T003 [P] Create `.env` file at repository root with placeholder `GMAIL_WATCH_ADDRESS=your-email@gmail.com` and comment explaining setup
- [x] T004 [P] Create `watchers/gmail/` directory and `watchers/gmail/requirements.txt` with pinned dependencies: `google-api-python-client>=2.0.0`, `google-auth-oauthlib>=1.0.0`, `google-auth-httplib2>=0.2.0`, `python-dotenv>=1.0.0`, `pyyaml>=6.0`
- [x] T005 [P] Verify `Company_Handbook.md` contains all required SMART rules: Communication Tone, Response Time Policy, Business Policies (Financial/Legal/Support/Sales), Reply Guidelines per intent, Error Protocols, and Accountability sections

**CHECKPOINT**: Owner reviews vault structure, `.gitignore`, and `.env` placement. Confirm no credentials in tracked files. Approve before proceeding.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Verify all existing skills and contracts are complete and operational before building new components.

**CRITICAL**: No user story work can begin until this phase is complete.

- [x] T006 [P] Verify `message-triage-reply` skill is complete: SKILL.md exists with 9-step workflow, `references/intent-taxonomy.md` has 11 intents, `references/sensitivity-rules.md` has 3 rule categories, `assets/reply-scaffold.md` has all placeholders — in `.claude/skills/engineering/message-triage-reply/`
- [x] T007 [P] Verify `approval-request-requester` skill is complete: SKILL.md exists with 7-step workflow, `references/action-types.md` has 7 action categories, `assets/approval-scaffold.md` has full audit trail template — in `.claude/skills/engineering/approval-request-requester/`
- [x] T008 [P] Verify `specs/001-bronze-tier/contracts/watcher-file-contract.md` defines: filename format `msg-YYYYMMDD-NNN.md`, required YAML fields (`id`, `channel`, `sender`, `received`), optional fields, and body format
- [x] T009 [P] Verify `specs/001-bronze-tier/contracts/log-entry-contract.md` defines: daily file format `/Logs/YYYY-MM-DD.json`, required fields (`timestamp`, `action_id`, `event`, `requesting_skill`, `action_type`, `channel`, `outcome`), error log schema

**CHECKPOINT**: Owner confirms all prerequisites pass. Foundation is ready — user story implementation can now begin.

---

## Phase 3: User Story 1 — CEO Dashboard Overview (Priority: P1) MVP

**Goal**: Build a functional `Dashboard.md` that displays folder counts, recent log entries, and system health. The CEO opens Obsidian and immediately sees the Digital FTE's status.

**Independent Test**: Place test files in `/Needs_Action/` (3 files), `/Pending_Approval/` (1 file), and `/Done/` (2 files). Create a test log file in `/Logs/`. Invoke the dashboard-update skill. Open `Dashboard.md` and verify accurate counts, log entries, and health status.

### Implementation for User Story 1

- [x] T010 [US1] Create skill directory structure: `.claude/skills/engineering/dashboard-update/` with subdirectory `assets/`
- [x] T011 [P] [US1] Create `assets/dashboard-template.md` in `.claude/skills/engineering/dashboard-update/` with sections: Header (title, last-updated timestamp), Folder Status table (7 rows, one per vault folder with file count), Recent Activity table (last 10 log entries: timestamp, event, action_id, outcome), System Health section (watcher last-run, error count in 24h, status indicator), Quick Actions section (links to /Needs_Action/, /Pending_Approval/)
- [x] T012 [US1] Implement `SKILL.md` in `.claude/skills/engineering/dashboard-update/` with workflow: (1) Count `.md` files in each of the 7 vault folders, (2) Read latest `/Logs/YYYY-MM-DD.json` and extract last 10 entries, (3) Determine system health from log error count and watcher last-run timestamp, (4) Fill dashboard-template.md with current values, (5) Write updated `Dashboard.md` to repository root
- [x] T013 [US1] Place test files in vault folders (3 in `/Needs_Action/`, 1 in `/Pending_Approval/`, 2 in `/Done/`) and a test log file in `/Logs/2026-02-10.json` with 5 sample entries, then invoke the dashboard-update skill to populate `Dashboard.md`
- [x] T014 [US1] Verify all US1 acceptance scenarios against `Dashboard.md`: (SC-1) counts show "3 Needs Action | 1 Pending Approval | 2 Done", (SC-2) last 5 log entries in reverse chronological order, (SC-3) warning indicator for watcher error, (SC-4) "All clear" when folders empty

**CHECKPOINT**: Owner opens `Dashboard.md` in Obsidian and reviews layout, counts, and health indicators. Approve before proceeding to watcher development.

---

## Phase 4: User Story 2 — Gmail Watcher Intake (Priority: P2)

**Goal**: Build a Python script that connects to Gmail via OAuth2, fetches unread emails, and creates structured `.md` files in `/Needs_Action/` following the watcher file contract.

**Independent Test**: Send a test email to the monitored Gmail account, run `python watchers/gmail/gmail_watcher.py`, verify a correctly formatted `.md` file appears in `/Needs_Action/` within 60 seconds with all required YAML frontmatter fields.

### Implementation for User Story 2

- [x] T015 [US2] Implement OAuth2 authentication module in `watchers/gmail/gmail_watcher.py`: load credentials from `watchers/gmail/credentials.json`, handle token refresh via `watchers/gmail/token.json`, load `GMAIL_WATCH_ADDRESS` from `.env` using `python-dotenv`, build Gmail API service object with `gmail.readonly` scope
- [x] T016 [US2] Implement email listing function in `watchers/gmail/gmail_watcher.py`: query unread emails via `users().messages().list(userId="me", q="is:unread")`, handle pagination with `nextPageToken`, return list of message IDs, handle empty inbox (return empty list, log "No new messages")
- [x] T017 [US2] Implement email parsing function in `watchers/gmail/gmail_watcher.py`: fetch full message via `users().messages().get(userId="me", id=msg_id, format="full")`, extract headers (From, Subject, Date), extract sender email and sender_name from From header, extract thread_id, detect attachments (filename + MIME type without downloading), convert HTML body to plain text (strip tags), truncate body at 10,000 characters with `[truncated]` marker
- [x] T018 [US2] Implement watcher file generation in `watchers/gmail/gmail_watcher.py`: generate filename `msg-YYYYMMDD-NNN.md` (scan `/Needs_Action/` for existing files to determine NNN), build YAML frontmatter per `specs/001-bronze-tier/contracts/watcher-file-contract.md` (id, channel, sender, sender_name, received, subject, thread_id, priority, attachments), write complete `.md` file to `/Needs_Action/` with UTF-8 encoding
- [x] T019 [P] [US2] Implement deduplication in `watchers/gmail/gmail_watcher.py`: load processed IDs from `watchers/gmail/.processed_ids.json` (create empty array if file missing), check each message ID against the set before processing, append newly processed IDs with timestamp, save updated JSON after each successful processing
- [x] T020 [P] [US2] Implement JSON logging in `watchers/gmail/gmail_watcher.py`: create or append to `/Logs/YYYY-MM-DD.json` per `specs/001-bronze-tier/contracts/log-entry-contract.md`, log events: `watcher_event` for each email processed (with action_id, channel, outcome), `error` for API failures (with severity and details), handle file creation for first entry of the day
- [x] T021 [US2] Implement error handling in `watchers/gmail/gmail_watcher.py`: catch `HttpError` 403 → log critical + create system notification in `/Needs_Action/`, catch `HttpError` 500 → log high severity, catch encoding errors → use UTF-8 fallback, no retries (per Company Handbook Error Protocols), always exit cleanly with summary
- [x] T022 [US2] Implement `main()` entry point in `watchers/gmail/gmail_watcher.py`: orchestrate auth → list → parse → deduplicate → write → log flow, print summary on completion ("Processed N new emails, M skipped (duplicates), K errors"), support `--dry-run` flag for testing without writing files, enforce 60-second performance target for 50 emails
- [ ] T023 [US2] Test Gmail watcher with real Gmail account: send 10 consecutive test emails with varied content (plain text, HTML, with attachment, Unicode characters), run watcher, verify 10 `.md` files in `/Needs_Action/` with correct YAML frontmatter fields per SC-002, run watcher again and verify zero duplicates created

**CHECKPOINT**: Owner reviews generated watcher files in `/Needs_Action/`, inspects YAML frontmatter accuracy, verifies `/Logs/` entries, confirms deduplication works. Approve before proceeding.

---

## Phase 5: User Story 3 — End-to-End Message Pipeline (Priority: P3)

**Goal**: Validate the full pipeline from email intake to approval gate. A test email arrives, gets processed by the watcher, triaged by the message-triage-reply skill, routed through approval, and the CEO reviews the draft reply in Obsidian.

**Independent Test**: Send a test email ("Please send me the January invoice"), run the watcher, invoke message-triage-reply, and verify: (a) draft reply in `/Pending_Approval/` with intent `invoice_request`, (b) dashboard reflects pending approval, (c) log entries in `/Logs/`.

**Dependencies**: Requires US1 (dashboard) and US2 (watcher) to be complete.

### Implementation for User Story 3

- [x] T024 [US3] Wire `message-triage-reply` skill to invoke `approval-request-requester` for all external replies: update SKILL.md Step 8 to call the approval skill with `action_type: external_reply`, `requesting_skill: message-triage-reply`, `proposed_action` containing the draft reply, and `original_message_id` from the source watcher file — in `.claude/skills/engineering/message-triage-reply/SKILL.md`
- [x] T025 [US3] Run full pipeline test: send test email "Please send me the January invoice" → run gmail_watcher.py → verify file in `/Needs_Action/` → invoke message-triage-reply skill → verify `reply-YYYYMMDD-NNN.md` in `/Pending_Approval/` with intent `invoice_request`, sensitivity flags `financial` + `external`, draft reply following Company Handbook tone
- [x] T026 [US3] Verify intent classification accuracy: test with 3 different message types — (1) invoice request → `invoice_request`, (2) support complaint → `support_complaint`, (3) social message → `social` — confirm each output file has correct intent key and confidence level
- [x] T027 [US3] Verify JSON log chain: inspect `/Logs/YYYY-MM-DD.json` for complete event sequence — `watcher_event` (email processed), `approval_created` (draft reply generated) — each with all required fields per log-entry-contract
- [x] T028 [US3] Test malformed file handling: place a `.md` file in `/Needs_Action/` missing the required `sender` field, invoke message-triage-reply skill, verify the file is skipped with a warning logged in `/Logs/`, verify other valid files continue processing
- [x] T029 [US3] Verify HITL gate end-to-end: (1) confirm draft reply in `/Pending_Approval/` has clear "To Approve: Move to /Approved/" and "To Reject: Move to /Rejected/" instructions, (2) manually move file to `/Approved/` and verify it's accessible, (3) manually move a different file to `/Rejected/` and verify it remains as audit trail, (4) invoke dashboard-update and verify counts reflect movements

**CHECKPOINT**: Owner walks through the full pipeline, reviews draft reply quality, verifies HITL instructions are clear, confirms all log entries are present. Approve before proceeding.

---

## Phase 6: User Story 4 — Vault Read/Write Accuracy (Priority: P4)

**Goal**: Validate that Claude Code can reliably read from and write to vault files with 100% accuracy — no data corruption, no encoding issues, no lost content.

**Independent Test**: Read `Company_Handbook.md`, modify one line, write it back, verify the file matches expected output with no side effects.

### Implementation for User Story 4

- [x] T030 [P] [US4] Test Claude Code read accuracy: read `Company_Handbook.md` and verify returned content matches the file completely — no truncation, no encoding errors, all sections present from Communication Tone through Accountability
- [x] T031 [P] [US4] Test Claude Code write accuracy: add a single test line to `Dashboard.md` (e.g., "Last verified: 2026-02-10"), verify only the specified change is made — no other lines modified, deleted, or reordered — then revert the test change
- [x] T032 [US4] Test Unicode preservation: create a test file in `/Needs_Action/` containing emojis, accented characters, and special symbols (e.g., `sender_name: "Jose Garcia"`), read it back with Claude Code, verify all Unicode characters are preserved identically

**CHECKPOINT**: Owner confirms all 3 read/write tests pass (SC-003: 100% content accuracy). Approve before final audit.

---

## Phase 7: Polish & Final Audit

**Purpose**: Cross-cutting verification, security hardening, and final system validation.

- [x] T033 [P] Credential security scan: search all `.md` and `.json` files in the vault for common secret patterns (API keys, tokens, passwords, OAuth strings) — verify zero matches per SC-006
- [x] T034 [P] Final JSON logging audit: verify 100% of skill-initiated actions across all phases have corresponding log entries in `/Logs/` with all required fields (`timestamp`, `action_id`, `event`, `outcome`) per SC-005
- [x] T035 Run `specs/001-bronze-tier/quickstart.md` end-to-end validation: follow all 8 steps from prerequisites through verification checklist, confirm each step succeeds
- [x] T036 Final dashboard refresh: invoke dashboard-update skill, verify `Dashboard.md` shows accurate folder counts, recent activity from all pipeline tests, and correct system health status

**CHECKPOINT**: Owner performs final review of Dashboard.md, log files, security scan results, and quickstart validation. Bronze Tier Foundation is complete upon approval.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 completion — BLOCKS all user stories
- **US1 Dashboard (Phase 3)**: Depends on Phase 2 — can use manually placed test files
- **US2 Gmail Watcher (Phase 4)**: Depends on Phase 2 — independent of US1
- **US3 E2E Pipeline (Phase 5)**: Depends on US1 AND US2 completion
- **US4 Vault R/W (Phase 6)**: Depends on Phase 2 — independent of US1/US2 (but scheduled late to validate mature vault state)
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

```
Phase 1 (Setup) ──────────┐
                           ▼
Phase 2 (Foundational) ───┬──────────────────┬──────────────┐
                           ▼                  ▼              ▼
              Phase 3 (US1 Dashboard)  Phase 4 (US2 Watcher)  Phase 6 (US4 R/W)
                           │                  │
                           └──────┬───────────┘
                                  ▼
                     Phase 5 (US3 E2E Pipeline)
                                  │
                                  ▼
                        Phase 7 (Polish & Audit)
```

### Within Each User Story

- Skill directory/structure before SKILL.md implementation
- Implementation before testing/verification
- All acceptance scenarios verified before checkpoint
- Owner approval at checkpoint before next phase

### Parallel Opportunities

**Phase 1**: All 5 tasks (T001–T005) can run in parallel — different files, no dependencies
**Phase 2**: All 4 tasks (T006–T009) can run in parallel — independent verification checks
**Phase 3**: T011 can run in parallel with T012 after T010 completes
**Phase 4**: T019 (dedup) and T020 (logging) can run in parallel with T016–T018 (core email processing)
**Phase 5**: T026 and T027 can run in parallel after T025 (different verification targets)
**Phase 6**: T030 and T031 can run in parallel — different files
**Phase 7**: T033 and T034 can run in parallel — independent audits

---

## Parallel Example: Phase 1 (Setup)

```
# All setup tasks can run simultaneously:
T001: Create .gitignore
T002: Verify vault folders
T003: Create .env
T004: Create watchers/gmail/ + requirements.txt
T005: Verify Company_Handbook.md
```

## Parallel Example: Phase 4 (Gmail Watcher)

```
# Sequential core path:
T015 (OAuth2) → T016 (listing) → T017 (parsing) → T018 (file gen) → T022 (main)

# Parallel with core path:
T019 (deduplication) ─┐
T020 (logging) ───────┤── can build alongside T016-T018
T021 (error handling) ┘

# Final:
T023 (integration test) — requires all above
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001–T005)
2. Complete Phase 2: Foundational verification (T006–T009)
3. Complete Phase 3: US1 Dashboard (T010–T014)
4. **STOP and VALIDATE**: CEO opens Dashboard.md, confirms layout and test data accuracy
5. MVP is deployable — CEO has visibility into vault state

### Incremental Delivery

1. Setup + Foundational → Environment ready
2. Add US1 (Dashboard) → CEO has visibility → **MVP delivered**
3. Add US2 (Gmail Watcher) → Automated email intake working
4. Add US3 (E2E Pipeline) → Full pipeline validated
5. Add US4 (Vault R/W) → Tool reliability confirmed
6. Polish → Security scan + final audit → **Bronze Tier complete**

### Checkpoint Pattern (Per User Requirement)

Every phase ends with a human-review checkpoint:
- Phase 1: Verify environment security (no credentials in tracked files)
- Phase 2: Verify prerequisite skills and contracts are complete
- Phase 3: Verify dashboard displays accurate data
- Phase 4: Verify watcher creates correct files with no duplicates
- Phase 5: Verify full pipeline produces correct output
- Phase 6: Verify read/write accuracy at 100%
- Phase 7: Final security scan and logging audit

**No phase proceeds without explicit owner approval at its checkpoint.**

---

## Task Summary

| Phase | Description | Tasks | Parallelizable |
|---|---|---|---|
| 1 | Setup | T001–T005 (5) | 5 of 5 |
| 2 | Foundational | T006–T009 (4) | 4 of 4 |
| 3 | US1 Dashboard (P1) | T010–T014 (5) | 1 of 5 |
| 4 | US2 Gmail Watcher (P2) | T015–T023 (9) | 2 of 9 |
| 5 | US3 E2E Pipeline (P3) | T024–T029 (6) | 0 of 6 |
| 6 | US4 Vault R/W (P4) | T030–T032 (3) | 2 of 3 |
| 7 | Polish & Audit | T033–T036 (4) | 2 of 4 |
| **Total** | | **36 tasks** | **16 parallelizable** |

---

## Notes

- [P] tasks = different files, no dependencies on incomplete tasks
- [Story] label maps task to specific user story for traceability
- Each user story is independently testable at its checkpoint
- Commit after each task or logical group
- Stop at any checkpoint to validate independently
- All tasks adhere to local-first and privacy-centric constraints (Constitution)
- No automated test suite — Bronze Tier uses manual acceptance testing
- Every phase has an explicit human-review checkpoint
