---
name: schedule-management-skill
description: >
  Orchestrate the operational cadence of the Digital FTE by managing recurring
  tasks through system schedulers. This skill should be used when the system
  needs to set up, update, or audit recurring routines — watcher polling
  intervals, daily briefings, dashboard refreshes, LinkedIn posting cadence,
  weekly audits, and the Monday Morning CEO Briefing. Generates platform-aware
  scheduler configurations (cron for Linux/Mac, Task Scheduler/PowerShell for
  Windows) with overlap prevention, error recovery, and full audit trails.
version: 1.0.0
---

# Schedule Management Skill

## Purpose

Manage the operational heartbeat of the Digital FTE. Every recurring task —
watcher polling, dashboard updates, LinkedIn posts, briefings, audits — needs
a reliable, platform-appropriate scheduler configuration. This skill inventories
all recurring tasks, determines optimal frequencies, generates scheduler
configs, and verifies they run without conflicts.

No recurring task runs without a schedule defined through this skill.

## Trigger Conditions

Invoke this skill when:
- The system needs to set up initial recurring routines (first deployment)
- A new recurring task is added (e.g., new watcher, new posting cadence)
- An existing schedule needs updating (frequency change, time shift)
- The user asks to audit or review the current schedule
- A scheduled task has been failing and the schedule needs adjustment
- The user asks for a briefing, polling, or cadence setup

---

## Workflow (The Scheduling Loop)

Execute these steps in order.

### Step 1: Inventory Recurring Tasks

Identify all tasks in the Digital FTE that require recurring execution.

**1a. Scan Existing Skills**

Read each skill's SKILL.md in `.claude/skills/engineering/` to identify
tasks that mention:
- Polling intervals or cadence (e.g., "every 15 minutes", "3x per week")
- Scheduled triggers (e.g., "Monday Morning", "daily at 8 AM")
- Periodic checks (e.g., "check /Approved/ for new files")

**1b. Load Schedule Registry**

Read [references/schedule-registry.md](./references/schedule-registry.md)
for the current list of registered recurring tasks.

**1c. Check Business Requirements**

Read `Company_Handbook.md` for:
- Response SLAs (determines watcher polling frequency)
- Business hours (determines active windows)
- Reporting cadence (determines briefing schedules)

If `Business_Goals.md` exists in the project root, read it for:
- LinkedIn posting frequency targets
- Client response time goals
- Operational efficiency targets

**1d. Build Task Inventory**

For each recurring task, capture:

| Field | Description | Example |
|---|---|---|
| `task_name` | Human-readable name | "Gmail Watcher Polling" |
| `task_id` | Unique identifier | `sched-gmail-watcher` |
| `command` | What to execute | `python watchers/gmail/gmail_watcher.py` |
| `source_skill` | Which skill requires this | `message-triage-reply` |
| `current_schedule` | Existing schedule (if any) | `*/15 * * * *` |
| `recommended_schedule` | Based on SLAs and goals | `*/15 * * * *` |
| `priority` | `critical`, `high`, `normal`, `low` | `critical` |
| `resource_weight` | `light`, `medium`, `heavy` | `light` |

### Step 2: Define Frequency

Determine the optimal schedule for each task based on business requirements.

**2a. Frequency Rules**

| Task Category | Frequency Rule | Basis |
|---|---|---|
| Email watchers | Every 15 min during business hours, every 60 min outside | Company_Handbook.md §Response Time (4h Gmail SLA) |
| WhatsApp watchers | Every 5 min during business hours, every 15 min outside | Company_Handbook.md §Response Time (30min WhatsApp SLA) |
| Dashboard refresh | Every 30 min during business hours, daily outside | Dashboard accuracy requirements |
| LinkedIn posting | Mon/Wed/Fri at 9:00 AM | linkedin-automation-skill cadence |
| CEO Briefing | Sunday at 11:59 PM (ready for Monday AM) | SC-003 requirement |
| Security audit | Weekly — Sunday at 10:00 PM | Pre-briefing security check |
| Log rotation check | Daily at midnight | Operational hygiene |
| Overdue message check | Every 2 hours during business hours | Company_Handbook.md §Overdue Check |

**2b. Business Hours Awareness**

All schedules MUST respect business hours from Company_Handbook.md:
- **Business hours**: Monday-Friday, 9:00 AM - 5:00 PM local timezone
- **Active polling**: Higher frequency during business hours
- **Quiet hours**: Reduced frequency outside business hours
- **Weekend**: Minimal — only critical tasks (briefing prep, security audit)

**2c. Time Slot Assignment**

Assign each task a specific time slot. Follow these rules:
1. **Stagger start times** by at least 2 minutes to avoid overlap
2. **Heavy tasks** (watcher runs, briefing generation) get isolated slots
3. **Light tasks** (dashboard refresh, log checks) can share time windows
4. **Critical tasks** get prime slots (top of the hour)
5. **Never schedule two heavy tasks within 5 minutes of each other**

### Step 3: Generate Configuration

Draft the platform-specific scheduler configuration.

**3a. Detect Platform**

Determine the operating system:
- **Windows**: Generate PowerShell commands for Task Scheduler
- **Linux/Mac**: Generate cron expressions for crontab

**3b. Environment Variables**

All paths MUST use environment variables — never hardcode absolute paths.

| Variable | Purpose | Example |
|---|---|---|
| `$VAULT_PATH` | Root of the Obsidian vault | `/home/user/Digital-FTE` or `C:\Users\Hp\3D Objects\Digital-FTE-Autonomous-Employee` |
| `$PYTHON_PATH` | Python interpreter path | `/usr/bin/python3` or `C:\Python313\python.exe` |
| `$LOG_PATH` | Log output directory | `$VAULT_PATH/Logs` |

**3c. Cron Format (Linux/Mac)**

Generate standard 5-field cron expressions:

```
# Digital FTE — Recurring Schedules
# Generated by schedule-management-skill v1.0.0
# Last updated: {{GENERATED_ISO}}

# ┌───── minute (0-59)
# │ ┌───── hour (0-23)
# │ │ ┌───── day of month (1-31)
# │ │ │ ┌───── month (1-12)
# │ │ │ │ ┌───── day of week (0-7, 0=Sun, 7=Sun)
# │ │ │ │ │
# Gmail Watcher — every 15 min during business hours (Mon-Fri 9-17)
*/15 9-17 * * 1-5  cd $VAULT_PATH && $PYTHON_PATH watchers/gmail/gmail_watcher.py >> $LOG_PATH/cron.log 2>&1

# Gmail Watcher — every 60 min outside business hours
0 0-8,18-23 * * 1-5  cd $VAULT_PATH && $PYTHON_PATH watchers/gmail/gmail_watcher.py >> $LOG_PATH/cron.log 2>&1
0 */1 * * 0,6  cd $VAULT_PATH && $PYTHON_PATH watchers/gmail/gmail_watcher.py >> $LOG_PATH/cron.log 2>&1
```

**3d. PowerShell / Task Scheduler Format (Windows)**

Generate PowerShell commands using `schtasks` or `Register-ScheduledTask`:

```powershell
# Digital FTE — Recurring Schedules
# Generated by schedule-management-skill v1.0.0
# Last updated: {{GENERATED_ISO}}

# Gmail Watcher — every 15 min during business hours
$VaultPath = $env:VAULT_PATH
$PythonPath = $env:PYTHON_PATH

$Action = New-ScheduledTaskAction `
    -Execute $PythonPath `
    -Argument "watchers\gmail\gmail_watcher.py" `
    -WorkingDirectory $VaultPath

$Trigger = New-ScheduledTaskTrigger `
    -Once -At "09:00" `
    -RepetitionInterval (New-TimeSpan -Minutes 15) `
    -RepetitionDuration (New-TimeSpan -Hours 8)

$Settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -DontStopOnIdleEnd `
    -RestartCount 0

Register-ScheduledTask `
    -TaskName "DigitalFTE-GmailWatcher" `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Description "Poll Gmail for new messages every 15 minutes"
```

**3e. Error Recovery Configuration**

Every scheduled task MUST include error handling:

| Setting | Cron | Task Scheduler |
|---|---|---|
| No auto-restart on failure | Default behavior (no retries per handbook) | `-RestartCount 0` |
| Log stderr | `2>&1 >> $LOG_PATH/cron.log` | Redirect in action args |
| Timeout | Use `timeout` command wrapper (300s default) | `-ExecutionTimeLimit (New-TimeSpan -Minutes 5)` |
| Run if missed | N/A (cron skips missed) | `-StartWhenAvailable` |
| Don't queue multiple | Use lockfile pattern | `-MultipleInstances IgnoreNew` |

**Lockfile pattern for cron** (prevents overlapping runs):

```bash
#!/bin/bash
LOCKFILE="/tmp/digitalfte-gmail-watcher.lock"
if [ -f "$LOCKFILE" ]; then
    echo "$(date -Iseconds) SKIP: Gmail watcher already running" >> $LOG_PATH/cron.log
    exit 0
fi
trap "rm -f $LOCKFILE" EXIT
touch "$LOCKFILE"
cd $VAULT_PATH && $PYTHON_PATH watchers/gmail/gmail_watcher.py
```

### Step 4: Verification

Validate all schedules before deployment.

**4a. Overlap Analysis**

Build a timeline of all scheduled tasks for a sample week (Monday through
Sunday). For each 5-minute slot:
1. Count how many tasks are scheduled to run
2. Sum the `resource_weight` of concurrent tasks
3. Flag any slot where:
   - More than 2 tasks overlap
   - Two `heavy` tasks overlap
   - A `critical` task overlaps with any `heavy` task

**Overlap resolution**:
- Shift the lower-priority task by 2-5 minutes
- If both are critical, stagger by the minimum safe interval

**4b. SLA Compliance Check**

Verify that polling frequencies satisfy the SLAs in Company_Handbook.md:

| SLA | Requirement | Schedule Satisfies? |
|---|---|---|
| Gmail response: 4 business hours | Watcher polls every 15 min | Yes — worst case 15 min detection delay |
| WhatsApp response: 30 min | Watcher polls every 5 min | Yes — worst case 5 min detection delay |
| Overdue check: 2 business hours | Runs every 2 hours | Yes — exact match |

**4c. Dry Run**

For each generated schedule:
1. Parse the cron expression or PowerShell command for syntax validity
2. Verify the target command/script exists at the specified path
3. Confirm environment variables are defined in `.env`
4. Calculate the next 5 execution times and display them

**4d. Resource Estimation**

Estimate system resource usage:

| Task | Avg Duration | Memory | Network |
|---|---|---|---|
| Gmail Watcher | 5-15 sec | ~50 MB | Gmail API calls |
| Dashboard Refresh | 2-5 sec | ~30 MB | None (local files) |
| LinkedIn Post Draft | 10-30 sec | ~100 MB | WebSearch calls |
| CEO Briefing | 30-60 sec | ~100 MB | None (local files) |

Flag if total concurrent resource usage exceeds estimated system capacity.

### Step 5: Write Output

Write the generated schedule to `/Pending_Approval/` for owner review.

**5a. Fill Schedule Scaffold**

Load the template from [assets/schedule-scaffold.md](./assets/schedule-scaffold.md).

Fill all placeholders and write to `/Pending_Approval/` with filename:
`schedule-YYYYMMDD-NNN.md`

**5b. Invoke Approval Gate**

Invoke the `approval-request-requester` skill:

| Input | Value |
|---|---|
| `action_type` | `system_configuration` |
| `requesting_skill` | `schedule-management-skill` |
| `proposed_action` | The full schedule configuration |
| `action_context` | "Schedule configuration for N recurring tasks. Platform: [OS]. Changes: [summary of new/modified/removed schedules]." |
| `urgency` | `normal` |
| `expiry_hours` | `72` |

**5c. Log**

Log to `/Logs/YYYY-MM-DD.json`:

```json
{
  "timestamp": "ISO-8601",
  "action_id": "schedule-YYYYMMDD-NNN",
  "event": "schedule_drafted",
  "requesting_skill": "schedule-management-skill",
  "action_type": "system_configuration",
  "channel": "system",
  "outcome": "success",
  "details": "Schedule configuration drafted for N tasks. Platform: [OS]. Output: /Pending_Approval/schedule-YYYYMMDD-NNN.md"
}
```

### Step 6: Deploy (Post-Approval)

After the owner approves (moves file to `/Approved/`):

1. Read the approved schedule file for any owner edits
2. Install the schedule:
   - **Linux/Mac**: Write to user crontab via `crontab -l | cat - new_entries | crontab -`
   - **Windows**: Execute the PowerShell `Register-ScheduledTask` commands
3. Verify installation:
   - **Linux/Mac**: `crontab -l` and confirm entries exist
   - **Windows**: `Get-ScheduledTask -TaskName "DigitalFTE-*"` and confirm
4. Move approval file from `/Approved/` to `/Done/`
5. Log the deployment with `event: schedule_deployed`

---

## Quality Criteria (SMART Standards)

Every schedule MUST satisfy ALL of the following:

| # | Criterion | Standard |
|---|---|---|
| 1 | **Specific** | Each task has a unique name, exact command, and defined output behavior |
| 2 | **Measurable** | Every execution is logged with timestamp and outcome in `/Logs/` |
| 3 | **Achievable** | Resource estimates confirm the system can handle the concurrent load |
| 4 | **Relevant** | Every schedule ties to a business requirement (SLA, cadence, audit need) |
| 5 | **Time-bound** | Every task has an explicit cron expression or trigger with exact timing |
| 6 | **Error recovery** | Failed tasks log the error, do NOT retry, and notify via `/Needs_Action/` |
| 7 | **No hardcoded paths** | All paths use `$VAULT_PATH`, `$PYTHON_PATH`, `$LOG_PATH` env vars |
| 8 | **No overlap conflicts** | Verification step confirms no resource-heavy tasks run simultaneously |
| 9 | **HITL approved** | Schedule changes route through `/Pending_Approval/` before deployment |
| 10 | **Platform-aware** | Generates correct syntax for the detected OS (cron vs Task Scheduler) |

---

## Example: Monday Morning CEO Briefing

### Requirement

From SC-003: The CEO wants a weekly briefing summarizing all Digital FTE
activity, ready to read when they open Obsidian on Monday morning.

### Schedule Definition

| Field | Value |
|---|---|
| `task_name` | Monday Morning CEO Briefing |
| `task_id` | `sched-ceo-briefing` |
| `command` | Claude Code skill invocation (dashboard-update + log aggregation) |
| `source_skill` | `dashboard-update` (extended for weekly summary) |
| `frequency` | Weekly — Sunday at 11:59 PM |
| `priority` | `high` |
| `resource_weight` | `heavy` (reads all logs from the week) |

### Why Sunday 11:59 PM?

- The briefing aggregates the entire week's activity (Mon-Sun)
- Running at 11:59 PM Sunday captures all weekend activity
- The output is ready and waiting in `Dashboard.md` for Monday 9:00 AM
- No overlap with business-hours tasks (Sunday quiet hours)

### Cron Expression (Linux/Mac)

```cron
# Monday Morning CEO Briefing — runs Sunday at 11:59 PM
# Aggregates weekly activity into Dashboard.md
59 23 * * 0  cd $VAULT_PATH && $PYTHON_PATH -c "
import subprocess
import json
from datetime import datetime, timedelta

# Generate weekly briefing
# Invokes dashboard-update skill with --weekly flag
subprocess.run([
    'claude', '--skill', 'dashboard-update',
    '--args', '--weekly-briefing',
    '--vault', '$VAULT_PATH'
], cwd='$VAULT_PATH')
" >> $LOG_PATH/cron.log 2>&1
```

### PowerShell / Task Scheduler (Windows)

```powershell
# Monday Morning CEO Briefing — runs Sunday at 11:59 PM
$VaultPath = $env:VAULT_PATH
$PythonPath = $env:PYTHON_PATH

$Action = New-ScheduledTaskAction `
    -Execute "claude" `
    -Argument "--skill dashboard-update --args --weekly-briefing --vault $VaultPath" `
    -WorkingDirectory $VaultPath

$Trigger = New-ScheduledTaskTrigger `
    -Weekly -DaysOfWeek Sunday -At "23:59"

$Settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -DontStopOnIdleEnd `
    -RestartCount 0 `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 10) `
    -MultipleInstances IgnoreNew

Register-ScheduledTask `
    -TaskName "DigitalFTE-CEOBriefing" `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Description "Weekly CEO Briefing — aggregates all activity Mon-Sun"
```

### Verification

```
Overlap check:
  Sunday 23:59 — only sched-ceo-briefing scheduled
  No conflicts with other tasks (next task: Gmail watcher at Mon 00:00)
  Result: PASS

SLA compliance:
  CEO Briefing required: ready by Monday 9:00 AM
  Schedule: Sunday 23:59 PM → 9+ hours buffer
  Result: PASS

Resource estimate:
  Duration: ~60 seconds (reads 7 daily log files)
  Memory: ~100 MB
  Network: none (local vault only)
  Result: PASS — well within capacity

Dry run — next 5 executions:
  1. Sun 2026-02-16 23:59
  2. Sun 2026-02-23 23:59
  3. Sun 2026-03-02 23:59
  4. Sun 2026-03-09 23:59
  5. Sun 2026-03-16 23:59
```

### Expected Output

The briefing updates `Dashboard.md` with an additional "Weekly Summary" section:

```markdown
## Weekly Summary (2026-02-10 to 2026-02-16)

| Metric | Count |
|---|---|
| Messages received | 23 |
| Replies drafted | 18 |
| Replies approved & sent | 15 |
| Replies rejected | 2 |
| Replies pending | 1 |
| LinkedIn posts published | 3 |
| Errors logged | 1 |
| Avg response time | 2.3 hours |

**Highlights**:
- 3 new sales inquiries received (2 converted to calls)
- 1 API error on Wednesday (Gmail 403 — resolved same day)
- LinkedIn engagement: 47 reactions, 12 comments across 3 posts
```

---

## Error Handling

| Condition | Action |
|---|---|
| Company_Handbook.md missing | Use default frequencies, flag output with warning |
| Business_Goals.md missing | Use skill-defined defaults, skip goal-based optimization |
| Platform detection fails | Default to cron (most portable), log warning |
| Overlap detected | Auto-stagger lower-priority task, log the adjustment |
| Target script not found | Log `critical` error, exclude from schedule, notify owner |
| Env variable not defined | Log `high` error, list missing variables, halt deployment |
| Cron syntax invalid | Refuse to deploy, log error with the invalid expression |
| Task Scheduler command fails | Log error, provide manual install instructions |
| Scheduled task fails at runtime | Task's own error handling applies (no retry, log, notify) |

---

## Default Schedule (Full Inventory)

The complete default schedule for a fully operational Digital FTE:

| Task | ID | Frequency | Time | Priority | Weight |
|---|---|---|---|---|---|
| Gmail Watcher | `sched-gmail-watcher` | Every 15 min (biz hrs) | :00, :15, :30, :45 | critical | light |
| Gmail Watcher (off-hours) | `sched-gmail-watcher-off` | Every 60 min | :00 | normal | light |
| Dashboard Refresh | `sched-dashboard` | Every 30 min (biz hrs) | :05, :35 | normal | light |
| Overdue Message Check | `sched-overdue-check` | Every 2 hours (biz hrs) | :10 | high | light |
| LinkedIn Post (Mon) | `sched-linkedin-mon` | Weekly Monday | 09:00 | normal | heavy |
| LinkedIn Post (Wed) | `sched-linkedin-wed` | Weekly Wednesday | 09:00 | normal | heavy |
| LinkedIn Post (Fri) | `sched-linkedin-fri` | Weekly Friday | 09:00 | normal | heavy |
| Log Rotation Check | `sched-log-rotation` | Daily | 00:00 | low | light |
| Security Audit | `sched-security-audit` | Weekly Sunday | 22:00 | high | medium |
| CEO Briefing | `sched-ceo-briefing` | Weekly Sunday | 23:59 | high | heavy |

**Staggering notes**: Dashboard at :05/:35 avoids Gmail watcher at :00/:15/:30/:45.
Overdue check at :10 fills the gap. LinkedIn posts at 09:00 conflict with
watcher at 09:00 — watcher is `light` so overlap is acceptable.

---

## File References

| Resource | Path | Purpose |
|---|---|---|
| Schedule Registry | `references/schedule-registry.md` | Current list of registered recurring tasks |
| Schedule Scaffold | `assets/schedule-scaffold.md` | Template for `/Pending_Approval/` output |
| Company Handbook | `Company_Handbook.md` (project root) | SLAs, business hours, response times |
| Business Goals | `Business_Goals.md` (project root, optional) | Cadence targets and efficiency goals |
| Log Entry Contract | `specs/001-bronze-tier/contracts/log-entry-contract.md` | Required log fields |

---

## Folder Convention

```
/Pending_Approval/   ← Schedule configs written here for owner review (OUTPUT)
/Approved/           ← Owner approves schedule changes here (INPUT for deploy)
/Done/               ← Deployed schedule configs archived here
/Needs_Action/       ← Error notifications for failed deployments
/Logs/               ← Audit entries for schedule drafts and deployments
```
