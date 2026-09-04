#!/usr/bin/env node
// Gmail MCP server — stdio transport only.
//
// Built directly on the official `googleapis` client and the official
// `@modelcontextprotocol/sdk` (no third-party Gmail MCP package). Read-only
// tools (search/list/get/labels) are always available once authorized; the
// send tool is only registered when GMAIL_MCP_ENABLE_SEND=true.
//
// Authorization is handled by src/lib/oauth.js, which was populated by
// running `npm run auth` (see SETUP.md and README.md).

import { google } from 'googleapis';
import { z } from 'zod';
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';

import {
  getAuthorizedClient,
  isSendEnabled,
  getAccountLabel,
  getTokenPath,
  AuthRequiredError,
  ConfigError,
} from './lib/oauth.js';
import { summarizeMessage, extractHeaders, extractPlainTextBody, clampMaxResults } from './lib/gmailHelpers.js';

const accountLabel = getAccountLabel();
// Suffix shown in every tool description below when this server instance is
// one of several connected Gmail accounts, so the model (and you) can tell
// them apart — e.g. "gmail_search" from the "gwu" account vs the default one.
const accountSuffix = accountLabel ? ` [account: ${accountLabel}]` : '';

const server = new McpServer({
  name: accountLabel ? `gmail-mcp-${accountLabel}` : 'gmail-mcp',
  version: '0.1.0',
});

/** Lazily build (and cache) an authorized Gmail API client for this process. */
let gmailClientPromise = null;
function getGmail() {
  if (!gmailClientPromise) {
    gmailClientPromise = getAuthorizedClient().then(
      (auth) => google.gmail({ version: 'v1', auth }),
      (err) => {
        // Don't cache a rejected auth attempt — a later call might succeed
        // once the user has run `npm run auth`.
        gmailClientPromise = null;
        throw err;
      }
    );
  }
  return gmailClientPromise;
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
      return errorResult(`Gmail API error: ${detail}`);
    }
  };
}

// ---------------------------------------------------------------------------
// gmail_search — search messages using Gmail's query syntax (e.g. "from:x
// is:unread newer_than:7d").
// ---------------------------------------------------------------------------
server.registerTool(
  'gmail_search',
  {
    title: 'Search Gmail messages',
    description:
      `Search messages using Gmail query syntax (e.g. "from:someone@example.com is:unread", "subject:invoice newer_than:30d"). Returns a page of matching message summaries.${accountSuffix}`,
    inputSchema: {
      query: z.string().describe('Gmail search query syntax.'),
      maxResults: z
        .number()
        .int()
        .optional()
        .describe('Max results to return (default 10, capped at 50).'),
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
      maxResults: z
        .number()
        .int()
        .optional()
        .describe('Max results to return (default 10, capped at 50).'),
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
      maxResults: z
        .number()
        .int()
        .optional()
        .describe('Max results to return (default 10, capped at 50).'),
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
    const msg = await gmail.users.messages.get({
      userId: 'me',
      id: messageId,
      format: 'full',
    });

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
    const labels = (res.data.labels || []).map((l) => ({
      id: l.id,
      name: l.name,
      type: l.type,
    }));
    return textResult({ labels });
  })
);

// ---------------------------------------------------------------------------
// gmail_whoami — reports which real mailbox this connector instance is
// authorized against, so multiple simultaneous accounts are never a guess.
// ---------------------------------------------------------------------------
server.registerTool(
  'gmail_whoami',
  {
    title: 'Identify the authorized Gmail account',
    description: `Return the real email address and account label this connector instance is authorized for.${accountSuffix}`,
    inputSchema: {},
  },
  withErrorHandling(async () => {
    const gmail = await getGmail();
    const profile = await gmail.users.getProfile({ userId: 'me' });
    return textResult({
      emailAddress: profile.data.emailAddress,
      accountLabel: accountLabel || 'default',
      tokenPath: getTokenPath(),
    });
  })
);

// ---------------------------------------------------------------------------
// gmail_create_draft — always available (creates a draft only, never sends).
// Uses the gmail.compose scope, requested by default in getEnabledScopes().
// ---------------------------------------------------------------------------
server.registerTool(
  'gmail_create_draft',
  {
    title: 'Create a Gmail draft',
    description:
      `Create a new draft email in the authorized mailbox. This only saves a draft — it never sends anything.${accountSuffix}`,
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
// gmail_send_message — opt-in only (GMAIL_MCP_ENABLE_SEND=true).
// ---------------------------------------------------------------------------
if (isSendEnabled()) {
  server.registerTool(
    'gmail_send_message',
    {
      title: 'Send a Gmail message',
      description:
        `Send an email from the authorized mailbox. Only available because GMAIL_MCP_ENABLE_SEND=true is set; requires the gmail.send scope (re-run npm run auth after enabling this for the first time).${accountSuffix}`,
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

      const res = await gmail.users.messages.send({
        userId: 'me',
        requestBody: { raw: encoded },
      });

      return textResult({ id: res.data.id, threadId: res.data.threadId, status: 'sent' });
    })
  );
} else {
  // Not registering the tool at all keeps it invisible in tools/list, which
  // is the clearest signal that send is disabled — rather than registering
  // it and returning a permission error at call time.
  console.error(
    'gmail_send_message is disabled (set GMAIL_MCP_ENABLE_SEND=true to enable; requires re-running npm run auth for the gmail.send scope).'
  );
}

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error('Gmail MCP server running on stdio.');
}

main().catch((err) => {
  console.error(`Gmail MCP server failed to start: ${err.message}`);
  process.exitCode = 1;
});
