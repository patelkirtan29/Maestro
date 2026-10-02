Show the status of the most recent Maestro session.

## Instructions

1. Run `python3 scripts/session_manager.py list` and take the first (most recent) session ID. If there are none, tell the user no `/maestro-run` session exists yet.
2. Run `python3 scripts/session_manager.py show <session-id>` and print it (projects, task counts by status, open questions).
3. If `.maestro/sessions/<session-id>/summary.md` exists, print it.
4. Mention: live agents are in `python3 scripts/agent_log.py panel`; older sessions via `/maestro-sessions`.
