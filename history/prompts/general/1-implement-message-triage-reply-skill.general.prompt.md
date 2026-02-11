---
id: 1
title: Implement Message Triage Reply Skill
stage: general
date: 2026-02-10
surface: agent
model: claude-opus-4-6
feature: none
branch: main
user: owner
command: implement
labels: ["skill", "message-triage", "automation", "HITL"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/engineering/message-triage-reply/SKILL.md
  - .claude/skills/engineering/message-triage-reply/references/intent-taxonomy.md
  - .claude/skills/engineering/message-triage-reply/references/sensitivity-rules.md
  - .claude/skills/engineering/message-triage-reply/assets/reply-scaffold.md
  - Company_Handbook.md
  - Needs_Action/.gitkeep
  - Pending_Approval/.gitkeep
  - Approved/.gitkeep
  - Done/.gitkeep
  - Needs_Action/msg-20260209-001.md
tests:
  - Manual: Place sample watcher file in /Needs_Action/ and invoke skill to verify output
---

## Prompt

Implement the following plan:

# Plan: Message-Triage-Reply Agent Skill

## Context

**Problem**: The Digital FTE has no way to process incoming messages (Gmail, WhatsApp) that land in `/Needs_Action`. Without a reusable skill, every message requires manual reading, classification, and reply drafting — defeating the purpose of an autonomous employee.

**Outcome**: A reusable Agent Skill that Claude Code can invoke to read watcher files, classify intent, draft handbook-compliant replies, and route sensitive actions through human approval.

[Full plan provided with 11 sections covering skill location, folder convention, watcher file contract, intent taxonomy, sensitivity rules, pending approval file contract, company handbook structure, SKILL.md design, dependencies, risks, and verification plan.]

## Response snapshot

Implemented all artifacts for the message-triage-reply skill:

1. **Vault-level folders**: Created `/Needs_Action/`, `/Pending_Approval/`, `/Approved/`, `/Done/` with `.gitkeep` files.
2. **Skill directory**: `.claude/skills/engineering/message-triage-reply/` with `references/` and `assets/` subdirectories.
3. **SKILL.md**: Core 9-step workflow (scan, parse, validate, classify, read handbook, check sensitivity, draft, write, log) with error handling and file contracts.
4. **intent-taxonomy.md**: 7 business intents + 4 personal intents in configurable table format.
5. **sensitivity-rules.md**: 3 rule categories, keyword triggers, routing logic, v1 default-safe policy.
6. **reply-scaffold.md**: Template with all placeholders for `/Pending_Approval/` output files.
7. **Company_Handbook.md**: Full structure with real defaults and TODO markers for owner customization.
8. **Sample watcher file**: `msg-20260209-001.md` in `/Needs_Action/` for verification testing.

## Outcome

- ✅ Impact: Created complete message-triage-reply skill enabling the Digital FTE to process inbound messages with HITL safety
- 🧪 Tests: Sample watcher file created for manual verification
- 📁 Files: 10 files created across skill, vault folders, handbook, and test data
- 🔁 Next prompts: Populate Company_Handbook.md TODO sections with real content; Build Gmail/WhatsApp watchers; Run end-to-end test
- 🧠 Reflection: v1 routes ALL replies through /Pending_Approval for maximum safety — correct starting posture for an autonomous agent handling external communications

## Evaluation notes (flywheel)

- Failure modes observed: None — clean implementation of plan artifacts
- Graders run and results (PASS/FAIL): N/A (no automated graders for skill creation)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Invoke the skill against the sample watcher file to validate end-to-end flow
