# What Maestro adopts from DeepSeek Harness — synthesis (2026-10-02)

Inputs: [01-skills](01-skills.md) · [02-patterns](02-patterns.md) · [03-web](03-web.md) · [04-codex](04-codex.md). Brief: [BRIEF](BRIEF.md).
Sources: dsh repo @639ed01 (official), OpenAI Codex docs, HN threads (747 / 358 pts), The Decoder. No established-channel video found.

## Tier 1 — consensus, small, do first  (DONE 2026-10-02)
A was already in place: `orchestrator/skills/` is the single source, symlinked into `.claude/skills/` and `.agents/skills/` (04-codex misread them as copies). B and C shipped; `fresh-loop` linked into both dirs.

| # | Adoption | Where | Backed by | Effort |
|---|---|---|---|---|
| A | `.agents/skills` canonical; `.claude/skills/<name>` → relative symlink (dsh layout; Codex discovers `.agents/skills`) | skills dirs | 03, 04 | S |
| B | `handoff-packet` edit: bounded results (head/tail + path to full output), locality, permission posture (read-only / workspace-write / full), worker returns BLOCKED instead of waiting for approval | handoff-packet, route-task | 01, 02, 03, 04 | S |
| C | New `fresh-loop` skill: fresh agent per round, bounded handoff, leader re-runs acceptance check, cap ~5 rounds, "blocked" = same blocker 3×, never auto-resume | new skill | 02 | S |

## Tier 2 — new skills trimmed from dsh (MIT, credit line)  (DONE 2026-10-02: D, E, F in orchestrator/skills/, linked into both dirs)
| D | `test-reliability` (flaky/concurrent test design + diagnosis) | dsh-ci-test-reliability | 01 | S |
| E | `find-simplifications` (evidence per candidate; reject moved-not-removed complexity) | dsh-find-simplifications | 01 | S-M |
| F | `prose-hygiene` (one test + 8-class taxonomy for leaked reasoning in committed text) | dsh-trim-cot-leakage | 01 | S-M |

## Tier 3 — small code in `scripts/bridge.py`
| G | Failure classifier (limit / access / service / transport / timeout) before truncation; kill process group on timeout; keyless lifecycle tests | 02, 04 | S (~50 lines) |
| H (DONE 2026-10-02: per-conversation threads; `send --thread-from <conv>` continues one) | Owner decision: Codex thread shared per agent (today) vs per (agent, conversation) | 04 | S |
| I | `bridge.py interrupt <conv>` keeping queued messages | 02 | S-M |

## Folded in, no new skill
Review-checklist nuggets (bypass paths, real entry path, test strength) → code-review prompt. Decision-record habits (mandatory "Alternatives considered", supersede-not-rewrite) → mattpocock domain-modeling ADRs. Audit skills for steps that belong in hooks/scripts (top HN critique).

## Skipped
Codex app-server JSON-RPC (no gain over `exec` + resume), workflow engine, Agent Notes system, plan mode / hooks / scheduling (native in Claude Code), dsh-specific skills (docs translation, stacked PRs, upgrade guides, UI, perf, Cordis).
