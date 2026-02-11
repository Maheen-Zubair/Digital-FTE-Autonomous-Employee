---
id: 3
title: Ratify Digital FTE Constitution
stage: constitution
date: 2026-02-10
surface: agent
model: claude-opus-4-6
feature: none
branch: main
user: owner
command: /sp.constitution
labels: ["constitution", "governance", "principles", "HITL", "privacy"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
  - Inbox/.gitkeep
  - Logs/.gitkeep
tests:
  - Manual: Verify no bracket placeholders remain in constitution.md
  - Manual: Verify version line reads 1.1.0
---

## Prompt

/sp.constitution with user-provided principles:

Project: Personal AI Employee (Digital FTE)
Core principles:
- Local-First & Privacy-Centric: Obsidian is the primary GUI and memory; sensitive data stays on-device
- Context7 Optimization: Always utilize 'context7' protocols for enhanced reasoning and precise data retrieval during task execution.
- Human-in-the-Loop (HITL): Critical actions like payments or social posts require manual approval
- Proactive Business Partnering: Focus on identifying bottlenecks and revenue opportunities
- Accountability: Every external action must have a verifiable audit trail
Key standards:
- Skills-Based Implementation: All AI logic must be modular Agent Skills (.claude/skills/)
- Communication Style: Professional, polite, and concise (per Company Handbook standards)
- Documentation: Every task must result in structured Markdown logs in /Vault/Logs/
- Verification: Always verify claims against local data before reporting to the CEO
Constraints:
- Security: Zero plain-text credentials in the vault; use environment variables only
- Execution: Multi-step tasks must use the Ralph Wiggum loop for persistence
- Approval Gates: Any financial transaction >$50 or social media DM requires moving a file to /Approved
- Folder Structure: Strict adherence to /Inbox, /Needs_Action, /Pending_Approval, /Done, and /Logs
Success criteria:
- 100% of external MCP actions are logged in JSON format with timestamps
- Zero leaks of .env or secret tokens in the Obsidian vault
- Successful autonomous generation of the "Monday Morning CEO Briefing"

## Response snapshot

Ratified the Digital FTE constitution at v1.1.0. Replaced all template placeholders with concrete, testable principles derived from user input. 5 core principles (Local-First, Context7, HITL, Proactive Partnering, Accountability), 4 key standards, 4 constraints, 3 success criteria, and governance rules. Created /Inbox/ and /Logs/ vault folders. All dependent templates checked — no updates needed (they reference constitution dynamically). Version 1.1.0 (MINOR bump: initial ratification plus Success Criteria section added from follow-up input).

## Outcome

- Impact: Project now has a ratified constitution governing all agent behavior
- Tests: Manual verification — no unresolved placeholders, version line correct
- Files: 3 files created/modified (constitution.md, Inbox/.gitkeep, Logs/.gitkeep)
- Next prompts: Build Monday Morning CEO Briefing skill; populate Company_Handbook.md TODOs; wire skills together
- Reflection: Constitution is the foundation — all future skills and watchers MUST reference it for compliance checks

## Evaluation notes (flywheel)

- Failure modes observed: User input was truncated across multiple interrupted attempts; reconstructed from clearest submission plus follow-up message
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Reference constitution principles in plan-template.md Constitution Check section
