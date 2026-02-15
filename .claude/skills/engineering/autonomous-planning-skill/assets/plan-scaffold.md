---
id: {{PLAN_ID}}
source_message_id: {{SOURCE_MESSAGE_ID}}
channel: {{CHANNEL}}
sender: "{{SENDER}}"
sender_name: {{SENDER_NAME}}
intent: {{INTENT}}
complexity: {{COMPLEXITY}}
risk_score: {{RISK_SCORE}}
risk_level: {{RISK_LEVEL}}
objective: "{{OBJECTIVE}}"
goal_alignment: {{GOAL_ALIGNMENT}}
total_steps: {{TOTAL_STEPS}}
sensitive_steps: {{SENSITIVE_STEPS}}
hitl_checkpoints: {{HITL_CHECKPOINTS}}
tools_required:
{{TOOLS_YAML}}
created: {{CREATED_ISO}}
sla_deadline: {{SLA_DEADLINE}}
status: active
---

## Objective

{{OBJECTIVE}}

## Success Evals

{{SUCCESS_EVALS}}

## Context

- **Source**: {{SOURCE_MESSAGE_ID}} from {{SENDER_NAME}} via {{CHANNEL_DISPLAY}}
- **Received**: {{RECEIVED_DISPLAY}}
- **Deadline**: {{SLA_DEADLINE_DISPLAY}}
- **Handbook alignment**: {{HANDBOOK_ALIGNMENT}}
- **Goal alignment**: {{GOAL_ALIGNMENT_DETAIL}}
- **Precedent**: {{PRECEDENT}}

## Steps

{{PLAN_STEPS}}

## Dependencies

```
{{DEPENDENCY_GRAPH}}
```

## Tool Requirements

{{TOOL_REQUIREMENTS_TABLE}}

## Risk Assessment

| Factor | Count | Points |
|---|---|---|
{{RISK_TABLE_ROWS}}
| **Total** | | **{{RISK_SCORE}} ({{RISK_LEVEL}})** |

{{RISK_GUIDANCE}}

## Timeline

| Phase | Steps | Estimate |
|---|---|---|
{{TIMELINE_ROWS}}
| **Total** | | **{{TOTAL_ESTIMATE}}** |
| **SLA deadline** | | {{SLA_DEADLINE_DISPLAY}} |

## Quality Checklist

- [ ] Objective is a single clear sentence
- [ ] Success Evals are measurable (not vague)
- [ ] Every step is atomic (one action each)
- [ ] Dependencies are explicitly stated
- [ ] Sensitive steps have HITL checkpoints
- [ ] Required MCP tools are available (or flagged as blockers)
- [ ] Timeline fits within SLA deadline
- [ ] Handbook policies are respected
- [ ] No forbidden phrases in any output text
- [ ] Plan is traceable to source message ID
