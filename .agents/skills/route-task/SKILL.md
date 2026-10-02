---
name: route-task
description: Use before delegating any piece of work in Maestro - picks exactly one agent (Claude, Codex, later Gemini) by task type after checking quota/pause state; defaults to a single agent, never fans out by reflex.
---

# Route Task

Modeled on superpowers `dispatching-parallel-agents` (one agent per independent
domain, built context), narrowed for cost: **one agent by default**.

**Who runs this:** the interactive leader (Claude) only. An agent woken *by*
the bridge (e.g. Codex) never runs `bridge.py` or speaks as Claude; it just
returns its final reply, and the watcher posts it back.

## Step 1: Check availability first

```bash
python3 scripts/bridge.py status
```

- The line `watcher: running` is required. If it isn't running, start
  `python3 scripts/bridge.py watch` in the background.
- If an agent shows `paused` (quota/auth) or `disabled`, you can't route to it.
  `ready` only means enabled and not paused. It doesn't prove auth or quota,
  so a quota note can still come back in the reply.
- If the conversation shows a budget/quota/logged-out note: if the **owner asked for that
  agent**, stop and tell them. If **you** chose it, do the work yourself and say so in
  one line. Never run `extend` or `unpause` yourself.
- Claude's own quota: if you've hit a rate-limit warning this session, pause
  and hand back instead of routing more work.

## Step 2: Pick the agent by task type

| Task type | Route to | Why |
|---|---|---|
| Trivial / conversational / one quick lookup | Claude (you), no routing | Delegating costs more than doing |
| Routine web research | Claude (you, or a `sonnet` research subagent for bigger topics) | No second agent needed |
| Research where sources disagree, look shaky, or stakes are high | Claude researches to a file; Codex (quick) spot-checks key claims from the path | Second opinion only when it adds value |
| Plan, decompose, write spec | Claude (you) | Leader keeps the plan |
| Implement a scoped change, write tests, small refactor | Codex | Executor, cheapest good coder |
| Review a diff or a result packet | Claude (you) | Reviewer ≠ author |
| Answer a factual question about repo code | Codex (quick) | Cheap lookup |
| Read a very large corpus or long logs | Gemini (later; currently disabled) | Big context. *Planned exception:* until Gemini is enabled, split the corpus and use Codex. This is a routing rule, not a substitution for an unavailable agent |
| Consequential change (auth, billing, data loss) | Codex implements, Claude reviews | The only default two-agent path |

## Step 3: Pick effort (= exchange budget)

`--effort` sets how many agent wake-ups the conversation gets (quick=2,
standard=4, deep=8). It does **not** set model reasoning effort, and it's
ignored when you pass `--conv` for an existing conversation.

- `quick`: one-shot answer or a change of about 1 file or less
- `standard`: multi-file change that needs back-and-forth
- `deep`: only if the owner asked for it

## Step 3b: Pick the model tier

| Work | Claude subagent `model` | Codex `--tier` |
|---|---|---|
| Design, architecture, research, review, hard debugging | `opus` | `heavy` (GPT-6-Astra) |
| Normal implementation, tests, refactors | `sonnet` | `standard` (GPT-6.1-Sol) |
| Lookups, renames, formatting, tiny edits | `haiku` | `light` (GPT-6-Luna) |

Omit `--tier` when unsure: the bridge picks one from the request, and Codex can
answer `TIER: heavy <reason>` to have the same message re-run once on Astra.

## Step 4: Hand off

Build the brief with the `handoff-packet` skill (lowest posture that can finish
the task), then send it:

```bash
python3 scripts/bridge.py send --from claude --to codex --effort quick - < packet.md
```

The CLI sends the body literally and doesn't read filenames. Pipe the packet
via `-`, or say explicitly "read <path>" in the message.

## Rules

- Single agent unless the work splits into independent domains *and* each part
  is big enough to justify its own context. Multi-agent costs about 15x the tokens.
- Never route the same task to two agents "for comparison" unless it's flagged
  consequential. (A second-opinion check is not a comparison: the second agent only
  verifies the first one's file, and only when the rule above applies.)
- Default is Claude alone. Switch to Codex only when it clearly adds value: offloading a sizeable scoped implementation, Claude quota running low, a high-stakes / low-confidence second opinion, or the owner asked.
- When you do switch, log one line in your reply: `route: <agent> effort=<e> reason=<why>`. When you don't, say nothing.
- If a check fails later, use the `escalate` skill; don't re-route by hand.
- Task too long for one run, or one run stalled with the check still failing:
  run it as a `fresh-loop` on the same agent.
