# Intent Taxonomy

This file defines the configurable intent categories used by the message-triage-reply skill to classify inbound messages. Add, remove, or modify rows to customize classification behavior. The skill reads this file dynamically at invocation time — no code changes needed.

## Business Intents

| Intent Key | Description | Example Trigger |
|---|---|---|
| `invoice_request` | Request to create/send an invoice | "Can you send the invoice?" |
| `payment_followup` | Payment status, reminders, confirmations | "Has payment been received?" |
| `support_complaint` | Issue report, complaint, bug | "This isn't working, please fix" |
| `sales_inquiry` | Pricing, product info, availability | "What are your rates?" |
| `meeting_request` | Schedule, reschedule, cancel meetings | "Can we meet Thursday?" |
| `partnership_proposal` | Collaboration, JV, referral offers | "Let's partner on this project" |
| `general_business` | Catch-all for business messages | "Quick question about the project" |

## Personal Intents

| Intent Key | Description | Example Trigger |
|---|---|---|
| `social` | Friends, social invitations | "Let's grab coffee" |
| `family` | Family coordination | "Mom's birthday is next week" |
| `personal_errand` | Appointments, deliveries, admin | "Your package is arriving today" |
| `general_personal` | Catch-all for personal messages | "Hey, just checking in" |

## Extensibility

- Add new rows to either table to create new intent categories.
- Remove rows to disable recognition of specific intents.
- The `custom` catch-all always exists implicitly for any message that does not match a defined intent.
- When a message matches multiple intents, select the most specific one (e.g., `invoice_request` over `general_business`).
