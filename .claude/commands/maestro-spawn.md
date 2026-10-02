Manually trigger the worker-spawning step for an existing Maestro session, right now. This command does NOT plan, decide, or guide work — the leader agent already did that (`/maestro-run` Phase 1) and wrote it to `tasks.json`. This command's only job is to take whatever pending tasks the leader already defined and actually fire the worker agents to execute them, in parallel, immediately — for when that spawn step should have happened automatically but didn't.

Arguments: $ARGUMENTS — optional `<session-id>`. If omitted, use the most recently active session.

---

## Instructions

1. **Resolve the session** — do not invent tasks or take shortcuts here:
   - If `$ARGUMENTS` is a session ID, use it.
   - Otherwise read `.maestro/sessions/index.json` and pick the most recent session with `status: "active"` (most recent `created_at` if there are several). If none are active, pick the single most recent session overall and tell the user you're using it.
   - If there are no sessions at all, stop and tell the user: "No Maestro session exists yet — run `/maestro-run <spec>` first so the leader can plan tasks."

2. **Load the leader's plan** — read `.maestro/sessions/<session-id>/tasks.json`. This is the leader's work, not yours to alter:
   - If the file doesn't exist or `tasks` is empty, stop and tell the user: "The leader hasn't produced a task plan for this session yet — run `/maestro-run` (or wait for its planning phase to finish) before spawning workers."
   - Run `python3 scripts/session_state.py dispatch <session-id>` and use its groups. Only pending tasks are selected. Explicit stale recovery may use `--reclaim-stale` (TTL 7200 seconds); pass that flag to claims too. Tasks whose `depends_on` prerequisites are not all completed are excluded and reported as `waiting` or `blocked`. Fresh claims are always excluded. Use `answer` to unblock answered questions.
   - If that selection is empty, stop and tell the user: "No pending tasks to spawn for session `<session-id>` — everything is already completed, failed, or waiting on an unanswered question (check `/maestro-instances` or `python3 scripts/session_manager.py qa <session-id>`)."

3. **Group and spawn** — mirror `/maestro-run` Phase 2/4 exactly, no improvisation:
   - Use every returned (project, project_path, role) group; acquire each project with `python3 scripts/session_state.py lock-project <session-id> <project_path>` before work. Refuse conflicts naming the holder; only explicit stale recovery uses `--takeover`.
   - Read `.maestro/config.json` for each role's `allowed_tools` / `allowed_paths` / `blocked_paths`.
   - Launch one worker agent per project/role group **simultaneously, in a single message** (this is the actual trigger — do not spawn them one at a time across separate messages). Cap at 5 concurrent; batch if more. (This is also enforced automatically — a `PreToolUse` hook denies any spawn past `max_parallel_workers` from `.maestro/config.json` — but batch anyway rather than relying on the hard block.)
   - Use the exact worker agent prompt template from `/maestro-run` Phase 2 (session ID, session directory, role, project, permission policy, task list, instructions to claim before work and report only through `session_state.py`, and the final markdown summary block). If any selected tasks were previously `blocked_on_question`, include their answers from `qa.json` in the prompt the same way Phase 4 does.

4. **Logging is automatic** — every spawn and completion is recorded by hooks (`scripts/agent_log.py hook-start` / `hook-stop` / `hook-describe`, wired in `.claude/settings.local.json`), the same as `/maestro-run`. No manual step needed here.

5. **Report back** — a table of what was actually spawned, nothing more:

   | Project | Role | Tasks Spawned | Result |
   |---------|------|----------------|--------|

   After the workers finish, dispatch again and spawn the next wave; repeat while dispatch returns groups.
   Include every undispatched, blocked and waiting task ID and reason (including claim refusal or spawn failure).
   After all workers stop, finalize with `python3 scripts/session_state.py set-session-status <session-id> derive`; resolve abandoned claims first, never finalize over live workers.

   Then remind the user this only ran the spawn step: the leader still owns planning, answering worker questions, and final synthesis. If tasks are now `blocked_on_question`, tell them to continue with `/maestro-run` (or the leader's Q&A phase) to unblock them, not another `/maestro-spawn`.

## Notes

- This command never plans work itself and never writes new entries into `tasks.json` beyond what the spawned workers report — it strictly executes what the leader already decided.
- Use it as the manual override for the one specific failure mode: the leader planned tasks, but workers never actually got spawned to run them.
