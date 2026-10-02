Browse and manage all Maestro sessions.

Arguments: $ARGUMENTS (optional: session ID to inspect, or "clean" to archive old sessions)

---

## If $ARGUMENTS is empty — show session list

Run: `python3 scripts/session_manager.py list`

Then print instructions:
```
Commands:
  /maestro-sessions <session-id>   — inspect a specific session
  /maestro-sessions clean          — archive completed sessions older than 30 days
  /maestro-resume <session-id>     — resume a session
```

---

## If $ARGUMENTS is a session ID — show full session detail

Run these in order and print all output:
1. `python3 scripts/session_manager.py show $ARGUMENTS`
2. `python3 scripts/session_manager.py tasks $ARGUMENTS`
3. `python3 scripts/session_manager.py qa $ARGUMENTS`

Then ask: "Would you like to export this session to a markdown file? (yes/no)"
If yes: `python3 scripts/session_manager.py export $ARGUMENTS`

---

## If $ARGUMENTS is "clean" — prune old sessions

1. Read `.maestro/sessions/index.json`
2. Find all sessions with status `completed` where `created_at` is older than 30 days from today.
3. List them and ask: "Archive these <N> sessions? (yes/no)"
4. If yes, for each run `python3 scripts/session_state.py archive <session-id>`. This updates the index under the shared lock and moves the session into `.maestro/sessions/.archive/`. Never edit index.json with file tools.
5. Confirm: "Archived <N> old sessions."
