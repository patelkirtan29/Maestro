# Maestro Orchestrator — brief (lightweight plan)

Status: adopted 2026-09-27. Personal use only; not a company product.

## Idea

Send each piece of work to the cheapest agent that can do it well on the owner's
own subscriptions, escalate only when a real check fails, and pass small
file-referencing packets instead of whole conversations.

## The lighter plan: reuse, don't build

| Piece | What we use |
|---|---|
| Engineering skills | User-scope plugins `superpowers` and `mattpocock-skills`, installed in Claude Code and Codex |
| Transport | Existing bridge, `scripts/bridge.py` (watcher, budgets, quota pause) |
| Orchestration logic | Three Markdown skills in `.agents/skills/` (below) |

Skills (real files in `.agents/skills/<name>/SKILL.md`, which Codex reads;
`.claude/skills` is one symlink to that folder for Claude):

- **route-task**: check quota/pauses, then pick one agent by task type (Claude
  plans/reviews, Codex implements, Gemini later for large-context reading).
  Single agent by default.
- **handoff-packet**: a task/result brief of 2k tokens or less: goal, scope,
  repo-map slice, file refs, acceptance checks, prior attempt.
- **escalate**: move exactly one tier up only when a re-run check fails; at most
  2 escalations, then hand back to the owner.
- **fresh-loop**: a long task with a re-runnable check runs as capped rounds of
  fresh agents (adapted from DeepSeek Harness `ralph`, MIT).
- **test-reliability**, **find-simplifications**, **prose-hygiene**: trimmed
  from DeepSeek Harness skills (MIT) for flaky-test design, evidence-backed
  deletion surveys, and leaked-reasoning cleanup in committed prose.

## Deferred (build only if the skills prove insufficient)

Router code, quota/outcome ledger, learned routing, cached repo-map generator,
PAL clink / ACP transport, OmniRoute (and never for subscription traffic).

## Guardrails

- Official unmodified CLIs under the owner's own login. Codex keeps its
  ChatGPT login lock; **no API keys**, and billing env vars stay stripped.
- Pause on quota and never auto-resume (`extend`/`unpause` are owner-only).
- No credential extraction or proxying; volume at individual-use level.
- Gemini stays off until the owner installs it and accepts its ToS risk.
- If an agent/plugin is unavailable, report it; don't substitute another.

## Success check

One real task routed with `route-task`, sent as a `handoff-packet`, verified by
a runnable command, and escalated only if that command fails, with packet size
and token use reported.
