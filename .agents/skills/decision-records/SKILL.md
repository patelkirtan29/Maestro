---
name: decision-records
description: Use when a change makes or reverses an architecture decision in Maestro and the why needs recording, or when writing, superseding or pruning an ADR.
---

# Decision Records

Adapted from DeepSeek Harness `.agents/notes/README.md` and `dsh-archive-agent-notes` (MIT).

A record keeps the why and what was given up, the parts code and docs cannot carry. ADR mechanics and format come from `mattpocock-skills:domain-modeling`; these habits sit on top of it.

## Where it goes

Record the decision in the living doc that owns the topic:

- `ARCHITECTURE.md`: a dated change-log line plus the affected section.
- `BRIDGE.md`: bridge behaviour and rationale.
- `DEEPSEEK-HARNESS-ADOPTIONS.md`: adopt, adapt or reject calls on the DeepSeek Harness items.

Updating the doc that already owns the decision counts; never add a duplicate. Mechanical or local edits need no record. A decision gets no lifecycle folder tree and no sealed archive.

Done when: the decision appears in exactly one owning doc and any other mention links to it.

## Record shape

- **Status:** `proposed`, `accepted`, or `superseded by <path>`.
- **Alternatives considered:** mandatory. Each rejected option, with why it lost and what the chosen option gives up.
- **Decision and consequences:** the choice, and what it commits later work to.

Done when: the record has a Status line and at least one named alternative.

## Changing a decision

- **Supersede, never rewrite.** A different decision gets a new record; the old one gets `superseded by <path>` and a link to the new one.
- **Facts follow the code.** Update paths, names and defaults in an accepted record in the same change as the code; the decision itself stays as written.
- **Delete a rejected record** unless its rationale still prevents a tempting mistake. A kept rejected record says which mistake it prevents.
- A fully superseded record may be folded into its successor and deleted once the successor carries every unique rationale and alternative; fix inbound links in the same change.

Done when: no live doc links to a deleted record, and every superseded record names its successor.
