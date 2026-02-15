# Research: Silver Tier — Functional Assistant

**Feature**: 002-silver-tier | **Date**: 2026-02-14

## MCP Server Configuration

**Decision**: Use `mcp.json` with `mcpServers` structure for all MCP server registrations. Env vars via `env` block reference `.env` values.

**Rationale**: Standard MCP SDK pattern (verified via Context7 `/modelcontextprotocol/python-sdk`). Same structure as Claude Desktop, allowing easy addition of servers.

**Configuration pattern** (from Context7):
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

**Alternatives considered**:
- HTTP transport (`claude mcp add --transport http`) — rejected: requires persistent server process
- Python SDK server — rejected: unnecessary complexity for standard email operations

## Email MCP Server

**Decision**: Use `email-mcp` as the primary MCP server for Silver Tier (US3). Start with Gmail send capability.

**Rationale**: Gmail watcher already exists (Bronze Tier). Adding send capability completes the email lifecycle: receive → triage → plan → draft → approve → send.

**Required tools**: `send_email` (primary), `search_emails` (thread context)

**Auth**: OAuth2 credentials via `.env` — same credential set as Gmail watcher, extended scope from read-only to read+send.

**Alternatives considered**:
- SMTP-based sending — rejected: less feature-rich, no thread integration
- Multiple separate servers — rejected: one server per channel is simpler

## Scheduling on Windows

**Decision**: Windows Task Scheduler via PowerShell `Register-ScheduledTask` cmdlets. Lockfile pattern via PowerShell equivalent for overlap prevention.

**Rationale**: Owner's machine is Windows (MSYS_NT-10.0-19045). Task Scheduler is the native, reliable scheduling system. No need for third-party tools.

**Alternatives considered**:
- Windows cron emulators (e.g., `nncron`) — rejected: adds dependency
- Python-based scheduler (`schedule` library) — rejected: requires persistent process
- WSL cron — rejected: adds WSL dependency

## Plan Execution Model

**Decision**: Plans are documentation artifacts. The owner reads `/Plans/` and manually invokes skills per step (from `/sp.clarify` session).

**Rationale**: Silver Tier non-goal explicitly excludes automated orchestration. Manual execution maintains maximum HITL control. Gold Tier will add orchestration.

**Alternatives considered**:
- Full orchestrator reading `/Plans/` — deferred to Gold Tier
- Hybrid (auto for low-risk) — deferred to Gold Tier

## LinkedIn Publishing

**Decision**: Silver Tier drafts posts only. Actual publishing is done by the owner (manual copy-paste to LinkedIn) or via `social-mcp:post_linkedin` if owner configures the server. Not a Silver Tier requirement.

**Rationale**: US2 success criteria measures draft quality and cadence, not publishing. SC-002 says "generates 3 LinkedIn post drafts per week." Social MCP is in the registry but optional for Silver.

**Alternatives considered**:
- Require social-mcp configuration — rejected: adds OAuth complexity not in Silver scope
- LinkedIn API direct — rejected: not skills-based, violates Constitution

## Constitutional Amendment for /Plans/

**Decision**: Amend Constitution v1.1.0 → v1.2.0 to add `/Plans/` to the canonical folder structure (MINOR version bump — new section, no principle changes).

**Rationale**: Constitution §Constraints §Folder Structure lists 7 folders and states "MUST NOT create ad-hoc folders outside this structure." `/Plans/` is a permanent architectural addition, not ad-hoc.

**Alternatives considered**:
- Store plans inside `/Needs_Action/` or `/Pending_Approval/` — rejected: plans are reasoning artifacts, not approval-gated actions
- Use an ADR exception instead of amendment — rejected: `/Plans/` is permanent, not an exception
