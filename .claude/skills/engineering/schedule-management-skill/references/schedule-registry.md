# Schedule Registry

> This file is the single source of truth for all recurring tasks managed
> by the Digital FTE. The schedule-management-skill reads this file to
> inventory existing schedules and detect changes. Update this file whenever
> a schedule is added, modified, or removed.

---

## Registered Schedules

| Task ID | Task Name | Status | Frequency | Time | Platform | Last Modified |
|---|---|---|---|---|---|---|
| `sched-gmail-watcher` | Gmail Watcher (business hours) | pending | Every 15 min | Mon-Fri 9:00-17:00 | auto | — |
| `sched-gmail-watcher-off` | Gmail Watcher (off-hours) | pending | Every 60 min | Off-hours + weekends | auto | — |
| `sched-dashboard` | Dashboard Refresh | pending | Every 30 min | Mon-Fri 9:05-17:05 | auto | — |
| `sched-overdue-check` | Overdue Message Check | pending | Every 2 hours | Mon-Fri 9:10-17:10 | auto | — |
| `sched-linkedin-mon` | LinkedIn Post (Monday) | pending | Weekly | Mon 09:00 | auto | — |
| `sched-linkedin-wed` | LinkedIn Post (Wednesday) | pending | Weekly | Wed 09:00 | auto | — |
| `sched-linkedin-fri` | LinkedIn Post (Friday) | pending | Weekly | Fri 09:00 | auto | — |
| `sched-log-rotation` | Log Rotation Check | pending | Daily | 00:00 | auto | — |
| `sched-security-audit` | Security Audit | pending | Weekly | Sun 22:00 | auto | — |
| `sched-ceo-briefing` | Monday Morning CEO Briefing | pending | Weekly | Sun 23:59 | auto | — |

## Status Values

| Status | Meaning |
|---|---|
| `pending` | Defined but not yet deployed to the system scheduler |
| `active` | Currently deployed and running on schedule |
| `paused` | Temporarily disabled (owner request) |
| `retired` | Permanently removed from schedule |

## Change Log

| Date | Task ID | Change | Reason |
|---|---|---|---|
| — | — | — | No changes recorded yet |

---

## Adding a New Schedule

To register a new recurring task:

1. Add a row to the Registered Schedules table above
2. Set status to `pending`
3. Run the schedule-management-skill to generate the configuration
4. After owner approval and deployment, update status to `active`
5. Record the change in the Change Log
