#!/usr/bin/env node
// One-time (and re-run-as-needed) interactive OAuth authorization for the
// Google MCP connector (Gmail + Calendar, and future Google services). Uses
// a loopback HTTP redirect on localhost per Google's recommended flow for
// installed/desktop apps (RFC 8252) — this is NOT the MCP server transport,
// just a transient helper for this script.
//
// Usage: npm run auth   (from mcp-servers/google/)
//
// Requires GOOGLE_MCP_CREDENTIALS_PATH to already point at a Desktop-app
// OAuth client credentials JSON downloaded from Google Cloud Console — see
// SETUP.md. This script does not, and cannot, create that file for you.

import http from 'node:http';
import { exec } from 'node:child_process';
import {
  createOAuth2Client,
  saveToken,
  getEnabledScopes,
  getCredentialsPath,
  getTokenPath,
  getAccountLabel,
  isGmailSendEnabled,
  isCalendarCreateEnabled,
  isDriveCreateEnabled,
  isSheetsWriteEnabled,
  ConfigError,
} from './lib/oauth.js';

function tryOpenBrowser(url) {
  const platform = process.platform;
  const cmd =
    platform === 'darwin'
      ? `open "${url}"`
      : platform === 'win32'
        ? `start "" "${url}"`
        : `xdg-open "${url}"`;
  exec(cmd, () => {
    // Best-effort only — if this fails, the user still has the printed URL.
  });
}

function waitForAuthorizationCode(oAuth2Client, scopes) {
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      let reqUrl;
      try {
        reqUrl = new URL(req.url, `http://127.0.0.1`);
      } catch {
        res.writeHead(400).end();
        return;
      }
      if (reqUrl.pathname !== '/oauth2callback') {
        res.writeHead(404).end();
        return;
      }

      const error = reqUrl.searchParams.get('error');
      const code = reqUrl.searchParams.get('code');
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });

      if (error) {
        res.end(
          `<html><body><h1>Authorization failed</h1><p>${error}</p><p>You can close this tab and check the terminal.</p></body></html>`
        );
        server.close();
        reject(new Error(`Google returned an OAuth error: ${error}`));
        return;
      }

      res.end(
        '<html><body><h1>Google MCP authorized</h1><p>You can close this tab and return to the terminal.</p></body></html>'
      );
      server.close();
      resolve(code);
    });

    server.on('error', reject);

    server.listen(0, '127.0.0.1', () => {
      const { port } = server.address();
      const redirectUri = `http://127.0.0.1:${port}/oauth2callback`;
      oAuth2Client.redirectUri = redirectUri;

      const authUrl = oAuth2Client.generateAuthUrl({
        access_type: 'offline',
        prompt: 'consent',
        scope: scopes,
      });

      console.log('Open this URL in your browser to authorize Google MCP:\n');
      console.log(`  ${authUrl}\n`);
      console.log(`Waiting for authorization on http://127.0.0.1:${port} ...`);
      tryOpenBrowser(authUrl);
    });
  });
}

async function main() {
  console.log('Google MCP (Gmail + Calendar + Drive + Sheets) — one-time authorization\n');

  let oAuth2Client;
  try {
    oAuth2Client = await createOAuth2Client();
  } catch (err) {
    if (err instanceof ConfigError) {
      console.error(err.message);
      process.exitCode = 1;
      return;
    }
    throw err;
  }

  const label = getAccountLabel();
  if (label) console.log(`Account label: ${label}`);
  const scopes = getEnabledScopes();
  console.log(`Credentials: ${getCredentialsPath()}`);
  console.log(`Token will be saved to: ${getTokenPath()}`);
  console.log(`Requesting scopes:\n  ${scopes.join('\n  ')}`);

  if (isGmailSendEnabled()) {
    console.log('(gmail.send included because GOOGLE_MCP_ENABLE_GMAIL_SEND=true)');
  } else {
    console.log('(set GOOGLE_MCP_ENABLE_GMAIL_SEND=true before running auth again to also request gmail.send)');
  }
  if (isCalendarCreateEnabled()) {
    console.log('(calendar.events included because GOOGLE_MCP_ENABLE_CALENDAR_CREATE=true)');
  } else {
    console.log('(set GOOGLE_MCP_ENABLE_CALENDAR_CREATE=true before running auth again to also request calendar.events)');
  }
  if (isDriveCreateEnabled()) {
    console.log('(drive.file included because GOOGLE_MCP_ENABLE_DRIVE_CREATE=true)');
  } else {
    console.log('(set GOOGLE_MCP_ENABLE_DRIVE_CREATE=true before running auth again to also request drive.file)');
  }
  if (isSheetsWriteEnabled()) {
    console.log('(spreadsheets included because GOOGLE_MCP_ENABLE_SHEETS_WRITE=true)');
  } else {
    console.log('(set GOOGLE_MCP_ENABLE_SHEETS_WRITE=true before running auth again to also request full spreadsheets access)');
  }
  console.log('');

  const code = await waitForAuthorizationCode(oAuth2Client, scopes);
  const { tokens } = await oAuth2Client.getToken(code);
  await saveToken(tokens);

  console.log(`\nAuthorization complete. Token saved to:\n  ${getTokenPath()}`);
  console.log('(file permissions set to 600)');
  console.log('\nYou can now start the Google MCP server.');
}

main().catch((err) => {
  console.error(`\nAuthorization failed: ${err.message}`);
  process.exitCode = 1;
});
