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

Your output — write this JSON to a temporary plan file, then publish it with
`python3 scripts/session_state.py add-tasks <session-id> <plan-file>` (never edit session JSON directly):
{
  "session_id": "<session-id>",
  "tasks": [
    {
      "id": "task_001",
      "project": "<project name>",
      "project_path": "<path>",
      "description": "<specific, actionable task description>",
      "role": "<frontend_worker | backend_worker | research_worker | general_worker>",
      "depends_on": [],
      "status": "pending",
      "result": null,
      "files_changed": [],
      "questions": []
    }
  ]
}

Rules for planning:
- Break each goal into coherent, independently verifiable tasks sized for one worker context. Avoid micro-tasks; one worker should be able to finish and check a task without waiting on another.
- Assign roles based on what the task touches (UI = frontend_worker, API/DB = backend_worker,
  research/docs = research_worker, anything else = general_worker).
- Emit dependencies explicitly as `"depends_on": ["task_00X", ...]` (ids in this session). Never leave a dependency only in prose. `add-tasks` rejects unknown ids, self-dependencies and cycles.
- Tasks within a project often depend on each other. Tasks across projects are usually independent, but use `depends_on` when one needs another's output.
- Write a one-sentence description that gives the worker full clarity on what to do.
- After writing tasks.json, print: "PLANNING COMPLETE: <N> tasks across <M> projects"
```

Wait for the leader agent to finish (its completion is logged automatically). Read `.maestro/sessions/<session-id>/tasks.json`.

---

## Phase 2 — Workers Execute in Parallel

Run `python3 scripts/session_state.py dispatch <session-id>`. Use every returned
(project, project_path, role) group, with one worker per group. Report all
`undispatched`, `blocked` and `waiting` task IDs/reasons, and any group whose Agent call fails.
Run in waves: dispatch, run the returned workers to completion, then dispatch again;
repeat while dispatch returns groups. `waiting` tasks have unfinished prerequisites and
become ready in a later wave; `blocked` tasks have a failed/cancelled prerequisite and
are never dispatched until it is retried. Dispatch output includes a `next` hint.
Before dispatch, acquire each project with `python3 scripts/session_state.py lock-project <session-id> <project_path>`.
A conflict names the holder: stop that project. Stale locks require explicit
`--takeover` (default TTL 7200 seconds); never silently take over.
Launch groups simultaneously (all in one message). Cap at 5 concurrent agents.
If more than 5 groups, batch them. (This cap is also enforced automatically by the `gate` hook — a 6th spawn attempt gets denied with an explanation — but batch anyway rather than relying on the hard block.)

Each worker's start/finish is logged automatically (see "Logging agent instances (automatic)" above) — no manual step needed here.

Worker agent prompt template (fill in per project/role group):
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
These path/tool limits are advisory (not enforced by the harness) — follow them anyway.
Google tools (mcp__google*) ask the owner before every call; use them only if the task needs them.

=== YOUR TASKS ===
<list only the tasks where role matches this worker's role and project matches>
For each task:
  ID: <task_id>
  Description: <description>

=== INSTRUCTIONS ===
1. Start by reading the project structure:
   Run: find <project_path> -type f | grep -v node_modules | grep -v .git | head -80

2. For each task, use the absolute path to this repo's scripts/session_state.py
   when your cwd is the project. These reporting commands apply to every role,
   including research_worker; role path guidance does not prohibit reporting.
   Never edit tasks.json, qa.json, manifest.json, or index.json with file tools.
   a. Before any work, run:
      python3 scripts/session_state.py claim <session-id> <task-id> --owner <unique-worker-label-or-agent-id>
      Save the returned claim_token. If refused, skip and report the task.
      Only explicitly approved stale recovery may add --reclaim-stale; a fresh
      in_progress claim is never eligible. TTL defaults to 7200 seconds.
   b. Execute the task, then report through exactly one command:
      python3 scripts/session_state.py complete <session-id> <task-id> --token <claim_token> --text "summary" --files <paths...>
      python3 scripts/session_state.py fail <session-id> <task-id> --token <claim_token> --text "failure"
      python3 scripts/session_state.py block <session-id> <task-id> --token <claim_token> --text "reason"
   c. If you need an answer, ask (this also blocks the task) and move on:
      python3 scripts/session_state.py ask <session-id> <task-id> --token <claim_token> --text "question" --context "details"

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
- Run `python3 scripts/session_state.py answer <session-id> <question-id> --text "answer"`.
  Once every question for a task is answered, the CLI returns it to pending.

Also update context.md with any key decisions you made:
Read `.maestro/sessions/<session-id>/context.md`, append:
## Q&A Round — <timestamp>
<Q: question>
<A: answer>
<Decision: what this means going forward>
```

---

## Phase 4 — Workers Resume (if any were blocked)

After answers return tasks to pending, run `dispatch` again and use the same
project/role grouping and claim-before-work protocol as Phase 2. Include relevant
Q&A answers in each worker prompt. Never dispatch unanswered blocked tasks or
fresh in_progress claims. Keep dispatching in waves (Phase 2) while groups are returned. Report every task left undispatched, blocked or waiting.

Repeat Phase 3 → 4 up to 3 rounds (from config `qa_rounds_max`).

---

## Phase 5 — Leader Synthesizes

Spawn one final leader agent to write the session summary (logged automatically):

```
You are the Maestro leader. Workers have returned. Write the final session summary.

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

After every worker has stopped, run:
python3 scripts/session_state.py set-session-status <session-id> derive
This derives completed only when every task completed, otherwise failed or
incomplete; it updates manifest/index and releases this session's project locks.
If claims remain, report them and resolve stopped workers with fail/block using
their claim tokens before finalizing. Never release a live worker's ownership.
For an explicit cancellation, stop workers first, resolve claims, then use
set-session-status <session-id> cancelled. Never write session JSON directly.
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
