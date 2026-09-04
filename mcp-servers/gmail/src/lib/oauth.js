// Shared OAuth/token handling used by both `npm run auth` (src/auth.js) and
// the MCP server itself (src/server.js). Keeping this in one place means
// both entry points agree on scopes, file locations, and error messages.

import { readFile, writeFile, mkdir, chmod } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { google } from 'googleapis';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
// mcp-servers/gmail/src/lib -> mcp-servers/gmail
const PACKAGE_ROOT = path.resolve(__dirname, '..', '..');
const DEFAULT_TOKEN_PATH = path.join(PACKAGE_ROOT, '.credentials', 'token.json');

export const READONLY_SCOPE = 'https://www.googleapis.com/auth/gmail.readonly';
export const SEND_SCOPE = 'https://www.googleapis.com/auth/gmail.send';
// Covers creating/reading/updating/deleting drafts (does not grant sending or
// modifying arbitrary existing mail) — needed for gmail_create_draft.
export const COMPOSE_SCOPE = 'https://www.googleapis.com/auth/gmail.compose';

/** Raised for setup/config problems the user must fix (missing/invalid files, env vars). */
export class ConfigError extends Error {}

/** Raised when there's no valid token yet and the user needs to run `npm run auth`. */
export class AuthRequiredError extends Error {}

export function isSendEnabled() {
  return process.env.GMAIL_MCP_ENABLE_SEND === 'true';
}

/** Scopes to request/expect, based on whether the send tool is opted into. */
export function getEnabledScopes() {
  const scopes = [READONLY_SCOPE, COMPOSE_SCOPE];
  if (isSendEnabled()) scopes.push(SEND_SCOPE);
  return scopes;
}

/**
 * Optional label distinguishing multiple Gmail accounts connected through this
 * same wrapper (e.g. "personal", "gwu"). Unset by default so the original
 * single-account setup keeps working with no changes required.
 */
export function getAccountLabel() {
  return process.env.GMAIL_MCP_ACCOUNT_LABEL || null;
}

export function getCredentialsPath() {
  const p = process.env.GMAIL_MCP_CREDENTIALS_PATH;
  if (!p) {
    throw new ConfigError(
      'GMAIL_MCP_CREDENTIALS_PATH is not set.\n\n' +
        'It must point to the OAuth client credentials JSON downloaded from\n' +
        'Google Cloud Console. See mcp-servers/gmail/SETUP.md to create one,\n' +
        'then set GMAIL_MCP_CREDENTIALS_PATH to its absolute path (e.g. in the\n' +
        'env block of this server\'s entry in .mcp.json).'
    );
  }
  return p;
}

export function getTokenPath() {
  // Explicit path always wins (backward compatible with existing setups).
  if (process.env.GMAIL_MCP_TOKEN_PATH) return process.env.GMAIL_MCP_TOKEN_PATH;
  // Otherwise, an account label derives a dedicated token file, so adding a
  // new Gmail account is just: pick a label, run `npm run auth` with it set,
  // add one more entry to .mcp.json with that same label. No code changes.
  const label = getAccountLabel();
  if (label) return path.join(PACKAGE_ROOT, '.credentials', `token-${label}.json`);
  // No label, no explicit path: the original single-account default.
  return DEFAULT_TOKEN_PATH;
}

async function loadClientCredentials() {
  const credPath = getCredentialsPath();
  if (!existsSync(credPath)) {
    throw new ConfigError(
      `Gmail OAuth client credentials not found at:\n  ${credPath}\n\n` +
        'Follow mcp-servers/gmail/SETUP.md to create a Google Cloud Desktop-app\n' +
        'OAuth client and download its credentials JSON to this path (or point\n' +
        'GMAIL_MCP_CREDENTIALS_PATH at wherever you saved it).'
    );
  }
  let parsed;
  try {
    parsed = JSON.parse(await readFile(credPath, 'utf8'));
  } catch (err) {
    throw new ConfigError(
      `Could not parse credentials file at ${credPath} as JSON: ${err.message}`
    );
  }
  const key = parsed.installed || parsed.web;
  if (!key || !key.client_id || !key.client_secret) {
    throw new ConfigError(
      `Credentials file at ${credPath} doesn't look like a Desktop-app OAuth\n` +
        'client JSON (expected an "installed" key with client_id/client_secret).\n' +
        'Re-download it from Google Cloud Console following mcp-servers/gmail/SETUP.md.'
    );
  }
  return key;
}

/** Build an OAuth2 client from the stored client credentials (no token loaded yet). */
export async function createOAuth2Client({ redirectUri } = {}) {
  const { client_id, client_secret, redirect_uris } = await loadClientCredentials();
  const fallback = (redirect_uris && redirect_uris[0]) || 'http://localhost';
  return new google.auth.OAuth2(client_id, client_secret, redirectUri || fallback);
}

export async function loadSavedToken() {
  const tokenPath = getTokenPath();
  if (!existsSync(tokenPath)) return null;
  try {
    return JSON.parse(await readFile(tokenPath, 'utf8'));
  } catch (err) {
    throw new ConfigError(`Could not parse token file at ${tokenPath}: ${err.message}`);
  }
}

/** Persist tokens with restrictive (600) permissions. */
export async function saveToken(tokens) {
  const tokenPath = getTokenPath();
  await mkdir(path.dirname(tokenPath), { recursive: true });
  await writeFile(tokenPath, JSON.stringify(tokens, null, 2), { mode: 0o600 });
  await chmod(tokenPath, 0o600);
}

/**
 * Returns an OAuth2 client with saved credentials loaded, wired to persist
 * silently-refreshed access tokens as googleapis rotates them. Throws
 * AuthRequiredError with an actionable message if no token exists yet.
 */
export async function getAuthorizedClient() {
  const oAuth2Client = await createOAuth2Client();
  const token = await loadSavedToken();
  if (!token) {
    const label = getAccountLabel();
    const authCmd = label
      ? `GMAIL_MCP_ACCOUNT_LABEL=${label} npm run auth`
      : 'npm run auth';
    throw new AuthRequiredError(
      `No Gmail authorization found${label ? ` for account "${label}"` : ''} ` +
        `(no token at ${getTokenPath()}).\n\n` +
        'Run this once to authorize:\n' +
        `  cd mcp-servers/gmail && ${authCmd}\n\n` +
        'If you haven\'t created Google Cloud OAuth credentials yet, start with\n' +
        'mcp-servers/gmail/SETUP.md.'
    );
  }
  oAuth2Client.setCredentials(token);
  // googleapis fires 'tokens' on silent refresh (new access_token, and
  // occasionally a rotated refresh_token). Persist whatever it gives us,
  // merged over what we already had, so refresh_token is never dropped.
  oAuth2Client.on('tokens', (rotated) => {
    saveToken({ ...token, ...rotated }).catch((err) => {
      console.error(`Warning: failed to persist refreshed Gmail token: ${err.message}`);
    });
  });
  return oAuth2Client;
}
