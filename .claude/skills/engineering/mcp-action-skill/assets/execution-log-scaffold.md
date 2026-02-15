---
id: {{EXECUTION_ID}}
task_id: {{TASK_ID}}
action_type: {{ACTION_TYPE}}
requesting_skill: mcp-action-skill
mcp_server: {{MCP_SERVER}}
mcp_tool: {{MCP_TOOL}}
target_system: {{TARGET_SYSTEM}}
recipient: {{RECIPIENT}}
sensitivity_flags:
{{SENSITIVITY_FLAGS_YAML}}
approval_id: {{APPROVAL_ID}}
status: {{STATUS}}
created: {{CREATED_ISO}}
---

## Action Summary

**Task**: {{TASK_ID}} — {{TASK_DESCRIPTION}}
**Tool**: {{MCP_SERVER}}:{{MCP_TOOL}}
**Target**: {{RECIPIENT}} ({{TARGET_SYSTEM}})
**Triggered by**: {{TRIGGER_SOURCE}}

## Security Checks

- [x] MCP server configured in mcp.json
- [x] Tool available on server
- [x] Sensitivity classified: {{SENSITIVITY_SUMMARY}}
- [x] Approval verified: {{APPROVAL_ID}} (status: {{APPROVAL_STATUS}})
- [x] No secrets in payload
- [x] Payload matches task goal

## Payload (Redacted)

```json
{{REDACTED_PAYLOAD}}
```

## Execution Result

- **Start**: {{START_TIME}}
- **End**: {{END_TIME}}
- **Duration**: {{EXECUTION_MS}} ms
- **Status**: {{STATUS}}
- **Response**: {{RESPONSE_SUMMARY}}

## Post-Execution

- {{FILE_MOVEMENT}}
- Log entry: /Logs/{{LOG_DATE}}.json
