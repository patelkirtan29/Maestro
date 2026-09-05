// Small formatting helpers shared by the Calendar MCP tools. Kept separate
// from server.js so the tool-registration code stays readable.

/** Clamp a caller-provided max-results value into a sane, bounded range. */
export function clampMaxResults(value, { fallback = 10, max = 50 } = {}) {
  const n = Number.isFinite(value) ? Math.floor(value) : fallback;
  if (n <= 0) return fallback;
  return Math.min(n, max);
}

/** Compact summary of an event for list-style results. */
export function summarizeEvent(event) {
  return {
    id: event.id,
    summary: event.summary || null,
    start: event.start || null,
    end: event.end || null,
    htmlLink: event.htmlLink || null,
    status: event.status || null,
  };
}
