---
name: review-checklist
description: Use when reviewing a Maestro diff (a branch, a PR, or a delegated agent's result) and wanting the generic checks that reading the code alone does not surface, or when writing review findings.
---

# Review Checklist

Adapted from DeepSeek Harness `dsh-code-review` (MIT).

Guidance, not a complete list. It runs alongside the review workflow, which lives in `mattpocock-skills:code-review` (standards plus spec, side by side) and `superpowers:requesting-code-review`. Read the diff and enough surrounding code to understand the design first; a short review with one substantiated blocker beats a list of nits.

## Checks

1. **Enforcement reaches its executor.** Follow each denial or enforcement path to the operation that carries it out, then try alternate callers that skip it.
   - `scripts/agent_log.py gate` denies Agent spawns past `max_parallel_workers`: confirm the `PreToolUse` hook in `.claude/settings.local.json` matches every spawn route, not only the one the test uses.
   - `scripts/bridge.py` pause (`st["paused"]`, cleared by `unpause`) and the `precheck` auth check: confirm every send, extend, and `--thread-from` path honours them.
2. **Bounds cover the final emitted result.** Find the owner of the complete output, including wrappers and metadata, then probe tiny and exact limits, one oversized chunk, and multibyte text for byte limits. Example: `HARD_CEILING` and the budget arithmetic in `scripts/bridge.py` bound the whole conversation, so check `extend` and `--thread-from` against that ceiling.
3. **Tests hit the real entry path.** The shipped CLI command, hook command line, or subprocess runs, not a hand-built stand-in for it. Example: run `python3 scripts/bridge.py send ...` as the hook or user would.
4. **Test strength.** Each assertion fails on the intended regression and checks external state (files, log lines, exit codes), not a restatement of the implementation. An agent's "tests pass" report is evidence to re-run, not a verdict; coverage alone does not show the scenario is right.
5. **No single-consumer API on a generic surface.** A new flag or public function on a shared surface (a bridge subcommand, an `agent_log.py` verb) whose only caller is one consumer should be a private closure handed to that consumer.

Done when: each check has a recorded outcome (pass, finding, or not applicable with the reason).

## Reporting findings

- Each finding states the defect, its location (`path:line`), the impact, and the evidence (command output or a failing case).
- Blockers and suggestions sit in separate lists.
- Issues a passing check already enforces stay out.
- Reply to review feedback by verifying each claim, then fixing it or rebutting it on technical grounds.
