# Maestro — accepted architecture

**Status:** accepted, living document. **Owner:** Kirtan (personal use).
**Update rule:** every change to an architecture-relevant file (see
[What counts as an update](#what-counts-as-an-update)) updates this document in
the same change and adds a [change log](#change-log) line. A Stop hook in
Claude Code checks this ([Hooks](#7-hooks)).

Proposals that were *not* adopted live in [`architecture/`](architecture/) and
are history, not current design (see [§10](#10-not-on-the-live-path)).

---

## 1. Principles

- **Personal use**, on the owner's own subscriptions. Official, unmodified CLIs
  under the owner's login; **no API keys**; billing env vars are stripped from
  every child process.
- **Skills over infrastructure.** Behaviour lives in small Markdown skills plus
  minimal scripts; build code only when a skill proves insufficient.
- **One agent by default.** Claude does the work; other agents are brought in
  only when they clearly add value (`route-task`).
- **Evidence before claims.** Delegated work carries a runnable acceptance check
  that the leader re-runs.
- **Stop, don't substitute.** An unavailable agent, account or destination is
  reported; nothing silently falls back to another one.
- **Pause on quota, never auto-resume.** `extend` / `unpause` are owner-only.

## 2. Components

```
            owner
              │
     Claude Code session  ── leader: plans, routes, reviews, verifies
      │        │       │
      │        │       └── Agent tool → Claude subagents (parallel, capped)
      │        │
      │        └── scripts/bridge.py ── watcher ──► codex exec (headless)
      │              (messages.jsonl, state.json, per-conversation threads)
      │
      ├── skills: .agents/skills/  (+ superpowers, mattpocock plugins)
      ├── hooks:  .claude/settings.local.json → scripts/agent_log.py, bridge.py,
      │           maestro_clean.py, arch_check.py
      └── MCP:    google / google_personal (mcp-servers/google), claude.ai connectors
```

| Agent | Kind | Status | Role |
|---|---|---|---|
| Claude | interactive (this session) | live | leader: plan, route, review, verify |
| Claude subagents | `Agent` tool | live | parallel research / implementation workers |
| Codex | CLI via bridge (`codex exec --json`, ChatGPT login) | enabled | scoped implementation, second opinions |
| Gemini | CLI via bridge | disabled (`agents.json`) | planned: large-context reading |

## 3. Routing

`route-task` runs before any delegation: check bridge status and pauses, then
pick exactly one agent by task type. Default is Claude alone. Codex when it
clearly adds value: a sizeable scoped implementation, Claude quota running low,
a high-stakes second opinion, or the owner asks. Parallel Claude subagents for
multi-file or multi-domain work (owner preference), within the worker cap
(`.maestro/config.json` `max_parallel_workers` = 5, enforced by a hook).
Failures move up one tier at a time with `escalate` (max 2 escalations).

**Model tiers.** Claude subagents get `model: "sonnet"` / `"haiku"` / `"opus"` by
task weight. Codex turns get a tier from `.maestro/bridge/agents.json`:
`heavy` = GPT-6-Astra (design, research, review, hard debugging), `standard` =
GPT-6.1-Sol (normal coding, the default), `light` = GPT-6-Luna (lookups, tiny
edits). Claude passes `bridge.py send --tier`, or the bridge picks one from the
request text; **Codex judges the tier itself**: on a too-weak tier it replies
`TIER: heavy <reason>` without doing the work and the bridge re-runs the same
message once on that tier; `TIER: light|standard` in a normal reply lowers the
tier for later turns in that conversation.

## 4. Bridge (`scripts/bridge.py`)

Full final design: [`BRIDGE.md`](BRIDGE.md). Summary:

- **Transport:** append-only `.maestro/bridge/messages.jsonl` (file-locked);
  state in `.maestro/bridge/state.json`; human log `log.md`.
- **Watcher** (`watch --daemon`, auto-started on SessionStart) wakes CLI agents
  headlessly and posts their final reply to Claude's inbox; a UserPromptSubmit
  hook injects unread messages.
- **Conversations and budgets:** each conversation has an exchange budget
  (`--effort quick|standard|deep|N|auto`, hard ceiling 12). Agents end replies
  with `BRIDGE: done | continue | more N <reason>`.
- **Threads:** one agent thread **per conversation** (`convs[c].threads[agent]`).
  A plain `send` starts a clean thread; `send --conv <id>` continues the same
  conversation; `send --thread-from <conv>` opens a new conversation on an
  earlier conversation's thread (used by `escalate`). `--thread-from` with
  `--conv` is refused. `new-thread <agent>` clears all of an agent's threads and
  bumps a reset counter so an in-flight turn cannot write the old thread back.
- **Working directory:** each conversation stores one absolute `cwd`
  (`send --cwd <repo>`, default Maestro) used for every start and resume and the
  prompt's `Repo:` line; changing it mid-conversation or via `--thread-from` is
  refused. `-c mcp_servers.<name>.…` overrides are dropped for servers Codex
  doesn't define in that repo (an override for an undefined server fails Codex's
  config load). Bridge state and the watcher stay in Maestro.
- **Precheck:** before each wake the agent's precheck runs with a 10 s timeout;
  non-zero exit, missing command, timeout or a missing expected string pauses
  **only that agent** (`paused (precheck|auth)`), marks the message delivered,
  and never retries.
- **Quota/auth pause:** errors matching quota/rate-limit patterns or `AUTH`
  pause the agent until the owner runs `unpause`.
- **Failures** get a category (precheck / auth / payment / limit pause the agent; timeout / interrupted / service / transport / other only fail); each wake runs in its own process group, killed whole on timeout. `interrupt <conv>` / `release <conv>` stop and resume a conversation. `send` refuses paused agents.
- **Tests:** `python3 scripts/bridge.py selftest` (offline, fake agents, 80 checks); script tests `python3 -m unittest discover -s scripts -p 'test_*.py'`.

## 5. Skills

Real files in [`.agents/skills/`](.agents/skills/) (read by Codex); `.claude/skills`
is a single symlink to that folder (read by Claude). One copy, one git entry per file;
`scripts/arch_check.py` watches it.

| Skill | Purpose |
|---|---|
| `route-task` | pick one agent by task type after checking availability |
| `handoff-packet` | ≤2k-token task/result packet: goal, **posture** (read-only / workspace-write / full-access), scope, file refs, acceptance checks; bounded results (head/tail + path to full log) |
| `escalate` | one tier up only when a re-run check fails; max 2 |
| `fresh-loop` | long task as capped rounds of fresh agents (cap 5, blocked after 3 identical blockers, never auto-resume) |
| `test-reliability` | designing/diagnosing nondeterministic tests |
| `find-simplifications` | evidence-backed deletion surveys; report first, implement on approval |
| `prose-hygiene` | remove leaked-reasoning prose from committed text |
| `review-checklist` | five generic review checks + finding format, alongside the code-review skills |
| `decision-records` | Status line, mandatory alternatives, supersede-not-rewrite; decisions live in the owning doc |

Plugins installed
at user scope: superpowers, mattpocock-skills, slack. Several skills are adapted
from DeepSeek Harness (MIT); research in [`.maestro/research/dsh/`](.maestro/research/dsh/),
adopted and planned items in [`DEEPSEEK-HARNESS-ADOPTIONS.md`](DEEPSEEK-HARNESS-ADOPTIONS.md).

## 6. Slash commands (`.claude/commands/`)

`/maestro-planner` (goal → validated `projects.json` spec), `/maestro-run`
(spawn parallel workers from a spec), `/maestro-spawn`, `/maestro-resume`,
`/maestro-sessions`, `/maestro-status`, `/maestro-instances` (live agent
count), `/maestro-clean` (archive old state), `/bridge` (talk to Codex).

Session files (`tasks.json`, `qa.json`, `manifest.json`, `index.json`) are
written only by `scripts/session_state.py` (one lock, `sessions/.state.lock`,
atomic replace): `add-tasks`, `dispatch`, `claim` (returns a token; a fresh
claim is never re-selected, a claim older than the TTL can be reclaimed),
`complete` / `fail` / `block` / `ask` / `answer` (need the claim token),
`retry`, `lock-project` (one live session per canonical project path; stale
takeover is explicit), `set-session-status derive` (completed only if every
task completed) and `archive`. The commands call it instead of editing JSON.
`session_init.py` and `maestro_clean.py` share the same lock.

## 7. Hooks (`.claude/settings.local.json`)

| Event | Command | Effect |
|---|---|---|
| PreToolUse `Agent` | `agent_log.py gate` | denies spawns past the worker cap |
| PreToolUse `Bash` | `bridge.py hook-guard` | `bridge.py extend` / `unpause` from an agent asks the owner first |
| SubagentStart / SubagentStop / PostToolUse `Agent` | `agent_log.py hook-*` | instance log `.maestro/agent_log.jsonl`; full prompt saved per invocation to `.maestro/results/agent-<id>.<tool_use_id>.prompt.md` and referenced by path |
| SessionStart | `bridge.py watch --daemon`, `maestro_clean.py --auto` | start watcher; weekly tidy |
| UserPromptSubmit | `bridge.py inbox claude --unread --hook` | inject unread Codex replies |
| Stop | `arch_check.py` | asks Claude to update this doc when watched files are newer than it |

## 8. State on disk

| Path | Contents | Git |
|---|---|---|
| `.maestro/bridge/` | messages, state, agents registry (incl. Codex model tiers), watcher pid | ignored |
| `.maestro/agent_log.jsonl` | agent start/stop events | ignored |
| `.maestro/plans/` | planner specs | ignored |
| `.maestro/loops/`, `.maestro/results/` | fresh-loop rounds, full result logs | ignored |
| `.maestro/research/` | research notes and briefs | not ignored |
| `.maestro/sessions/<id>/` | `/maestro-run` session records (manifest, tasks, qa, summary); workers write in each project's own `path` | ignored (index too, since 2026-10-02) |
| `.maestro/gate_reservations.json` | concurrency-gate slot reservations (expire after 120 s) | ignored |

## 9. MCP

`mcp-servers/google` provides Gmail, Calendar, Drive and Sheets tools, run as two
servers (`google` and `google_personal`, one per Google account). claude.ai connectors are
available per account; unauthenticated ones are reported, never substituted.

**Access (decision T-07, 2026-10-02): ask every time.** In Claude Code (leader
and subagents) every `mcp__google*` call prompts the owner
(`permissions.ask` in `.claude/settings.local.json`). Bridge-run Codex turns
start with both Google servers disabled (`-c mcp_servers.<name>.enabled=false`,
since headless runs cannot ask); Codex says in its reply when a task needs them.

## 10. Not on the live path

- The R1 runner prototype (`maestro/` package + `tests/`) from the 2026-09-26
  joint architecture was deleted 2026-10-02 (never on the live path); backup in
  `.maestro/archive/removed-20261002.tar.gz`.
- `architecture/`: the proposed heavy architecture, reviews and tickets
  (2026-09-26); status note in `architecture/STATUS.md`. Superseded by the "reuse, don't build" plan in
  [`orchestrator/BRIEF.md`](orchestrator/BRIEF.md) (2026-09-27).
- Deferred until skills prove insufficient: router code, quota ledger, learned
  routing, repo-map generator, ACP / app-server transport.
- Rejected 2026-10-02: DeepSeek as a bridge worker (no free tier for agent use;
  pre-release CLI), Ollama Cloud DeepSeek (paid), OpenRouter.

## 11. Known limitations

- Resuming a Codex thread whose rollout was deleted fails without retry.
- Tests: `python3 -m unittest discover -s scripts -p 'test_*.py'` and
  `python3 scripts/bridge.py selftest` (stdlib; pytest is not installed).

## What counts as an update

Changes to: `scripts/*.py`, `.agents/skills/`, `orchestrator/BRIEF.md`, `.claude/commands/`,
`.claude/settings.local.json`, `.maestro/config.json`,
`.maestro/bridge/agents.json`, `CLAUDE.md`, `AGENTS.md`, `mcp-servers/*/src/`.
Pure typo fixes still get a one-line change-log entry.

## Change log

- 2026-10-02 — Document created. Records: per-conversation Codex threads with
  `--thread-from` and reset guard; precheck timeout/exit-code pause; skills
  `fresh-loop`, `test-reliability`, `find-simplifications`, `prose-hygiene`;
  `handoff-packet` posture and bounded results; Stop hook `arch_check.py`.
- 2026-10-02 — Update rule wired in: section in `CLAUDE.md` and `AGENTS.md`; `architecture/README.md` marked superseded.
- 2026-10-02 — `architecture/README.md` restored to its original text; the superseded note moved to a new file, `architecture/STATUS.md`.
- 2026-10-02 — Doc edits reverted at the owner's request: the update-rule sections removed from `CLAUDE.md` and `AGENTS.md`, and the related memory entry removed. Code and the Stop hook stay. Bridge final design written to the new file `BRIDGE.md`.
- 2026-10-02 — New file `DEEPSEEK-HARNESS-ADOPTIONS.md`: adopted DeepSeek Harness items, the finalized next-to-add list, and items decided against.
- 2026-10-02 — Built DeepSeek Harness items G, I, J, K, L, M, N: bridge failure categories + process-group kill, `interrupt`/`release`, `send` pre-checks, owner-only `hook-guard` (new PreToolUse Bash hook), agent-log prompt trace, skills `review-checklist` and `decision-records`. Awaiting independent review.
- 2026-10-02 — Removed unused code: `maestro/` prototype package, its `tests/`, and `orchestrator/experiments/bridge-fresh-thread/` (per-conversation threads are now in `scripts/bridge.py`). The one test of live code moved to `scripts/test_agent_log_trace.py` (`python3 -m unittest discover -s scripts -p 'test_*.py'`). Backup: `.maestro/archive/removed-20261002.tar.gz`. `test-reliability` skill commands repointed to the remaining tests.
- 2026-10-02 — Reconciliation of the 2026-09-26 tickets with Codex (`architecture/RECONCILIATION.md`). Built: T-01 rest (agent TTL `session.agent_ttl_minutes` + `agent_log.py reap`; gate fails closed with a reason; duplicate hooks removed from `.claude/settings.json`), T-03 (gate reserves slots under a lock, released on SubagentStart, expire after 120 s), F5/F6 (per-invocation trace files; UTF-8-safe truncation within the cap), T-06 (exclusive, sanitized session IDs with a random suffix; locked index write; missing index handled; strict spec validator; `CLAUDE.md` and `/maestro-status` aligned with the session-based commands; role paths documented as advisory).
- 2026-10-02 — Bridge fixes from Codex's independent G–N review (implemented by Codex, reviewed by Claude): F1 structured errors classified before truncation (incl. exit-0 failures); F2 persistent selection claim + cancellation check at completion; F3 guard recognizes quoted and `python3 -m` forms (documented as an approval aid, not a sandbox); F4 lifetime wake counter caps automatic grants, owner `extend` raises it; restart safety: abandoned in-flight turns are marked interrupted and reported once, never replayed; exclusive watcher lock. Selftest 30 → 56 checks.
- 2026-10-02 — Skills consolidated: real files moved from `orchestrator/skills/` to `.agents/skills/`; `.claude/skills` is now one directory symlink to it (was nine per-skill symlinks in each of two folders). Removed the stale Codex-migrated `source-command-maestro-status` skill (duplicated `/maestro-status` and still described `workspace/`). Backup: `.maestro/archive/skills-before-merge-20261002.tar.gz`.
- 2026-10-02 — `AGENTS.md` rewritten for Codex's actual role (worker / second opinion; Claude leads; bridge reply directive; no `extend`/`unpause`; repo map; checks). It had been an automatic copy of `CLAUDE.md` that cast Codex as the leader. `.claude/settings.json`: stale NNDL one-off allow rules and the obsolete `gmail*` MCP names removed. Backups in `.maestro/archive/`.
- 2026-10-02 — Built by Codex, reviewed by Claude (bridge conv `20261002-160414-74b1`): `scripts/session_state.py` single writer + claims + derived session status + per-task dispatch + project lock (T-02/T-04/T-05/T-09); 18 tests in `scripts/test_session_state.py`; `/maestro-run`, `/maestro-spawn`, `/maestro-resume`, `/maestro-sessions` call it. `maestro_clean.py` index writes now take the same lock.
- 2026-10-02 — Codex model tiers: `agents.json` `tiers` (heavy Astra / standard Sol 6.1 / light Luna) passed as `-m` + `model_reasoning_effort`; `send --tier`, auto tier from the request, and Codex's own `TIER:` verdict (upgrade = one automatic re-run, downgrade = later turns). Live check: a standard-tier turn ran on gpt-6.1-sol. Selftest 56 → 67. `route-task` Step 3b and `CLAUDE.md` routing describe the tier choice.
- 2026-10-02 — T-07 decided by the owner: Google MCP asks every time. `permissions.ask` for `mcp__google`/`mcp__google_personal`; bridge Codex runs disable both servers; `/maestro-run` worker prompt says role limits are advisory and Google tools prompt the owner.
- 2026-10-02 — Closed Codex final-audit gaps (Codex paused on quota; fixed by Claude + two Sonnet workers): G1/G2 cleanup re-plans under `sessions/.state.lock`, `bridge/.lock` and `.agent_log.lock` (all log appends take it), runs serialized by `.clean.lock` (`scripts/test_maestro_clean.py`); G3 gate hook prints a deny if the launcher fails; G4 corrupt reservations deny; G5/G11 task `depends_on` with cycle/unknown checks and dependency waves in dispatch, planner asks for coherent tasks; G6 boolean watcher health and per-invocation Codex activity in panel/dashboard; G7 unknown usage stays unknown; G8 failed-turn diagnostics kept; G9 heuristic categories labelled; G10 compatibility record in `BRIDGE.md` §9b; G12 one unavailable-agent policy (owner asked → stop and report; Claude chose → do it and say so), stale counts fixed. G13 (tracking `index.json`) left to the owner.
- 2026-10-02 — G10 closed: live light-tier check on Codex 0.159.3 ran on gpt-6-luna; sandbox allows repo writes and blocks `$HOME` and `.git/` (`BRIDGE.md` §9b).
- 2026-10-02 — G13 decided by the owner: `.maestro/sessions/index.json` is no longer tracked. Owner's interactive Codex default switched from gpt-6-astra to gpt-6.1-sol (`~/.codex/config.toml`; backup in `.maestro/archive/`).
- 2026-10-02 — Bridge: logged Codex model now comes from the rollout's last `turn_context` (was the last `"model"` string, which message text can contain); tier-escalation notes are sent as `bridge`, not the agent. First real self-escalation (sol → astra) verified in the rollout.
- 2026-10-02 — Bridge: per-conversation working directory (`send --cwd`), so Codex can work in other repos (first: JobMaestro); MCP disable overrides dropped where the server isn't defined. Selftest 69 → 80; live check: Codex ran in JobMaestro, could write there, was blocked from Maestro, and resume kept the directory.
