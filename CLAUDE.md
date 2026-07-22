# Maestro — Claude Code Multi-Agent Orchestration

Maestro runs **inside Claude Code's harness** using your claude.ai subscription.
No API key is required. Auth is handled by Claude Code itself.

## How it works

- **You** (Claude Code) are the orchestrator — the "Opus leader" role.
- Parallel work is delegated via the `Agent` tool (multiple agents run concurrently).
- Each agent is sandboxed in its own `isolation: "worktree"` or workspace subdirectory.
- Results are collected and synthesized in this session.

---

## Skills

> Skills are registered in `.claude/commands/` — each `.md` file there becomes a `/command`.

### `/maestro-run`

**Trigger:** User types `/maestro-run` (optionally followed by a goal or path to a spec file)

**What to do:**

1. If the user passed a path to a JSON file (e.g. `projects.json`), read it with the Read tool to get the project list.
   If the user passed a plain-text goal instead, treat it as a single project with one task.
   If nothing was passed, ask the user: "Provide a goal or a path to a projects.json spec."

2. For each project in the spec (or the single goal), build a clear agent prompt:
   - Project name and description
   - Numbered task list
   - Any extra context from the spec
   - Instruction to write all output files into `workspace/<project-slug>/`
   - Instruction to return a structured markdown summary at the end

3. Launch **all agents in parallel** by emitting multiple `Agent` tool calls in a single message.
   - Use `subagent_type: "claude"` for standard tasks.
   - Use `isolation: "worktree"` only if the project involves git operations.
   - Cap at 5 parallel agents (or the value of `MAESTRO_MAX_WORKERS` if set in the environment).
   - If there are more projects than the cap, batch them: finish the first batch, then launch the next.

4. Wait for all agents to return. Collect their result strings.

5. Synthesize a final cross-project report:
   - One-paragraph summary per project
   - Overall themes and highlights
   - Any errors or blockers encountered
   - Recommended next steps

<!-- 6. Print the report to the user with rich markdown formatting.
   Also write the report to `workspace/maestro_report.md`. -->

**Agent prompt template (fill in per project):**

```
You are a focused worker agent executing tasks for the Maestro orchestration system.

Project: {{name}}
Description: {{description}}

Tasks to complete:
{{tasks_numbered_list}}

{{#if context}}
Extra context:
{{context_json}}
{{/if}}

Rules:
- Complete ONLY the tasks listed above — do not expand scope.
- Use tools freely: Bash, Read, Write, WebSearch, WebFetch as needed.
- Write any output files to: workspace/{{slug}}/
- At the end, return a structured markdown summary of what you did and what you produced.
- If a task fails, note the error and move on to the next one.
```

---

### `/maestro-status`

**Trigger:** User types `/maestro-status`

**What to do:**

1. Read `workspace/maestro_report.md` if it exists.
2. List all subdirectories under `workspace/` and for each, list the files inside.
3. Print a status table: project name | files produced | last modified.

---

### `/maestro-instances`

**Trigger:** User types `/maestro-instances` (optionally followed by `history`)

**What to do:**

1. Run `python3 scripts/agent_log.py status` and print the output — shows how many leader/worker agent instances are running right now, across all sessions, with agent ID, session, role, project, and running time.
2. If the user passed `history`, run `python3 scripts/agent_log.py history 30` instead and print the recent start/end event log.

**How the log gets populated:** every agent spawned during a Maestro run should be logged via `scripts/agent_log.py start <session-id> <agent-id> <role> <project>` right after it's spawned, and `scripts/agent_log.py end <agent-id> <completed|failed>` when it finishes. The log is a plain append-only file at `.maestro/agent_log.jsonl`. For a live-refreshing view in a separate terminal, run `python3 scripts/agent_log.py status --watch`.

---

### `/maestro-clean`

**Trigger:** User types `/maestro-clean`

**What to do:**

1. Confirm with the user before deleting: "This will delete the `workspace/` directory. Proceed? (yes/no)"
2. If confirmed, run `rm -rf workspace/` via Bash.
3. Confirm deletion.

---

## Project spec format (projects.json)

```json
{
  "projects": [
    {
      "name": "Human-readable project name",
      "description": "One sentence describing the project goal",
      "tasks": [
        "Task 1 description",
        "Task 2 description"
      ],
      "tier": "standard",
      "context": {
        "any": "extra key-value pairs the worker needs"
      }
    }
  ]
}
```

- `tier`: `"standard"` (default) or `"fast"` — hint for task complexity (no functional difference in Claude Code mode, kept for compatibility)
- `context`: optional dict of extra data passed verbatim to the worker agent

## Workspace layout

```
workspace/
├── maestro_report.md        ← overall synthesis report
├── <project-slug>/          ← one subdirectory per project
│   ├── (output files)
│   └── ...
```

`<project-slug>` is the project name lowercased with spaces replaced by underscores.

## Security notes

- Worker agents have access to Bash, file tools, and web tools.
- They are instructed to write only within `workspace/<slug>/`.
- Destructive commands (rm -rf /, sudo, etc.) require explicit user confirmation per Claude Code's normal permission model.
- Sensitive data (passwords, keys) should never be put in `projects.json` — use environment variables and reference them by name in the context.
