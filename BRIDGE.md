# Maestro bridge — final design

**Status:** accepted 2026-10-02, after a Claude–Codex review (bridge conversation
`20261002-133425-7d0e`). **Code:** [`scripts/bridge.py`](scripts/bridge.py).
**Tests:** `python3 scripts/bridge.py selftest` (80 checks, offline, fake agents).

The bridge lets Claude Code (the interactive leader) and CLI agents (Codex today,
Gemini later) message each other without the owner relaying anything.

## 1. Pieces

| Piece | Where | Role |
|---|---|---|
| Message log | `.maestro/bridge/messages.jsonl` | append-only; only `bridge.py` writes it, under a file lock |
| State | `.maestro/bridge/state.json` | conversations, threads, delivered ids, pauses, reset counters, in-flight turns (pgid) |
| Agent registry | `.maestro/bridge/agents.json` | per agent: `kind`, `enabled`, `parser`, `precheck`, `start` / `resume` argv |
| Human log | `.maestro/bridge/log.md` | readable transcript |
| Watcher | `bridge.py watch --daemon` | polls every 2 s; wakes CLI agents headlessly; posts their final reply back |
| Inbox hook | UserPromptSubmit → `inbox claude --unread --hook` | injects unread replies into Claude's next prompt |

The watcher starts automatically on SessionStart. Idle costs no tokens.

## 2. Agents

| Agent | Kind | State | Invocation |
|---|---|---|---|
| claude | interactive | — | sends with `send`, reads with `inbox` |
| codex | cli | enabled | `codex exec --json` on the ChatGPT login (`forced_login_method="chatgpt"`), `sandbox_mode="workspace-write"`; resume via `codex exec resume <thread>` |
| gemini | cli | disabled | placeholder flags; enable after install + sign-in |

Billing variables (`OPENAI_API_KEY`, `CODEX_API_KEY`, `ANTHROPIC_API_KEY`,
`GEMINI_API_KEY`, `GOOGLE_API_KEY`, …) are stripped from every child process so a
CLI can never fall back to API billing.

## 3. Conversations and budgets

- A plain `send` opens a **new conversation** with an exchange budget:
  `--effort quick` = 2, `standard` = 4, `deep` = 8, a number, or `auto`
  (sized from the request text). Automatic grants cap **total conversation wakes**
  at 12, counting failed and interrupted attempts. State tracks `consumed`,
  `granted`, and `ceiling`; repeated `more` cannot replenish a spent ceiling.
  Legacy state conservatively counts delivered/claimed messages as consumed,
  including old disabled/closed deliveries, and clamps the remaining budget.
- Every agent reply ends with one directive line:
  `BRIDGE: done` (closes the conversation) · `BRIDGE: continue` ·
  `BRIDGE: more <N> <reason>` (extends the budget, up to the ceiling).
- Budget exhausted → status `awaiting_owner`; the message is held until the owner
  runs `extend <conv> [N]`. A positive owner extension adds N to both the
  lifetime ceiling and remaining budget (the ceiling first catches up to any
  legacy overrun). A negative adjustment removes remaining
  budget (floored at zero) without reducing consumed wakes or the ceiling.
- **Pre-send checks** in `send` (CLI agents): sending to a **paused** agent is
  refused; a message over 8000 bytes (the `handoff-packet` budget) and a stopped
  watcher each print a warning but still queue.

## 4. Threads (decision H)

**One agent thread per conversation**, stored as `convs[conv].threads[agent]`.
`st.threads[agent]` is display-only ("last thread" in `status`).

| You want | Command | Thread |
|---|---|---|
| a new topic | `send --to codex "…"` | fresh, clean |
| a follow-up in the same topic | `send --conv <id> "…"` | same conversation's thread |
| to continue a finished topic (e.g. an `escalate` retry) | `send --thread-from <id> "…"` | new conversation seeded with that thread |
| to forget everything | `new-thread <agent>` | clears the agent's thread from every conversation |
| to work in another repo | `send --cwd /path/to/repo "…"` | fresh; the agent runs in that repo for the whole conversation |

Rules agreed in review:
- `--thread-from` always starts a **new** conversation; combining it with
  `--conv` is refused before any state changes (existing or unknown id).
  The new conversation receives an independent allowance, even when sharing a thread.
- `--thread-from` is refused when the source conversation has no thread for that
  agent.
- **Working directory:** each conversation stores one absolute `cwd` (default: the
  Maestro repo) and uses it for every start, resume and the prompt's `Repo:` line.
  `--cwd` that differs from an existing conversation's, or from a `--thread-from`
  source's, is refused; `--thread-from` without `--cwd` keeps the source's repo.
  Bridge state, logs and the watcher stay in Maestro, and the agent never writes
  them: the watcher posts its reply.
- `-c mcp_servers.<name>.…` overrides in `agents.json` are dropped for a server
  that no Codex config for that `cwd` defines (user config, plus `.codex/config.toml`
  from `cwd` up to the git root); Codex rejects an override that creates a server
  with no transport.
- **Reset guard:** `new-thread` bumps `st.resets[agent]`. A turn captures the
  counter when it starts and writes its returned thread back only if the counter
  is unchanged, for both the conversation thread and the display thread.
  Missing counters (old state files) read as 0.
- Old conversations without a `threads` key start a fresh thread on their next
  message.
- A conversation with two CLI agents keeps a separate thread per agent.

## 4b. Model tiers

The `codex` entry in `.maestro/bridge/agents.json` has
`tiers: {heavy: gpt-6-astra/medium, standard: gpt-6.1-sol/low, light: gpt-6-luna/low}`;
each wake adds `-m <model> -c model_reasoning_effort="<effort>"`.

- **Choice:** `send --tier heavy|standard|light`; without it a new conversation
  gets `_auto_tier(body)` (judgement words → heavy, implementation words →
  standard, short lookups → light). The conversation keeps its tier for
  follow-ups; an explicit `--tier` replaces it.
- **Codex decides too:** the prompt states `model_tier` and the tier meanings.
  `TIER: heavy <reason>` instead of doing the work → the watcher re-runs the
  same body once on that tier (`escalated_from` marks the copy; a re-run never
  escalates again) and tells the sender. `TIER: light|standard` in a normal
  reply lowers the conversation's tier for later turns.
- Each re-run is a normal wake against the conversation budget.

## 5. Wake, precheck and failure handling

Each wake runs under `AGENT_TIMEOUT_SECONDS` = 1800, **in its own process
group**. On timeout or `interrupt`, the whole group gets SIGTERM, then SIGKILL
after 3 s, so helper processes a CLI spawned cannot keep running or hold the
pipes open.

1. `_LAST_USAGE` is cleared at the start of every turn, so a turn that fails
   early never logs the previous turn's tokens.
2. **Precheck** (if the agent has one) runs with a 10 s timeout:
   - timeout → `PRECHECK timed out`
   - command missing / not runnable → `PRECHECK could not run`
   - non-zero exit → `AUTH precheck failed (exit N)`
   - expected text absent (`precheck_expect`, e.g. `ChatGPT`) → `AUTH precheck failed`
3. A failed turn gets a **category**, decided on the full error text *before*
   it is truncated for display (tagged as `[category]` in the error):

   | Category | Signal | Effect |
   |---|---|---|
   | `precheck` | precheck timed out / could not run, CLI not installed | pause agent |
   | `auth` | precheck exit/expect failure, 401/403, "unauthorized", "not logged in" | pause agent |
   | `payment` | 402, "payment required" | pause agent |
   | `limit` | usage limit, rate limit, quota, 429, credits | pause agent (`quota/limit`) |
   | `timeout` | turn ran past the timeout (group killed) | fail only |
   | `interrupted` | owner ran `interrupt` | fail only; conversation held |
   | `service` | 500–504, "overloaded", "service unavailable" | fail only |
   | `transport` | connection reset/refused, DNS, TLS | fail only |
   | `other` | anything else | fail only |

   A pausing category pauses **only that agent**, marks the message delivered,
   and posts a notice to the sender. Every failure is logged with its
   `failure` category in `.maestro/agent_log.jsonl`. Nothing is retried and
   nothing falls back to another agent. Successful replies are never scanned.
4. Paused agents keep their queue; the owner runs `unpause <agent>`, then
   resubmits the failed work explicitly (unpause does not replay it).
5. A disabled agent or a closed conversation gets a "not delivered" notice.

`extend` and `unpause` are reserved for the owner by agent instructions.
The Claude PreToolUse(Bash) hook (`bridge.py hook-guard`) requests approval for
literal script invocations (including quoted paths/verbs) and
`python -m scripts.bridge extend|unpause`. This is a Claude Bash approval aid,
not an authorization boundary: dynamic shell construction, imported Python calls,
other executors and direct edits to shared state do not pass through this hook.
Cross-executor enforcement requires an owner-controlled boundary outside writable
worker state.

### Interrupt

`interrupt <conv>` sets the conversation to `interrupted`, kills its in-flight
turn's process group (if one is running), and **holds** its queued messages.
A persistent claim is written atomically with the budget debit, before precheck.
Both precheck and worker spawn/PID publication share the cancellation lock;
completion also checks cancellation before publishing a reply. An interrupt of a
claimed turn survives `release` racing with that turn's completion.
The interrupted message is reported as failed (`interrupted`) and is not
replayed. `release <conv>` reopens the conversation so the queue is delivered.

### Watcher restart

A watcher holds `watch.lock` for its lifetime, including `--once`. Startup marks
leftover claimed turns delivered and their conversations `interrupted`, keeping
the original budget debit and notifying the sender once. It never replays an
abandoned attempt. Claims remain until reply append and state commit; a crash
between those writes can leave a reply followed by a restart interruption notice.
Recovery notices have stable IDs so recovery itself can be repeated safely.
Old process completion is unknown: recovery does not signal persisted PIDs, which
may have been reused. Inspect prior effects before releasing or resubmitting work.
The claim protocol covers new watcher attempts; old versions did not record the
precheck window and cannot retroactively recover that window.

## 6. Commands

```
send --from claude --to codex [--conv ID | --thread-from CONV] [--effort E] [MESSAGE | -]
watch [--once | --daemon]
inbox claude [--follow] [--all] [--unread [--hook]]
show <message-id>
status
extend <conv-id> [N]      # owner
unpause <agent>           # owner
interrupt <conv-id>       # stop the running turn now, hold the queue
release <conv-id>         # deliver the held queue
new-thread <agent>
hook-guard                # PreToolUse(Bash) hook: owner-only commands ask first
selftest
```

## 7. How the skills use it

- `route-task`: checks `status` (watcher running, agent not paused) before routing.
- `handoff-packet`: task/result packets with posture and bounded results; long
  packets are piped with `send ... -`.
- `escalate`: tier-1 retry is `send --thread-from <failed-conv> --effort standard`.
- `fresh-loop`: each Codex round is a plain new conversation (fresh thread).

## 8. Verified

- `selftest`: 69/69 PASS (incl. model tiers and Codex `TIER:` verdicts, unknown usage, failure diagnostics), including precheck missing / hang / logged-out,
  stale-token guard, new-conversation thread isolation, `--thread-from`
  carry-over and refusals, the mid-turn reset regression, failure categories,
  a rate-limit message beyond the truncation window, service failure without
  pause, timeout killing a grandchild process within the deadline, interrupt +
  release, send-to-paused refusal, quoted/module hook invocations, structured
  quota/auth errors on zero/nonzero exits, selection/precheck/completion interrupt
  races, atomic PID publication, lifetime grants and migration, restart recovery
  at claim/result boundaries, and exclusive watcher startup.
- Regression tests confirmed to fail without their fix: the reset guard, the
  process-group kill, and classify-before-truncate.
- Codex reviewed the thread design (decision H) and agreed with the fixes; the
  2026-10-02 additions (categories, group kill, interrupt, guard, pre-send
  checks) await review.

## 9. Known limitations

- Resuming a thread whose Codex rollout file was deleted fails and is not retried.
- Failure categories other than our own prefixes are inferred from error text
  (heuristic); notices say so. Full stdout/stderr of a failed turn is kept in
  `.maestro/results/bridge-<msg>.log` (200 KiB, tail kept).
- Missing token usage is recorded as unknown (`tokens_unknown`), never zero.

## 9b. Codex compatibility record (2026-10-02)

- Installed CLI **0.159.3** (it updated itself from 0.157.0 during the day; no
  version pin exists — re-run `selftest` and the checks below after an update).
- `codex login status -c 'forced_login_method="chatgpt"'` → "Logged in using
  ChatGPT"; with `"api"` → "Not logged in".
- **Warning:** `codex exec` with a *mismatched* `forced_login_method` exits 1
  ("API key login is required, but ChatGPT is currently being used") **and logs
  the user out** (deletes `~/.codex/auth.json`). Never test the lock with a
  mismatched value; the bridge always passes `"chatgpt"`.
- Verified on 0.159.3 (bridge conv `20261002-184106-8c14`, light tier): the turn
  ran on **gpt-6-luna** (rollout model field), writes inside the repo succeed,
  writes to `$HOME` and to `.git/` are blocked ("operation not permitted").
  Linked-worktree git metadata is untested (the live path uses no worktrees).

## 10. Considered and not adopted

- **Codex `app-server --stdio` (JSON-RPC)**, as DeepSeek Harness uses: no gain over
  `exec` + resume for personal use; more protocol to maintain.
- **DeepSeek as a bridge agent** (via `dsh` headless or Ollama Cloud): no free
  tier for agent use; pre-release CLI. Setup notes kept in
  [`.maestro/research/deepseek-ollama-brief.md`](.maestro/research/deepseek-ollama-brief.md).
- **One shared Codex thread per agent** (the earlier design): unrelated tasks
  leaked context into each other.

## 11. Adding a new CLI agent (checklist)

Adapted from the runtime-adapter definitions in `nexu-io/open-design`
(Apache-2.0) and DeepSeek Harness subagent providers.

1. **Headless invocation:** a one-shot command that reads the prompt (stdin `-`
   if supported, otherwise `{prompt}` as an argument; watch argv length limits).
2. **Structured output:** a JSON / JSONL event stream with an explicit terminal
   event; write a parser and treat "exit 0 but no final message" as failure.
3. **Resume:** how a thread/session id is reported and how a later call resumes
   it; note which flags must come before / after the `resume` subcommand.
4. **Auth precheck:** a zero-cost command whose exit code and output prove the
   subscription login (not an API key); set `precheck_expect`.
5. **Billing isolation:** list the CLI's API-key variables in `BILLING_ENV`.
6. **Sandbox:** the CLI's own sandbox flag set to workspace-write; no
   approval prompts (headless runs cannot answer them).
7. **Version policy:** record the tested version *range*, not a single pin.
8. **Failure signals:** check its quota / auth / payment messages against the
   categories in §5; add patterns if needed, with a selftest case.
9. Add the entry to `agents.json` with `"enabled": false`, run one trial
   exchange, then enable it and add a `route-task` row.
