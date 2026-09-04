# Gmail MCP Connector

A local, stdio-only [Model Context Protocol](https://modelcontextprotocol.io)
server exposing read-oriented Gmail tools (search, list, read, labels), built
directly on Google's official `googleapis` client and the official
`@modelcontextprotocol/sdk` — no third-party Gmail MCP package.

This connector is **device-local**: credentials and tokens live only on this
machine's disk, and access is scoped only to the mailbox you personally
authorize via your own Google account. It never syncs through, or touches,
the shared claude.ai account — Claude Code just runs it as a local
subprocess over stdio, like any other MCP server in `.mcp.json`.

See also: `mcp-servers/README.md` for the general multi-connector convention
this package follows, and `mcp-servers/gmail/SETUP.md` for the one-time
Google Cloud Console setup required before any of this works.

## Install

```
cd mcp-servers/gmail
npm install
```

## Auth (one-time, and again if scopes change)

1. Complete the manual Google Cloud Console steps in `SETUP.md` — creating a
   project, enabling the Gmail API, configuring the OAuth consent screen,
   and creating a Desktop-app OAuth client. Download that client's
   credentials JSON to `mcp-servers/gmail/.credentials/credentials.json` (or
   anywhere else, as long as `GMAIL_MCP_CREDENTIALS_PATH` points at it).

2. Make sure `GMAIL_MCP_CREDENTIALS_PATH` is set to the absolute path of
   that file. (If you're running this via Claude Code's `.mcp.json`, it's
   already set there — see "Registering with Claude Code" below. For running
   `npm run auth` from a plain terminal, export it in your shell first.)

3. Run:

   ```
   npm run auth
   ```

   This starts a one-time interactive flow: it prints (and best-effort
   opens) a Google consent URL, spins up a transient localhost loopback
   listener to receive the redirect, exchanges the returned code for a
   refresh token, and saves it to `GMAIL_MCP_TOKEN_PATH` (default:
   `mcp-servers/gmail/.credentials/token.json`) with file permissions `600`.

   If `GMAIL_MCP_CREDENTIALS_PATH` isn't set or doesn't point at a valid
   credentials file, this exits immediately with a message pointing you back
   to `SETUP.md` — it does not hang waiting for a browser that will never
   redirect anywhere useful.

4. Once a token exists, the server (`npm start`, or however Claude Code
   launches it) uses it automatically, silently refreshing the access token
   in the background as needed. You do not need to run `npm run auth` again
   unless the token is revoked/deleted or you change which scopes are
   requested (see "Enabling send" below).

## Available tools

All tools return JSON as their text content. IDs referenced below come from
`gmail_search` / `gmail_list_messages` results.

- **`gmail_search`** — search messages by [Gmail query
  syntax](https://support.google.com/mail/answer/7190).
  ```
  { "query": "from:billing@example.com is:unread newer_than:30d", "maxResults": 10 }
  ```
- **`gmail_list_messages`** — list recent messages, optionally by label.
  ```
  { "labelIds": ["INBOX"], "maxResults": 20 }
  ```
- **`gmail_list_threads`** — list recent conversation threads, optionally
  filtered by query or label.
  ```
  { "query": "subject:invoice", "maxResults": 10 }
  ```
- **`gmail_get_message`** — fetch one message's headers (Subject/From/To/Cc/Date)
  and decoded plaintext body.
  ```
  { "messageId": "18f2a9c0b1e4d3aa" }
  ```
- **`gmail_list_labels`** — list all labels in the mailbox. No arguments.

All list/search tools cap `maxResults` at 50 (default 10) and return a
`nextPageToken` you can pass back in as `pageToken` to page further.

### Send (opt-in, disabled by default)

- **`gmail_send_message`** — only registered at all when
  `GMAIL_MCP_ENABLE_SEND=true` is set. With it unset (the default), the tool
  doesn't appear in `tools/list` — there's nothing to accidentally invoke.
  ```
  { "to": "someone@example.com", "subject": "Hi", "body": "Plaintext body." }
  ```
  Enabling it for the first time requires the `gmail.send` scope, which
  wasn't part of your original consent grant — **re-run `npm run auth`**
  after setting `GMAIL_MCP_ENABLE_SEND=true` so Google re-issues a token
  covering the new scope.

## Registering with Claude Code

Already done for this repo at `/Users/kirtan/Projects/Maestro/.mcp.json`
(gitignored, device-local) with an absolute `node` path, absolute path to
`src/server.js`, and the three env vars above. Claude Code picks up
`.mcp.json` automatically; no further registration step is needed. If you
ever need to recreate that entry (e.g. on a new machine), see
`mcp-servers/README.md`'s copy-and-adapt checklist for the general shape.

## Troubleshooting

- **"GMAIL_MCP_CREDENTIALS_PATH is not set" / "credentials not found"** —
  you haven't finished `SETUP.md` yet, or the env var / file path is wrong.
- **"No Gmail authorization found (no token at ...)"** — run
  `npm run auth` from `mcp-servers/gmail/`.
- **Expired or revoked token** (API calls start failing with an
  authorization/invalid_grant error) — this usually means access was revoked
  from https://myaccount.google.com/permissions, or the refresh token
  otherwise stopped working. Delete the file at `GMAIL_MCP_TOKEN_PATH` and
  run `npm run auth` again.
- **Scope changes** (e.g. turning on `GMAIL_MCP_ENABLE_SEND`) — a token
  issued for a smaller scope set does not automatically gain new scopes.
  Re-run `npm run auth` any time the effective scope set changes.
- **"Gmail API error: ..."** — the underlying error message from Google's
  API is passed through directly; common causes are rate limiting, an
  invalid message/thread ID, or a malformed search query.

## Device-local by design

Everything this connector reads or writes — the OAuth client credentials,
the refresh token, and the mailbox contents it fetches at runtime — stays on
this machine. It is not part of, and never flows through, the shared
claude.ai account. If you use Claude Code on another machine, you'll need to
repeat the setup in `SETUP.md` and `npm run auth` there independently.
