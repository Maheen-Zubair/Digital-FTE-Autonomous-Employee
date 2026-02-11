---
name: message-triage-reply
description: Triage inbound messages from Gmail and WhatsApp watchers, classify intent, draft handbook-compliant replies, and route through human approval. This skill should be used when files exist in /Needs_Action/ that need processing, or when the user asks to process, triage, or reply to incoming messages.
---

# Message Triage & Reply

## Purpose

Process inbound message files dropped by Gmail/WhatsApp watchers into `/Needs_Action/`, classify their intent, draft context-appropriate replies following the Company Handbook, and write structured output files to `/Pending_Approval/` for human review before sending.

## Trigger Conditions

Invoke this skill when:
- Files exist in `/Needs_Action/` directory
- The user asks to process, triage, or reply to incoming messages
- The Ralph Wiggum loop detects pending inbound messages

---

## Workflow

Execute these steps in order for each `.md` file found in `/Needs_Action/`:

### Step 1: Scan

Glob `/Needs_Action/*.md` to find all pending inbound message files. If no files exist, report "No messages to process" and exit.

### Step 2: Parse

For each file, extract:
- **YAML frontmatter** — all fields between the opening and closing `---` delimiters
- **Message body** — all content below the closing `---` delimiter

### Step 3: Validate

Verify these required fields exist in the frontmatter:
- `id` (string, format: `msg-YYYYMMDD-NNN`)
- `channel` (string, one of: `gmail`, `whatsapp`)
- `sender` (string, email or phone)
- `received` (string, ISO 8601 datetime)

**On validation failure**: Skip the file, log a warning with the filename and missing fields, continue to the next file. Do not crash or halt processing.

### Step 4: Classify Intent

Read [references/intent-taxonomy.md](./references/intent-taxonomy.md) to load the current intent categories.

Match the message body against intent descriptions and example triggers:
1. Compare the message body against each intent's description and example triggers.
2. Select the single most specific matching intent.
3. Assign a confidence level: `High`, `Medium`, or `Low`.
4. If no intent matches, classify as `custom` with confidence `Low` and add the `unsure` sensitivity flag.

When a message could match multiple intents, prefer the more specific one (e.g., `invoice_request` over `general_business`).

### Step 5: Read Company Handbook

Load `Company_Handbook.md` from the project root.

**If the file is missing or empty**: Refuse to draft a reply. Log an error: "Company_Handbook.md is missing or empty — cannot draft compliant replies." Write a minimal output file to `/Pending_Approval/` with status `handbook_missing` and skip the draft reply section. Continue to the next file.

Extract from the handbook:
- **Communication Tone** — default tone, channel-specific adjustments, forbidden phrases, required sign-offs
- **Response Time Policy** — acknowledgment windows per channel
- **Business Policies** — relevant policy section matching the classified intent (Financial, Legal, Support, Sales)
- **Reply Guidelines** — intent-specific template or guidelines if available
- **Personal Communication** — tone and boundaries for personal intents

### Step 6: Check Sensitivity

Read [references/sensitivity-rules.md](./references/sensitivity-rules.md) to load the current sensitivity rules.

Apply sensitivity flags:
1. `external` — if the reply is to anyone other than the owner
2. `financial` — if the intent is `invoice_request`, `payment_followup`, or `sales_inquiry`, OR if the body contains financial keywords
3. `legal` — if the body contains legal keywords (`contract`, `NDA`, `agreement`, `compliance`, `terms`, `liability`)
4. `unsure` — if intent confidence is `Low`

**v1 routing**: ALL replies route to `/Pending_Approval/` regardless of sensitivity flags.

### Step 7: Draft Reply

Compose a reply following these rules:
1. **Tone**: Match the handbook's Communication Tone section. Adjust formality for channel (Gmail = more formal, WhatsApp = more casual).
2. **Content**: Follow the handbook's Reply Guidelines for the classified intent. If no specific guideline exists, use general business communication best practices.
3. **Forbidden phrases**: Do not use any phrases listed in the handbook's forbidden phrases list.
4. **Sign-off**: Use the required sign-off for the channel.
5. **Disclaimers**: Include any required disclaimers specified in the handbook for the intent category.
6. **Length**: Keep replies concise and action-oriented. State what will be done and by when.

### Step 8: Write Output

Load the reply scaffold template from [assets/reply-scaffold.md](./assets/reply-scaffold.md).

Fill all template placeholders:

| Placeholder | Source |
|---|---|
| `{{REPLY_ID}}` | Generate: `reply-YYYYMMDD-NNN` (match date from original, increment NNN) |
| `{{ORIGINAL_MESSAGE_ID}}` | From input file frontmatter `id` |
| `{{CHANNEL}}` | From input file frontmatter `channel` |
| `{{RECIPIENT}}` | From input file frontmatter `sender` (we reply to the sender) |
| `{{RECIPIENT_NAME}}` | From input file frontmatter `sender_name` (or extract from sender) |
| `{{INTENT}}` | The classified intent key |
| `{{SENSITIVITY_FLAGS_YAML}}` | YAML list of applicable flags, e.g., `  - financial\n  - external` |
| `{{CREATED_ISO}}` | Current ISO 8601 timestamp |
| `{{SENDER_NAME}}` | From input file frontmatter `sender_name` |
| `{{SENDER}}` | From input file frontmatter `sender` |
| `{{CHANNEL_DISPLAY}}` | Human-readable channel name (e.g., "Gmail", "WhatsApp") |
| `{{RECEIVED_DISPLAY}}` | Human-readable date/time from frontmatter `received` |
| `{{ORIGINAL_BODY_QUOTED}}` | Message body, each line prefixed with `> ` |
| `{{INTENT_DISPLAY}}` | Human-readable intent name (e.g., "Invoice Request") |
| `{{INTENT_GROUP}}` | "Business" or "Personal" |
| `{{INTENT_SUBGROUP}}` | Category (e.g., "Financial", "Support", "Social") |
| `{{CONFIDENCE}}` | "High", "Medium", or "Low" |
| `{{SENSITIVITY_SUMMARY}}` | Human-readable summary of sensitivity flags |
| `{{DRAFT_REPLY}}` | The composed reply text from Step 7 |

Write the filled file to `/Pending_Approval/` with filename: `reply-YYYYMMDD-NNN.md`

Mark all Handbook Compliance checkboxes as checked (`[x]`) only if the corresponding rule was verified. Leave unchecked (`[ ]`) if verification was not possible.

### Step 8b: Invoke Approval Gate

After writing the reply file to `/Pending_Approval/`, invoke the `approval-request-requester` skill to formally register the approval request. Provide the following inputs:

| Input | Value |
|---|---|
| `action_type` | `external_reply` |
| `requesting_skill` | `message-triage-reply` |
| `proposed_action` | The draft reply text from Step 7 |
| `action_context` | Summary: "Inbound message [original_id] from [sender_name]. Intent: [intent_key]. Sensitivity: [flags]." |
| `original_message_id` | From input file frontmatter `id` |
| `urgency` | `urgent` if priority is urgent, otherwise `normal` |
| `expiry_hours` | `48` (default) |

This ensures every external reply passes through the HITL gate with full audit trail. The reply file already exists in `/Pending_Approval/` — the approval skill creates a parallel approval record for tracking.

**Note**: In v1 (Bronze Tier), ALL replies go through this gate regardless of sensitivity level. The approval file written in Step 8 already contains approve/reject instructions for the owner.

### Step 9: Log

After processing each file, output a summary line:

```
Processed: [original_id] | Intent: [intent_key] ([confidence]) | Sensitivity: [flags] | Output: /Pending_Approval/[filename]
```

After all files are processed, output a final summary:

```
Triage complete: [N] messages processed, [M] skipped, [K] errors
```

---

## Error Handling

| Condition | Action |
|---|---|
| No files in `/Needs_Action/` | Report "No messages to process", exit cleanly |
| Missing required YAML fields | Skip file, log warning with filename and missing fields |
| Unknown/unmatched intent | Classify as `custom`, set confidence to `Low`, add `unsure` flag |
| `Company_Handbook.md` missing or empty | Refuse to draft reply, write minimal output with `handbook_missing` status |
| Malformed YAML frontmatter | Skip file, log warning |
| Multiple files | Process each independently, one output per input |

---

## Watcher File Contract (Input)

Every file in `/Needs_Action/` must follow this format:

```markdown
---
id: msg-YYYYMMDD-NNN
channel: gmail | whatsapp
sender: john@example.com
sender_name: John Smith
received: 2026-02-09T10:30:00Z
subject: "Invoice Request for January"
thread_id: thread-abc123
priority: normal | urgent
attachments:
  - filename: invoice-jan.pdf
    type: application/pdf
---

Message body content here.
```

**Required fields**: `id`, `channel`, `sender`, `received`
**Optional fields**: `sender_name`, `subject`, `thread_id`, `priority`, `attachments`

---

## File References

| Resource | Path | Purpose |
|---|---|---|
| Intent Taxonomy | `references/intent-taxonomy.md` | Configurable intent categories for classification |
| Sensitivity Rules | `references/sensitivity-rules.md` | Configurable sensitivity flags and routing logic |
| Reply Scaffold | `assets/reply-scaffold.md` | Template for `/Pending_Approval/` output files |
| Company Handbook | `Company_Handbook.md` (project root) | Tone, policies, and reply guidelines |

---

## Folder Convention

```
/Needs_Action/       ← Watchers drop inbound message files here (INPUT)
/Pending_Approval/   ← Skill writes draft replies here for HITL review (OUTPUT)
/Approved/           ← Human moves approved items here (triggers send)
/Done/               ← Completed messages archived here
```
