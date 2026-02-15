# Decomposition Patterns

> Pre-defined step patterns for common business intents. The
> autonomous-planning-skill uses these as starting templates when
> decomposing tasks. Customize patterns by adding or modifying entries.
>
> Each pattern lists the standard steps, their executors, sensitivity
> levels, and HITL requirements. The skill adapts these to the specific
> context of each request.

---

## Invoice Request

**Trigger**: Sender asks for an invoice for services rendered.

| Step | Action | Executor | Sensitivity | HITL |
|---|---|---|---|---|
| 1 | Identify client billing details | owner | none | no |
| 2 | Calculate invoice amount (line items, hours, rate, tax) | owner | financial | no |
| 3 | Generate invoice document (PDF) | skill or owner | none | no |
| 4 | Draft cover message with invoice attached | skill:message-triage-reply | external, financial | no |
| 5 | Route invoice + message for owner approval | skill:approval-request-requester | financial, external | **yes** |
| 6 | Send invoice via email/WhatsApp | mcp-action-skill | financial, external | no (pre-approved) |
| 7 | Acknowledge delivery to sender | skill:message-triage-reply | external | yes |
| 8 | Log all actions and archive to /Done/ | system | none | no |

---

## Meeting Request

**Trigger**: Sender wants to schedule a meeting.

| Step | Action | Executor | Sensitivity | HITL |
|---|---|---|---|---|
| 1 | Check owner availability (calendar or stated preferences) | calendar-mcp or owner | none | no |
| 2 | Propose 2-3 time slots to requester | skill:message-triage-reply | external | yes |
| 3 | Wait for sender confirmation | system (poll) | none | no |
| 4 | Create calendar event with confirmed time | mcp-action-skill → calendar-mcp | none | no |
| 5 | Send calendar invite to attendees | mcp-action-skill → email-mcp | external | yes |
| 6 | Log and archive | system | none | no |

---

## Support Complaint

**Trigger**: Sender reports an issue or complaint.

| Step | Action | Executor | Sensitivity | HITL |
|---|---|---|---|---|
| 1 | Acknowledge receipt within SLA | skill:message-triage-reply | external | yes |
| 2 | Classify issue severity (Tier 1/2/3) | skill:autonomous-planning-skill | none | no |
| 3 | Search knowledge base or past tickets for resolution | system | none | no |
| 4 | Draft resolution reply | skill:message-triage-reply | external | no |
| 5 | Route reply for approval | skill:approval-request-requester | external | **yes** |
| 6 | Send resolution reply | mcp-action-skill | external | no (pre-approved) |
| 7 | Schedule follow-up check (2 business days) | skill:schedule-management-skill | none | no |
| 8 | Log and archive | system | none | no |

---

## Sales Inquiry

**Trigger**: Sender asks about pricing, services, or availability.

| Step | Action | Executor | Sensitivity | HITL |
|---|---|---|---|---|
| 1 | Acknowledge interest within SLA | skill:message-triage-reply | external | yes |
| 2 | Note: MUST NOT share pricing (per handbook) | — | — | — |
| 3 | Offer to arrange a call | skill:message-triage-reply | external | yes |
| 4 | If sender accepts, schedule call | skill:schedule-management-skill | none | no |
| 5 | Notify owner to prepare pricing for the call | system → /Needs_Action/ | none | no |
| 6 | Log and archive | system | none | no |

---

## Partnership Proposal

**Trigger**: Sender proposes a business partnership or collaboration.

| Step | Action | Executor | Sensitivity | HITL |
|---|---|---|---|---|
| 1 | Acknowledge with professional interest | skill:message-triage-reply | external | yes |
| 2 | Request a one-pager or brief from sender | skill:message-triage-reply | external | yes |
| 3 | Wait for sender response | system (poll) | none | no |
| 4 | Summarize proposal for owner review | skill:autonomous-planning-skill | none | no |
| 5 | Route summary to owner for decision | /Pending_Approval/ | external | **yes** |
| 6 | Execute owner's decision (accept/decline/negotiate) | mcp-action-skill | external | no (pre-approved) |
| 7 | Log and archive | system | none | no |

---

## LinkedIn Post (from trending topic)

**Trigger**: Scheduled cadence or user request for a LinkedIn post.

| Step | Action | Executor | Sensitivity | HITL |
|---|---|---|---|---|
| 1 | Scan for trending topics | skill:linkedin-automation-skill | none | no |
| 2 | Connect topic to business services | skill:linkedin-automation-skill | none | no |
| 3 | Draft post with hook, body, CTA, hashtags | skill:linkedin-automation-skill | none | no |
| 4 | Route draft for owner approval | skill:approval-request-requester | reputational, external | **yes** |
| 5 | Publish to LinkedIn | mcp-action-skill → social-mcp | reputational, external | no (pre-approved) |
| 6 | Log and archive | system | none | no |

---

## Adding a New Pattern

To add a decomposition pattern:

1. Identify the triggering intent (match to intent-taxonomy.md)
2. List all steps from trigger to completion
3. For each step: assign executor, classify sensitivity, determine HITL need
4. Add the pattern to this file following the table format above
5. The skill will automatically use the new pattern for matching intents
