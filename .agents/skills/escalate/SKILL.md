---
name: escalate
description: Use when a delegated task's acceptance check actually fails - moves the task exactly one tier up the ladder with the failure evidence attached, capped at 2 escalations per task; never escalates on vibes or without a failing command.
---

# Escalate

Modeled on superpowers `verification-before-completion` (evidence before
claims) and `systematic-debugging` (understand the failure before retrying).

## Trigger: only a real failing check

Escalate **only** when you've re-run the packet's acceptance check yourself
and it failed (non-zero exit, wrong output, or a scope violation). For scope,
record `git status --porcelain -uall` *before* sending and compare it afterwards. That
catches untracked new files and doesn't blame pre-existing edits
(`git diff --stat` alone misses both). These aren't triggers: "the reply seems weak", a long
reply, or an agent saying it's unsure without any check failing.

## Ladder (one step at a time)

| Tier | Agent | Effort |
|---|---|---|
| 0 | Codex | quick |
| 1 | Codex, same thread, with the failure evidence | standard |
| 2 | Claude (leader) fixes it directly, or a Claude subagent | - |
| stop | Owner | - |

Move **exactly one tier** per failure. Never jump from 0 to 2.
Start at the tier matching the routed effort: `quick` starts at 0, and
`standard`/`deep` start at 1 (so they get only one escalation, to tier 2).

## Procedure

1. Re-run the check and capture the output (trim it to about 20 lines).
2. Read the diff/reply once. Name the likely cause in one line.
3. Build a new `handoff-packet` with a filled-in **Prior attempt** section:
   tier, agent, failing command plus trimmed output, your one-line cause.
4. Send it to the next tier's agent (check `route-task` Step 1 availability first).
   Tier 1 (same Codex thread): `send --thread-from <failed-conv> --effort standard`.
5. Re-run the same check on the new result.

## Limits

- **Max 2 escalations per task.** After tier 2 fails, stop and report to the
  owner with the full chain (tier, agent, check output for each).
- If an escalation would hit a paused, quota-limited or disabled agent, stop
  and report; don't swap in a different agent.
- The bridge doesn't track task ID, tier or count. Carry them yourself in the
  packet's **Prior attempt** section and in your reply log. Record each step
  in one line:
  `escalate: <task> tier <n>-><n+1> check=<cmd> reason=<cause>`.
