---
id: 14
title: Create Autonomous Planning Skill
stage: general
date: 2026-02-11
surface: agent
model: claude-opus-4-6
feature: none
branch: 002_Silver_Tier
user: owner
command: skill-creation
labels: ["planning", "skill", "silver-tier", "sdd-ri", "decomposition", "reasoning"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/engineering/autonomous-planning-skill/SKILL.md
  - .claude/skills/engineering/autonomous-planning-skill/references/decomposition-patterns.md
  - .claude/skills/engineering/autonomous-planning-skill/assets/plan-scaffold.md
  - Plans/.gitkeep
tests:
  - Verified 7-step planning loop (Ingest, Context Alignment, Decomposition, Tool Selection, Safety Review, Write Output, Log)
  - Verified SMART quality criteria (11 checks)
  - Verified full WhatsApp invoice example with 8 decomposed steps
  - Verified risk scoring system (Low/Medium/High with point values)
  - Verified integration with mcp-action-skill, approval-request-requester, and message-triage-reply
  - Verified 6 decomposition patterns (invoice, meeting, support, sales, partnership, LinkedIn)
---

## Prompt

Create autonomous-planning-skill to transform raw inputs from /Needs_Action/ into structured Plan.md files. Include: ingest, context alignment (handbook + goals), task decomposition into atomic checkboxes, tool selection (MCP servers), safety review (HITL), SMART quality criteria with objective + success evals + explicit dependencies, and WhatsApp invoice example.

## Response snapshot

Created the complete autonomous-planning-skill with 3 files + 1 vault folder:

1. **SKILL.md**: 7-step Planning Loop — Ingest (parse trigger, classify complexity, define objective), Context Alignment (handbook check, business goals, precedent search), Task Decomposition (atomic steps with executor/input/output/dependency/sensitivity/HITL/time), Tool Selection (match to MCP registry, verify availability, tag non-tool steps), Safety Review (classify each step, insert HITL checkpoints, calculate risk score), Write Output (fill scaffold → /Plans/, approve high-risk plans), Log. Includes 11 SMART quality criteria, risk scoring (0-3 Low, 4-8 Medium, 9+ High), and full WhatsApp invoice example with 8 steps + dependency graph.

2. **references/decomposition-patterns.md**: 6 pre-defined patterns (Invoice Request, Meeting Request, Support Complaint, Sales Inquiry, Partnership Proposal, LinkedIn Post) with step-by-step tables including executors, sensitivity, and HITL flags.

3. **assets/plan-scaffold.md**: Template for /Plans/ output with YAML frontmatter, objective, success evals, context, steps, dependencies, tool requirements, risk assessment, timeline, and quality checklist.

4. **Plans/.gitkeep**: New vault folder for generated plans.

## Outcome

- Impact: Silver Tier planning layer fully designed — the "reasoning engine" that bridges perception (watchers) and action (MCP)
- Tests: Structure follows existing skill patterns, integrates with 4 other skills (message-triage-reply, approval-request-requester, mcp-action-skill, linkedin-automation-skill)
- Files: 4 files created
- Next prompts: Test with a sample /Needs_Action/ file, create Business_Goals.md for goal alignment
- Reflection: This completes the Perceive → Reason → Plan → Act loop. The decomposition patterns provide reusable templates that reduce planning time for common intents.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual structure review PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Test by placing a sample WhatsApp message in /Needs_Action/ and invoking the skill
