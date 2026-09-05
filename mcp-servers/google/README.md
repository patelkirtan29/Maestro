# Google MCP connector (Gmail + Calendar + Drive + Sheets)

A single local, device-only MCP server covering Gmail, Google Calendar,
Drive, and Sheets, built directly on Google's official `googleapis` client
and the official `@modelcontextprotocol/sdk` — no third-party MCP package
for any of these services.

This replaces what used to be two separate per-service packages
(`mcp-servers/gmail/`, `mcp-servers/calendar/`). Both services share one
`node_modules` install (avoiding a duplicated `googleapis`, which is a large
package on its own), one OAuth client, and one token per Google account.

Runs over **stdio only** — no persistent network listener, no HTTP/SSE
server. Credentials and tokens live in gitignored local files
(`mcp-servers/google/.credentials/`) and never sync anywhere, including
through a shared claude.ai account.

## Install

```bash
cd mcp-servers/google
npm install
```

## First-time setup

See [SETUP.md](./SETUP.md) for the one-time Google Cloud OAuth app creation
(or reuse of an existing one) and enabling the Gmail, Calendar, Drive, and
Sheets APIs.

## Authorize an account

```bash
npm run auth
```

For additional Google accounts, use an account label — this derives its own
token file rather than overwriting the previous one:

```bash
GOOGLE_MCP_ACCOUNT_LABEL=personal npm run auth
```

Re-run `npm run auth` (with the same label, if any) whenever you change
`GOOGLE_MCP_ENABLE_GMAIL_SEND`, `GOOGLE_MCP_ENABLE_CALENDAR_CREATE`,
`GOOGLE_MCP_ENABLE_DRIVE_CREATE`, or `GOOGLE_MCP_ENABLE_SHEETS_WRITE` from
false→true for the first time, since that changes which scopes are needed.

## Registering in `.mcp.json`

Each authorized account gets its own entry in the project-root `.mcp.json`,
e.g.:

```json
{
  "mcpServers": {
    "google": {
      "command": "/usr/local/bin/node",
      "args": ["/absolute/path/to/mcp-servers/google/src/server.js"],
      "env": {
        "GOOGLE_MCP_CREDENTIALS_PATH": "/absolute/path/to/mcp-servers/google/.credentials/credentials.json",
        "GOOGLE_MCP_ENABLE_GMAIL_SEND": "true",
        "GOOGLE_MCP_ENABLE_CALENDAR_CREATE": "true"
      }
    },
    "google_personal": {
      "command": "/usr/local/bin/node",
      "args": ["/absolute/path/to/mcp-servers/google/src/server.js"],
      "env": {
        "GOOGLE_MCP_ACCOUNT_LABEL": "personal",
        "GOOGLE_MCP_CREDENTIALS_PATH": "/absolute/path/to/mcp-servers/google/.credentials/credentials.json",
        "GOOGLE_MCP_ENABLE_GMAIL_SEND": "true",
        "GOOGLE_MCP_ENABLE_CALENDAR_CREATE": "true"
      }
    }
  }
}
```

Each `.mcp.json` server key becomes the tool-name prefix Claude sees, e.g.
`mcp__google__gmail_search` vs `mcp__google_personal__gmail_search`.

## Available tools

Every tool description includes an `[account: <label>]` suffix when this
instance is a labeled (non-default) account, so multiple simultaneous
accounts are never a guess.

- `google_whoami` — returns the real authorized email address, account
  label, and token path for this connector instance. Use this any time
  you're unsure which mailbox/calendar a given connector maps to.

Gmail:
- `gmail_search(query, maxResults?, pageToken?)` — e.g. `gmail_search({query: "is:unread newer_than:7d"})`
- `gmail_list_messages(labelIds?, maxResults?, pageToken?)`
- `gmail_list_threads(query?, labelIds?, maxResults?, pageToken?)`
- `gmail_get_message(messageId)`
- `gmail_list_labels()`
- `gmail_create_draft(to, subject, body, cc?)` — always available, only ever creates a draft
- `gmail_send_message(to, subject, body, cc?)` — only registered when `GOOGLE_MCP_ENABLE_GMAIL_SEND=true`

Calendar:
- `calendar_list_calendars()`
- `calendar_list_events(calendarId?, timeMin?, timeMax?, query?, maxResults?, pageToken?)`
- `calendar_get_event(calendarId?, eventId)`
- `calendar_create_event(calendarId?, summary, start, end, description?, location?, attendees?)` — only registered when `GOOGLE_MCP_ENABLE_CALENDAR_CREATE=true`

Drive:
- `drive_list_files(query?, maxResults?, pageToken?)` — `query` uses Drive's query syntax, e.g. `{query: "mimeType = 'application/vnd.google-apps.spreadsheet'"}`
- `drive_get_file(fileId)` — metadata only (name, mimeType, size, links); does not download file content
- `drive_create_file(name, content, mimeType?, parentId?)` — only registered when `GOOGLE_MCP_ENABLE_DRIVE_CREATE=true`; uses the narrow `drive.file` scope, so this connector can only ever see/manage files it created itself, never your whole Drive

Sheets:
- `sheets_get_values(spreadsheetId, range)` — e.g. `{spreadsheetId: "...", range: "Sheet1!A1:C10"}`
- `sheets_list_sheets(spreadsheetId)` — lists the tabs within one spreadsheet (use `drive_list_files` to find spreadsheet files themselves)
- `sheets_update_values(spreadsheetId, range, values)` — only registered when `GOOGLE_MCP_ENABLE_SHEETS_WRITE=true`

## Troubleshooting

- **"No Google authorization found"** — run `npm run auth` (with
  `GOOGLE_MCP_ACCOUNT_LABEL=<label>` if this is a non-default account).
- **"insufficient authentication scopes" / a tool you just enabled fails**
  — you flipped one of the `GOOGLE_MCP_ENABLE_*` flags to `true` after
  already authorizing; re-run `npm run auth` (same label) to get a token
  with the new scope.
- **"... API has not been used in project ... before or it is disabled"**
  — you haven't enabled that particular API (Gmail/Calendar/Drive/Sheets) on
  your GCP project yet; see SETUP.md step 2.
- **Google shows "hasn't verified this app"** — expected, since this is your
  own personal OAuth client in Testing status. Click Continue.
- Restart Claude Code (or reload MCP connections) after any code or
  `.mcp.json` change so the running server picks it up.
