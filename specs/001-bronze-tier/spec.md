# Feature Specification: Personal AI Employee Foundation (Bronze Tier)

**Feature Branch**: `001_Bronze_Tier`
**Created**: 2026-02-10
**Status**: Draft
**Input**: Build the foundational "Nerve Center" and local-first infrastructure for an autonomous Digital FTE. This layer handles basic information intake, local memory management, and proactive dashboard updates.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - CEO Dashboard Overview (Priority: P1)

The CEO opens Obsidian and immediately sees a live dashboard showing: how many messages are pending action, how many replies are awaiting approval, recent activity log, and any system warnings. This is the single pane of glass for the Digital FTE's status.

**Why this priority**: Without a functional dashboard, the CEO has no visibility into the system's state. The dashboard is the primary interface between the owner and the Digital FTE — it must work before any automation has value.

**Independent Test**: Open `Dashboard.md` in Obsidian and verify it displays current counts from each vault folder, recent log entries, and system health status. No watcher or skill needs to be running — the dashboard reads directly from folder contents and log files.

**Acceptance Scenarios**:

1. **Given** the vault has 3 files in `/Needs_Action/`, 1 file in `/Pending_Approval/`, and 2 files in `/Done/`, **When** the CEO opens `Dashboard.md`, **Then** the dashboard displays "3 Needs Action | 1 Pending Approval | 2 Done" with accurate counts.
2. **Given** the `/Logs/` folder contains today's log file with 5 entries, **When** the CEO opens `Dashboard.md`, **Then** the last 5 log entries are displayed in reverse chronological order.
3. **Given** a watcher script has failed (error logged in `/Logs/`), **When** the CEO opens `Dashboard.md`, **Then** a warning indicator is visible showing "Gmail Watcher: ERROR — last checked [timestamp]".
4. **Given** no files exist in any action folder, **When** the CEO opens `Dashboard.md`, **Then** the dashboard displays "All clear — no pending items" with zero counts.

---

### User Story 2 - Gmail Watcher Intake (Priority: P2)

The CEO receives a business email (e.g., an invoice request from a client). The Gmail watcher script detects the new email, extracts the sender, subject, body, and metadata, and creates a structured `.md` file in `/Needs_Action/` following the watcher file contract. The CEO can see the new file appear in Obsidian.

**Why this priority**: Without an operational watcher, there is no automatic input into the system. The Gmail watcher is the first "sense organ" of the Digital FTE — it converts external signals into vault files the skills can process.

**Independent Test**: Send a test email to the monitored Gmail account, run the watcher script, and verify a correctly formatted `.md` file appears in `/Needs_Action/` within 60 seconds with all required YAML frontmatter fields populated.

**Acceptance Scenarios**:

1. **Given** a new email arrives in the monitored Gmail inbox from "john@example.com" with subject "Invoice Request", **When** the watcher script runs, **Then** a file `msg-YYYYMMDD-NNN.md` is created in `/Needs_Action/` with YAML frontmatter containing `id`, `channel: gmail`, `sender`, `sender_name`, `received`, `subject`, and the email body below the frontmatter.
2. **Given** an email with a PDF attachment arrives, **When** the watcher script runs, **Then** the created file's YAML frontmatter includes an `attachments` list with `filename` and `type` fields. The attachment itself is NOT downloaded (Bronze Tier constraint).
3. **Given** the Gmail API returns a 403 error (expired credentials), **When** the watcher script runs, **Then** it logs a JSON error entry in `/Logs/` with `severity: critical` and creates a system notification file in `/Needs_Action/` per the Error Protocols.
4. **Given** the watcher has already processed an email (tracked by message ID), **When** the watcher runs again, **Then** it does NOT create a duplicate file for the same email.

---

### User Story 3 - End-to-End Message Pipeline (Priority: P3)

A test email arrives, gets picked up by the watcher, processed by the message-triage-reply skill (intent classified, reply drafted), routed through the approval-request-requester skill to `/Pending_Approval/`, and the CEO reviews the draft reply in Obsidian. This validates the full Bronze Tier pipeline from intake to approval gate.

**Why this priority**: This story validates that all components work together as a system. It depends on US1 (dashboard shows status) and US2 (watcher creates files), making it the natural capstone test.

**Independent Test**: Send a specific test email (e.g., "Please send me the January invoice"), run the watcher, invoke the message-triage-reply skill, and verify: (a) a draft reply file appears in `/Pending_Approval/` with correct intent classification, (b) the dashboard reflects the new pending approval, (c) a log entry is written to `/Logs/`.

**Acceptance Scenarios**:

1. **Given** a watcher file `msg-20260210-001.md` exists in `/Needs_Action/` with an invoice request, **When** the message-triage-reply skill is invoked, **Then** a file `reply-20260210-001.md` appears in `/Pending_Approval/` with intent `invoice_request`, sensitivity flags `financial` + `external`, a draft reply following Company Handbook tone, and handbook compliance checkboxes.
2. **Given** a draft reply exists in `/Pending_Approval/`, **When** the CEO opens it in Obsidian, **Then** the file clearly states "To Approve: Move this file to /Approved/" and "To Reject: Move this file to /Rejected/".
3. **Given** the skill processes a message, **When** processing completes, **Then** a JSON log entry is appended to `/Logs/YYYY-MM-DD.json` containing `action_id`, `timestamp`, `requesting_skill`, `action_type`, `channel`, `sensitivity_flags`, and `outcome`.
4. **Given** a malformed watcher file (missing `sender` field) exists in `/Needs_Action/`, **When** the skill is invoked, **Then** the malformed file is skipped with a warning logged in `/Logs/`, and other valid files continue processing.

---

### User Story 4 - Vault Read/Write Accuracy (Priority: P4)

The CEO asks Claude Code to read a specific file from the vault, update it, and write it back. Claude Code performs the operation with 100% accuracy — no data corruption, no encoding issues, no lost content.

**Why this priority**: Claude Code's ability to reliably read and write vault files underpins every other story. This story validates the tool-level foundation.

**Independent Test**: Ask Claude Code to read `Company_Handbook.md`, modify one specific line, write it back, and verify the file is identical to the expected output with no side effects on other content.

**Acceptance Scenarios**:

1. **Given** `Company_Handbook.md` exists with known content, **When** Claude Code reads the file, **Then** the returned content matches the file byte-for-byte (no truncation, no encoding errors).
2. **Given** Claude Code is asked to add a line to `Dashboard.md`, **When** the edit is performed, **Then** only the specified change is made — no other lines are modified, deleted, or reordered.
3. **Given** a file contains Unicode characters (e.g., emojis in WhatsApp messages), **When** Claude Code reads and writes the file, **Then** all Unicode characters are preserved.

---

### Edge Cases

- What happens when the Gmail watcher runs but the Gmail inbox is empty? The watcher completes successfully with no files created and logs "No new messages" in `/Logs/`.
- What happens when `/Needs_Action/` contains 50+ files at once? The skill processes each file independently. Processing order is by `received` timestamp (oldest first). No batch limit in Bronze Tier.
- What happens when the vault is opened on a different device (Obsidian Sync)? The folder structure and file contracts remain valid. The watcher script runs only on the primary device.
- What happens when two emails arrive from the same sender within 1 minute? Each gets its own unique `msg-YYYYMMDD-NNN.md` file with incrementing NNN.
- What happens when the CEO manually creates a file in `/Needs_Action/`? The skill processes it identically to watcher-created files, provided it follows the YAML frontmatter contract. Malformed files are skipped with a warning.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST maintain a functional `Dashboard.md` that displays real-time counts of files in each vault folder (`/Inbox/`, `/Needs_Action/`, `/Pending_Approval/`, `/Approved/`, `/Rejected/`, `/Done/`).
- **FR-002**: The system MUST include a Gmail watcher script that monitors a configured Gmail inbox and creates structured `.md` files in `/Needs_Action/` for each new email.
- **FR-003**: The Gmail watcher MUST authenticate using OAuth2 credentials stored in environment variables (never plain-text in the vault).
- **FR-004**: The Gmail watcher MUST track processed message IDs to prevent duplicate file creation on subsequent runs.
- **FR-005**: Every watcher-created file MUST contain valid YAML frontmatter with required fields: `id`, `channel`, `sender`, `received`.
- **FR-006**: The message-triage-reply skill MUST read files from `/Needs_Action/`, classify intent, draft a handbook-compliant reply, and write output to `/Pending_Approval/`.
- **FR-007**: The approval-request-requester skill MUST be invoked for every external-facing reply, creating a structured approval file with clear approve/reject instructions.
- **FR-008**: 100% of external actions MUST be logged in JSON format in `/Logs/YYYY-MM-DD.json` with timestamps.
- **FR-009**: The `Dashboard.md` MUST display the 10 most recent log entries from `/Logs/`.
- **FR-010**: The `Dashboard.md` MUST display system health status (watcher last-run time, error count in last 24 hours).
- **FR-011**: All AI functionality MUST be implemented as modular Agent Skills in `.claude/skills/` — no inline ad-hoc logic for repeatable workflows.
- **FR-012**: The system MUST follow the vault folder convention defined in the Constitution: `/Inbox/`, `/Needs_Action/`, `/Pending_Approval/`, `/Approved/`, `/Rejected/`, `/Done/`, `/Logs/`.
- **FR-013**: The system MUST NOT delete files or move files to `/Done/` without explicit manual verification by the owner (HITL constraint).
- **FR-014**: The `Company_Handbook.md` MUST contain testable, SMART rules governing all Digital FTE communication behavior.

### Key Entities

- **Watcher File**: A structured Markdown file with YAML frontmatter representing an inbound message. Key attributes: `id` (unique), `channel` (gmail/whatsapp), `sender`, `received` (ISO 8601), `subject`, `body`. Created by watcher scripts, consumed by triage skills.
- **Approval File**: A structured Markdown file with YAML frontmatter representing a pending action awaiting owner decision. Key attributes: `id`, `action_type`, `requesting_skill`, `sensitivity_flags`, `status`, `proposed_action`. Created by skills, consumed by the owner and orchestrator.
- **Log Entry**: A JSON object representing a single action or event. Key attributes: `timestamp`, `action_id`, `event`, `requesting_skill`, `action_type`, `outcome`. Stored in daily log files in `/Logs/`.
- **Dashboard**: An Obsidian Markdown file that aggregates folder counts, recent logs, and system health into a single view. Updated by a dedicated skill or on-demand.

## Constraints

- **Local-First Architecture**: Obsidian remains the primary GUI and long-term memory. All data stays on-device. No external databases.
- **Privacy & Security**: Zero plain-text credentials in the vault. All API keys and tokens MUST use environment variables via `.env` files that are `.gitignore`d.
- **Human-in-the-Loop (HITL)**: The AI MUST NOT delete files or move them to `/Done/` without explicit manual verification. All external replies route through `/Pending_Approval/`.
- **Communication Tone**: Professional, polite, and concise, as defined in the Company Handbook.
- **Context7 Integration**: All reasoning tasks involving external libraries or frameworks MUST use Context7 MCP protocols (`resolve-library-id`, `query-docs`) for verified documentation.

## Non-Goals

- Integration with external social media platforms (deferred to Silver/Gold tier).
- Automated payments or financial transactions (all financial actions require HITL approval).
- Continuous autonomous loops using the Ralph Wiggum pattern (deferred to Silver tier).
- WhatsApp watcher (deferred — Gmail watcher is the Bronze Tier deliverable).
- Auto-sending approved replies (the orchestrator/send step is deferred to Silver tier).

## Assumptions

- The CEO has a Gmail account with API access enabled and OAuth2 credentials configured.
- The CEO uses Obsidian as their primary vault viewer on a single primary device.
- The vault is a local git repository for version control.
- Business hours are Monday-Friday, 9:00 AM - 5:00 PM local timezone (per Company Handbook).
- The Gmail watcher runs on-demand or via a scheduled task (e.g., cron/Task Scheduler) — not as a persistent daemon in Bronze Tier.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The CEO can open `Dashboard.md` and see accurate folder counts, recent activity, and system health within 5 seconds of opening Obsidian.
- **SC-002**: The Gmail watcher successfully detects and converts new emails into `/Needs_Action/` files with 100% field accuracy (all required YAML fields populated correctly) for 10 consecutive test emails.
- **SC-003**: Claude Code reads from and writes to any vault file with 100% content accuracy — zero data corruption or encoding errors across 20 consecutive read/write operations.
- **SC-004**: The end-to-end pipeline (email receipt to draft reply in `/Pending_Approval/`) completes for a test message with correct intent classification and handbook-compliant draft.
- **SC-005**: 100% of skill-initiated actions produce a JSON log entry in `/Logs/` with all required fields (`timestamp`, `action_id`, `event`, `outcome`).
- **SC-006**: Zero plain-text credentials exist anywhere in the vault (verified by scanning all `.md` and `.json` files for common secret patterns).
