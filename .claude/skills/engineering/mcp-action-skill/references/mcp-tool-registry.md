# MCP Tool Registry

> This file is the authoritative registry of MCP servers and tools available
> to the Digital FTE. The mcp-action-skill reads this file to identify the
> correct tool for a given action. Add new servers and tools as they are
> configured.
>
> **Keep this file in sync with `mcp.json`.** When a new MCP server is added
> to the configuration, register its tools here.

---

## Registry Format

Each server entry includes:
- **Server name**: The key used in `mcp.json`
- **Purpose**: What the server provides
- **Tools**: Available tool names with input schemas
- **Auth**: How credentials are managed (always via `.env`)

---

## email-mcp

**Purpose**: Send and manage emails via Gmail API.

| Tool | Description | Required Inputs | Optional Inputs |
|---|---|---|---|
| `send_email` | Send an email message | `to` (string), `subject` (string), `body` (string) | `cc` (string[]), `bcc` (string[]), `attachments` (string[]), `reply_to_message_id` (string) |
| `read_inbox` | List recent inbox messages | `max_results` (int, default: 10) | `query` (string), `label` (string) |
| `search_emails` | Search emails by query | `query` (string) | `max_results` (int), `after_date` (string) |
| `get_email` | Get a specific email by ID | `message_id` (string) | `format` (string: "full" or "metadata") |

**Auth**: `GMAIL_API_KEY` or OAuth2 credentials via `.env`
**Sensitivity**: All `send_email` calls are `external` + require HITL.
Read-only tools (`read_inbox`, `search_emails`, `get_email`) are non-sensitive.

---

## browser-mcp

**Purpose**: Web browsing, screenshots, and content extraction.

| Tool | Description | Required Inputs | Optional Inputs |
|---|---|---|---|
| `navigate` | Open a URL in the browser | `url` (string) | `wait_for` (string: CSS selector) |
| `screenshot` | Take a screenshot of current page | — | `selector` (string), `full_page` (bool) |
| `extract_text` | Extract text content from page | — | `selector` (string) |
| `click` | Click an element on page | `selector` (string) | — |
| `fill_form` | Fill a form field | `selector` (string), `value` (string) | — |

**Auth**: None required (browser session)
**Sensitivity**: `navigate` and read operations are non-sensitive. `click` and
`fill_form` may be sensitive depending on context (e.g., submitting a payment
form). Classify based on the target page and action.

---

## google-maps-mcp

**Purpose**: Location queries, geocoding, and directions.

| Tool | Description | Required Inputs | Optional Inputs |
|---|---|---|---|
| `geocode` | Convert address to coordinates | `address` (string) | — |
| `reverse_geocode` | Convert coordinates to address | `lat` (float), `lng` (float) | — |
| `directions` | Get directions between two points | `origin` (string), `destination` (string) | `mode` (string: "driving", "walking", "transit") |
| `places_search` | Search for nearby places | `query` (string) | `location` (string), `radius` (int) |

**Auth**: `GOOGLE_MAPS_API_KEY` via `.env`
**Sensitivity**: All tools are read-only and non-sensitive.

---

## calendar-mcp

**Purpose**: Google Calendar event management.

| Tool | Description | Required Inputs | Optional Inputs |
|---|---|---|---|
| `create_event` | Create a calendar event | `title` (string), `start` (ISO datetime), `end` (ISO datetime) | `description` (string), `attendees` (string[]), `location` (string) |
| `list_events` | List upcoming events | — | `max_results` (int), `time_min` (ISO datetime), `time_max` (ISO datetime) |
| `update_event` | Update an existing event | `event_id` (string) | `title`, `start`, `end`, `description`, `attendees`, `location` |
| `delete_event` | Delete a calendar event | `event_id` (string) | — |

**Auth**: `GOOGLE_CALENDAR_CREDENTIALS` via `.env`
**Sensitivity**: `create_event` with external attendees is `external`.
`delete_event` is `destructive`. `list_events` is non-sensitive.

---

## social-mcp

**Purpose**: Social media publishing and scheduling.

| Tool | Description | Required Inputs | Optional Inputs |
|---|---|---|---|
| `post_linkedin` | Publish a LinkedIn post | `content` (string) | `visibility` (string: "public", "connections"), `hashtags` (string[]) |
| `post_twitter` | Publish a tweet | `content` (string) | `media_urls` (string[]) |
| `schedule_post` | Schedule a post for later | `platform` (string), `content` (string), `scheduled_time` (ISO datetime) | `visibility` (string) |

**Auth**: Platform-specific OAuth tokens via `.env`
**Sensitivity**: ALL social media tools are `external` + `reputational` and
require HITL approval without exception.

---

## Adding a New MCP Server

To register a new server:

1. Add the server to `mcp.json` with connection details
2. Add credentials to `.env` (never hardcode)
3. Add a new section to this file with:
   - Server name and purpose
   - Tool table (name, description, required/optional inputs)
   - Auth method
   - Sensitivity classification for each tool
4. Update `.gitignore` if the server creates local state files
