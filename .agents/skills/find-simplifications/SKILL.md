---
name: find-simplifications
description: Use when asked to find what can be deleted or simplified in Maestro, to survey for dead, duplicated or speculative code, config paths, hooks, commands, skills or prose, or to assess a branch's proposed simplifications.
---

# Finding Simplifications

Adapted from DeepSeek Harness `dsh-find-simplifications` (MIT).

Find changes that remove maintained obligations: functions, flags, config keys, hooks, commands, file formats, dependencies, tests, or prose. Offer a few well-supported candidates, not a deletion count. This is guidance, not a checklist. A survey is not permission to implement.

## 1. Scope the survey

Survey areas: `scripts/` (bridge.py, agent_log.py, maestro_clean.py, agent_panel.py), `maestro/`, `.agents/skills/`, `.claude/commands/`, hooks in `.claude/settings.local.json`, `mcp-servers/`. Read `CLAUDE.md` and the user's request first; stay inside the stated scope.

Done when: the area list is written down and any user-protected component (named in the request or `CLAUDE.md`) is marked "keep".

## 2. Split broad surveys

When the survey spans several substantial, independent domains, launch one subagent per domain in a single message (respect the worker cap); a survey of one or two small areas runs directly. Give each a bounded domain, this skill's steps 3-5, and the required return: candidate records plus rejected candidates, each with consumer evidence. Inspect substantial machinery (whole modules, hooks, commands), not only unused symbols.

Done when: every area has a returned report, or the leader covered it directly.

## 3. Ask the six discovery questions

- **Complete effect path?** Trace producer, transformation, and observable result. A field can be copied everywhere with no setter, no reader, or only consumers that ignore it.
- **Which distinctions change a consumer's action?** Merge states no consumer acts on. Keep distinctions that control authorization, durability, or ownership.
- **Would a smaller explicit behavior remove the subsystem?** A fixed interval or a required argument can replace a generalized scheduler or stored default. Name the capability given up and the machinery deleted.
- **Can the consumer read the authoritative value when needed?** Look for copied state, caches, and notify-then-read pairs. Establish when the consumer needs the value before deriving it.
- **Is composition mistaken for policy?** Presence of a file, flag, or sibling tool may stand in for an explicit setting. Keep operations whose ownership or timing differ.
- **What is the whole maintenance cost?** Count pass-through config, duplicate trees, helper scripts with their own upgrade path, and docs. Compare the full removed system to the replacement including leftover glue.

Calibration examples: [references/calibration.md](references/calibration.md).

Done when: each area has been checked against all six questions.

## 4. Prove reachability

Start with `rg` (or `grep -rnE` where `rg` is missing), then read the matches. Search exact symbols, string keys (JSONL fields, event names, log keys), config keys in `.maestro/config.json` and `settings*.json`, CLI subcommands and flags, env var names, and both `.method(` and `method(` call forms. Cover hooks, slash-command markdown that shells out, skill text that names scripts, MCP tool registrations, tests, and docs. A test or declaration shows a contract, not a live producer or consumer. Zero repo callers is weaker than unreachable: externally triggered entry points (hooks fired by the harness, slash commands, MCP tools called by models) count as callers.

Done when: each candidate cites the `rg` queries used and the matches read.

## 5. Record each candidate

Fields: current owner; producer and consumer path; what disappears; what remains; strongest reason to keep. Classify as exactly one:

- **Supported**: unreachable or unread behavior removed.
- **Trade-off**: narrower behavior with an explicit, stated loss.
- **Protected or insufficient evidence**: keep or defer.

Reject a candidate that breaks a retained obligation, only moves the same complexity elsewhere, or reduces nothing meaningful. A rejection applies to that exact change; refresh evidence before re-proposing. Module-interface redesigns belong to `mattpocock-skills:codebase-design`; correctness review belongs to the code-review skills.

Done when: every candidate has all five fields and one class.

## 6. Test replacements for net reduction

Before swapping hand-written code for a dependency, builtin, or existing tool, list the exact code and tests it deletes, its install and maintenance cost, and every behavior the glue must still preserve (error handling, cancellation, size or time bounds, deterministic tests, platform differences). Count only the net. A replacement that needs the old logic rebuilt around it is not a simplification.

Done when: the removed lines, remaining glue, and preserved behaviors are listed side by side.

## 7. Report and hand back

Write the report to `.maestro/research/simplifications-<YYYY-MM-DD>.md` with sections: Surveyed areas, Supported candidates, Trade-offs, Rejections (with reason), Deferrals (what evidence is missing), and Commands run. Do not call an unverified search exhaustive. Present the report path and stop; implement only the items the owner approves, then verify each with the relevant script or test run.

Done when: the report file exists and the reply names it with the candidate counts per class.
