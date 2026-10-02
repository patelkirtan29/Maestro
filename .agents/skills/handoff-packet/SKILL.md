---
name: handoff-packet
description: Use when sending a task to another agent (Codex, a subagent, later Gemini) or returning a result - fills a fixed template of 2k tokens or less with goal, posture, repo-map slice, file refs, acceptance checks and prior-attempt summary; references files by path, never pastes them.
---

# Handoff Packet

Modeled on mattpocock-skills `handoff`: write only what the next agent needs,
and reference existing artifacts by path instead of duplicating them.
Posture and bounded results are adapted from DeepSeek Harness (MIT):
permission presets and the `agent-experience` skill.

## Budget

**2k tokens or less.** 8,000 bytes is a rough heuristic (about 4 bytes per
token), not a guarantee. Aim lower for code-heavy packets:

```bash
wc -c packet.md   # keep <= 8000; bytes/4 is roughly the token count
```

If it's over, cut the repo-map slice first, then prose. Never cut the
acceptance checks.

## Task packet template

```markdown
# TASK <short-id>: <one-line goal>

## Goal
<1-3 sentences: what done looks like, for whom>

## Scope
- Posture: read-only | workspace-write | full-access
- Touch: <paths/globs allowed to change>
- Do not touch: <preserved paths>

## Repo-map slice
<5-15 lines: only the files/symbols relevant here, `path: symbol - role`>

## File refs
- <path>:<line-range> - <why it matters>

## Acceptance checks
- `<command>` -> <expected output / exit 0>
(At least one runnable command. The receiver runs it before replying. If it
can't run, the receiver replies `blocked` with the reason instead of guessing.)

## Prior attempt
<"none", or 2-4 lines: who tried, what failed, the failing check output (trimmed)>

## Reply format
Result packet (below), 300 words or less.
```

## Result packet template

```markdown
# RESULT <short-id>: pass | fail | blocked
- Changed: <paths>
- Checks: `<command>` -> <actual output, bounded (see below)>
- Notes: <1-3 lines; open risks or questions>
```

## Posture

Pick the lowest posture that can finish the task; the leader sets it, the
receiver stays inside it.

| Posture | Receiver may | Claude subagent | Codex via bridge |
|---|---|---|---|
| read-only | read, search, run read-only commands | `Explore` agent | say "read-only" in Goal (bridge sandbox is workspace-write) |
| workspace-write | edit inside Scope, run tests | `general-purpose` | default |
| full-access | network installs, paths outside the repo | owner approves first | owner approves first |

When the task needs more than its posture allows, the receiver stops and
returns `blocked: needs <posture> for <reason>`. Approval prompts have no one
to answer them in a headless run, so blocked-and-return is the only exit.

## Bounded results

A result carries the evidence, and a path to the rest:

- Output over ~40 lines (test runs, logs, diffs): write it in full to
  `.maestro/results/<short-id>.log`, then quote the first ~20 and last ~10
  lines with the marker `[... N lines cut, full: <path>]`.
- Locality: quote the lines around the failure (the assertion, the stack
  frame, the 3-5 lines before it), not just the final error line.

## Rules

- Paths, not pastes. Include a snippet only if it's under 10 lines and essential.
- No secrets, keys or tokens in packets (they're logged to `.maestro/bridge/`).
- Bridge directives: the receiver ends with `BRIDGE: done`, which closes the
  conversation *before* the leader verifies. If the check then fails, the retry
  (see `escalate`) goes in a **new** conversation opened with
  `send --thread-from <old-conv>`, so Codex continues the same thread and keeps
  the earlier context. A plain new conversation starts a clean thread.
- One task per packet. If you need two, send two packets (see `route-task`).
- The acceptance check must be something the *leader* can re-run to verify,
  not "looks good".
