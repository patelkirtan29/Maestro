# mcp-servers/ — local MCP connector pattern

This directory holds small, local Model Context Protocol (MCP) servers that
give Claude Code access to specific external services (Google's Gmail +
Calendar today, and later other providers like Slack, GitHub, etc.).

## Convention

**One shared wrapper per *provider SDK*, not per individual service.**

That means:

- All services that share the same provider's official SDK live in ONE
  package. Gmail and Calendar both use Google's official `googleapis`
  client, so they share `mcp-servers/google/` — one `package.json`, one
  `node_modules` install, one OAuth client, one token per Google account.
  This matters in practice: `googleapis` is a large dependency (~250MB
  installed) that bundles generated clients for every Google API, so
  splitting Gmail and Calendar into separate packages meant installing it
  twice for no benefit. Adding Drive later means adding `drive_*` tools
  directly into the existing `mcp-servers/google/` package — not a new
  directory.
- A genuinely different provider with its own SDK (e.g. Slack's
  `@slack/web-api`, GitHub's `@octokit/rest`) gets its own separate
  top-level package under `mcp-servers/<provider>/`, since there's no shared
  dependency to deduplicate across providers.
- Every connector wraps that provider's **official SDK** — never a
  third-party/community MCP package for the same service. We want the
  thinnest possible layer between the MCP tool surface and the vendor's own
  client library.
- Each connector is registered as its own entry (or, for multi-account
  support, one entry per account) in the project-root `.mcp.json`
  `mcpServers` map.

## Layout

```
mcp-servers/
├── README.md              ← this file
└── google/                ← Gmail + Calendar (+ future Drive, etc.)
    ├── package.json        ← standalone, not a workspace member
    ├── SETUP.md            ← one-time manual Google Cloud OAuth setup
    ├── README.md           ← install/auth/tools/troubleshooting
    ├── .env                ← gitignored; local-only config for `npm run auth`/`npm start`
    ├── .credentials/       ← gitignored; credentials.json + token[-<label>].json live here
    └── src/
        ├── auth.js         ← npm run auth: loopback OAuth, token refresh
        ├── server.js       ← stdio MCP server, all tool definitions (gmail_*, calendar_*, google_whoami)
        └── lib/
            ├── oauth.js           ← shared OAuth/token handling, multi-account label support
            ├── gmailHelpers.js    ← message/header parsing
            └── calendarHelpers.js ← event summarizing, maxResults clamping

# future, genuinely different providers get their own top-level package:
# ├── slack/                 ← same shape as google/, own package.json/node_modules
# └── github/                ← same shape as google/, own package.json/node_modules
```

Multiple Google accounts are supported without duplicating any code: each
account gets its own `.mcp.json` entry (e.g. `google`, `google_personal`)
pointing at the *same* `mcp-servers/google/src/server.js`, distinguished by
a `GOOGLE_MCP_ACCOUNT_LABEL` env var. See `mcp-servers/google/README.md` for
the exact pattern — the same approach generalizes to any future provider
package.

## Shared conventions every connector must follow

1. **stdio transport only.** No HTTP/SSE server, no persistent network
   listener. A transient localhost loopback during a one-time, interactive
   OAuth consent exchange (run manually via `npm run auth`) is fine — that's
   not the MCP transport itself, just how the one-time token is obtained.
2. **Gitignored per-connector credential directory.** Every connector that
   needs credentials/tokens stores them under its own
   `mcp-servers/<provider>/.credentials/` directory, and the root
   `.gitignore` must exclude it (`mcp-servers/*/.credentials/`). Never
   commit a credentials or token file, under any name, anywhere in the repo.
3. **Env-var-based configuration.** Nothing that identifies the user's
   account, client ID/secret, or token contents lives in a committed file.
   Connectors read all of that from environment variables (paths to
   credential/token files, feature flags like an opt-in "enable send"
   switch, account labels), supplied via the `env` block of the connector's
   entry in `.mcp.json` (itself gitignored) — not hardcoded.
4. **Consistent `<service>_<verb>` tool naming**, even when multiple
   services share one package. MCP tool names are `snake_case`, prefixed
   with the *service*, not the provider package — e.g. `gmail_search`,
   `gmail_get_message`, `calendar_list_events`, `calendar_create_event`. A
   single `<provider>_whoami` tool (e.g. `google_whoami`) can cover identity
   for every service in that provider's package, since they share one
   authorized account.
5. **Read-oriented by default; mutating actions are opt-in.** Any tool that
   sends/writes/deletes data on the user's behalf (e.g. `gmail_send_message`,
   `calendar_create_event`) must be gated behind an explicit env var opt-in
   (`<PROVIDER>_MCP_ENABLE_<ACTION>=true`-style), disabled by default (not
   registered at all when off, so it's invisible in `tools/list` rather than
   registered-then-blocked), and should only request the OAuth scope it
   needs when actually enabled.
6. **Manual, documented one-time setup.** Any provider that requires OAuth
   app registration (a Google Cloud project, a Slack app, a GitHub OAuth
   app, etc.) gets a `SETUP.md` documenting the manual console steps a human
   must perform once. No connector automates browser-based consent flows or
   third-party developer console configuration — only the local token
   exchange after the user has manually created the app in the sequence
   documented in `SETUP.md`.
7. **Multi-account via account labels, not duplicated code.** A provider
   package that might ever need more than one authorized account (personal
   vs. work, etc.) supports a `<PROVIDER>_MCP_ACCOUNT_LABEL` env var: when
   set (and no explicit `<PROVIDER>_MCP_TOKEN_PATH` override), the token
   path is derived as `.credentials/token-<label>.json`; when unset, it
   falls back to `.credentials/token.json`. Adding an account is then just:
   pick a label, add one more `.mcp.json` entry with that label, run
   `<PROVIDER>_MCP_ACCOUNT_LABEL=<label> npm run auth` — no code changes.

## Adding a new service from an existing provider (e.g. Google Drive)

1. Add the new scope(s) to that provider's `oauth.js` `getEnabledScopes()`
   (gated behind a new opt-in env var if the service needs mutating access).
2. Add `<service>_<verb>` tool registrations directly into that provider's
   existing `server.js`, using the already-authorized shared client
   (`google.drive({version: 'v3', auth})` alongside the existing
   `google.gmail(...)` / `google.calendar(...)` clients).
3. Update that provider's `SETUP.md` to mention enabling the new service's
   API, and its `README.md` to list the new tools.
4. No new directory, no new `package.json`, no new `.mcp.json` entry
   structure — existing accounts just need one more `npm run auth` run if
   the new service needs a scope they don't already have.

## Adding a genuinely new provider (e.g. Slack, GitHub)

1. `mkdir mcp-servers/<provider>` with its own `package.json` (that
   provider's official SDK + `@modelcontextprotocol/sdk` + `zod`).
2. If it uses OAuth: write `mcp-servers/<provider>/SETUP.md` following the
   shape of `mcp-servers/google/SETUP.md` (app creation → enable/configure →
   consent/scopes → client credentials → gitignored local path referenced by
   a `<PROVIDER>_MCP_CREDENTIALS_PATH` env var).
3. Copy `mcp-servers/google/src/auth.js` and `src/lib/oauth.js` as a
   starting point if a comparable loopback OAuth exchange applies; adapt
   scopes, env var prefix, and the account-label pattern from convention #7
   above.
4. Copy `mcp-servers/google/src/server.js`'s structure (accountLabel/
   accountSuffix, `withErrorHandling`, `textResult`/`errorResult`) as a
   starting point; replace the tool definitions with `<service>_<verb>`
   tools for that provider's services, gating mutating ones per convention
   #5.
5. Register in the root `.mcp.json`, run `git check-ignore -v` against the
   new `.credentials/` directory to confirm it's excluded, write a
   `README.md`, `npm install`, run the auth script, and smoke-test the
   server over stdio (list tools; exercise a read tool) before considering
   it done.
