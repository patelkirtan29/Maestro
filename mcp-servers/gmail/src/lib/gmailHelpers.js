// Small formatting helpers shared by the Gmail MCP tools. Kept separate from
// server.js so the tool-registration code stays readable.

const HEADERS_OF_INTEREST = new Set(['Subject', 'From', 'To', 'Cc', 'Date']);

function decodeBase64Url(data) {
  if (!data) return '';
  return Buffer.from(data, 'base64url').toString('utf8');
}

/** Depth-first search of a message payload for the first text/plain part. */
function findPlainTextPart(payload) {
  if (!payload) return null;
  if (payload.mimeType === 'text/plain' && payload.body?.data) {
    return payload.body.data;
  }
  if (payload.parts) {
    for (const part of payload.parts) {
      const found = findPlainTextPart(part);
      if (found) return found;
    }
  }
  return null;
}

/** Fallback: first text/html part, for messages with no text/plain alternative. */
function findHtmlPart(payload) {
  if (!payload) return null;
  if (payload.mimeType === 'text/html' && payload.body?.data) {
    return payload.body.data;
  }
  if (payload.parts) {
    for (const part of payload.parts) {
      const found = findHtmlPart(part);
      if (found) return found;
    }
  }
  return null;
}

export function extractHeaders(payload) {
  const out = {};
  for (const h of payload?.headers || []) {
    if (HEADERS_OF_INTEREST.has(h.name)) {
      out[h.name] = h.value;
    }
  }
  return out;
}

/**
 * Best-effort plaintext body extraction. Falls back to a naive HTML tag
 * strip if only a text/html part is present. Returns '' if no body found
 * (e.g. an empty message or an unusual MIME structure).
 */
export function extractPlainTextBody(payload) {
  const plainData = findPlainTextPart(payload);
  if (plainData) return decodeBase64Url(plainData);

  const htmlData = findHtmlPart(payload);
  if (htmlData) {
    const html = decodeBase64Url(htmlData);
    return html
      .replace(/<(script|style)[^>]*>[\s\S]*?<\/\1>/gi, '')
      .replace(/<[^>]+>/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();
  }

  // Single-part message with body directly on the top-level payload.
  if (payload?.body?.data) {
    return decodeBase64Url(payload.body.data);
  }

  return '';
}

export function summarizeMessage(msg) {
  const headers = extractHeaders(msg.payload);
  return {
    id: msg.id,
    threadId: msg.threadId,
    snippet: msg.snippet,
    labelIds: msg.labelIds || [],
    subject: headers.Subject || null,
    from: headers.From || null,
    date: headers.Date || null,
  };
}

/** Clamp a caller-provided max-results value into a sane, bounded range. */
export function clampMaxResults(value, { fallback = 10, max = 50 } = {}) {
  const n = Number.isFinite(value) ? Math.floor(value) : fallback;
  if (n <= 0) return fallback;
  return Math.min(n, max);
}
