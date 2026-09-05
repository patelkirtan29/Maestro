# Google MCP connector — one-time setup

This connector covers **Gmail, Google Calendar, Drive, and Sheets** (and any
future Google services) from one shared OAuth client and one shared
`googleapis` install. If you already went through this for a previous
setup, you can reuse the same Google Cloud project and OAuth client — just
make sure all the APIs below are enabled on it.

## 1. Create (or reuse) a Google Cloud project

Go to [console.cloud.google.com](https://console.cloud.google.com), create a
project (or pick an existing one you already use for this).

## 2. Enable the APIs you need

APIs & Services → Library, then enable each of:
- **Gmail API**
- **Google Calendar API**
- **Google Drive API**
- **Google Sheets API**

All need to be enabled on the same project — the OAuth client and token are
shared across every service.

## 3. Configure the OAuth consent screen

APIs & Services → OAuth consent screen:
- User type: **External**
- Publishing status: **Testing**
- Add your own Google account under **Test users** (only test users can
  authorize an app in Testing status — this is expected and fine for
  personal/local use, not a problem to fix).

## 4. Create OAuth client credentials

APIs & Services → Credentials → Create Credentials → OAuth client ID:
- Application type: **Desktop app**
- Download the resulting JSON.

## 5. Save the credentials file locally

Save the downloaded JSON to a path only this device knows about, e.g.:

```
mcp-servers/google/.credentials/credentials.json
```

This path is covered by `.gitignore` (`mcp-servers/*/.credentials/`) — it
will never be committed. Point `GOOGLE_MCP_CREDENTIALS_PATH` at this file
(already set in `mcp-servers/google/.env` and in each server entry's `env`
block in the project-root `.mcp.json`).

## 6. Run the authorization flow

```bash
cd mcp-servers/google
npm run auth
```

For a second (or third...) Google account, set an account label so it gets
its own token file instead of overwriting the first:

```bash
GOOGLE_MCP_ACCOUNT_LABEL=personal npm run auth
```

This opens (or prints, if it can't auto-open) a Google consent URL. Since
the app is in Testing status, Google will show "Google hasn't verified this
app" — that's expected for your own personal OAuth client; click
**Continue** to proceed, then approve the requested scopes.

## Scopes requested

Always requested (read-oriented):
- `gmail.readonly`
- `gmail.compose` (drafts only — creating/reading/updating/deleting drafts,
  not sending)
- `calendar.readonly`
- `drive.readonly`
- `spreadsheets.readonly`

Requested only when explicitly opted into via env vars:
- `gmail.send` — when `GOOGLE_MCP_ENABLE_GMAIL_SEND=true`
- `calendar.events` — when `GOOGLE_MCP_ENABLE_CALENDAR_CREATE=true`
  (lets the connector create events; does not grant deleting/modifying
  other people's calendars)
- `drive.file` — when `GOOGLE_MCP_ENABLE_DRIVE_CREATE=true` (deliberately
  narrow: only grants access to files this connector itself creates, never
  your whole Drive)
- `spreadsheets` — when `GOOGLE_MCP_ENABLE_SHEETS_WRITE=true` (lets the
  connector write/update cell values)

## Where things live

- Client credentials: wherever `GOOGLE_MCP_CREDENTIALS_PATH` points (per
  account, can be shared/reused across accounts and services since it's the
  same OAuth client).
- Token (per account): `GOOGLE_MCP_TOKEN_PATH` if set explicitly, otherwise
  `mcp-servers/google/.credentials/token-<label>.json` if
  `GOOGLE_MCP_ACCOUNT_LABEL` is set, otherwise
  `mcp-servers/google/.credentials/token.json`. All gitignored, `chmod 600`.

## Revoking access

Go to [myaccount.google.com/permissions](https://myaccount.google.com/permissions),
find this app under third-party access, and remove it. Then delete the
corresponding local token file so the connector correctly reports
"not authorized" again.
