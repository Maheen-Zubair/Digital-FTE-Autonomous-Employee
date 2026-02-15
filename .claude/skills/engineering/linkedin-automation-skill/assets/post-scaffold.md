---
id: {{POST_ID}}
channel: linkedin
action_type: public_publishing
requesting_skill: linkedin-automation-skill
trending_topic: "{{TRENDING_TOPIC}}"
topic_source: {{TOPIC_SOURCE}}
business_angle: "{{BUSINESS_ANGLE}}"
content_pillar: {{CONTENT_PILLAR}}
sensitivity_flags:
{{SENSITIVITY_FLAGS_YAML}}
status: pending_approval
suggested_post_day: {{SUGGESTED_DAY}}
suggested_post_time: {{SUGGESTED_TIME}}
word_count: {{WORD_COUNT}}
created: {{CREATED_ISO}}
---

## Trending Topic

**Topic**: {{TRENDING_TOPIC}}
**Source**: {{TOPIC_SOURCE}}
**Detected**: {{CREATED_ISO}}

## Business Connection

**Angle**: {{BUSINESS_ANGLE}}
**Content Pillar**: {{CONTENT_PILLAR}}

## Draft Post

{{POST_CONTENT}}

{{HASHTAGS}}

## Scheduling

- **Suggested Day**: {{SUGGESTED_DAY}}
- **Suggested Time**: {{SUGGESTED_TIME}} (local timezone)
- **Reason**: {{SCHEDULING_REASON}}

## Quality Checklist

- [ ] Professional tone — no hype words or slang
- [ ] No spammy language — no ALL CAPS, excessive emojis, or engagement bait
- [ ] Handbook-compliant — no forbidden phrases, no pricing, no competitor names
- [ ] Value-first — post leads with insight, not a sales pitch
- [ ] Clear CTA — single call-to-action at the end
- [ ] Proper length — 150-300 words
- [ ] Hashtags — 3-5 tags in CamelCase
- [ ] Mobile-friendly — short paragraphs with line breaks
- [ ] Brand-aligned — matches Company_Handbook.md tone
- [ ] Factually grounded — no fabricated statistics

## Action Required

- [ ] **Approve** — publish as-is at the suggested time
- [ ] **Edit** — modify the post content, then approve
- [ ] **Reschedule** — change the posting day/time, then approve
- [ ] **Reject** — discard this post draft
