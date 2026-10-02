# Independent review — 2026-10-02

Scope: Claude's named live changes, current working tree against tracked HEAD (`db12a3e`) where available; new scripts reviewed as full files. Review only. No implementation changes. Historical completeness audit is appended to `architecture/RECONCILIATION.md`.

## Findings

### F1 — P1: cleanup overwrites concurrent session updates

`scripts/maestro_clean.py:91-97`, `:257`, `:286-294`, `:359-362`.
The new shared lock covers only writing a snapshot read before acquiring it. A session initialized or updated after planning disappears from the index. A completed session resumed between planning and deletion can be archived/deleted while active. Restore has the same read-before-lock problem.

Evidence: isolated temporary-directory probe planned removal of a dangling entry, initialized a new session through `session_state.initialize`, then applied `_save_index(plan.raw, plan.keep)`: index changed from `{new, dangling}` to empty. Fix: hold the session-state lock across fresh read, eligibility revalidation, archive/removal and index publication; likewise serialize restore. Never publish the old dry-run snapshot.

### F2 — P1: cleanup can erase bridge claims, messages and agent starts

`scripts/maestro_clean.py:272-275`, `:299-317`; `.claude/settings.local.json:81-91`.
Compaction replaces agent log, bridge mailbox and bridge state using unlocked planning snapshots. A watcher selection, pause, completion or send between planning and publication is lost; losing an in-flight claim or delivered ID can permit replay. Losing an agent start defeats the concurrency count. SessionStart launches the watcher and weekly cleanup together, so this is a supported execution path.

Fix: use the bridge's existing `.lock` for its complete fresh-read/compact/write transaction, and a common stable lock for every agent-log append and compaction (including bridge logging). Serialize concurrent cleanup runs as well. Atomic replace alone does not protect concurrent appenders.

### F3 — P2: the shipped gate launcher still fails open

`.claude/settings.local.json:25`; `scripts/agent_log.py:459-470`.
Python catches errors after `_gate_decision` starts, but the shell command suppresses interpreter, import and missing-script failures with `2>/dev/null || true`. Reproduction using the exact configured command and a nonexistent `CLAUDE_PROJECT_DIR` returned exit 0 with empty stdout/stderr: no denial reaches the harness.

Fix: on launcher failure emit a valid explicit PreToolUse denial, or use the harness's supported blocking failure path. Cover the configured shell entrypoint with a failing-launch test; merely removing `|| true` does not establish that arbitrary nonzero hook exits block execution.

### F4 — P2: corrupt reservation storage is treated as spare capacity

`scripts/agent_log.py:405-410`, `:428`.
Malformed JSON or a non-object returns `{}`. With cap=1, reserve one slot, replace reservation contents with `{broken`, then request a second slot: both `_gate_decision` calls return `None` (allowed), before either start event exists.

Fix: initialize empty state only for a missing file; reject malformed existing state and let `cmd_gate` emit the denial reason. Validate reservation record shape as well.

### F5 — P2: panel associates running Codex work with the previous conversation

`scripts/agent_panel.py:228-254`, `:280`; `scripts/bridge.py:684`, `:707-708`.
Activity and staleness use global `state.threads.codex`, which is the last completed thread. A fresh conversation does not publish its thread until completion. The panel therefore shows the previous task's activity; if that rollout is over ten minutes old, the new running turn is immediately hidden as stale because rollout mtime is used instead of its newer start time.

Fix: associate activity with the current invocation/conversation, publish the observed thread ID during execution, and use at least the current start timestamp. Until an actual rollout is known, show the current task without borrowing another conversation's activity.

### F6 — P2: a stopped watcher is shown as healthy

`scripts/agent_log.py:553`; `scripts/agent_panel.py:338`.
Both check `"running" in _bridge_status()`, which is also true for `"bridge watcher: not running"`. An absent temporary PID file reproduced a panel reading `Bridge watcher: running`.

Fix: expose process-health as a boolean separately from display text and use it in both views.

### F7 — P2: routing instructions disagree on unavailable agents

`CLAUDE.md:28` instructs Claude to do the work itself when Codex is paused/out of budget/down. `.agents/skills/route-task/SKILL.md:23-30`, `orchestrator/BRIEF.md:45`, and `ARCHITECTURE.md:24` require reporting unavailability without substituting. A paused delegation therefore has two contradictory prescribed next steps.

Fix: record one owner-approved policy and align the leader instructions and skill. Current accepted design says stop and report; do not silently switch execution paths.

### F8 — P3: current reference docs contain stale verification claims

`BRIDGE.md:5`, `:196`, `:210-216` still report 56 checks, pending G–N review and two login-dependent tests in deleted `tests/`; `ARCHITECTURE.md:99` says 30 checks and `:147` describes the old non-invocation trace filename. `architecture/STATUS.md:10` still points to the removed prototype. `CLAUDE.md:62` says per-project workers rather than the current project/role groups.

Fix: update the live references to 67 offline bridge checks, 31 script tests, the completed review/fix status, actual trace naming and current dispatch contract. Preserve historical review bodies; supersede them by dated notes. The freshness checker passing is an mtime check, not semantic evidence that these claims agree.

## Checks and non-findings

- `python3 -m unittest discover -s scripts -p 'test_*.py'`: **31 passed**, exit 0.
- `python3 scripts/bridge.py selftest`: **67 PASS**, exit 0; temporary fake agents, no model invocation.
- `python3 scripts/arch_check.py --list`: **ARCHITECTURE.md is current**, exit 0.
- Trace tests redirect ROOT/log/config/results/reservations/lock/transcript discovery to temp storage; session-state subprocess tests supply a temporary sessions root; bridge selftest redirects its state/log paths. No test writes to real `.maestro/` identified.
- `test_parallel_calls_cannot_exceed_cap` is sequential, despite its name. It validates reservation accounting, not actual interprocess contention. Add real entrypoint/concurrency regressions with the relevant fixes.
- Tier choice, model/effort argv on start and resume, single automatic escalation marker, later-turn downgrade, and charging reruns against the lifetime budget were inspected; no additional reproducible tier defect found. Budget exhaustion may hold a rerun, as designed.
- Both default and live Codex registry start/resume argv disable Google servers. Claude's `permissions.ask` entries are present. A live owner-prompt inheritance check was not performed; do not call configuration inspection end-to-end proof.
- Session-ID containment/exclusive creation, strict spec shapes, unique prompt/result filenames and whole-output UTF-8 byte cap inspected; no additional defect found.
- `.claude/skills` resolves as one directory symlink to `../.agents/skills`; reviewed moved skills for stale path references. No broken live skill link found.
- Checklist: enforcement **findings F1–F4**; output bounds **pass**; real entry paths **F3/test coverage gap**; test strength **coverage limitation above**; single-consumer public API **no finding**.

## Recommended order

1. F1/F2: serialize cleanup with live writers; add deterministic interleaving tests.
2. F3/F4: enforce denial at the launched-hook boundary and on corrupt reservations.
3. Resolve the live dependency-dispatch gap in the final audit (phased dispatch or explicit dependency support), then F5/F6 monitor correctness.
4. F7/F8: align policy/docs; close audit compatibility-evidence, unknown-usage and durable-diagnostic gaps without reviving the retired runner.
