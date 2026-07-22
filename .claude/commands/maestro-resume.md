Resume an existing Maestro session — pick up incomplete tasks with full context from the previous run.

Arguments: $ARGUMENTS (session ID, or empty to pick from a list)

---

## Step 1 — Identify the session

If `$ARGUMENTS` is a session ID:
- Read `.maestro/sessions/<session-id>/manifest.json` to confirm it exists.

If `$ARGUMENTS` is empty:
- Read `.maestro/sessions/index.json`
- Print a numbered list of the last 10 sessions (most recent first):
  ```
  Recent sessions:
  1. 20240115-143022-portfolio  [completed]  Portfolio, College Project
  2. 20240114-091045-myapp      [active]     MyApp
  ```
- Ask the user: "Which session would you like to resume? (enter number or session ID)"
- Wait for input, then use that session ID.

---

## Step 2 — Load session context

Read all session files:
- `.maestro/sessions/<session-id>/manifest.json`   → projects, status, created_at
- `.maestro/sessions/<session-id>/tasks.json`      → all tasks and their current status
- `.maestro/sessions/<session-id>/qa.json`         → all questions and answers
- `.maestro/sessions/<session-id>/context.md`      → decisions and accumulated knowledge
- `.maestro/sessions/<session-id>/summary.md`      → final summary (if session completed)

Print a status overview:
```
Resuming session: <session-id>
Created: <date>  |  Status: <status>

Tasks:
  ✓ completed: <N>
  → in_progress: <N>
  ○ pending: <N>
  ? blocked_on_question: <N>
  ✗ failed: <N>

Unanswered questions: <N>
```

---

## Step 3 — Ask what to do

Present options:
```
What would you like to do?
1. Continue incomplete tasks (re-run workers on pending/blocked tasks)
2. Add new tasks to this session
3. Re-run a specific failed task (tell me the task ID)
4. Just show me the full summary
```

Wait for user input.

---

## Step 4 — Execute based on choice

**Option 1 — Continue incomplete tasks:**
- Collect all tasks with status `pending`, `in_progress`, or `blocked_on_question`
- For `blocked_on_question` tasks: check if qa.json has answers. If yes, include the answers in the worker prompt.
- Spawn worker agents exactly as in `/maestro-run` Phase 2, but:
  - Prefix the worker prompt with the session context:
    ```
    RESUMING SESSION: <session-id>
    Context from previous runs:
    <contents of context.md>

    Previously answered questions relevant to your tasks:
    <relevant Q&A entries>
    ```
- After workers finish, run Phase 3 (leader answers new questions) and Phase 5 (synthesis) as normal.

**Option 2 — Add new tasks:**
- Ask: "Describe the new tasks you want to add (project name and what to do):"
- Spawn a leader agent to incorporate the new tasks into tasks.json, then run Phase 2.

**Option 3 — Re-run a specific task:**
- Ask: "Enter the task ID to re-run:"
- Spawn one worker agent for just that task, with full context from the session.

**Option 4 — Show summary:**
- Print the contents of `summary.md` if it exists, otherwise print tasks.json in a readable format.
