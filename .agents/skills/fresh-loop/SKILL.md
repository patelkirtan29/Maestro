---
name: fresh-loop
description: Use when a scoped task with a runnable acceptance check is too long for one agent run, or a single delegated run stalled or drifted - runs it as capped rounds of fresh agents, each given only the fixed objective and the previous round's bounded report, with the leader re-running the check after every round.
---

# Fresh Loop

Adapted from DeepSeek Harness (MIT): the `ralph` fresh-agent loop and the
goal round allowance. A fresh agent per round keeps each context small and
lets a stuck approach die with its round instead of compounding.

Fit: the work has an acceptance check the leader can re-run. Exploratory work
with no check stays a single `handoff-packet`.

## 1. Write the objective (once, then frozen)

`.maestro/loops/<id>/OBJECTIVE.md`, a `handoff-packet` task packet plus:

- `Rounds: 5` (cap; the owner may set another number)
- `Blocked after: 3` (the same blocker this many rounds in a row ends the loop)

The objective stays unchanged for the whole loop. A changed goal is a new loop.

## 2. Run one round

Spawn a **fresh** agent: a new `Agent` call (default), or Codex through the
bridge in a new conversation (plain `send`, no `--conv` or `--thread-from`):
each bridge conversation gets its own clean Codex thread.

The round's input is exactly three things:
1. `OBJECTIVE.md`
2. the previous round's report (round 1: none)
3. the workspace as it stands

Prior transcripts and earlier reports stay out. The round writes
`.maestro/loops/<id>/round-<n>.md` as a result packet plus two lines:

```markdown
- Next: <the single next step a fresh agent should take>
- Blocker: none | <one line, specific enough to compare across rounds>
```

## 3. Verify, then decide

The leader re-runs the acceptance check itself after every round; the round's
own claim of success is evidence to check, not the verdict.

| Observation | Action |
|---|---|
| Check passes | Stop: done. Report to the owner with the last round's packet |
| Check fails, rounds remain | Next round, with this round's report plus the failing output (bounded) |
| Same blocker for `Blocked after` rounds in a row | Stop: blocked. Hand back with the blocker |
| Round cap reached | Stop: capped. Hand back with the last report and check output |
| Quota or rate-limit warning (any agent) | Stop now. Hand back; the owner restarts the loop |

A stopped loop stays stopped until the owner restarts it. Going a tier up
(`escalate`) is the owner's call after a capped or blocked loop.

## 4. Hand back

One message: final state (done / blocked / capped / quota), rounds used, the
acceptance check's last output (bounded), and the path to the loop folder.
