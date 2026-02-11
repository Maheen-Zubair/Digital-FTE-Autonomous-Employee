---
id: 8
title: Generate Bronze Tier Task List
stage: tasks
date: 2026-02-10
surface: agent
model: claude-opus-4-6
feature: 001-bronze-tier
branch: 001_Bronze_Tier
user: owner
command: /sp.tasks
labels: ["bronze-tier", "tasks", "task-generation", "implementation-plan"]
links:
  spec: specs/001-bronze-tier/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-bronze-tier/tasks.md
tests:
  - Format validation: ALL 36 tasks follow checklist format (checkbox + ID + labels + file paths)
  - Constitution check: All tasks adhere to local-first and privacy-centric constraints
---

## Prompt

/sp.tasks for Personal AI Employee Foundation (Bronze Tier)

Intent: Break down the implementation plan into atomic work units (15-30 minutes each) with clear acceptance criteria. Ensure the workflow follows the checkpoint pattern to maintain human-in-the-loop control.

Phase 1: Environment & Vault Setup (Checkpointed)
- Initialize the Obsidian vault with the mandatory folder structure: /Inbox, /Needs_Action, /Done, and /Logs.
- Create and finalize the 'Company_Handbook.md' based on the refined 10/10 rules.
- Set up the .env file with necessary environment variables for security.

Phase 2: Watcher Development (Checkpointed)
- Implement the Python-based Watcher script using the BaseWatcher template from the sources.
- Configure the Watcher to monitor the target input (Gmail or File Drop) and create structured .md files in /Inbox.
- Test the Watcher's "fail-fast" error protocol and logging.

Phase 3: Dashboard & Intelligence (Checkpointed)
- Create 'Dashboard.md' as the primary status GUI in Obsidian.
- Implement the 'Dashboard-Skill' in .claude/skills/ to handle autonomous reasoning and dashboard updates.
- Integrate context7 protocols for high-fidelity reasoning during task categorization.

Phase 4: Integration & Final Audit (Checkpointed)
- Verify the HITL (Human-in-the-Loop) gate by testing file movement from /Needs_Action to /Done.
- Conduct a final audit to ensure 100% of actions are logged in JSON format in /Logs.

Acceptance Criteria for the Task List:
- Each task must be atomic with a single verifiable output.
- Every phase must end with a human-review checkpoint to prevent "AI accidents."
- All tasks must adhere to the local-first and privacy-centric constraints of the Constitution.

## Response snapshot

Generated `specs/001-bronze-tier/tasks.md` with 36 atomic tasks across 7 phases:

| Phase | Description | Tasks | Parallel |
|---|---|---|---|
| 1 | Setup (Environment & Vault) | T001-T005 (5) | 5/5 |
| 2 | Foundational (Blocking Prerequisites) | T006-T009 (4) | 4/4 |
| 3 | US1 Dashboard (P1 MVP) | T010-T014 (5) | 1/5 |
| 4 | US2 Gmail Watcher (P2) | T015-T023 (9) | 2/9 |
| 5 | US3 E2E Pipeline (P3) | T024-T029 (6) | 0/6 |
| 6 | US4 Vault R/W (P4) | T030-T032 (3) | 2/3 |
| 7 | Polish & Final Audit | T033-T036 (4) | 2/4 |

Key design decisions:
- Organized by user story (spec priority order: P1 Dashboard, P2 Watcher, P3 Pipeline, P4 R/W)
- Every phase ends with owner checkpoint (no auto-proceed)
- MVP = Phase 1 + Phase 2 + Phase 3 (US1 Dashboard only)
- 16 of 36 tasks are parallelizable
- Dependency graph shows US3 depends on both US1 and US2; all others independent after foundational

## Outcome

- Impact: Complete task list ready for /sp.implement execution
- Tests: Format validation PASS (all 36 tasks have checkbox + ID + labels + file paths)
- Files: 1 file created (specs/001-bronze-tier/tasks.md)
- Next prompts: /sp.implement to begin Phase 1 execution, or /sp.analyze for cross-artifact consistency check
- Reflection: User's 4-phase structure aligned well with spec's 4 user stories. Checkpoint pattern adds safety without adding overhead.

## Evaluation notes (flywheel)

- Failure modes observed: create-phr.sh needed exact feature dir name "001-bronze-tier" not "bronze-tier"
- Graders run and results (PASS/FAIL): Format validation PASS, Constitution compliance PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Run /sp.analyze to verify task-to-spec requirement coverage before implementation
