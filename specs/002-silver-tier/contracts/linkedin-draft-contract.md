# LinkedIn Post Draft Contract

Every LinkedIn post draft created by `linkedin-automation-skill` in `/Pending_Approval/` MUST conform to this contract.

## Filename

```
linkedin-YYYYMMDD-NNN.md
```
- `YYYYMMDD` = date the draft was created
- `NNN` = three-digit daily counter (001, 002, ...)

## Format

Uses the post scaffold template from `linkedin-automation-skill/assets/post-scaffold.md`.

## Required YAML Fields

| Field | Type | Validation |
|---|---|---|
| `id` | string | Must match filename without `.md` |
| `trending_topic` | string | Non-empty |
| `topic_source` | string | Where the topic was found |
| `business_angle` | string | Connection to owner's services |
| `sensitivity_flags` | array | Must include `reputational` and `external` |
| `status` | enum | `pending_approval` |
| `created` | string | ISO 8601 with timezone |
| `word_count` | integer | 150-300 |

## Body Sections

1. **Original Research** — topic, source, business angle
2. **Draft Post** — the actual LinkedIn post content
3. **Hashtags** — 3-5 CamelCase hashtags
4. **Posting Schedule** — suggested day and time
5. **Quality Compliance** — checklist of handbook/quality criteria
6. **Action Required** — approve/edit/reject instructions

## Quality Gates

- 150-300 words
- 3-5 CamelCase hashtags
- Zero forbidden phrases (per Company_Handbook.md)
- Zero direct sales pitches
- Zero fabricated statistics
- Professional tone, no slang or clickbait
- Clear CTA at end
