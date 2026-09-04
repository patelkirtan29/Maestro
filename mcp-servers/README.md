# mcp-servers/ — local MCP connector pattern

This directory holds small, local Model Context Protocol (MCP) servers that
give Claude Code access to specific external services (Gmail, and later
Calendar, Drive, Slack, GitHub, etc.).

## Convention

**One small wrapper per service, each built on that service's official SDK,
each its own `.mcp.json` entry.**

That means:

- Every connector is a standalone Node package under
  `mcp-servers/<service>/` — **not** a single shared workspace/monorepo
  package. Each has its own `package.json`, its own `node_modules`, and its
  own dependency versions. This keeps each connector simple to reason about,
  independently upgradable, and easy to delete without touching the others.
- Each connector wraps that service's **official SDK** (e.g. `googleapis`
  for Gmail/Calendar/Drive, `@slack/web-api` for Slack, `@octokit/rest` for
  GitHub) — never a third-party/community MCP package for the same service.
  We want the thinnest possible layer between the MCP tool surface and the
  vendor's own client library.
- Each connector is registered as its own entry in the project-root
  `.mcp.json` `mcpServers` map, with its own `command`/`args`/`env`.

## Layout

```
mcp-servers/
├── README.md              ← this file
├── gmail/
│   ├── package.json        ← standalone, not a workspace member
│   ├── SETUP.md            ← one-time manual Google Cloud OAuth setup
│   ├── README.md           ← install/auth/tools/troubleshooting
│   ├── src/
│   │   ├── auth.js         ← npm run auth: loopback OAuth, token refresh
│   │   └── server.js       ← stdio MCP server, tool definitions
│   └── .credentials/       ← gitignored; credentials.json + token.json live here
├── calendar/                ← (future) same shape as gmail/
├── drive/                   ← (future) same shape as gmail/
├── slack/                   ← (future) same shape as gmail/
└── github/                  ← (future) same shape as gmail/
```

Each `<service>/` package is self-contained: its own `package.json`
dependencies, its own auth script if the service needs OAuth, its own
`.credentials/` directory, its own server entry point.

## Shared conventions every connector must follow

1. **stdio transport only.** No HTTP/SSE server, no persistent network
   listener. A transient localhost loopback during a one-time, interactive
   OAuth consent exchange (run manually via `npm run auth`) is fine — that's
   not the MCP transport itself, just how the one-time token is obtained.
2. **Gitignored per-connector credential directory.** Every connector that
   needs credentials/tokens stores them under its own
   `mcp-servers/<service>/.credentials/` directory, and the root
   `.gitignore` must exclude it. Never commit a credentials or token file,
   under any name, anywhere in the repo.
3. **Env-var-based configuration.** Nothing that identifies the user's
   account, client ID/secret, or token contents lives in a committed file.
   Connectors read all of that from environment variables (paths to
   credential/token files, feature flags like an opt-in "enable send"
   switch), and those env vars are supplied via the `env` block of the
   connector's entry in `.mcp.json` (itself gitignored) — not hardcoded.
4. **Consistent `<service>_<verb>` tool naming.** MCP tool names are
   `snake_case`, prefixed with the service name, e.g. `gmail_search`,
   `gmail_list_messages`, `gmail_get_message`, `gmail_list_labels`,
   `gmail_send_message`. This keeps tool names unambiguous once multiple
   connectors are registered side by side (e.g. `calendar_list_events`,
   `slack_send_message`, `github_list_prs`).
5. **Read-oriented by default; mutating actions are opt-in.** Any tool that
   sends/writes/deletes data on the user's behalf (e.g. `gmail_send_message`)
   must be gated behind an explicit env var opt-in
   (`GMAIL_MCP_ENABLE_SEND=true`-style, following the pattern
   `<SERVICE>_MCP_ENABLE_<ACTION>`), disabled by default, and should only
   request the OAuth scope it needs when actually enabled.
6. **Manual, documented one-time setup.** Any service that requires OAuth
   app registration (a Google Cloud project, a Slack app, a GitHub OAuth
   app, etc.) gets a `SETUP.md` documenting the manual console steps a human
   must perform once. No connector automates browser-based consent flows or
   third-party developer console configuration — only the local token
   exchange after the user has manually created the app in the sequences
   documented in `SETUP.md`.

## Copy-and-adapt checklist for the next connector (e.g. Calendar, Drive, Slack, GitHub)

1. `mkdir mcp-servers/<service>` and copy `mcp-servers/gmail/package.json`
   as a starting point — rename the package, swap `googleapis` for the new
   service's official SDK if different (e.g. `@slack/web-api`,
   `@octokit/rest`; keep `googleapis` for Calendar/Drive since they share the
   same SDK as Gmail), keep `@modelcontextprotocol/sdk` as-is.
2. If the service uses OAuth: write `mcp-servers/<service>/SETUP.md`
   documenting the manual app-registration steps in that service's
   developer console, following the shape of `mcp-servers/gmail/SETUP.md`
   (project/app creation → enable the API → configure consent/scopes →
   create a client → download credentials to a gitignored path referenced
   by a `<SERVICE>_MCP_CREDENTIALS_PATH` env var).
3. Copy `mcp-servers/gmail/src/auth.js` as a starting point for
   `mcp-servers/<service>/src/auth.js` if the service needs a comparable
   loopback OAuth exchange; adapt scopes and token storage path
   (`<SERVICE>_MCP_TOKEN_PATH`).
4. Copy `mcp-servers/gmail/src/server.js` as a starting point for
   `mcp-servers/<service>/src/server.js`; keep the stdio transport
   boilerplate, replace the tool definitions with `<service>_<verb>` tools
   for that API, and gate any mutating tool behind a new
   `<SERVICE>_MCP_ENABLE_<ACTION>` env var, defaulting to disabled.
5. Add `mcp-servers/<service>/.credentials/` — no extra `.gitignore` entry
   should be needed if the root `.gitignore` already excludes
   `mcp-servers/*/.credentials/` (see below); otherwise add one.
6. Register the new server in the root `.mcp.json` `mcpServers` map, mirroring
   the `gmail` entry: absolute `node` command, absolute path to
   `mcp-servers/<service>/src/server.js`, and the service's env vars.
7. Run `git check-ignore -v` against the new `.credentials/` directory (and
   any other new path that could contain secrets) to confirm it can't be
   committed.
8. Write `mcp-servers/<service>/README.md` covering install, auth, tools
   with example invocations, and troubleshooting — following the shape of
   `mcp-servers/gmail/README.md`.
9. `npm install` in the new package directory, run the auth script if
   applicable, and smoke-test the server over stdio (list tools; exercise a
   read tool) before considering the connector done.
