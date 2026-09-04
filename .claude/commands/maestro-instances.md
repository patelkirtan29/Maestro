Show how many Maestro agent instances (leaders + workers) are running right now, across all sessions.

Arguments: $ARGUMENTS (optional: "history" to show recent start/end activity instead of live status)

---

## Default — live instance count

Run: `python3 scripts/agent_log.py status`

Print the output as-is. It shows a count of currently running instances and, if any are running, a table with agent ID, session, role, project, and how long each has been running.

If the count is 0, tell the user no agents are currently running, and mention they can watch live from a separate terminal with:
```
python3 scripts/agent_log.py status --watch
```

---

## If $ARGUMENTS is "history" — recent activity

Run: `python3 scripts/agent_log.py history 30`

Print the start/end event log as-is (most recent 30 events).

---

## Notes

- Logging is automatic: `SubagentStart`/`SubagentStop`/`PostToolUse` hooks (matcher `Agent`), wired in `.claude/settings.local.json`, call `scripts/agent_log.py hook-start` / `hook-stop` / `hook-describe` on every Agent tool call — no model action required. This reflects every Agent-tool spawn in this project, not just ones launched from `/maestro-run` or `/maestro-resume`, and not arbitrary background shell processes.
- The concurrency cap (`max_parallel_workers` in `.maestro/config.json`, default 5) is enforced the same way: a `PreToolUse` hook (`scripts/agent_log.py gate`) denies new spawns past the cap.
- The log file lives at `.maestro/agent_log.jsonl` and grows forever (append-only); it's small text, safe to leave as-is, or ask the user before truncating it.
