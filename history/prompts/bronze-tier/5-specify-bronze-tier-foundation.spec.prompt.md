---
id: 5
title: Specify Bronze Tier Foundation
stage: spec
date: 2026-02-10
surface: agent
model: claude-opus-4-6
feature: bronze-tier
branch: 001_Bronze_Tier
user: owner
command: /sp.specify
labels: ["spec", "bronze-tier", "foundation", "nerve-center", "dashboard", "watcher"]
links:
  spec: specs/001-bronze-tier/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-bronze-tier/spec.md
  - specs/001-bronze-tier/checklists/requirements.md
tests:
  - Checklist: specs/001-bronze-tier/checklists/requirements.md — all items pass
---

## Prompt

/sp.specify Personal AI Employee Foundation (Bronze Tier)

Intent: Build the foundational 'Nerve Center' and local-first infrastructure for an autonomous Digital FTE. This layer handles basic information intake, local memory management, and proactive dashboard updates.

Target Audience: The CEO (Self) who requires a high-level summary of business and personal tasks via a local Obsidian dashboard.

Success Criteria: Obsidian vault initialized with functional Dashboard.md and Company_Handbook.md, one operational Gmail watcher, Claude Code vault read/write accuracy, mandatory folder structure, modular Agent Skills, Context7 integration.

Constraints: Local-first, zero plaintext credentials, HITL for file moves/deletes, professional communication tone.

Non-Goals: Social media integration, automated payments, Ralph Wiggum loops, WhatsApp watcher.

## Response snapshot

Created feature spec with 4 user stories:
- P1: CEO Dashboard Overview (folder counts, recent logs, system health)
- P2: Gmail Watcher Intake (email detection, .md file creation, dedup, error handling)
- P3: End-to-End Message Pipeline (watcher → triage → approval gate)
- P4: Vault Read/Write Accuracy (encoding, no corruption)

14 functional requirements, 4 key entities, 6 measurable success criteria, 5 edge cases, 5 constraints, 5 non-goals, 5 assumptions. Quality checklist passes all items — zero NEEDS CLARIFICATION markers.

## Outcome

- Impact: Bronze Tier feature fully specified and ready for planning
- Tests: Quality checklist at specs/001-bronze-tier/checklists/requirements.md — all pass
- Files: 2 files created (spec.md, requirements.md checklist)
- Next prompts: /sp.clarify or /sp.plan for Bronze Tier
- Reflection: Scoped non-goals carefully to avoid scope creep into Silver/Gold tier features

## Evaluation notes (flywheel)

- Failure modes observed: create-new-feature.sh created a separate branch that conflicted with user's manually created Bronze_Tier branch — resolved by renaming
- Graders run and results (PASS/FAIL): Checklist PASS (all items)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Run /sp.plan to generate implementation plan
