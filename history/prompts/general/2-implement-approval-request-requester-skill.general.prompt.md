---
id: 2
title: Implement Approval Request Requester Skill
stage: general
date: 2026-02-10
surface: agent
model: claude-opus-4-6
feature: none
branch: main
user: owner
command: implement
labels: ["skill", "HITL", "approval", "safety", "automation"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/engineering/approval-request-requester/SKILL.md
  - .claude/skills/engineering/approval-request-requester/references/action-types.md
  - .claude/skills/engineering/approval-request-requester/assets/approval-scaffold.md
  - Rejected/.gitkeep
tests:
  - Manual: Invoke skill with sample financial action and verify approval file in /Pending_Approval/
---

## Prompt

I want to create a reusable Agent Skill called 'Approval-Request-Requester'. This skill must implement the HITL (Human-in-the-Loop) pattern for sensitive actions.
My core requirements based on the Digital FTE architecture are:
1. Whenever a task involves financial commitments, legal matters, or external-facing replies, this skill must be triggered.
2. Instead of acting, you must draft an approval file in /Pending_Approval.
3. The file must clearly state: 'To Approve, move this file to /Approved folder'.
4. You must wait for the file to appear in /Approved before the orchestrator triggers the final action.

User decisions via clarifying questions:
- Scope: General-purpose HITL gate for ANY sensitive action (not just replies)
- File naming: approval-YYYYMMDD-NNN.md
- Rejection flow: Move to /Rejected/ folder for audit trail
- Metadata: Full audit trail (requesting_skill, original_message_id, urgency, expiry_hours, owner_notes, approval_timestamp, approved_by, changelog)

## Response snapshot

Created the approval-request-requester skill with:
1. **SKILL.md**: 7-step workflow (detect trigger, determine sensitivity, generate ID, fill scaffold, write file, notify, wait/poll pattern) with integration protocol and error handling.
2. **references/action-types.md**: 7 action categories (financial, legal, external, destructive, access, purchase, publish) with keyword triggers and 7 sensitivity flags.
3. **assets/approval-scaffold.md**: Full audit trail template with changelog, owner notes, and clear approve/reject/edit instructions.
4. **/Rejected/ folder**: New vault folder for rejection audit trail.

Used skill-creator guide (init_skill.py for scaffolding, then manual edit due to encoding issues on Windows).

## Outcome

- Impact: Created general-purpose HITL safety gate that any Digital FTE skill can invoke before sensitive actions
- Tests: Manual verification needed — invoke with sample financial action
- Files: 4 files created (SKILL.md, action-types.md, approval-scaffold.md, Rejected/.gitkeep)
- Next prompts: Wire message-triage-reply to invoke this skill; build orchestrator polling loop; end-to-end test
- Reflection: Separating the approval gate from message-triage-reply was the right call — it makes the HITL pattern reusable across all future skills

## Evaluation notes (flywheel)

- Failure modes observed: init_skill.py failed on Windows due to cp1252 encoding vs emoji/unicode chars — worked around by creating files manually
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Test integration between message-triage-reply and approval-request-requester
