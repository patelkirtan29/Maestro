# Maestro — Claude Code Multi-Agent Orchestration

Maestro runs **inside Claude Code's harness** using your claude.ai subscription.
No API key is required. Auth is handled by Claude Code itself.

## How it works

- **You** (Claude Code) are the interactive leader: you plan, review, and decide.
- Parallel Claude work goes to subagents via the `Agent` tool (cap: `max_parallel_workers` in `.maestro/config.json`, enforced by a hook).
- Codex (and later Gemini) work goes through the bridge, `scripts/bridge.py` (see `BRIDGE.md`).
- The live architecture is `ARCHITECTURE.md`; `architecture/` is history.

---

## Automatic routing (always on — the owner does not need to ask)

Default: **do the work yourself.** Before each request, silently apply `route-task` and bring in Codex only when it clearly adds value:

- **Offload to Codex** — a sizeable, well-scoped implementation (multi-file change, boilerplate, tests) where Codex's quota is cheaper than yours; or your own quota is running low (rate-limit warning this session).
- **Ask Codex for a second opinion** — only when stakes are high or confidence is low: consequential changes (auth, billing, data loss, deletions), research whose sources disagree or look shaky, or a check you ran failed and a fresh pair of eyes helps (`escalate`).
- **Never** for trivial questions, conversation, small edits, planning, or routine research — that's you (a `sonnet` research subagent is fine for bigger research; no Codex check unless the rule above applies).
- The owner mentions Codex explicitly → use it.

Pick the model by weight (`route-task` Step 3b): Claude subagents `opus` / `sonnet` / `haiku`; Codex `--tier heavy` (Astra) / `standard` (Sol, default) / `light` (Luna) — or omit `--tier` and let the bridge and Codex choose (Codex can ask for `heavy`, which re-runs automatically).

When you do switch, use `handoff-packet` (file paths, not pasted content) and add one line to the reply: `route: codex — <why>`. When you don't, say nothing about routing. If Codex is paused, out of budget, logged out or the bridge is down: when the owner asked for Codex, stop and tell them; when you chose Codex yourself, do the work yourself and say so in one line. Never run `extend`/`unpause`. The bridge watcher auto-starts on SessionStart (idle = no tokens); unread Codex messages are injected on each prompt by a UserPromptSubmit hook.

---

## Skills

> Skills are registered in `.claude/commands/` — each `.md` file there becomes a `/command`.

### `/maestro-planner`

**Trigger:** User types `/maestro-planner` followed by a plain-English description of the goal (or nothing, in which case ask for one)

**What to do:**

1. Take the user's plain-English goal (asking for it first if not supplied). Only ask clarifying questions if a project's target directory truly can't be inferred, or the goal's project boundaries are genuinely ambiguous.
2. Spawn one planning agent with `model: "opus"` to decompose the goal into a `projects.json`-shaped spec (see "Project spec format" below), write it to `.maestro/plans/`, and validate it with `python3 scripts/validate_spec.py <path>`, fixing and re-validating until it passes.
3. Show the user the resulting spec and ask whether to hand off to `/maestro-run <path>` now, let them edit it first, or just save it for later.

This command only produces the spec that `/maestro-run` consumes — it never spawns worker agents or touches session files itself. Full details: `.claude/commands/maestro-planner.md`.

---

### `/maestro-run`

**Trigger:** `/maestro-run <path-to-spec.json>`. Full procedure: `.claude/commands/maestro-run.md`.

Creates a session with `python3 scripts/session_init.py <spec>` (prints an ID) then `python3 scripts/session_init.py <id> <spec>`, has a leader agent plan `tasks.json`, dispatches tasks in dependency waves to workers grouped by project and role, each working in its project's own `path` (not in this repo), runs Q&A rounds, and writes `summary.md`. Session records live in `.maestro/sessions/<id>/`.

---

### Other commands

| Command | What it does |
|---|---|
| `/maestro-status` | Latest session's status (`scripts/session_manager.py`) |
| `/maestro-sessions` | Browse all sessions |
| `/maestro-resume <id>` | Continue a session's unfinished tasks |
| `/maestro-spawn [<id>]` | Launch workers for a session's pending tasks |
| `/maestro-instances` | Running agents now (`agent_log.py dashboard --once`); live: `agent_log.py panel` |
| `/maestro-clean` | Archive old sessions/logs (`scripts/maestro_clean.py`); `workspace` arg deletes `workspace/` |
| `/bridge <agent> <msg>` | Message Codex over the bridge; `/bridge status` |

Agent logging and the concurrency cap are hook-driven (`.claude/settings.local.json` → `scripts/agent_log.py`); the cap fails closed with a reason, and `python3 scripts/agent_log.py reap` closes agents that crashed without a stop event.

---

## Project spec format (projects.json)

```json
{
  "projects": [
    {
      "name": "Human-readable project name",
      "path": "/absolute/path/to/the/project",
      "description": "One sentence describing the project goal",
      "tasks": ["Task 1 description", "Task 2 description"],
      "tier": "standard",
      "context": {"any": "extra key-value pairs the worker needs"}
    }
  ]
}
```

- Required: `name`, absolute `path`, non-empty `tasks` (strings). Check with `python3 scripts/validate_spec.py <spec>`.
- `tier`: `"standard"` (default) or `"fast"` — a complexity hint only.
- Session IDs are `<YYYYMMDD-HHMMSS>-<slug>-<4 hex>`; the slug is the first project's name lowercased with non-alphanumerics replaced by `-`.

## Security notes

- Worker agents have access to Bash, file tools, and web tools.
- Role `allowed_paths` / `blocked_paths` in `.maestro/config.json` are **advisory** (stated in worker prompts, not enforced by the harness); rely on Claude Code's permission model for real limits.
- Destructive commands (rm -rf /, sudo, etc.) require explicit user confirmation per Claude Code's normal permission model.
- Sensitive data (passwords, keys) should never be put in `projects.json` — use environment variables and reference them by name in the context.
