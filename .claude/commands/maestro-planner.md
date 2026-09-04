Turn a plain-English goal into a validated Maestro `projects.json` spec. Spawns a single Opus-tier planning agent to interview you (only if genuinely needed), decompose the goal into projects and tasks, and write + validate a spec file — ready for `/maestro-run` to execute. This command never spawns workers and never touches session files itself; it only produces the input `/maestro-run` consumes.

Arguments: $ARGUMENTS (optional: a plain-English description of what you want built/done — can cover one or several projects)

---

## Step 1 — Collect the goal

- If `$ARGUMENTS` is non-empty, treat it as the raw goal description.
- If empty, ask the user: "Describe what you want Maestro to build or do. One or more projects is fine — plain English, no JSON needed. Mention target directories if you already know them."
- Wait for their response before continuing.

---

## Step 2 — Clarify only if genuinely blocked

Do not interrogate the user — most goals should flow straight to Step 3. Only stop and ask (via `AskUserQuestion`, max 3 questions) if:
- A project needs a target directory and none can be inferred from the description or from scanning the current working tree.
- The description bundles clearly unrelated goals and it's genuinely ambiguous whether that's one project or several.

For everything else (task granularity, tier, context details), make the reasonable call yourself — the planning agent in Step 3 can also explore the filesystem to resolve small gaps.

---

## Step 3 — Spawn the Opus planning agent

Spawn **one** agent in the foreground (you need its output before continuing):

```
Agent({
  description: "Plan Maestro spec from goal",
  subagent_type: "claude",
  model: "opus",
  run_in_background: false,
  prompt: <see template below>
})
```

Planning agent prompt template:

```
You are the Maestro planning leader. Your job is to turn a plain-English goal into a
valid Maestro `projects.json` spec — the input format that `/maestro-run` consumes.
You are NOT executing any work and NOT writing a session's tasks.json — only producing
the upstream spec file.

User's goal (verbatim):
<goal description from Step 1, plus any clarifying answers from Step 2>

=== SPEC SCHEMA ===
{
  "projects": [
    {
      "name": "Human-readable project name",
      "path": "<absolute path to the project directory>",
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

Rules:
- "path" must be an absolute path. If the user didn't give one, explore the filesystem
  (ls, find) from the current working directory to find the matching project directory
  by name. If genuinely nothing matches and none should be created fresh, use the current
  working directory and note the assumption in "context".
- Split into multiple project entries only if the goal actually spans independent projects.
- Tasks should be medium-grained, independently meaningful line items (a handful per
  project, not micro-steps) — /maestro-run's own leader phase will decompose these further
  into fine-grained tasks with roles. Don't over-decompose here.
- "tier" is "standard" unless the user signals the work is trivial/low-effort, then "fast".
- Never put secrets (passwords, API keys) in "context" — reference environment variable
  names instead if needed.
- Write ONLY the JSON described above — no extra commentary keys.

=== YOUR STEPS ===
1. Decompose the goal into the spec JSON above.
2. Write it to: .maestro/plans/<slug>-<YYYYMMDD-HHMMSS>.json
   (slug = first project name, lowercased, spaces replaced with hyphens)
3. Run: python3 scripts/validate_spec.py <path-you-just-wrote>
4. If validation fails, fix the spec file and re-run validate_spec.py. Repeat until it
   passes. Do not stop on a failing validation.
5. Print the final file path, the full JSON content, and the passing validation output.
```

---

## Step 4 — Review with the user

Print the spec file path, its JSON content, and the validation output the agent returned.

Then ask via `AskUserQuestion`:

**Question:** "The spec is ready. What would you like to do?"
- **Run it now with /maestro-run (Recommended)** — hands off immediately to execute the plan.
- **Let me edit it first** — you'll open/edit the file yourself before running anything.
- **Just save it, I'll run it later** — stop here, no handoff.

---

## Step 5 — Handoff

- **Run it now:** invoke the `maestro-run` skill with the spec path as its argument (`Skill({ skill: "maestro-run", args: "<spec-path>" })`), so the existing session-init → leader-plan → worker-spawn → Q&A → synthesis pipeline runs unmodified on this spec.
- **Edit first:** tell the user the file path, and that once they're happy with it they can re-validate with `python3 scripts/validate_spec.py <path>` and then run `/maestro-run <path>`.
- **Save only:** print the file path and remind them of the exact `/maestro-run <path>` command to run whenever they're ready.

---

## Notes

- Generated specs live in `.maestro/plans/`, separate from the hand-written examples in `examples/` — nothing here overwrites those.
- This command produces exactly one artifact: a validated `projects.json`-shaped spec file. It does not create a `.maestro/sessions/` entry — that only happens once `/maestro-run` (or this command's handoff) actually consumes the spec.
- The planning agent is deliberately spawned with `model: "opus"` — this is the one place in the Maestro ecosystem where plan *quality* (correct task breakdown, sensible project splitting) matters more than speed, mirroring the "Opus leader" framing in this project's CLAUDE.md.
- If you already have a hand-written spec, skip this command entirely and go straight to `/maestro-run <path>` — this command exists only to remove the JSON-writing step for goals described in plain English.
