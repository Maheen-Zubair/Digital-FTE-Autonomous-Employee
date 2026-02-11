---
id: 7
title: Plan Bronze Tier Foundation
stage: plan
date: 2026-02-10
surface: agent
model: claude-opus-4-6
feature: bronze-tier
branch: 001_Bronze_Tier
user: owner
command: /sp.plan
labels: ["bronze-tier", "plan", "architecture", "gmail-watcher", "dashboard", "pipeline"]
links:
  spec: specs/001-bronze-tier/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-bronze-tier/research.md
  - specs/001-bronze-tier/data-model.md
  - specs/001-bronze-tier/contracts/watcher-file-contract.md
  - specs/001-bronze-tier/contracts/log-entry-contract.md
  - specs/001-bronze-tier/quickstart.md
  - specs/001-bronze-tier/plan.md
  - CLAUDE.md
tests:
  - Constitution check: ALL 9 PASS
---

## Prompt

User executed /sp.plan for the Bronze Tier Foundation feature. Provided:
- Implementation strategy: 4 phases (Vault Infrastructure, Gmail Watcher, Dashboard Skill, HITL Gate)
- ADR candidates: Nerve Center structure, Watcher architecture, Agent Skills reuse, Context7 protocol
- Non-goals: no WhatsApp watcher, no auto-send, no Ralph Wiggum loops, no social media
- Constraints: Local-first, zero plaintext credentials, HITL for all external actions, no persistent daemon
- Success criteria: 50 emails/run under 60 seconds, all acceptance scenarios verified

## Response snapshot

Generated full architectural plan with 6 artifacts:

1. **research.md**: 5 research decisions — Gmail API patterns (via Context7 MCP), deduplication strategy, dashboard mechanism, watcher execution model, credential security
2. **data-model.md**: 4 entities (Watcher File, Approval File, Log Entry, Processed ID Record) with full schemas, lifecycles, state transitions, and relationships
3. **contracts/watcher-file-contract.md**: YAML frontmatter schema for `/Needs_Action/` files (msg-YYYYMMDD-NNN.md)
4. **contracts/log-entry-contract.md**: JSON schema for `/Logs/YYYY-MM-DD.json` daily log entries
5. **quickstart.md**: 8-step setup guide with verification checklist
6. **plan.md**: Constitution check (all pass), 4 ADRs, 4 implementation phases, risk analysis

Updated CLAUDE.md with tech context via update-agent-context.sh.

## Outcome

- Impact: Full architectural blueprint for Bronze Tier ready for task generation
- Tests: Constitution check passed all 9 principles
- Files: 7 files created/updated (6 spec artifacts + CLAUDE.md)
- Next prompts: /sp.tasks to generate implementation task list from the plan
- Reflection: Context7 MCP integration for Gmail API research was smooth — verified OAuth2 patterns and message list/get endpoints before designing the watcher

## Evaluation notes (flywheel)

- Failure modes observed: None — all artifacts generated cleanly
- Graders run and results (PASS/FAIL): Constitution gate PASS (9/9)
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Validate plan against spec requirements coverage before generating tasks
