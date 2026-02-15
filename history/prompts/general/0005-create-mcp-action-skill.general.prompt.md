---
id: 12
title: Create MCP Action Skill
stage: general
date: 2026-02-11
surface: agent
model: claude-opus-4-6
feature: none
branch: 002_Silver_Tier
user: owner
command: skill-creation
labels: ["mcp", "skill", "silver-tier", "action-layer", "security", "hitl"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/engineering/mcp-action-skill/SKILL.md
  - .claude/skills/engineering/mcp-action-skill/references/mcp-tool-registry.md
  - .claude/skills/engineering/mcp-action-skill/assets/execution-log-scaffold.md
tests:
  - Verified 5-step action loop (Identify, Verify Tooling, Security/HITL, Payload Prep, Execution/Audit)
  - Verified 7 quality criteria (No Secrets, Traceability, HITL, Payload Verification, Audit, Fail-Safe, Handbook Compliance)
  - Verified full example with approved invoice email via email-mcp:send_email
  - Verified integration with approval-request-requester action-types.md
  - Verified log entry format extends log-entry-contract with task_id, mcp_tool, execution_ms
---

## Prompt

I want to create a new Agent Skill called 'mcp-action-skill'.
Purpose: This skill acts as the 'Action Layer' for my Digital FTE. It teaches the AI how to safely interact with external systems using Model Context Protocol (MCP) servers (like email-mcp, browser-mcp, or google-maps-mcp).
Quality Criteria: No Secrets (never log API keys, tokens, or passwords), Traceability (every action linked to a Task ID), Human-in-the-Loop (payments and public posts require /Approved/ signal).
Example: Processing an approved invoice email and sending it via email-mcp.

## Response snapshot

Created the complete mcp-action-skill with 3 files:

1. **SKILL.md** (main skill): 5-step Action Loop — Identify Required Action, Verify Tooling (check mcp.json + tool availability), Security & HITL Check (classify sensitivity, verify approval file in /Approved/, secret safety check), Payload Preparation (build params, cross-reference task goal, redact secrets), Execution & Audit (execute MCP call, handle success/failure, write log entry). Includes 7 quality criteria, full invoice email example, error handling table.

2. **references/mcp-tool-registry.md**: Registry of 5 MCP servers (email-mcp, browser-mcp, google-maps-mcp, calendar-mcp, social-mcp) with tool names, input schemas, auth methods, and per-tool sensitivity classifications.

3. **assets/execution-log-scaffold.md**: Template for structured execution reports with security checks, redacted payload, execution timing, and post-execution file movement.

## Outcome

- Impact: Silver Tier MCP Action Layer fully designed — single gateway for all external actions with security, HITL, and audit enforcement
- Tests: Structure follows existing skill patterns, integrates with approval-request-requester and log-entry-contract
- Files: 3 files created
- Next prompts: Configure mcp.json with first MCP server, test with a manual approval file workflow
- Reflection: This skill completes the "action" side of the pipeline — Bronze Tier built perception (watchers) and reasoning (triage), now Silver Tier adds execution (MCP actions).

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual structure review PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Test the skill by creating a mock approval file and walking through the action loop
