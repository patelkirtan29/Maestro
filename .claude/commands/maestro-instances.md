Show how many Maestro agent instances (leaders + workers) are running right now, across all sessions.

Arguments: $ARGUMENTS (optional: "history" to show recent start/end activity instead of live status)

---

## Default — live instance count

Run: `NO_COLOR=1 python3 scripts/agent_log.py dashboard --once`

Print the output as-is. It shows every running agent — Claude subagents and Codex/Gemini bridge turns — with provider, model (e.g. Claude Opus 5.5, GPT-6 Astra), role, elapsed time, the task, what it is doing right now, and tokens so far; then recently finished agents with duration and tokens, and today's token totals per provider.

Mention they can watch it live from a separate terminal with either:
```
python3 scripts/agent_log.py panel       # tiled panel: one live tile per agent + monitor / event log / queue
python3 scripts/agent_log.py dashboard   # compact list
```

---

## If $ARGUMENTS is "history" — recent activity

Run: `python3 scripts/agent_log.py history 30`

Print the start/end event log as-is (most recent 30 events).

---

## Notes

- Logging is automatic: `SubagentStart`/`SubagentStop`/`PostToolUse` hooks (matcher `Agent`), wired in `.claude/settings.local.json`, call `scripts/agent_log.py hook-start` / `hook-stop` / `hook-describe` on every Agent tool call — no model action required. This reflects every Agent-tool spawn in this project, not just ones launched from `/maestro-run` or `/maestro-resume`, and not arbitrary background shell processes. Codex/Gemini turns are logged by the bridge (`scripts/bridge.py`) into the same file and do not count toward the Claude concurrency cap.
- The concurrency cap (`max_parallel_workers` in `.maestro/config.json`, default 5) is enforced the same way: a `PreToolUse` hook (`scripts/agent_log.py gate`) denies new spawns past the cap.
- The log file lives at `.maestro/agent_log.jsonl` and grows forever (append-only); it's small text, safe to leave as-is, or ask the user before truncating it.
