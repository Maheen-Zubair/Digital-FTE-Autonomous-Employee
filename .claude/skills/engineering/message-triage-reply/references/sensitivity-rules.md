# Sensitivity Rules

This file defines the configurable sensitivity and routing rules used by the message-triage-reply skill. Modify these rules to control which messages require human approval before sending.

## Rule Categories

| Rule | Scope | Examples |
|---|---|---|
| **External-facing reply** | ALL replies to anyone outside the owner | Every drafted reply (maximum HITL safety) |
| **Financial commitment** | Money-related actions | Invoicing, pricing, refunds, discounts, payment promises |
| **Legal / contractual** | Binding or compliance-related | NDAs, agreements, terms changes, regulatory responses |

## Keyword Triggers (Supplementary)

When any of these keywords appear in the message body (case-insensitive), add the corresponding sensitivity flag:

```
payment, invoice, refund, discount, pricing, contract, NDA,
agreement, legal, compliance, terms, liability, guarantee,
commitment, deadline, penalty
```

## Routing Logic

```
IF reply is external-facing → route to /Pending_Approval (always)
IF intent matches financial OR legal category → route to /Pending_Approval
IF message body contains sensitivity keywords → route to /Pending_Approval
ELSE → route to /Pending_Approval (default-safe in v1)
```

### v1 Policy

ALL replies route to `/Pending_Approval/`. This is the maximum-safety default. As trust is established, the owner may relax rules to auto-send low-risk categories (e.g., social acknowledgments) by modifying this file.

## Sensitivity Flags

Apply one or more of these flags to each output file:

| Flag | When to Apply |
|---|---|
| `external` | Reply is to anyone outside the owner |
| `financial` | Intent or keywords relate to money, invoicing, pricing, refunds |
| `legal` | Intent or keywords relate to contracts, NDAs, compliance, liability |
| `unsure` | Intent classification confidence is low |
