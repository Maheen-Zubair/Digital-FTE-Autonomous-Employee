# Quickstart: Silver Tier — Functional Assistant

**Feature**: 002-silver-tier | **Date**: 2026-02-14

## Prerequisites

- Bronze Tier fully implemented (35/36 tasks complete)
- Python 3.11+ installed
- Gmail API credentials configured (from Bronze Tier)
- Obsidian vault operational at `C:\Users\Hp\3D Objects\Digital-FTE-Autonomous-Employee`

## Environment Setup

### 1. Verify `.env` File

Ensure these variables exist in `.env` (root of vault):

```env
# From Bronze Tier
GMAIL_API_KEY=<your-gmail-api-key>

# New for Silver Tier
VAULT_PATH=C:\Users\Hp\3D Objects\Digital-FTE-Autonomous-Employee
PYTHON_PATH=C:\Python313\python.exe
LOG_PATH=C:\Users\Hp\3D Objects\Digital-FTE-Autonomous-Employee\Logs
```

### 2. Verify Vault Folders

All 8 folders must exist (7 from Bronze + `/Plans/` from Silver):

```
/Inbox/
/Needs_Action/
/Pending_Approval/
/Approved/
/Rejected/
/Done/
/Logs/
/Plans/          ← NEW in Silver Tier
```

### 3. Configure MCP Server

Add `email-mcp` to `.claude/mcp.json` (or `~/.claude/mcp.json`):

```json
{
  "mcpServers": {
    "email-mcp": {
      "command": "npx",
      "args": ["-y", "@anthropic/email-mcp"],
      "env": {
        "GMAIL_API_KEY": "${GMAIL_API_KEY}"
      }
    }
  }
}
```

### 4. Verify Skills

All 7 skills must exist in `.claude/skills/engineering/`:

| Skill | Tier | Status |
|---|---|---|
| `message-triage-reply` | Bronze | Existing |
| `approval-request-requester` | Bronze | Existing |
| `dashboard-update` | Bronze | Existing |
| `autonomous-planning-skill` | Silver | Existing (validate) |
| `linkedin-automation-skill` | Silver | Existing (validate) |
| `mcp-action-skill` | Silver | Existing (validate) |
| `schedule-management-skill` | Silver | Existing (validate) |

## Verification Commands

```bash
# Check vault folders exist
ls Inbox/ Needs_Action/ Pending_Approval/ Approved/ Rejected/ Done/ Logs/ Plans/

# Check skills exist
ls .claude/skills/engineering/*/SKILL.md

# Check .env exists and is gitignored
git check-ignore .env

# Check MCP configuration
cat .claude/mcp.json
```

## First Run

1. Place a test message in `/Needs_Action/` (use existing Bronze test files)
2. Invoke `autonomous-planning-skill` → verify plan in `/Plans/`
3. Invoke `linkedin-automation-skill` → verify draft in `/Pending_Approval/`
4. Test `email-mcp` availability → verify tool responds
5. Invoke `schedule-management-skill` → verify schedule config in `/Pending_Approval/`
