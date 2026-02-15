---
id: 13
title: Create Schedule Management Skill
stage: general
date: 2026-02-11
surface: agent
model: claude-opus-4-6
feature: none
branch: 002_Silver_Tier
user: owner
command: skill-creation
labels: ["scheduling", "skill", "silver-tier", "cron", "task-scheduler", "cadence"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/engineering/schedule-management-skill/SKILL.md
  - .claude/skills/engineering/schedule-management-skill/references/schedule-registry.md
  - .claude/skills/engineering/schedule-management-skill/assets/schedule-scaffold.md
tests:
  - Verified 6-step scheduling loop (Inventory, Define Frequency, Generate Config, Verify, Write Output, Deploy)
  - Verified SMART quality criteria (10 checks)
  - Verified full CEO Briefing example with cron + PowerShell + verification
  - Verified overlap analysis and SLA compliance checks
  - Verified platform-aware generation (cron + Task Scheduler)
  - Verified no hardcoded paths (env vars only)
---

## Prompt

Create a schedule-management-skill for orchestrating the Digital FTE's operational cadence. Manage recurring tasks via cron (Linux/Mac) or Task Scheduler (Windows). Include inventory, frequency definition, config generation, overlap verification, SMART quality criteria, error recovery, and a Monday Morning CEO Briefing example.

## Response snapshot

Created the complete schedule-management-skill with 3 files:

1. **SKILL.md**: 6-step Scheduling Loop — Inventory Tasks (scan skills, load registry, check handbook/goals), Define Frequency (frequency rules per task type, business hours awareness, time slot staggering), Generate Configuration (platform detection, env vars, cron + PowerShell formats, lockfile pattern, error recovery settings), Verification (overlap analysis, SLA compliance, dry run, resource estimation), Write Output (scaffold + approval gate), Deploy (post-approval installation + verification). Includes 10 SMART quality criteria, full default schedule (10 tasks), and CEO Briefing example with both cron and PowerShell configs.

2. **references/schedule-registry.md**: Registry of 10 recurring tasks (Gmail watchers, dashboard, overdue check, LinkedIn x3, log rotation, security audit, CEO briefing) with status tracking and change log.

3. **assets/schedule-scaffold.md**: Template for /Pending_Approval/ output with task inventory, platform config, overlap analysis, SLA compliance, dry run, resource estimation, and approve/edit/partial-approve/reject actions.

## Outcome

- Impact: Silver Tier scheduling layer fully designed — platform-aware, overlap-safe, HITL-approved recurring task management
- Tests: Structure follows existing skill patterns, integrates with approval-request-requester and Company Handbook SLAs
- Files: 3 files created
- Next prompts: Set environment variables ($VAULT_PATH, $PYTHON_PATH), test with a single task deployment, configure Business_Goals.md
- Reflection: The staggering rules and overlap analysis add operational robustness. The lockfile pattern for cron prevents the common pitfall of overlapping long-running tasks.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual structure review PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Deploy the Gmail watcher schedule as a live test on the owner's Windows system
