---
id: 4
title: Clarify and Refine Company Handbook
stage: general
date: 2026-02-10
surface: agent
model: claude-opus-4-6
feature: none
branch: main
user: owner
command: /sp.clarify
labels: ["handbook", "clarification", "HITL", "SMART", "rules-of-engagement"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - Company_Handbook.md
tests:
  - Manual: Verify no unexplained TODO placeholders remain (only Company Identity deferred)
  - Manual: Verify all rules use MUST/MUST NOT language
  - Manual: Verify HITL Safety Gates table covers all sensitivity flags
  - Manual: Verify Error Protocols section has JSON log schema
  - Manual: Verify Accountability section defines log entry schema
---

## Prompt

/sp.clarify — Refine Company_Handbook.md using context7 reasoning protocol. Transform from general guide into strict "Rules of Engagement" manual for a Digital FTE. Analyze for: (1) Ambiguous terms, (2) Missing safety gates, (3) Operational logic alignment with folder structure, (4) Error protocols for graceful degradation. Success criteria: SMART rules, Communication Protocol section, Accountability section with JSON logging.

## Response snapshot

Asked 5 clarifying questions and integrated answers:
1. Company Identity → Deferred (owner will populate)
2. Invoicing terms → Net 30, bank transfer/PayPal, no discounts without approval
3. Business hours → Mon-Fri, 9:00 AM - 5:00 PM local timezone
4. Pricing disclosure → Never share; defer via call arrangement
5. Error retry strategy → No retries; log, notify owner, halt

Then performed full transformation adding 5 new structural sections:
- **Operational Logic**: Folder state machine table with read/write rules
- **Communication Protocol**: Gmail and WhatsApp tables with measurable standards (word limits, SLAs, attachment rules)
- **HITL Safety Gates**: 10-row table mapping every sensitive action to sensitivity flags
- **Error Protocols**: 5 error scenarios (watcher failure, 403, 500, malformed message, missing handbook) with JSON log schemas
- **Accountability**: JSON log entry schema, daily log file convention, append-only rules

Replaced all remaining vague language with MUST/MUST NOT. Resolved Legal, Support, and remaining Reply Guidelines TODOs with testable defaults. Only Company Identity TODOs remain (explicitly deferred by owner).

## Outcome

- Impact: Handbook transformed from placeholder-heavy guide into strict, SMART-testable Rules of Engagement
- Tests: Manual verification of MUST/MUST NOT language, JSON schemas, HITL gate coverage
- Files: 1 file modified (Company_Handbook.md — comprehensive rewrite)
- Next prompts: Owner populates Company Identity; build Monday Morning CEO Briefing skill; wire skills for end-to-end test
- Reflection: The clarification process surfaced that the handbook was fundamentally missing operational sections (error handling, logging, folder logic) that are critical for autonomous agent behavior

## Evaluation notes (flywheel)

- Failure modes observed: None — clean clarification and integration cycle
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Run message-triage-reply against the sample watcher file to verify handbook compliance checking works
