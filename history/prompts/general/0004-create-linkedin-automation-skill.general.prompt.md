---
id: 11
title: Create LinkedIn Automation Skill
stage: general
date: 2026-02-11
surface: agent
model: claude-opus-4-6
feature: none
branch: 001_Bronze_Tier
user: owner
command: skill-creation
labels: ["linkedin", "skill", "silver-tier", "social-media", "sales"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/engineering/linkedin-automation-skill/SKILL.md
  - .claude/skills/engineering/linkedin-automation-skill/references/industry-sources.md
  - .claude/skills/engineering/linkedin-automation-skill/references/content-guidelines.md
  - .claude/skills/engineering/linkedin-automation-skill/assets/post-scaffold.md
tests:
  - Verified YAML frontmatter includes name, description, version (1.0.0)
  - Verified 9-step workflow with approval gate integration
  - Verified quality criteria (10 checks) and banned content patterns
  - Verified example trending topic with sample post output
  - Verified handbook compliance (HITL, forbidden phrases, pricing, competitors)
---

## Prompt

I want to create a new Agent Skill called 'linkedin-automation-skill'.
Purpose: This skill is for the Silver Tier of my Digital FTE. It should autonomously identify trending business topics, write engaging LinkedIn posts to generate sales, and prepare them for scheduling.
Please help me build a SKILL.md file that includes:
1. YAML Frontmatter: name, description, and version (1.0.0).
2. When to Use: When the system needs to maintain social presence or when a new business opportunity/trending topic is detected.
3. Process Steps (The Reasoning Loop):
    - Scan industry sources for trending topics.
    - Connect the topic to our core business services.
    - Draft a post with a professional yet 'hooky' tone.
    - Include a clear Call-to-Action (CTA) and 3-5 relevant hashtags.
4. Output Format: The draft post content and a suggested posting time.
5. Quality Criteria: Must be professional, no 'spammy' language, and must align with our Company_Handbook.md standards.
6. Example: Show a sample trending topic input and the resulting sales-focused post.

## Response snapshot

Created the complete linkedin-automation-skill with 4 files:

1. **SKILL.md** (main skill): 9-step workflow — Load Business Context, Identify Trending Topic, Connect to Business Services, Draft Post, Generate Hashtags, Suggest Posting Time, Write Output, Invoke Approval Gate, Log. Includes version 1.0.0, quality criteria (10 checks), banned content patterns, scheduling integration (Mon/Wed/Fri cadence), full example with trending topic and resulting post.

2. **references/industry-sources.md**: Configurable source lists organized by industry (General Business, Technology, Finance, Marketing) with query patterns. Auto-detects from Company_Handbook.md industry field.

3. **references/content-guidelines.md**: Post structure (Hook/Body/CTA/Hashtags), tone spectrum, banned words/patterns, LinkedIn algorithm considerations, content pillars (Thought Leadership Mon, How-To Wed, Story Fri).

4. **assets/post-scaffold.md**: Template for /Pending_Approval/ output with YAML frontmatter, quality checklist (10 items), and approve/edit/reschedule/reject actions.

## Outcome

- Impact: Silver Tier LinkedIn skill fully designed — ready for integration with Company Handbook and scheduling loop
- Tests: Structure follows existing skill patterns (message-triage-reply, dashboard-update), HITL gate wired via approval-request-requester
- Files: 4 files created
- Next prompts: Populate Company_Handbook.md §Company Identity for branded posts, test with a manual invocation, integrate with Ralph Wiggum scheduler
- Reflection: Followed existing skill conventions closely. Asked 4 clarifying questions that shaped key decisions (auto-detect sources, both trigger modes, 3x/week cadence, post-only scope).

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual structure review PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Test the skill by asking Claude to draft a sample post using it
