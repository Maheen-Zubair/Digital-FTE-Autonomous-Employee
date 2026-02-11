# Research: Bronze Tier Foundation

**Feature**: Personal AI Employee Foundation (Bronze Tier)
**Date**: 2026-02-10

## R1: Gmail Watcher — API & Authentication

**Decision**: Use Google Gmail API v1 with `google-api-python-client` + `google-auth-oauthlib` for OAuth2 authentication. Read-only scope (`gmail.readonly`).

**Rationale**:
- Official Google SDK with high reputation (Context7 verified)
- OAuth2 flow stores refresh token in `token.json` (outside vault, in `.gitignore`d location)
- Read-only scope follows principle of least privilege
- Pagination support for large inboxes via `nextPageToken`
- Query filtering via `q` parameter (e.g., `is:unread`) to process only new emails

**Alternatives Considered**:
- IMAP with `imaplib`: Lower-level, no OAuth2 built-in, harder to extract structured metadata. Rejected.
- Third-party libraries (e.g., `simplegmail`): Wrapper around the same SDK, adds dependency with no material benefit. Rejected.

**Key API Patterns**:
- `users().messages().list(userId="me", q="is:unread")` — list unread messages
- `users().messages().get(userId="me", id=msg_id, format="full")` — get full message content
- `users().messages().modify(userId="me", id=msg_id, body={"removeLabelIds": ["UNREAD"]})` — mark as read after processing (requires `gmail.modify` scope)
- Pagination: loop while `nextPageToken` exists
- Error handling: catch `HttpError`, check `resp.status` (401 = revoked creds, 403 = insufficient permissions, 429 = rate limit)

**Dependencies**:
- `google-api-python-client>=2.0.0`
- `google-auth-oauthlib>=1.0.0`
- `google-auth-httplib2>=0.2.0`
- `python-dotenv>=1.0.0` (for `.env` loading)
- `pyyaml>=6.0` (for YAML frontmatter generation)

## R2: Deduplication Strategy

**Decision**: Track processed Gmail message IDs in a local JSON file (`watchers/gmail/.processed_ids.json`). Check before creating watcher files.

**Rationale**:
- Simple, file-based, local-first (no external database)
- JSON array of message IDs — fast lookup via set membership
- File is outside the vault proper (in `watchers/` directory)
- Survives watcher restarts without re-processing

**Alternatives Considered**:
- Store processed IDs in a vault file: Clutters the vault with internal state. Rejected.
- Use Gmail labels to mark processed: Requires `gmail.modify` scope and modifies the user's mailbox. Rejected for Bronze Tier (least privilege).
- SQLite database: Overkill for a simple ID set. Rejected.

## R3: Dashboard Update Mechanism

**Decision**: Dashboard is a static Markdown file with Obsidian Dataview-style queries OR a skill-generated file that Claude Code updates on demand.

**Rationale**:
- Bronze Tier constraint: no persistent daemon or Ralph Wiggum loop
- Two viable approaches:
  1. **Obsidian Dataview plugin**: Live queries that update on file open. Requires the plugin to be installed.
  2. **Dashboard-update skill**: Claude Code runs on demand to count files and rewrite `Dashboard.md`. No plugin dependency.
- Decision: Use **dashboard-update skill** — keeps all logic in Agent Skills (Constitution Key Standard), no plugin dependency, works with any Obsidian setup.

**Alternatives Considered**:
- Obsidian Dataview plugin: Adds external dependency, not all users have it. Rejected for Bronze Tier.
- Obsidian Templater plugin: Same issue. Rejected.
- Static file updated by watcher: Couples dashboard to watcher lifecycle. Rejected.

## R4: Watcher Execution Model

**Decision**: On-demand execution via command line or scheduled task (cron/Windows Task Scheduler). Not a persistent daemon.

**Rationale**:
- Bronze Tier non-goal: no Ralph Wiggum continuous loops
- On-demand model lets the CEO run the watcher when needed
- Scheduled task (e.g., every 5 minutes) provides near-real-time monitoring without a daemon
- Script runs, processes new emails, exits — stateless between runs (state in `.processed_ids.json`)

**Alternatives Considered**:
- Persistent daemon with polling loop: Violates Bronze Tier non-goal. Deferred to Silver.
- Google Pub/Sub push notifications: Requires external infrastructure. Rejected for local-first.

## R5: Credential Security

**Decision**: OAuth2 credentials stored as follows:
- `credentials.json` (OAuth client config): stored in `watchers/gmail/`, added to `.gitignore`
- `token.json` (refresh/access tokens): stored in `watchers/gmail/`, added to `.gitignore`
- Gmail address to monitor: stored in `.env` as `GMAIL_WATCH_ADDRESS`

**Rationale**:
- Zero plain-text credentials in the vault (Constitution constraint)
- OAuth2 tokens are automatically refreshed by the SDK
- `.env` file is `.gitignore`d
- `credentials.json` is a Google Cloud project artifact, not a secret per se, but still excluded from version control for safety

**Alternatives Considered**:
- Environment variables only: OAuth2 flow requires file-based credential exchange. Hybrid approach necessary.
- Vault-stored credentials: Violates Constitution security constraint. Rejected.
