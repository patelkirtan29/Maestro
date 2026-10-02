# 05 - Hooks-not-prose audit (item K)

Principle: deterministic guarantees go in hooks/scripts, judgment stays in skills. Only cheap (<=30 lines) and actually skippable/error-prone items get a hook.

Existing enforcement: agent_log.py `gate` (spawn cap, PreToolUse Agent), hook-start/stop/describe (logging), bridge.py `inbox --hook` (UserPromptSubmit), `watch --daemon` + maestro_clean `--auto` (SessionStart), arch_check.py (Stop). cmd_send already rejects unknown/disabled agents (scripts/bridge.py:200-203).

| Instruction (file:line) | Deterministic? | Already enforced by | Recommendation | Sketch | Effort |
|---|---|---|---|---|---|
| Never run `extend`/`unpause` (route-task:26-28, CLAUDE.md:24, bridge.md:31) | Yes (command string) | Nothing | hook | PreToolUse, Bash: if command matches `bridge.py (extend\|unpause)` return permissionDecision "ask" (owner can still approve) | ~12 lines |
| Check bridge status; watcher running; agent not paused/disabled (route-task:17-24, bridge.md:11-12) | Yes | Disabled only (bridge.py:202); paused and watcher state are not checked | script helper | In cmd_send: sys.exit if `to` in st["paused"] (message names the reason) and warn if the watcher pidfile is dead | ~8 lines |
| Packet <= 8000 bytes (handoff-packet:19) | Yes | Nothing | script helper | In cmd_send: reject body > 8000 bytes unless `--force`; message says to cut the repo-map slice first | ~5 lines |
| Record `git status --porcelain -uall` before send, compare after (escalate:15) | Yes | Nothing; the leader must remember to snapshot | script helper | `send` stores the porcelain snapshot in conv state; `bridge.py scope-diff <conv>` prints files that are new vs the snapshot | ~25 lines |
| Re-run the acceptance check before escalating (escalate:13; fresh-loop:45) | Check is task-specific | Nothing | keep prose | The command differs per task; a hook cannot know it. | - |
| Validate the spec until it passes (maestro-planner:87-89, CLAUDE.md:39) | Yes | Agent prose only | hook | PostToolUse, Write: if path matches `.maestro/plans/*.json`, run validate_spec.py and surface failures as additionalContext | ~10 lines |
| Cap at 5 workers (CLAUDE.md, maestro-run:95, maestro-spawn:22) | Yes | agent_log.py gate (:303) | already enforced | - | 0 |
| Log agent start/stop (maestro-instances) | Yes | SubagentStart/Stop hooks | already enforced | - | 0 |
| ARCHITECTURE.md current (CLAUDE.md) | Yes | arch_check.py Stop hook | already enforced | - | 0 |
| Unread bridge messages surface each prompt (CLAUDE.md:24) | Yes | UserPromptSubmit hook | already enforced | - | 0 |
| Max 2 escalations; one tier per failure (escalate:29,45) | Needs persisted state | Nothing (the bridge does not track tiers, escalate:49) | keep prose | A counter would be new infrastructure; the one-line log in the reply suffices. | - |
| Round cap and same-blocker stop (fresh-loop:19-20, 51-53) | Partly | Nothing | keep prose | Rare skill, owner-set values, and "same blocker" is a judgment call. | - |
| Bounded results: >40 lines go to `.maestro/results` (handoff-packet:84-86) | Yes, but the receiver's output | Nothing | keep prose | The hook would have to run in Codex's process, not ours. | - |
| No secrets in packets (handoff-packet:93) | Heuristic | Nothing | keep prose | Regex scanning gives false positives; a rare risk. | - |
| Route-choice table, effort selection, `route:` log line (route-task:34-45, 76) | No | - | keep prose | Judgment. | - |

## Top 3 to implement

1. Bash PreToolUse guard on `bridge.py extend|unpause` (about 12 lines). It is the only rule that spends the owner's quota and is repeated in three files. Deny or ask is a stronger guarantee than prose.
2. Pre-send checks inside `cmd_send` (paused agent, dead watcher, packet > 8000 bytes; about 13 lines, no new hook or file). Closes the gap between the status step the skill asks for and what the code enforces.
3. PostToolUse Write hook that runs validate_spec.py on `.maestro/plans/*.json` (about 10 lines).

The git-status scope-diff helper is useful but at ~25 lines is the borderline item. Defer it unless scope violations actually occur.

## Keep as prose

Acceptance-check re-runs, escalation and round counters, bounded results, secrets, and all routing and effort judgment. They either depend on per-task content or are rare, and the machinery would outweigh the risk.
