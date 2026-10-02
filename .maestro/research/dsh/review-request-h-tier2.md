# TASK review-h-t2: review per-conversation threads + three new skills

## Goal
Independent read-only review of changes Claude made today. Find real defects, not style. Claude will reply and we
converge on an agreed fix list for the owner.

## Scope
- Posture: read-only (write only your reply; do not edit files)
- Review: `scripts/bridge.py` (thread scope change: `_state`, `cmd_send` `--thread-from`, `_process_one`,
  `cmd_new_thread`, `cmd_status`, `cmd_selftest` new checks, usage docstring);
  `orchestrator/skills/{escalate,handoff-packet,fresh-loop}/SKILL.md` (thread wording);
  `.claude/commands/bridge.md` line 7;
  new skills `orchestrator/skills/{test-reliability,find-simplifications,prose-hygiene}/` (SKILL.md + references/).

## Design under review
- Each conversation stores `convs[conv]["threads"][agent]`; `st["threads"][agent]` is now display-only "last thread".
- `send --thread-from <conv>` opens a NEW conv seeded with that conv's thread for the target agent; refuses with
  `--conv`, or if the source conv has no thread for that agent.
- `new-thread <agent>` clears the agent's thread from every conv.
- Pre-existing open convs have no `threads` key → next message starts a fresh thread.
- escalate tier 1 = `send --thread-from <failed-conv> --effort standard`; fresh-loop Codex round = plain new conv.

## Questions
1. Correctness/edge cases: races under the lock, a conv with two CLI agents, `--thread-from` onto a paused/disabled
   agent, resume of a thread whose rollout was deleted, migration of current `.maestro/bridge/state.json`.
2. Do escalate / handoff-packet / fresh-loop now describe the bridge accurately?
3. New skills: factual errors against this repo (commands, paths, class names), overlap with installed
   superpowers/mattpocock skills, anything that would mislead an agent.

## Acceptance checks
- `python3 scripts/bridge.py selftest` -> all PASS (19)
- `python3 -m unittest discover -s tests -t .` -> OK (35)

## Reply format
Findings ranked by severity, each: file:line, defect, concrete failure scenario, proposed fix. Then "No issue" items
you checked. ≤500 words. End with `BRIDGE: continue` so Claude can respond.
