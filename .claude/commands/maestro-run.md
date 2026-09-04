Start a Maestro multi-project session. Spawns a leader agent to plan tasks, then parallel worker agents to execute them. Workers can raise questions to the leader. All decisions and outputs are tracked in a session directory.

Arguments: $ARGUMENTS

---

## Phase 0 — Setup

1. Read `.maestro/config.json` to load roles and permissions.

2. If `$ARGUMENTS` ends in `.json`, read that file to get the project list.
   If `$ARGUMENTS` is empty, say: "Provide a path: `/maestro-run examples/projects.json`"

3. Generate a session ID and initialize the session by running:
   ```bash
   python3 scripts/session_init.py "$ARGUMENTS"
   ```
   This prints a session ID. Then run:
   ```bash
   python3 scripts/session_init.py <session-id> "$ARGUMENTS"
   ```
   This creates `.maestro/sessions/<session-id>/` with `manifest.json`, `tasks.json`, `qa.json`, and `context.md`.

   Tell the user: "Session `<session-id>` started."

---

## Logging agent instances (automatic)

Every Agent tool call in this project is logged automatically by hooks (`SubagentStart` / `SubagentStop` / `PostToolUse` on the `Agent` matcher, wired in `.claude/settings.local.json`, calling `scripts/agent_log.py hook-start` / `hook-stop` / `hook-describe`) — this does **not** depend on you remembering to run `agent_log.py start`/`end`. `/maestro-instances` always reflects reality, even if a run is aborted mid-session.

The same mechanism enforces the concurrency cap: a `PreToolUse` hook (`scripts/agent_log.py gate`) reads `max_parallel_workers` from `.maestro/config.json` and **denies** any new Agent spawn once that many are already running, with a reason explaining the cap. So:

- You still **should** batch sensibly (see Phase 2/4) — it's more efficient and gives cleaner results than hitting the hard block and retrying.
- But if you miscount or forget, the hook is the actual backstop, not this instruction.
- If you want a richer label than the auto-derived one, you may still call `python3 scripts/agent_log.py start <session-id> <agent-id> <role> "<project-name>" "<description>"` manually — it's additive, not required.

---

## Phase 1 — Leader Plans All Tasks

Spawn **one leader agent** to decompose every project into structured tasks. (Logged automatically — see "Logging agent instances (automatic)" above.)

Leader agent prompt:
```
You are the Maestro leader agent. Your job is to plan all work across the projects below,
then write a structured task list to the session files.

Session ID: <session-id>
Session directory: .maestro/sessions/<session-id>/

Projects:
<for each project:>
  Name: <name>
  Path: <path>
  Goal tasks:
  <numbered list>
  Context: <context if any>

Your output — write this JSON to `.maestro/sessions/<session-id>/tasks.json`:
{
  "session_id": "<session-id>",
  "tasks": [
    {
      "id": "task_001",
      "project": "<project name>",
      "project_path": "<path>",
      "description": "<specific, actionable task description>",
      "role": "<frontend_worker | backend_worker | research_worker | general_worker>",
      "status": "pending",
      "result": null,
      "files_changed": [],
      "questions": []
    }
  ]
}

Rules for planning:
- Break each goal into the smallest independently executable tasks.
- Assign roles based on what the task touches (UI = frontend_worker, API/DB = backend_worker,
  research/docs = research_worker, anything else = general_worker).
- Tasks within the same project CAN depend on each other — note dependencies in the description.
- Tasks across different projects are always independent.
- Write a one-sentence description that gives the worker full clarity on what to do.
- After writing tasks.json, print: "PLANNING COMPLETE: <N> tasks across <M> projects"
```

Wait for the leader agent to finish (its completion is logged automatically). Read `.maestro/sessions/<session-id>/tasks.json`.

---

## Phase 2 — Workers Execute in Parallel

Group tasks by project. Launch one worker agent **per project** simultaneously (all in one message).
Cap at 5 concurrent agents. If more than 5 projects, batch them. (This cap is also enforced automatically by the `gate` hook — a 6th spawn attempt gets denied with an explanation — but batch anyway rather than relying on the hard block.)

Each worker's start/finish is logged automatically (see "Logging agent instances (automatic)" above) — no manual step needed here.

Worker agent prompt template (fill in per project):
```
You are a Maestro worker agent operating under the harness security policy.

Session ID: <session-id>
Session directory: .maestro/sessions/<session-id>/
Your role: <role>
Project: <project name>
Project directory: <project_path>

=== PERMISSION POLICY ===
Allowed tools: <from config.json role.allowed_tools>
Allowed paths (relative to project dir): <from config.json role.allowed_paths>
Blocked paths: <from config.json role.blocked_paths>
NEVER touch files outside your allowed paths. If a task requires it, raise a question instead.

=== YOUR TASKS ===
<list only the tasks where role matches this worker's role and project matches>
For each task:
  ID: <task_id>
  Description: <description>

=== INSTRUCTIONS ===
1. Start by reading the project structure:
   Run: find <project_path> -type f | grep -v node_modules | grep -v .git | head -80

2. For each task:
   a. Complete it thoroughly within your permission boundaries.
   b. If you are UNSURE about something and cannot proceed safely — write a question:
      Read `.maestro/sessions/<session-id>/qa.json`, add your question to the array:
      {
        "id": "q_<task_id>_<n>",
        "task_id": "<task_id>",
        "agent": "<role>",
        "question": "<specific question>",
        "context": "<what you know so far, what you were about to do>",
        "status": "pending",
        "answer": null
      }
      Then mark that task status as "blocked_on_question" in tasks.json and move to the next task.
   c. If you complete a task, update its entry in tasks.json:
      - status → "completed"
      - result → one-sentence summary of what you did
      - files_changed → list of files you created or modified

3. At the very end, print a markdown summary:
   ## Worker Summary — <project name>
   ### Completed
   - <task id>: <what was done>
   ### Blocked (questions raised)
   - <task id>: <question summary>
   ### Files Changed
   - <list>
```

---

## Phase 3 — Leader Answers Questions

After all workers finish, read `.maestro/sessions/<session-id>/qa.json`.

If there are pending questions, spawn **one leader agent** to answer all of them (logged automatically):

```
You are the Maestro leader. Your workers have raised questions they could not resolve.
Answer each one so they can continue.

Session: <session-id>
Project context: <brief summary of each project>

Pending questions:
<list all questions where status == "pending", with their context>

For each question:
- Give a clear, specific answer the worker can act on immediately.
- Update qa.json: set status → "answered", answer → your response, answered_at → ISO timestamp.

Also update context.md with any key decisions you made:
Read `.maestro/sessions/<session-id>/context.md`, append:
## Q&A Round — <timestamp>
<Q: question>
<A: answer>
<Decision: what this means going forward>
```

---

## Phase 4 — Workers Resume (if any were blocked)

If any tasks have status `blocked_on_question`, spawn worker agents again (logged automatically, same as Phase 2) — but this time:
- Only include the previously-blocked tasks
- Pass the Q&A answers in the prompt: "The leader answered your questions. Here are the answers: <qa entries>"
- Workers complete the remaining tasks and update tasks.json

Repeat Phase 3 → 4 up to 3 rounds (from config `qa_rounds_max`).

---

## Phase 5 — Leader Synthesizes

Spawn one final leader agent to write the session summary (logged automatically):

```
You are the Maestro leader. All work is complete. Write the final session summary.

Read:
- .maestro/sessions/<session-id>/tasks.json  (all tasks and results)
- .maestro/sessions/<session-id>/qa.json     (all questions and answers)
- .maestro/sessions/<session-id>/context.md  (decisions made)

Write a comprehensive summary to `.maestro/sessions/<session-id>/summary.md`:
# Session Summary — <session-id>

## What Was Accomplished
(per project: what tasks completed, files changed)

## Questions & Decisions
(key decisions made during the Q&A rounds)

## Remaining Work
(any tasks that failed or are incomplete)

## Recommended Next Steps
(concrete next actions per project)

Also update `.maestro/sessions/index.json`: find this session and set status → "completed".
Finally update manifest.json: set status → "completed", completed_at → ISO timestamp.
```

---

## Phase 6 — Report to User

Print the contents of `.maestro/sessions/<session-id>/summary.md`.

Also print:
```
Session saved: .maestro/sessions/<session-id>/

To review this session later:
  python3 scripts/session_manager.py show <session-id>
  python3 scripts/session_manager.py tasks <session-id>
  python3 scripts/session_manager.py qa <session-id>

To continue where you left off:
  /maestro-resume <session-id>

To see how many agent instances are running at any moment (this session or others):
  /maestro-instances
```
