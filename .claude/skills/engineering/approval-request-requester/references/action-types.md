# Action Types

This file defines the configurable action categories that trigger the approval-request-requester skill. Add, remove, or modify entries to customize which actions require human approval. The skill reads this file dynamically at invocation time.

## Action Categories

| Action Type | Description | Trigger Conditions | Default Sensitivity Flags |
|---|---|---|---|
| `financial_commitment` | Any action involving money | Invoicing, pricing quotes, refunds, discounts, payment promises, budget approvals | `financial`, `external` |
| `legal_contractual` | Binding or compliance-related actions | NDA responses, contract signing, terms changes, regulatory submissions, compliance statements | `legal`, `external` |
| `external_reply` | Any outbound communication to non-owner | Email replies, WhatsApp messages, social media posts, client communications | `external` |
| `data_destructive` | Irreversible data operations | File deletion, database drops, account deactivation, record purging | `destructive` |
| `access_change` | Permission or credential modifications | Granting/revoking access, API key rotation, password resets, role changes | `security` |
| `purchase_order` | Procurement or spending actions | Buying subscriptions, ordering supplies, booking services | `financial` |
| `public_publish` | Making content publicly visible | Blog posts, social media, press releases, documentation updates | `external`, `reputational` |

## Keyword Triggers (Supplementary)

When any of these keywords appear in the action context (case-insensitive), the approval gate activates regardless of explicit action type:

### Financial Keywords
```
payment, invoice, refund, discount, pricing, cost, budget,
purchase, subscription, fee, charge, expense, revenue
```

### Legal Keywords
```
contract, NDA, agreement, legal, compliance, terms, liability,
guarantee, indemnity, warranty, penalty, regulation
```

### Destructive Keywords
```
delete, remove, drop, purge, destroy, revoke, deactivate,
terminate, cancel, wipe
```

## Custom Action Types

To add a custom action type, append a row to the table above with:
- A unique `action_type` key (snake_case)
- A human-readable description
- Specific trigger conditions
- One or more sensitivity flags from the available set

## Available Sensitivity Flags

| Flag | Meaning |
|---|---|
| `financial` | Involves money or financial commitments |
| `legal` | Involves binding agreements or compliance |
| `external` | Visible to or affects people outside the owner |
| `destructive` | Irreversible data or system change |
| `security` | Affects access controls or credentials |
| `reputational` | Could affect public perception or brand |
| `unsure` | Requesting skill was uncertain whether approval is needed |
