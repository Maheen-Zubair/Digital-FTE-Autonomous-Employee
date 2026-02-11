---
id: {{REPLY_ID}}
original_message_id: {{ORIGINAL_MESSAGE_ID}}
channel: {{CHANNEL}}
recipient: {{RECIPIENT}}
recipient_name: {{RECIPIENT_NAME}}
intent: {{INTENT}}
sensitivity_flags:
{{SENSITIVITY_FLAGS_YAML}}
status: pending_approval
created: {{CREATED_ISO}}
---

## Original Message
> From: {{SENDER_NAME}} ({{SENDER}})
> Channel: {{CHANNEL_DISPLAY}}
> Received: {{RECEIVED_DISPLAY}}
>
> {{ORIGINAL_BODY_QUOTED}}

## Intent Analysis
- **Category**: {{INTENT_DISPLAY}} ({{INTENT_GROUP}} / {{INTENT_SUBGROUP}})
- **Confidence**: {{CONFIDENCE}}
- **Sensitivity**: {{SENSITIVITY_SUMMARY}}

## Draft Reply

{{DRAFT_REPLY}}

## Handbook Compliance
- [ ] Tone: Matches handbook guidelines (per Communication Tone)
- [ ] Turnaround: Acknowledged within policy (per Response Time Policy)
- [ ] No forbidden phrases used
- [ ] Required disclaimers included (if applicable)
- [ ] Channel-appropriate formality level

## Action Required
- [ ] **Approve** — send as-is
- [ ] **Edit** — modify draft then send
- [ ] **Reject** — discard this reply
