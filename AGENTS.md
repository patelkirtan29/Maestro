# Maestro — instructions for Codex

Maestro is the owner's personal harness for running Claude Code, Codex and (later)
Gemini together on their own subscriptions. The live design is
[`ARCHITECTURE.md`](ARCHITECTURE.md); the bridge is [`BRIDGE.md`](BRIDGE.md).
`architecture/` is history.

## Your role

- **Claude Code is the leader**: it plans, routes and reviews. You are the worker
  and second opinion: you implement scoped changes, review, and research.
- Work arrives two ways:
  - **Through the bridge** (`scripts/bridge.py` woke you). Your final message is
    delivered back automatically — do not run `bridge.py` yourself. End the final
    message with exactly one line: `BRIDGE: done`, `BRIDGE: continue`, or
    `BRIDGE: more <N> <reason>`.
  - **Directly from the owner** in a Codex terminal. To message Claude, run
    `python3 scripts/bridge.py send --from codex --to claude - <<'EOF' … EOF`.
- Stay inside the scope the request names. If a request lists files you may
  edit, edit only those; say what you chose not to do and why.

## Rules

- Personal use, subscription auth only: never use or ask for API keys; never
  change login, auth settings or billing.
- Never run `bridge.py extend` or `bridge.py unpause` (they spend the owner's
  quota) unless the owner tells you to directly.
- Don't commit, push or delete untracked files unless asked.
- Reference files by path instead of pasting them; keep replies short.

## Repo map

| Path | What |
|---|---|
| `scripts/bridge.py` | Claude ↔ Codex/Gemini message bridge (watcher, budgets, quota pause) |
| `scripts/agent_log.py`, `scripts/agent_panel.py` | Agent log, concurrency gate, live panel/dashboard |
| `scripts/session_*.py`, `scripts/validate_spec.py` | `/maestro-run` sessions and spec validation |
| `scripts/maestro_clean.py`, `scripts/arch_check.py` | Housekeeping; ARCHITECTURE.md freshness check |
| `.agents/skills/` | Project skills (shared with Claude via the `.claude/skills` symlink) |
| `.claude/commands/` | Claude Code slash commands (`/maestro-*`, `/bridge`) |
| `.maestro/` | Runtime state: sessions, bridge mailbox, logs, archive (mostly git-ignored) |
| `mcp-servers/google/` | Local Google MCP server |

## Checks

```bash
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/bridge.py selftest
python3 scripts/arch_check.py --list
```

Tests use temp directories, never the real `.maestro/`. pytest is not installed.
