---
id: 10
title: Specify Silver Tier Functional Assistant
stage: spec
date: 2026-02-14
surface: agent
model: claude-opus-4-6
feature: 002-silver-tier
branch: 002_Silver_Tier
user: owner
command: /sp.specify
labels: ["silver-tier", "spec", "autonomous-planning", "linkedin", "mcp", "scheduling"]
links:
  spec: specs/002-silver-tier/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/002-silver-tier/spec.md
  - specs/002-silver-tier/checklists/requirements.md
tests:
  - Specification quality checklist (14/14 items passed)
---

## Prompt

Silver Tier: Functional Assistant for Digital FTE"

Intent:
To evolve the Digital FTE from a "perception-only" system (Bronze) into a proactive "Action-Oriented" assistant. The goal is to implement autonomous reasoning, business marketing automation, and secure external tool execution using a Human-in-the-Loop (HITL) safety layer.

Success Evals (SMART):
1. Reasoning Autonomy: 100% of triggers detected in the /Needs_Action folder must result in the autonomous creation of a structured 'Plan.md' file in the /Vault/Plans/ directory.
2. LinkedIn Sales Engine: Autonomously generate 3 high-quality, sales-focused LinkedIn post drafts per week (Mon/Wed/Fri) based on trending industry topics detected via sources defined in the Company_Handbook.md.
3. Action Layer (MCP): Successfully configure and use at least one external MCP server (e.g., email-mcp) to execute actions like drafting or sending emails.
4. HITL Safeguard: 0% of sensitive actions (sending emails or publishing posts) shall be executed without a corresponding file appearing in the /Approved folder.
5. Scheduling: Establish an autonomous cadence using cron (Mac/Linux) or Task Scheduler (Windows) to trigger watchers and dashboard updates without manual intervention.
6. Audit Logging: Every action taken by the AI must be recorded in /Vault/Logs/YYYY-MM-DD.json with a timestamp, action type, and result (success/failure).

Constraints:
- Reusable Intelligence: All functionality must be implemented as Agent Skills within the '.claude/skills/' directory.
- Local-First Architecture: All business data and reasoning plans must remain within the local Obsidian vault.
- Credential Safety: API keys, tokens, and secrets must never be stored in the vault; use environment variables or a secure .env file.

Non-Goals (Scope for Gold Tier):
- Managing LinkedIn comment replies or engagement tracking (V1 is strictly post creation).
- Integration with Odoo accounting or secondary social platforms (Facebook/Instagram/X).
- Multi-step autonomous loops without human checkpoints (Ralph Wiggum loops).

## Response snapshot

Created Silver Tier feature specification at `specs/002-silver-tier/spec.md` with:
- 4 user stories (Autonomous Planning P1, LinkedIn Engine P2, MCP Actions P3, Scheduled Cadence P4)
- 14 functional requirements mapping to the 6 SMART success evals
- 7 measurable success criteria (technology-agnostic)
- 6 edge cases documented
- Assumptions and non-goals clearly bounded
- Quality checklist: 14/14 items passed

Key observations: 4 Silver Tier skills already exist (autonomous-planning, linkedin-automation, mcp-action, schedule-management). The /Plans/ folder needs a constitutional amendment (v1.2.0) to formalize.

## Outcome

- ✅ Impact: Silver Tier spec created — defines the full "Action-Oriented" evolution from Bronze perception-only to autonomous planning + marketing + MCP execution + scheduling
- 🧪 Tests: Quality checklist 14/14 passed; zero NEEDS CLARIFICATION markers
- 📁 Files: spec.md + requirements checklist created in specs/002-silver-tier/
- 🔁 Next prompts: `/sp.clarify` to validate edge cases, then `/sp.plan` to generate implementation plan
- 🧠 Reflection: User provided exceptionally detailed SMART criteria which eliminated all ambiguity. Existing skills aligned perfectly with spec requirements.

## Evaluation notes (flywheel)

- Failure modes observed: Branch naming mismatch (002_Silver_Tier vs 002-silver-tier) — handled by skipping create-new-feature.sh
- Graders run and results (PASS/FAIL): Quality checklist PASS (14/14)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Test /sp.clarify on this spec to validate completeness before planning
