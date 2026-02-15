---
id: {{SCHEDULE_ID}}
action_type: system_configuration
requesting_skill: schedule-management-skill
platform: {{PLATFORM}}
task_count: {{TASK_COUNT}}
changes_summary: "{{CHANGES_SUMMARY}}"
sensitivity_flags:
  - system_config
status: pending_approval
created: {{CREATED_ISO}}
---

## Schedule Configuration

**Platform**: {{PLATFORM}}
**Tasks**: {{TASK_COUNT}} recurring tasks
**Generated**: {{CREATED_ISO}}
**Business Hours**: {{BUSINESS_HOURS}}

## Task Inventory

{{TASK_INVENTORY_TABLE}}

## Generated Schedule

### {{PLATFORM_DISPLAY}} Configuration

```{{CODE_LANG}}
{{SCHEDULE_CONFIG}}
```

## Overlap Analysis

{{OVERLAP_ANALYSIS}}

**Result**: {{OVERLAP_RESULT}}

## SLA Compliance

{{SLA_COMPLIANCE_TABLE}}

## Dry Run — Next 5 Executions Per Task

{{DRY_RUN_TABLE}}

## Resource Estimation

{{RESOURCE_TABLE}}

**Total concurrent peak**: {{PEAK_ESTIMATE}}

## Quality Checklist

- [ ] Every task has a unique name and specific time
- [ ] All executions are logged with timestamp and outcome
- [ ] Resource estimates confirm system can handle the load
- [ ] Every schedule ties to a business requirement
- [ ] Exact cron/PowerShell syntax with defined timing
- [ ] Error recovery: no retries, log and notify on failure
- [ ] No hardcoded paths — all use environment variables
- [ ] No overlap conflicts between heavy tasks
- [ ] Platform-correct syntax verified
- [ ] Environment variables defined in .env

## Action Required

- [ ] **Approve** — deploy all schedules as-is
- [ ] **Edit** — modify times or frequencies, then approve
- [ ] **Partial approve** — approve some tasks, reject others (annotate below)
- [ ] **Reject** — discard this configuration

### Owner Notes

<!-- Add any modifications, time preferences, or task-specific notes here -->
