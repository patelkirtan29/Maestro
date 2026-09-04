# Gmail MCP Connector — One-Time Google Cloud OAuth Setup

This is a **manual, one-time setup** you (the human) perform in the Google
Cloud Console and your browser. Nothing in this repo automates these steps —
they require your own Google account and your own consent.

Once complete, you'll have a `credentials.json` file on disk that the
connector's `npm run auth` script (see `mcp-servers/gmail/README.md`) uses to
obtain a refresh token for day-to-day use.

---

## 1. Create a Google Cloud project

1. Go to https://console.cloud.google.com/projectcreate
2. Give it any name (e.g. "gmail-mcp-local") — this is just a container for
   the API credentials, not a production app.
3. Select the new project once it's created.

## 2. Enable the Gmail API

1. Go to https://console.cloud.google.com/apis/library/gmail.googleapis.com
2. Make sure your new project is selected in the top project picker.
3. Click **Enable**.

## 3. Configure the OAuth consent screen

1. Go to https://console.cloud.google.com/apis/credentials/consent
2. Choose **External** as the user type (Internal requires a Google
   Workspace org; External works fine for personal Gmail accounts and simply
   stays in "Testing" mode, which is what we want here).
3. Fill in the required fields (app name, user support email, developer
   contact email) — any reasonable values are fine since this app is never
   submitted for verification.
4. On the **Scopes** step, you do not need to add scopes here — the
   connector requests them directly at auth time (see below). You can skip
   this step.
5. On the **Test users** step, add **your own Google account email** (the
   mailbox you want the connector to access) as the sole test user.
6. Save. Leave the app in **Testing** publishing status — do NOT submit it
   for verification. Apps in Testing status work indefinitely for the test
   users you've explicitly added; they just show an "unverified app" warning
   screen during consent, which you click through for your own app.

## 4. Create a Desktop-app OAuth client

1. Go to https://console.cloud.google.com/apis/credentials
2. Click **Create Credentials → OAuth client ID**.
3. Application type: **Desktop app**.
4. Give it any name (e.g. "gmail-mcp-desktop").
5. Click **Create**, then **Download JSON** on the resulting client.

## 5. Store the credentials file locally

1. Move the downloaded JSON file to:

   ```
   mcp-servers/gmail/.credentials/credentials.json
   ```

   Create the `.credentials/` directory if it doesn't exist yet. This path
   (and its parent directory) is covered by the repo's `.gitignore` — it must
   never be committed.

2. Set the `GMAIL_MCP_CREDENTIALS_PATH` environment variable to the absolute
   path of that file, e.g. in your shell profile or in the `.mcp.json` env
   block that registers this server:

   ```
   GMAIL_MCP_CREDENTIALS_PATH=/absolute/path/to/mcp-servers/gmail/.credentials/credentials.json
   ```

   Nothing in this repo (including this doc) should ever contain the actual
   client ID or client secret — always reference the file by path via this
   env var.

## 6. Run the one-time auth flow

Once `GMAIL_MCP_CREDENTIALS_PATH` points at your downloaded credentials, run:

```
cd mcp-servers/gmail
npm install
npm run auth
```

This opens/prints a Google consent URL in your browser using a local
loopback redirect. Sign in with the same account you added as a test user,
approve the requested scopes, and the script will exchange the resulting
code for a refresh token and save it to the path pointed at by
`GMAIL_MCP_TOKEN_PATH` (default: `mcp-servers/gmail/.credentials/token.json`).
See `mcp-servers/gmail/README.md` for full details on that script.

## Scopes used

- **`https://www.googleapis.com/auth/gmail.readonly`** — requested by
  default. Covers all read/search tools (search messages, list
  messages/threads, fetch a message, list labels).
- **`https://www.googleapis.com/auth/gmail.send`** — requested **only** if
  you explicitly opt in to the send-message tool by setting
  `GMAIL_MCP_ENABLE_SEND=true`. If you never set that variable, this scope
  is never requested and the send tool is not exposed.

If you change which scopes are requested (e.g. later enabling send), Google
will require you to re-run `npm run auth` — a token issued for a smaller
scope set will not automatically pick up newly added scopes.

## Where files live on disk

| File | Purpose | Env var | Committed? |
|---|---|---|---|
| `mcp-servers/gmail/.credentials/credentials.json` | OAuth client ID/secret you downloaded from Google Cloud Console | `GMAIL_MCP_CREDENTIALS_PATH` | Never |
| `mcp-servers/gmail/.credentials/token.json` | Refresh token produced by `npm run auth`, permission `600` | `GMAIL_MCP_TOKEN_PATH` | Never |

Both live under `mcp-servers/gmail/.credentials/`, which is excluded via the
repo's root `.gitignore`.

## Revoking access later

If you want to revoke the connector's access to your Gmail account at any
time:

1. Go to https://myaccount.google.com/permissions
2. Find the OAuth client you created (by the name you gave it in step 4)
   under "Third-party apps with account access" (or "Apps with access to
   your account").
3. Click it, then **Remove Access**.
4. Locally, delete `mcp-servers/gmail/.credentials/token.json` so the
   connector doesn't keep trying to use the now-invalid refresh token — it
   will print an actionable error telling you to re-run `npm run auth`.

You can also delete the OAuth client entirely (or the whole Google Cloud
project) from the Cloud Console if you no longer want the connector to
exist at all.
