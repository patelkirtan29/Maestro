// Shared OAuth/token handling used by both `npm run auth` (src/auth.js) and
// the MCP server itself (src/server.js). Keeping this in one place means
// both entry points agree on scopes, file locations, and error messages.
//
// This module is intentionally generalized across every Google service this
// package exposes (Gmail, Calendar, and future ones like Drive) — one OAuth2
// client, one combined scope list, one token file per account, shared by
// every `google.<service>({ version, auth })` client built in server.js.

import { readFile, writeFile, mkdir, chmod } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { google } from 'googleapis';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
// mcp-servers/google/src/lib -> mcp-servers/google
const PACKAGE_ROOT = path.resolve(__dirname, '..', '..');
const DEFAULT_TOKEN_PATH = path.join(PACKAGE_ROOT, '.credentials', 'token.json');

export const GMAIL_READONLY_SCOPE = 'https://www.googleapis.com/auth/gmail.readonly';
export const GMAIL_SEND_SCOPE = 'https://www.googleapis.com/auth/gmail.send';
// Covers creating/reading/updating/deleting drafts (does not grant sending or
// modifying arbitrary existing mail) — needed for gmail_create_draft.
export const GMAIL_COMPOSE_SCOPE = 'https://www.googleapis.com/auth/gmail.compose';
export const CALENDAR_READONLY_SCOPE = 'https://www.googleapis.com/auth/calendar.readonly';
export const CALENDAR_EVENTS_SCOPE = 'https://www.googleapis.com/auth/calendar.events';
// drive.file only grants access to files this app itself creates/opens via
// the picker (not the user's whole Drive) — deliberately narrower than the
// full drive.readonly scope for the create/write path.
export const DRIVE_READONLY_SCOPE = 'https://www.googleapis.com/auth/drive.readonly';
export const DRIVE_FILE_SCOPE = 'https://www.googleapis.com/auth/drive.file';
export const SHEETS_READONLY_SCOPE = 'https://www.googleapis.com/auth/spreadsheets.readonly';
export const SHEETS_SCOPE = 'https://www.googleapis.com/auth/spreadsheets';

/** Raised for setup/config problems the user must fix (missing/invalid files, env vars). */
export class ConfigError extends Error {}

/** Raised when there's no valid token yet and the user needs to run `npm run auth`. */
export class AuthRequiredError extends Error {}

export function isGmailSendEnabled() {
  return process.env.GOOGLE_MCP_ENABLE_GMAIL_SEND === 'true';
}

export function isCalendarCreateEnabled() {
  return process.env.GOOGLE_MCP_ENABLE_CALENDAR_CREATE === 'true';
}

export function isDriveCreateEnabled() {
  return process.env.GOOGLE_MCP_ENABLE_DRIVE_CREATE === 'true';
}

export function isSheetsWriteEnabled() {
  return process.env.GOOGLE_MCP_ENABLE_SHEETS_WRITE === 'true';
}

/**
 * Combined scopes to request/expect across every Google service this package
 * wraps, based on which opt-in mutating tools are enabled. Always includes
 * the read-oriented scopes for Gmail, Calendar, Drive, and Sheets; adds the
 * mutating scope for each service only when its respective feature flag is
 * set.
 */
export function getEnabledScopes() {
  const scopes = [
    GMAIL_READONLY_SCOPE,
    GMAIL_COMPOSE_SCOPE,
    CALENDAR_READONLY_SCOPE,
    DRIVE_READONLY_SCOPE,
    SHEETS_READONLY_SCOPE,
  ];
  if (isGmailSendEnabled()) scopes.push(GMAIL_SEND_SCOPE);
  if (isCalendarCreateEnabled()) scopes.push(CALENDAR_EVENTS_SCOPE);
  if (isDriveCreateEnabled()) scopes.push(DRIVE_FILE_SCOPE);
  if (isSheetsWriteEnabled()) scopes.push(SHEETS_SCOPE);
  return scopes;
}

/**
 * Optional label distinguishing multiple Google accounts connected through
 * this same wrapper (e.g. "personal", "gwu"). Unset by default so the
 * original single-account setup keeps working with no changes required.
 */
export function getAccountLabel() {
  return process.env.GOOGLE_MCP_ACCOUNT_LABEL || null;
}

export function getCredentialsPath() {
  const p = process.env.GOOGLE_MCP_CREDENTIALS_PATH;
  if (!p) {
    throw new ConfigError(
      'GOOGLE_MCP_CREDENTIALS_PATH is not set.\n\n' +
        'It must point to the OAuth client credentials JSON downloaded from\n' +
        'Google Cloud Console. See mcp-servers/google/SETUP.md to create one,\n' +
        'then set GOOGLE_MCP_CREDENTIALS_PATH to its absolute path (e.g. in the\n' +
        'env block of this server\'s entry in .mcp.json).'
    );
  }
  return p;
}

export function getTokenPath() {
  // Explicit path always wins (highest precedence, backward compatible with
  // existing setups).
  if (process.env.GOOGLE_MCP_TOKEN_PATH) return process.env.GOOGLE_MCP_TOKEN_PATH;
  // Otherwise, an account label derives a dedicated token file, so adding a
  // new Google account is just: pick a label, run `npm run auth` with it
  // set, add one more entry to .mcp.json with that same label. No code
  // changes.
  const label = getAccountLabel();
  if (label) return path.join(PACKAGE_ROOT, '.credentials', `token-${label}.json`);
  // No label, no explicit path: the original single-account default.
  return DEFAULT_TOKEN_PATH;
}

async function loadClientCredentials() {
  const credPath = getCredentialsPath();
  if (!existsSync(credPath)) {
    throw new ConfigError(
      `Google OAuth client credentials not found at:\n  ${credPath}\n\n` +
        'Follow mcp-servers/google/SETUP.md to create a Google Cloud Desktop-app\n' +
        'OAuth client and download its credentials JSON to this path (or point\n' +
        'GOOGLE_MCP_CREDENTIALS_PATH at wherever you saved it).'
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
        'Re-download it from Google Cloud Console following mcp-servers/google/SETUP.md.'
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
      ? `GOOGLE_MCP_ACCOUNT_LABEL=${label} npm run auth`
      : 'npm run auth';
    throw new AuthRequiredError(
      `No Google authorization found${label ? ` for account "${label}"` : ''} ` +
        `(no token at ${getTokenPath()}).\n\n` +
        'Run this once to authorize:\n' +
        `  cd mcp-servers/google && ${authCmd}\n\n` +
        'If you haven\'t created Google Cloud OAuth credentials yet, start with\n' +
        'mcp-servers/google/SETUP.md.'
    );
  }
  oAuth2Client.setCredentials(token);
  // googleapis fires 'tokens' on silent refresh (new access_token, and
  // occasionally a rotated refresh_token). Persist whatever it gives us,
  // merged over what we already had, so refresh_token is never dropped.
  oAuth2Client.on('tokens', (rotated) => {
    saveToken({ ...token, ...rotated }).catch((err) => {
      console.error(`Warning: failed to persist refreshed Google token: ${err.message}`);
    });
  });
  return oAuth2Client;
}
