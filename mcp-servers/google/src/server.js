#!/usr/bin/env node
// Google MCP server — stdio transport only.
//
// Built directly on the official `googleapis` client and the official
// `@modelcontextprotocol/sdk` (no third-party MCP package for any of these
// services). Covers Gmail, Google Calendar, Drive, and Sheets from ONE
// process, ONE shared OAuth2 client, and ONE `node_modules` install —
// avoiding a duplicated `googleapis` dependency across services from the
// same provider.
//
// Read-oriented tools are always available once authorized; each mutating
// tool is gated behind its own opt-in env var: gmail_send_message requires
// GOOGLE_MCP_ENABLE_GMAIL_SEND=true, calendar_create_event requires
// GOOGLE_MCP_ENABLE_CALENDAR_CREATE=true, drive_create_file requires
// GOOGLE_MCP_ENABLE_DRIVE_CREATE=true, sheets_update_values requires
// GOOGLE_MCP_ENABLE_SHEETS_WRITE=true.
//
// Authorization is handled by src/lib/oauth.js, populated by running
// `npm run auth` (see SETUP.md and README.md).

import { google } from 'googleapis';
import { z } from 'zod';
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';

import {
  getAuthorizedClient,
  isGmailSendEnabled,
  isCalendarCreateEnabled,
  isDriveCreateEnabled,
  isSheetsWriteEnabled,
  getAccountLabel,
  getTokenPath,
  AuthRequiredError,
  ConfigError,
} from './lib/oauth.js';
import { summarizeMessage, extractHeaders, extractPlainTextBody, clampMaxResults } from './lib/gmailHelpers.js';
import { summarizeEvent, clampMaxResults as clampMaxEvents } from './lib/calendarHelpers.js';

const accountLabel = getAccountLabel();
// Suffix shown in every tool description when this server instance is one of
// several connected Google accounts, so the model (and you) can tell them
// apart — e.g. "gmail_search [account: personal]" vs the default one.
const accountSuffix = accountLabel ? ` [account: ${accountLabel}]` : '';

const server = new McpServer({
  name: accountLabel ? `google-mcp-${accountLabel}` : 'google-mcp',
  version: '0.1.0',
});

/** Lazily build (and cache) authorized Gmail/Calendar API clients for this process. */
let authClientPromise = null;
function getAuth() {
  if (!authClientPromise) {
    authClientPromise = getAuthorizedClient().catch((err) => {
      // Don't cache a rejected auth attempt — a later call might succeed
      // once the user has run `npm run auth`.
      authClientPromise = null;
      throw err;
    });
  }
  return authClientPromise;
}
async function getGmail() {
  return google.gmail({ version: 'v1', auth: await getAuth() });
}
async function getCalendar() {
  return google.calendar({ version: 'v3', auth: await getAuth() });
}
async function getDrive() {
  return google.drive({ version: 'v3', auth: await getAuth() });
}
async function getSheets() {
  return google.sheets({ version: 'v4', auth: await getAuth() });
}

function textResult(obj) {
  return { content: [{ type: 'text', text: JSON.stringify(obj, null, 2) }] };
}

function errorResult(message) {
  return { content: [{ type: 'text', text: message }], isError: true };
}

/** Wraps a tool handler so config/auth errors become clean tool errors instead of crashes. */
function withErrorHandling(handler) {
  return async (...args) => {
    try {
      return await handler(...args);
    } catch (err) {
      if (err instanceof AuthRequiredError || err instanceof ConfigError) {
        return errorResult(err.message);
      }
      // googleapis errors carry useful detail in err.errors / err.message.
      const detail = err?.errors?.[0]?.message || err?.message || String(err);
      return errorResult(`Google API error: ${detail}`);
    }
  };
}

// ---------------------------------------------------------------------------
// google_whoami — reports which real account this connector instance is
// authorized for. One identity check covers both Gmail and Calendar, since
// they're the same Google account.
// ---------------------------------------------------------------------------
server.registerTool(
  'google_whoami',
  {
    title: 'Identify the authorized Google account',
    description: `Return the real email address and account label this connector instance (Gmail + Calendar + Drive + Sheets) is authorized for.${accountSuffix}`,
    inputSchema: {},
  },
  withErrorHandling(async () => {
    const auth = await getAuth();
    const oauth2 = google.oauth2({ version: 'v2', auth });
    const info = await oauth2.userinfo.get();
    return textResult({
      emailAddress: info.data.email,
      accountLabel: accountLabel || 'default',
      tokenPath: getTokenPath(),
    });
  })
);

// ---------------------------------------------------------------------------
// gmail_search — search messages using Gmail's query syntax.
// ---------------------------------------------------------------------------
server.registerTool(
  'gmail_search',
  {
    title: 'Search Gmail messages',
    description: `Search messages using Gmail query syntax (e.g. "from:someone@example.com is:unread", "subject:invoice newer_than:30d"). Returns a page of matching message summaries.${accountSuffix}`,
    inputSchema: {
      query: z.string().describe('Gmail search query syntax.'),
      maxResults: z.number().int().optional().describe('Max results to return (default 10, capped at 50).'),
      pageToken: z.string().optional().describe('Page token from a previous call, to fetch the next page.'),
    },
  },
  withErrorHandling(async ({ query, maxResults, pageToken }) => {
    const gmail = await getGmail();
    const list = await gmail.users.messages.list({
      userId: 'me',
      q: query,
      maxResults: clampMaxResults(maxResults),
      pageToken,
    });

    const ids = list.data.messages || [];
    const messages = await Promise.all(
      ids.map(async ({ id }) => {
        const msg = await gmail.users.messages.get({
          userId: 'me',
          id,
          format: 'metadata',
          metadataHeaders: ['Subject', 'From', 'Date'],
        });
        return summarizeMessage(msg.data);
      })
    );

    return textResult({
      messages,
      nextPageToken: list.data.nextPageToken || null,
      resultSizeEstimate: list.data.resultSizeEstimate ?? null,
    });
  })
);

// ---------------------------------------------------------------------------
// gmail_list_messages — list recent messages, optionally filtered by label.
// ---------------------------------------------------------------------------
server.registerTool(
  'gmail_list_messages',
  {
    title: 'List recent Gmail messages',
    description: `List recent messages, optionally filtered by one or more label IDs (e.g. ["INBOX", "UNREAD"]).${accountSuffix}`,
    inputSchema: {
      labelIds: z.array(z.string()).optional().describe('Only return messages with all of these label IDs.'),
      maxResults: z.number().int().optional().describe('Max results to return (default 10, capped at 50).'),
      pageToken: z.string().optional().describe('Page token from a previous call, to fetch the next page.'),
    },
  },
  withErrorHandling(async ({ labelIds, maxResults, pageToken }) => {
    const gmail = await getGmail();
    const list = await gmail.users.messages.list({
      userId: 'me',
      labelIds,
      maxResults: clampMaxResults(maxResults),
      pageToken,
    });

    const ids = list.data.messages || [];
    const messages = await Promise.all(
      ids.map(async ({ id }) => {
        const msg = await gmail.users.messages.get({
          userId: 'me',
          id,
          format: 'metadata',
          metadataHeaders: ['Subject', 'From', 'Date'],
        });
        return summarizeMessage(msg.data);
      })
    );

    return textResult({
      messages,
      nextPageToken: list.data.nextPageToken || null,
      resultSizeEstimate: list.data.resultSizeEstimate ?? null,
    });
  })
);

// ---------------------------------------------------------------------------
// gmail_list_threads — list recent threads.
// ---------------------------------------------------------------------------
server.registerTool(
  'gmail_list_threads',
  {
    title: 'List recent Gmail threads',
    description: `List recent conversation threads, optionally filtered by label IDs or a Gmail search query.${accountSuffix}`,
    inputSchema: {
      query: z.string().optional().describe('Optional Gmail search query syntax to filter threads.'),
      labelIds: z.array(z.string()).optional().describe('Only return threads with all of these label IDs.'),
      maxResults: z.number().int().optional().describe('Max results to return (default 10, capped at 50).'),
      pageToken: z.string().optional().describe('Page token from a previous call, to fetch the next page.'),
    },
  },
  withErrorHandling(async ({ query, labelIds, maxResults, pageToken }) => {
    const gmail = await getGmail();
    const list = await gmail.users.threads.list({
      userId: 'me',
      q: query,
      labelIds,
      maxResults: clampMaxResults(maxResults),
      pageToken,
    });

    const threads = (list.data.threads || []).map((t) => ({
      id: t.id,
      snippet: t.snippet,
      historyId: t.historyId,
    }));

    return textResult({
      threads,
      nextPageToken: list.data.nextPageToken || null,
      resultSizeEstimate: list.data.resultSizeEstimate ?? null,
    });
  })
);

// ---------------------------------------------------------------------------
// gmail_get_message — fetch a single message with headers + decoded plaintext.
// ---------------------------------------------------------------------------
server.registerTool(
  'gmail_get_message',
  {
    title: 'Get a Gmail message',
    description: `Fetch a single message by ID: relevant headers (Subject/From/To/Cc/Date), labels, and the decoded plaintext body.${accountSuffix}`,
    inputSchema: {
      messageId: z.string().describe('The Gmail message ID (from gmail_search or gmail_list_messages).'),
    },
  },
  withErrorHandling(async ({ messageId }) => {
    const gmail = await getGmail();
    const msg = await gmail.users.messages.get({ userId: 'me', id: messageId, format: 'full' });

    const headers = extractHeaders(msg.data.payload);
    const body = extractPlainTextBody(msg.data.payload);

    return textResult({
      id: msg.data.id,
      threadId: msg.data.threadId,
      labelIds: msg.data.labelIds || [],
      headers,
      snippet: msg.data.snippet,
      body,
    });
  })
);

// ---------------------------------------------------------------------------
// gmail_list_labels
// ---------------------------------------------------------------------------
server.registerTool(
  'gmail_list_labels',
  {
    title: 'List Gmail labels',
    description: `List all labels (system and user-created) in the authorized mailbox.${accountSuffix}`,
    inputSchema: {},
  },
  withErrorHandling(async () => {
    const gmail = await getGmail();
    const res = await gmail.users.labels.list({ userId: 'me' });
    const labels = (res.data.labels || []).map((l) => ({ id: l.id, name: l.name, type: l.type }));
    return textResult({ labels });
  })
);

// ---------------------------------------------------------------------------
// gmail_create_draft — always available (creates a draft only, never sends).
// ---------------------------------------------------------------------------
server.registerTool(
  'gmail_create_draft',
  {
    title: 'Create a Gmail draft',
    description: `Create a new draft email in the authorized mailbox. This only saves a draft — it never sends anything.${accountSuffix}`,
    inputSchema: {
      to: z.string().describe('Recipient email address (or comma-separated list).'),
      subject: z.string().describe('Email subject.'),
      body: z.string().describe('Plaintext email body.'),
      cc: z.string().optional().describe('Cc email address(es), comma-separated.'),
    },
  },
  withErrorHandling(async ({ to, subject, body, cc }) => {
    const gmail = await getGmail();
    const headerLines = [`To: ${to}`, cc ? `Cc: ${cc}` : null, `Subject: ${subject}`, 'Content-Type: text/plain; charset="UTF-8"']
      .filter(Boolean)
      .join('\r\n');
    const rawMessage = `${headerLines}\r\n\r\n${body}`;
    const encoded = Buffer.from(rawMessage).toString('base64url');

    const res = await gmail.users.drafts.create({
      userId: 'me',
      requestBody: { message: { raw: encoded } },
    });

    return textResult({
      draftId: res.data.id,
      messageId: res.data.message?.id,
      threadId: res.data.message?.threadId,
      status: 'draft_created',
    });
  })
);

// ---------------------------------------------------------------------------
// gmail_send_message — opt-in only (GOOGLE_MCP_ENABLE_GMAIL_SEND=true).
// ---------------------------------------------------------------------------
if (isGmailSendEnabled()) {
  server.registerTool(
    'gmail_send_message',
    {
      title: 'Send a Gmail message',
      description: `Send an email from the authorized mailbox. Only available because GOOGLE_MCP_ENABLE_GMAIL_SEND=true is set; requires the gmail.send scope (re-run npm run auth after enabling this for the first time).${accountSuffix}`,
      inputSchema: {
        to: z.string().describe('Recipient email address (or comma-separated list).'),
        subject: z.string().describe('Email subject.'),
        body: z.string().describe('Plaintext email body.'),
        cc: z.string().optional().describe('Cc email address(es), comma-separated.'),
      },
    },
    withErrorHandling(async ({ to, subject, body, cc }) => {
      const gmail = await getGmail();
      const headerLines = [`To: ${to}`, cc ? `Cc: ${cc}` : null, `Subject: ${subject}`, 'Content-Type: text/plain; charset="UTF-8"']
        .filter(Boolean)
        .join('\r\n');
      const rawMessage = `${headerLines}\r\n\r\n${body}`;
      const encoded = Buffer.from(rawMessage).toString('base64url');

      const res = await gmail.users.messages.send({ userId: 'me', requestBody: { raw: encoded } });
      return textResult({ id: res.data.id, threadId: res.data.threadId, status: 'sent' });
    })
  );
} else {
  console.error(
    'gmail_send_message is disabled (set GOOGLE_MCP_ENABLE_GMAIL_SEND=true to enable; requires re-running npm run auth for the gmail.send scope).'
  );
}

// ---------------------------------------------------------------------------
// calendar_list_calendars
// ---------------------------------------------------------------------------
server.registerTool(
  'calendar_list_calendars',
  {
    title: 'List Google Calendars',
    description: `List the calendars in the authorized account's calendar list.${accountSuffix}`,
    inputSchema: {},
  },
  withErrorHandling(async () => {
    const calendar = await getCalendar();
    const res = await calendar.calendarList.list();
    const calendars = (res.data.items || []).map((c) => ({
      id: c.id,
      summary: c.summary,
      primary: !!c.primary,
      accessRole: c.accessRole,
    }));
    return textResult({ calendars });
  })
);

// ---------------------------------------------------------------------------
// calendar_list_events
// ---------------------------------------------------------------------------
server.registerTool(
  'calendar_list_events',
  {
    title: 'List Google Calendar events',
    description: `List events on a calendar within an optional time range, with an optional text query.${accountSuffix}`,
    inputSchema: {
      calendarId: z.string().optional().describe('Calendar ID to list events from (default "primary").'),
      timeMin: z.string().optional().describe('ISO datetime lower bound (inclusive).'),
      timeMax: z.string().optional().describe('ISO datetime upper bound (exclusive).'),
      query: z.string().optional().describe('Free-text search query over event fields.'),
      maxResults: z.number().int().optional().describe('Max results to return (default 10, capped at 50).'),
      pageToken: z.string().optional().describe('Page token from a previous call, to fetch the next page.'),
    },
  },
  withErrorHandling(async ({ calendarId, timeMin, timeMax, query, maxResults, pageToken }) => {
    const calendar = await getCalendar();
    const res = await calendar.events.list({
      calendarId: calendarId || 'primary',
      timeMin,
      timeMax,
      q: query,
      maxResults: clampMaxEvents(maxResults),
      pageToken,
      singleEvents: true,
      orderBy: 'startTime',
    });

    return textResult({
      events: (res.data.items || []).map(summarizeEvent),
      nextPageToken: res.data.nextPageToken || null,
    });
  })
);

// ---------------------------------------------------------------------------
// calendar_get_event
// ---------------------------------------------------------------------------
server.registerTool(
  'calendar_get_event',
  {
    title: 'Get a Google Calendar event',
    description: `Fetch full details of a single event: summary, description, location, start/end, attendees, status.${accountSuffix}`,
    inputSchema: {
      calendarId: z.string().optional().describe('Calendar ID the event belongs to (default "primary").'),
      eventId: z.string().describe('The event ID (from calendar_list_events).'),
    },
  },
  withErrorHandling(async ({ calendarId, eventId }) => {
    const calendar = await getCalendar();
    const res = await calendar.events.get({ calendarId: calendarId || 'primary', eventId });
    const e = res.data;
    return textResult({
      id: e.id,
      summary: e.summary || null,
      description: e.description || null,
      location: e.location || null,
      start: e.start || null,
      end: e.end || null,
      attendees: e.attendees || [],
      htmlLink: e.htmlLink || null,
      status: e.status || null,
    });
  })
);

// ---------------------------------------------------------------------------
// calendar_create_event — opt-in only (GOOGLE_MCP_ENABLE_CALENDAR_CREATE=true).
// ---------------------------------------------------------------------------
if (isCalendarCreateEnabled()) {
  server.registerTool(
    'calendar_create_event',
    {
      title: 'Create a Google Calendar event',
      description: `Create a new event on a calendar. Only available because GOOGLE_MCP_ENABLE_CALENDAR_CREATE=true is set; requires the calendar.events scope (re-run npm run auth after enabling this for the first time).${accountSuffix}`,
      inputSchema: {
        calendarId: z.string().optional().describe('Calendar ID to create the event on (default "primary").'),
        summary: z.string().describe('Event title.'),
        start: z.string().describe('Start time — ISO datetime (e.g. "2026-09-10T14:00:00-04:00") or a date "2026-09-10" for all-day.'),
        end: z.string().describe('End time — same format as start.'),
        description: z.string().optional().describe('Event description.'),
        location: z.string().optional().describe('Event location.'),
        attendees: z.array(z.string()).optional().describe('Attendee email addresses.'),
      },
    },
    withErrorHandling(async ({ calendarId, summary, start, end, description, location, attendees }) => {
      const calendar = await getCalendar();
      const isAllDay = /^\d{4}-\d{2}-\d{2}$/.test(start);
      const timeKey = isAllDay ? 'date' : 'dateTime';

      const res = await calendar.events.insert({
        calendarId: calendarId || 'primary',
        requestBody: {
          summary,
          description,
          location,
          start: { [timeKey]: start },
          end: { [timeKey]: end },
          attendees: attendees?.map((email) => ({ email })),
        },
      });

      return textResult({ eventId: res.data.id, htmlLink: res.data.htmlLink, status: 'created' });
    })
  );
} else {
  console.error(
    'calendar_create_event is disabled (set GOOGLE_MCP_ENABLE_CALENDAR_CREATE=true to enable; requires re-running npm run auth for the calendar.events scope).'
  );
}

// ---------------------------------------------------------------------------
// drive_list_files
// ---------------------------------------------------------------------------
server.registerTool(
  'drive_list_files',
  {
    title: 'List Google Drive files',
    description: `List files/folders in Drive, optionally filtered by a Drive query (e.g. "name contains 'report'", "mimeType = 'application/vnd.google-apps.spreadsheet'").${accountSuffix}`,
    inputSchema: {
      query: z.string().optional().describe("Drive query syntax (the 'q' parameter) — see Drive API docs for the full grammar."),
      maxResults: z.number().int().optional().describe('Max results to return (default 10, capped at 50).'),
      pageToken: z.string().optional().describe('Page token from a previous call, to fetch the next page.'),
    },
  },
  withErrorHandling(async ({ query, maxResults, pageToken }) => {
    const drive = await getDrive();
    const res = await drive.files.list({
      q: query,
      pageSize: clampMaxEvents(maxResults),
      pageToken,
      fields: 'nextPageToken,files(id,name,mimeType,modifiedTime,size,webViewLink,parents)',
    });
    return textResult({
      files: res.data.files || [],
      nextPageToken: res.data.nextPageToken || null,
    });
  })
);

// ---------------------------------------------------------------------------
// drive_get_file — metadata only (not file content/binary download).
// ---------------------------------------------------------------------------
server.registerTool(
  'drive_get_file',
  {
    title: 'Get Google Drive file metadata',
    description: `Fetch metadata for a single file: name, mimeType, size, modifiedTime, parents, webViewLink. Does not download file content.${accountSuffix}`,
    inputSchema: {
      fileId: z.string().describe('The Drive file ID (from drive_list_files).'),
    },
  },
  withErrorHandling(async ({ fileId }) => {
    const drive = await getDrive();
    const res = await drive.files.get({
      fileId,
      fields: 'id,name,mimeType,modifiedTime,size,webViewLink,parents,description',
    });
    return textResult(res.data);
  })
);

// ---------------------------------------------------------------------------
// drive_create_file — opt-in only (GOOGLE_MCP_ENABLE_DRIVE_CREATE=true).
// Uses drive.file scope: this app can only see/manage files it creates
// itself, never the user's whole Drive — deliberately least-privilege.
// ---------------------------------------------------------------------------
if (isDriveCreateEnabled()) {
  server.registerTool(
    'drive_create_file',
    {
      title: 'Create a Google Drive file',
      description: `Create a new plain-text file in Drive with the given content. Only available because GOOGLE_MCP_ENABLE_DRIVE_CREATE=true is set; requires the drive.file scope, which limits this connector to files it creates itself (re-run npm run auth after enabling this for the first time).${accountSuffix}`,
      inputSchema: {
        name: z.string().describe('File name.'),
        content: z.string().describe('Plain-text file content.'),
        mimeType: z.string().optional().describe('MIME type (default "text/plain").'),
        parentId: z.string().optional().describe('Parent folder ID to create the file in (default: My Drive root).'),
      },
    },
    withErrorHandling(async ({ name, content, mimeType, parentId }) => {
      const drive = await getDrive();
      const res = await drive.files.create({
        requestBody: {
          name,
          mimeType: mimeType || 'text/plain',
          parents: parentId ? [parentId] : undefined,
        },
        media: {
          mimeType: mimeType || 'text/plain',
          body: content,
        },
        fields: 'id,name,webViewLink',
      });
      return textResult({ fileId: res.data.id, name: res.data.name, webViewLink: res.data.webViewLink, status: 'created' });
    })
  );
} else {
  console.error(
    'drive_create_file is disabled (set GOOGLE_MCP_ENABLE_DRIVE_CREATE=true to enable; requires re-running npm run auth for the drive.file scope).'
  );
}

// ---------------------------------------------------------------------------
// sheets_get_values
// ---------------------------------------------------------------------------
server.registerTool(
  'sheets_get_values',
  {
    title: 'Get Google Sheets values',
    description: `Read cell values from a spreadsheet range (e.g. "Sheet1!A1:C10").${accountSuffix}`,
    inputSchema: {
      spreadsheetId: z.string().describe('The spreadsheet ID (from its URL or drive_list_files).'),
      range: z.string().describe('A1 notation range, e.g. "Sheet1!A1:C10".'),
    },
  },
  withErrorHandling(async ({ spreadsheetId, range }) => {
    const sheets = await getSheets();
    const res = await sheets.spreadsheets.values.get({ spreadsheetId, range });
    return textResult({ range: res.data.range, values: res.data.values || [] });
  })
);

// ---------------------------------------------------------------------------
// sheets_list_sheets — list the tabs within a spreadsheet, not spreadsheet
// files themselves (use drive_list_files for that).
// ---------------------------------------------------------------------------
server.registerTool(
  'sheets_list_sheets',
  {
    title: 'List tabs in a Google Sheet',
    description: `List the individual sheet tabs (name, ID, dimensions) within one spreadsheet.${accountSuffix}`,
    inputSchema: {
      spreadsheetId: z.string().describe('The spreadsheet ID (from its URL or drive_list_files).'),
    },
  },
  withErrorHandling(async ({ spreadsheetId }) => {
    const sheets = await getSheets();
    const res = await sheets.spreadsheets.get({
      spreadsheetId,
      fields: 'properties.title,sheets(properties(sheetId,title,gridProperties))',
    });
    return textResult({
      spreadsheetTitle: res.data.properties?.title || null,
      sheets: (res.data.sheets || []).map((s) => s.properties),
    });
  })
);

// ---------------------------------------------------------------------------
// sheets_create_spreadsheet — opt-in only (GOOGLE_MCP_ENABLE_SHEETS_WRITE=true).
// ---------------------------------------------------------------------------
if (isSheetsWriteEnabled()) {
  server.registerTool(
    'sheets_create_spreadsheet',
    {
      title: 'Create a Google Sheet',
      description: `Create a new, empty Google Spreadsheet with the given title (optionally seeding the first sheet's values). Only available because GOOGLE_MCP_ENABLE_SHEETS_WRITE=true is set; requires the spreadsheets scope (re-run npm run auth after enabling this for the first time).${accountSuffix}`,
      inputSchema: {
        title: z.string().describe('Spreadsheet title.'),
        sheetTitle: z.string().optional().describe('Title for the first sheet tab (default "Sheet1").'),
        values: z.array(z.array(z.union([z.string(), z.number(), z.boolean(), z.null()]))).optional().describe('Optional 2D array of row values to seed starting at A1.'),
      },
    },
    withErrorHandling(async ({ title, sheetTitle, values }) => {
      const sheets = await getSheets();
      const res = await sheets.spreadsheets.create({
        requestBody: {
          properties: { title },
          sheets: sheetTitle ? [{ properties: { title: sheetTitle } }] : undefined,
        },
        fields: 'spreadsheetId,spreadsheetUrl,properties.title,sheets(properties(sheetId,title))',
      });
      const spreadsheetId = res.data.spreadsheetId;
      if (values && values.length) {
        const firstSheet = res.data.sheets?.[0]?.properties?.title || sheetTitle || 'Sheet1';
        await sheets.spreadsheets.values.update({
          spreadsheetId,
          range: `${firstSheet}!A1`,
          valueInputOption: 'USER_ENTERED',
          requestBody: { values },
        });
      }
      return textResult({
        spreadsheetId,
        spreadsheetUrl: res.data.spreadsheetUrl,
        title: res.data.properties?.title,
        sheets: res.data.sheets?.map((s) => s.properties),
        status: 'created',
      });
    })
  );
} else {
  console.error(
    'sheets_create_spreadsheet is disabled (set GOOGLE_MCP_ENABLE_SHEETS_WRITE=true to enable; requires re-running npm run auth for the spreadsheets scope).'
  );
}

// ---------------------------------------------------------------------------
// sheets_update_values — opt-in only (GOOGLE_MCP_ENABLE_SHEETS_WRITE=true).
// ---------------------------------------------------------------------------
if (isSheetsWriteEnabled()) {
  server.registerTool(
    'sheets_update_values',
    {
      title: 'Update Google Sheets values',
      description: `Overwrite cell values in a spreadsheet range. Only available because GOOGLE_MCP_ENABLE_SHEETS_WRITE=true is set; requires the spreadsheets scope (re-run npm run auth after enabling this for the first time).${accountSuffix}`,
      inputSchema: {
        spreadsheetId: z.string().describe('The spreadsheet ID.'),
        range: z.string().describe('A1 notation range to write, e.g. "Sheet1!A1:B2".'),
        values: z.array(z.array(z.union([z.string(), z.number(), z.boolean(), z.null()]))).describe('2D array of row values matching the range shape.'),
      },
    },
    withErrorHandling(async ({ spreadsheetId, range, values }) => {
      const sheets = await getSheets();
      const res = await sheets.spreadsheets.values.update({
        spreadsheetId,
        range,
        valueInputOption: 'USER_ENTERED',
        requestBody: { values },
      });
      return textResult({
        updatedRange: res.data.updatedRange,
        updatedCells: res.data.updatedCells,
        status: 'updated',
      });
    })
  );
} else {
  console.error(
    'sheets_update_values is disabled (set GOOGLE_MCP_ENABLE_SHEETS_WRITE=true to enable; requires re-running npm run auth for the spreadsheets scope).'
  );
}

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error('Google MCP server (Gmail + Calendar + Drive + Sheets) running on stdio.');
}

main().catch((err) => {
  console.error(`Google MCP server failed to start: ${err.message}`);
  process.exitCode = 1;
});
