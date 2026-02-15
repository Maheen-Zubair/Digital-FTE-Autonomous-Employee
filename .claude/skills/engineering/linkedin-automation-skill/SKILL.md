---
name: linkedin-automation-skill
description: >
  Autonomously identify trending business topics, connect them to core services,
  and draft engaging LinkedIn posts for sales generation. This skill should be
  used when the system needs to maintain social media presence, when a new
  business opportunity or trending topic is detected, or on the scheduled
  Mon/Wed/Fri posting cadence. Outputs draft posts to /Pending_Approval/ for
  owner review before publishing. Post creation only — no comments or analytics
  in v1.
version: 1.0.0
---

# LinkedIn Automation Skill

## Purpose

Scan industry-relevant sources for trending topics, connect each topic to the
owner's core business services, and draft professional LinkedIn posts designed
to generate inbound sales interest. Every draft routes through `/Pending_Approval/`
for owner review before publishing — the Digital FTE MUST NOT publish directly.

Target cadence: **3 posts per week** (Monday, Wednesday, Friday).

## Trigger Conditions

Invoke this skill when:
- The user asks to create, draft, or schedule a LinkedIn post
- The Ralph Wiggum loop fires on the Mon/Wed/Fri posting schedule
- The user identifies a specific trending topic to write about
- A business opportunity, product launch, or industry event warrants a post

---

## Workflow

Execute these steps in order. Each invocation produces **one** draft post.
For batch generation (e.g., "draft this week's 3 posts"), invoke the skill
once per post.

### Step 1: Load Business Context

Read `Company_Handbook.md` from the project root.

**If the file is missing or empty**: Refuse to draft. Log an error:
"Company_Handbook.md is missing or empty — cannot draft brand-compliant posts."
Write a minimal output file to `/Pending_Approval/` with status
`handbook_missing` and exit.

Extract:
- **Company Identity** — name, tagline, mission, industry/domain
- **Communication Tone** — default tone, forbidden phrases
- **Sales policies** — pricing disclosure rules, competitor mention policy
- **Business Policies** — service offerings, value propositions

If Company Identity fields are still `TODO(OWNER)`:
- Use generic professional language (e.g., "our team", "we specialize in")
- MUST NOT fabricate a company name, tagline, or mission
- Flag the output with a note: "Company Identity not yet configured —
  post uses generic language. Populate Company_Handbook.md §Company Identity
  for branded posts."

### Step 2: Identify Trending Topic

Load the configurable source list from
[references/industry-sources.md](./references/industry-sources.md).

**Topic discovery approach** (in priority order):

1. **User-provided topic**: If the user specifies a topic, use it directly.
   Skip source scanning.
2. **Industry-specific scanning**: Use WebSearch to query each source in
   the industry sources list for trending topics from the last 7 days.
   Focus on the industry/domain from Company_Handbook.md §Company Identity.
3. **General business fallback**: If no industry is configured, scan general
   business trend sources (LinkedIn Trending, Google Trends, HBR).

**Topic selection criteria** (evaluate each candidate):

| Criterion | Weight | Description |
|---|---|---|
| Relevance | High | Topic connects to the owner's services or industry |
| Recency | High | Trending within the last 7 days |
| Engagement potential | Medium | Likely to spark comments and shares |
| Differentiation | Medium | Owner can offer a unique perspective |
| Controversy | Low | Mildly provocative is good; divisive is bad |

Select the **single best topic** from candidates. If multiple are equally
strong, prefer the one with the strongest connection to the owner's services.

### Step 3: Connect Topic to Business Services

Map the trending topic to the owner's core business:

1. Identify which service, product, or expertise area is most relevant
2. Determine the **angle**: How does this topic affect the owner's clients?
3. Define the **value bridge**: What insight can the owner uniquely provide?
4. Extract a **lesson or takeaway** that positions the owner as a thought leader

**Rules**:
- MUST NOT directly sell or pitch in the post body — lead with value
- MUST NOT mention specific pricing (per Company_Handbook.md §Sales)
- MUST NOT name or disparage competitors (per Company_Handbook.md §Sales)
- The connection should feel natural, not forced

### Step 4: Draft the LinkedIn Post

Load content formatting rules from
[references/content-guidelines.md](./references/content-guidelines.md).

Compose the post following this structure:

```
[HOOK - 1-2 lines]        ← Pattern-interrupt opening that stops the scroll
                           ← (blank line for readability)
[BODY - 3-8 lines]        ← Value-driven content: insight, story, or data
                           ← Use short paragraphs (1-3 sentences each)
                           ← Include line breaks for mobile readability
                           ← One concrete example, stat, or mini-story
                           ← (blank line)
[CTA - 1-2 lines]         ← Clear call-to-action (question, invitation, offer)
                           ← (blank line)
[HASHTAGS - 3-5 tags]     ← Mix of broad (#Leadership) and niche (#YourIndustry)
```

**Tone requirements**:
- Professional yet conversational — write like a respected peer, not a brand
- "Hooky" opening — use curiosity gaps, counterintuitive statements, or
  bold claims backed by the post body
- Action-oriented — every post should move the reader toward engagement
- Authentic — share genuine insight, not generic platitudes
- Follow all forbidden phrase rules from Company_Handbook.md

**Post length**: 150-300 words (LinkedIn algorithm favors this range).

**Formatting rules**:
- Use line breaks liberally — dense paragraphs lose mobile readers
- Emojis: maximum 2 per post, only if they add meaning (not decoration)
- No ALL CAPS except for one-word emphasis (e.g., "This is NOT optional")
- No excessive exclamation marks (maximum 1 per post)

### Step 5: Generate Hashtags

Select 3-5 hashtags following this mix:

| Type | Count | Examples |
|---|---|---|
| Broad reach | 1-2 | #Leadership, #Innovation, #Business |
| Industry-specific | 1-2 | Based on Company_Handbook.md industry |
| Topic-specific | 1 | Related to the trending topic |

**Rules**:
- Use CamelCase for multi-word hashtags (#DigitalTransformation not #digitaltransformation)
- MUST NOT use banned or controversial hashtags
- MUST NOT use more than 5 hashtags (appears spammy)
- MUST NOT use #FollowForFollow, #Like4Like, or engagement-bait tags

### Step 6: Suggest Posting Time

Recommend an optimal posting time based on LinkedIn engagement data:

| Day | Optimal Windows (Local Timezone) |
|---|---|
| Monday | 8:00-10:00 AM |
| Tuesday | 8:00-10:00 AM |
| Wednesday | 9:00-11:00 AM or 12:00-1:00 PM |
| Thursday | 8:00-10:00 AM |
| Friday | 8:00-10:00 AM |

Determine the next available posting slot based on:
1. Current day and time
2. The Mon/Wed/Fri cadence (skip already-posted days if tracked)
3. Default to the next available window

### Step 7: Write Output

Load the post scaffold template from
[assets/post-scaffold.md](./assets/post-scaffold.md).

Fill all placeholders:

| Placeholder | Source |
|---|---|
| `{{POST_ID}}` | Generate: `linkedin-YYYYMMDD-NNN` |
| `{{TRENDING_TOPIC}}` | The selected topic from Step 2 |
| `{{TOPIC_SOURCE}}` | Where the topic was found (e.g., "Google Trends", "User-provided") |
| `{{BUSINESS_ANGLE}}` | The service/expertise connection from Step 3 |
| `{{SENSITIVITY_FLAGS_YAML}}` | `  - reputational\n  - external` (always) |
| `{{CREATED_ISO}}` | Current ISO 8601 timestamp |
| `{{POST_CONTENT}}` | The full drafted post from Step 4 |
| `{{HASHTAGS}}` | The generated hashtags from Step 5 |
| `{{SUGGESTED_TIME}}` | The recommended posting time from Step 6 |
| `{{SUGGESTED_DAY}}` | The recommended day |
| `{{WORD_COUNT}}` | Actual word count of the post body |

Write the filled file to `/Pending_Approval/` with filename:
`linkedin-YYYYMMDD-NNN.md`

### Step 8: Invoke Approval Gate

After writing the post file, invoke the `approval-request-requester` skill
to formally register the approval request:

| Input | Value |
|---|---|
| `action_type` | `public_publishing` |
| `requesting_skill` | `linkedin-automation-skill` |
| `proposed_action` | The full post content from Step 4 |
| `action_context` | "LinkedIn post draft based on trending topic: [topic]. Business angle: [angle]. Suggested posting: [day] at [time]." |
| `original_message_id` | `null` (no inbound message triggered this) |
| `urgency` | `normal` |
| `expiry_hours` | `72` (3 days — allows time for scheduling) |

This ensures every LinkedIn post passes through the HITL gate with full
audit trail. The post file in `/Pending_Approval/` contains approve/edit/reject
instructions for the owner.

### Step 9: Log

Log the action to `/Logs/YYYY-MM-DD.json`:

```json
{
  "timestamp": "ISO-8601",
  "action_id": "linkedin-YYYYMMDD-NNN",
  "event": "post_drafted",
  "requesting_skill": "linkedin-automation-skill",
  "action_type": "public_publishing",
  "channel": "linkedin",
  "sensitivity_flags": ["reputational", "external"],
  "approval_status": "pending",
  "outcome": "success",
  "details": "LinkedIn post drafted on topic: [topic]. Output: /Pending_Approval/linkedin-YYYYMMDD-NNN.md"
}
```

Output a summary:

```
LinkedIn post drafted:
  Topic: [trending topic]
  Angle: [business connection]
  Post: /Pending_Approval/linkedin-YYYYMMDD-NNN.md
  Suggested: [Day] at [Time]
  Status: Awaiting owner approval
```

---

## Quality Criteria

Every drafted post MUST satisfy ALL of the following before writing to
`/Pending_Approval/`:

| # | Criterion | Check |
|---|---|---|
| 1 | Professional tone | No slang, no clickbait, no hype words ("revolutionary", "game-changing", "insane") |
| 2 | No spammy language | No ALL CAPS sentences, no excessive emojis, no engagement bait |
| 3 | Handbook-compliant | No forbidden phrases, no pricing disclosure, no competitor names |
| 4 | Value-first | Post leads with insight or value, not a sales pitch |
| 5 | Clear CTA | Post ends with a specific call-to-action |
| 6 | Proper length | 150-300 words |
| 7 | Hashtag count | Exactly 3-5 hashtags, CamelCase |
| 8 | Mobile-friendly | Short paragraphs, line breaks between sections |
| 9 | Brand-aligned | Tone matches Company_Handbook.md §Communication Tone |
| 10 | Factually grounded | No fabricated statistics or unverifiable claims |

---

## Example

### Input: Trending Topic

**Topic**: "AI agents are replacing SaaS dashboards — businesses now ask
questions in plain English instead of navigating complex UIs"
**Source**: LinkedIn Trending + HBR article
**Industry**: Technology / Software Development (from Company_Handbook.md)

### Output: Draft Post

```
Most SaaS dashboards will be obsolete within 3 years.

Not because dashboards are bad — but because asking a question
is faster than navigating five menus to find an answer.

AI agents are changing how businesses interact with their own data.
Instead of training teams on complex UIs, companies are deploying
agents that understand plain English:

"What were our top 3 revenue sources last quarter?"
"Flag any invoices overdue by more than 30 days."

The shift isn't about replacing software.
It's about replacing the friction between people and their tools.

The businesses moving fastest are the ones who stopped asking
"what tool should we buy?" and started asking
"what should our tools do for us?"

What's one repetitive task you wish you could just ask your
software to handle? Drop it in the comments.

#AIAgents #DigitalTransformation #FutureOfWork #Automation #Leadership
```

**Suggested posting**: Wednesday at 9:30 AM
**Word count**: 128 (within range after formatting)
**CTA**: Question that invites comments
**Business angle**: Positions owner's expertise in AI agent development

---

## Error Handling

| Condition | Action |
|---|---|
| `Company_Handbook.md` missing or empty | Refuse to draft, log error, write minimal output with `handbook_missing` status |
| Company Identity fields are TODO | Draft with generic language, add warning note to output |
| No trending topics found | Log warning, suggest the user provide a topic manually |
| WebSearch unavailable | Fall back to user-provided topic or general industry themes from references |
| Post exceeds 300 words | Trim to 300 words, prioritizing hook and CTA preservation |
| Post under 150 words | Expand body with an additional example or data point |

---

## Banned Content Patterns

The following patterns MUST NOT appear in any drafted post. These are
checked in addition to the Company_Handbook.md forbidden phrases.

| Pattern | Reason |
|---|---|
| Direct sales pitch ("Buy now", "Sign up today", "DM me for pricing") | Appears spammy, violates value-first principle |
| Fabricated statistics ("90% of businesses fail because...") | Unverifiable, damages credibility |
| Competitor names or comparisons | Violates Company_Handbook.md §Competitor Mention Policy |
| Specific pricing or rates | Violates Company_Handbook.md §Pricing Disclosure Rules |
| Engagement bait ("Like if you agree", "Share this with your network") | LinkedIn algorithm penalizes engagement bait |
| Humble-brag framing ("I'm humbled to announce...") | Perceived as inauthentic |
| Excessive self-promotion (>20% of post about the owner) | Value-first principle — lead with insight |
| Unverified claims without citation | Factual grounding criterion |

---

## Scheduling Integration

### Cadence: 3 Posts Per Week (Mon / Wed / Fri)

When invoked by the Ralph Wiggum loop or scheduler:

1. Check `/Pending_Approval/` and `/Done/` for `linkedin-YYYYMMDD-*.md`
   files from the current week (Monday to Sunday).
2. Count how many posts have already been drafted this week.
3. If fewer than 3, draft a post for the next available slot
   (Monday → Wednesday → Friday).
4. If 3 posts already exist for this week, report:
   "Weekly LinkedIn cadence met (3/3 posts). Next post due: Monday."

### Week Boundary

A "week" runs Monday 00:00 to Sunday 23:59 local timezone.

---

## File References

| Resource | Path | Purpose |
|---|---|---|
| Industry Sources | `references/industry-sources.md` | Configurable list of trend-scanning sources |
| Content Guidelines | `references/content-guidelines.md` | Post formatting rules, banned patterns, tone specs |
| Post Scaffold | `assets/post-scaffold.md` | Template for `/Pending_Approval/` output files |
| Company Handbook | `Company_Handbook.md` (project root) | Brand tone, policies, and identity |

---

## Folder Convention

```
/Pending_Approval/   ← Skill writes draft posts here for HITL review (OUTPUT)
/Approved/           ← Owner moves approved posts here (triggers scheduling/publishing)
/Rejected/           ← Owner moves rejected posts here (audit trail)
/Done/               ← Published posts archived here
/Logs/               ← JSON log entries for every draft action
```
