# Independent Codex review: DSH G, I, J, K, L, M, N

Date: 2026-10-02. Scope: current working tree; review only. No implementation changed. All additional probes used imported modules with storage redirected to a temporary directory and local Python fake agents; no live bridge messages, pauses or budgets were changed.

## Checks run

- `python3 scripts/bridge.py selftest`: exit 0, **30/30 PASS**. Stopped-watcher warnings refer to the isolated test directory.
- `python3 -m unittest discover -s scripts -p 'test_*.py'`: exit 0, **6 tests, OK**.
- Targeted isolated probes below reproduce gaps not covered by those checks. These are review probes, not committed regression tests.

## Verdict by adoption

| Item | Verdict |
|---|---|
| G | Partial: stderr classification before truncation and ordinary process-group timeout work; structured provider errors still truncate too early (F1). |
| I | Partial: registered running turns stop and their queue holds; interrupt during precheck loses the stop (F2). |
| J | Implemented: five checks and finding format exist (`orchestrator/skills/review-checklist/SKILL.md:14`). Its whole-conversation ceiling example currently exposes F4. |
| K | Partial: paused sends are refused before append, including thread-from (`scripts/bridge.py:284`); oversize/stopped-watcher warnings exist (`:314`). Guard is a limited Claude Bash hook, not an executor-wide owner boundary (F3). |
| L | Partial: prompt/result paths and supplied transcript paths are logged (`scripts/agent_log.py:304`, `:336`). Resume overwrites historical artifacts (F5); truncation is not valid UTF-8 in all cases (F6). “Full prompt” is also inaccurate above the documented 200 KiB cap. |
| M | Implemented: owning-doc rule, status, alternatives and supersession guidance exist (`orchestrator/skills/decision-records/SKILL.md:14`, `:26`, `:34`). No blocker found. |
| N | Checklist exists (`BRIDGE.md:176`); its disabled-agent trial ordering cannot be followed through the bridge (S1). This is documentation, not an implemented new provider. |

## Findings requiring fixes

### F1 — High: JSON error truncation can suppress quota/auth pauses

Location: `scripts/bridge.py:364`, `:378`, `:499`, `:552`.

Failure scenario: a Codex `turn.failed` event contains more than 500 characters before its quota/auth signal, with no redundant signal in stderr. `_parse_codex` truncates each event to 500 characters before `_wake` classifies it. This affects nonzero exits too, despite the “full text” comment. Gemini's placeholder parser has the same ordering issue.

Reproduction: feed `_parse_codex` a JSON event shaped as `{"type":"turn.failed","error":{"message":"<600 x characters> HTTP 429 rate limit"}}`, with an absent output file. `_classify(full_event)` returns `limit`; `_classify(parsed_error)` returns `other`, and parsed error length is 500. The watcher therefore fails the turn without pausing the agent, allowing queued work to continue.

Fix: classify the complete structured error before any rendering/truncation and carry a separate category through parser/wake/process results. Add an end-to-end fake Codex JSONL regression with the signal beyond character 500, both nonzero and zero process exits. The existing `noisy` selftest exercises stderr, not this parser path (`scripts/bridge.py:792`, `:885`).

### F2 — High: interrupt can miss a selected/prechecking turn and lose queue hold

Location: `scripts/bridge.py:446`, `:467`, `:486`, `:539`, `:572`, `:727`.

Failure scenario: after the watcher selects a message, but before the worker's PID is registered, the owner interrupts the conversation. No running record exists during precheck. Interrupt holds the conversation, yet `_wake` continues to launch the worker, `_set_running` writes `interrupted: False`, and a successful `BRIDGE: done` overwrites the interrupted status. There is another unregistered window between `Popen` and `on_start`.

Reproduction: in isolated storage, use a fake agent with a local Python precheck and a worker that writes a marker then returns `BRIDGE: done`. Wrap `_run_group` to call `cmd_interrupt(conv)` exactly when the precheck begins, then execute the original function. Observed: `child ran=True`, final conversation status `done`. This deterministically models an interrupt at the real race boundary; it does not depend on sleeps.

Fix: register a claimed attempt/cancellation generation under the selection lock; track precheck and worker processes; honor cancellation before spawning and when publishing a PID/result. Preserve interrupt status even when completion races the stop. Test precheck, PID-registration and completion boundaries as well as the already-covered registered-worker case.

### F3 — High: owner-only claim exceeds the guard's actual reach

Location: `scripts/bridge.py:70`, `:748`, `:996`; `.claude/settings.local.json:26`.

Failure scenario: the Bash hook scans raw command text for an unquoted verb following `bridge.py`. Equivalent valid invocations, such as `python3 scripts/bridge.py "unpause" codex` or `python3 -m scripts.bridge unpause codex`, produce no approval decision. Codex execution does not pass through this Claude-only hook; imported calls also have no owner check. `cmd_unpause` and `cmd_extend` mutate state without checking authorization themselves.

Reproduction: invoke `cmd_hook_guard` with each command in a hook payload. Normal `python3 scripts/bridge.py unpause codex` emits `permissionDecision: ask`; the quoted and module forms emit nothing. No unpause operation was executed in the live bridge.

Fix: cover supported shell forms with parsed-command tests, and describe the guard accurately as a Claude Bash approval aid. If owner-only enforcement is required across agents, use a trusted owner-controlled authorization boundary inaccessible to workers. Another regex or a caller-supplied environment flag cannot enforce that boundary while agents can write the same state. Existing selftest only checks the regex on three strings (`scripts/bridge.py:935`), not actual hook execution or alternate callers.

### F4 — High: the hard ceiling limits remaining budget, not total conversation wakes

Location: `scripts/bridge.py:300`, `:539`, `:575`, `:713`; `orchestrator/skills/review-checklist/SKILL.md:17`.

Failure scenario: a worker repeatedly returns `BRIDGE: more 12 reason`. Each wake subtracts one, then replenishes the balance to 12. Thus the conversation never reaches the claimed whole-conversation ceiling and never requires owner extension while the leader keeps sending work. This is not a claim that the watcher automatically creates further requests.

Reproduction: fake Python agent returns `BRIDGE: more 12 need room`; process 14 sequential messages in one conversation initially funded with 2 exchanges. Observed: **14 wakes completed, remaining budget 12**. The existing test intentionally permits one extension, but does not count lifetime wakes (`scripts/bridge.py:820`).

Fix: track consumed and granted totals and cap automatic extensions against the intended total; define owner-extension semantics explicitly. Decide whether thread-from starts a new independent allowance or shares a lineage cap, then test that decision. If only a balance ceiling was intended, correct the “whole conversation” claim and acknowledge the resulting unbounded total spend.

### F5 — Medium: resumed agents overwrite the earlier prompt/result trace

Location: `scripts/agent_log.py:243`, `:308`, `:336`.

Failure scenario: two Agent calls resume the same agent ID. Both describe events point to the same `agent-<id>.prompt.md`, and the second atomic replace destroys the first call's prompt. Repeated stops likewise overwrite the result path. The log remains append-only, but its historical references no longer identify historical content.

Reproduction: call `cmd_hook_describe` twice with `agentId: same`, first prompt `first prompt`, second `resumed prompt`. Both events contain the same path; reading the first event's path contains only the second prompt (`first content retained=False`).

Fix: use immutable per-invocation paths, ideally keyed by tool-use/turn ID, and record that ID on the corresponding events. Keep a latest alias separately if desired. Test two calls/stops with the same agent ID. Current trace tests use a distinct ID for every case (`scripts/test_agent_log_trace.py:29`).

### F6 — Medium: byte truncation creates invalid UTF-8 and exceeds the advertised cap

Location: `scripts/agent_log.py:232`, `:238`; `scripts/test_agent_log_trace.py:40`.

Failure scenario: a long prompt/result contains multibyte text across the 200 KiB boundary. Raw byte slicing can split a character; the appended truncation notice also takes the file above MAX_SAVED_BYTES. Consumers using normal UTF-8 `read_text()` then fail.

Reproduction: `_save_text('utf8.md', '€' * 100000)` produces **204837 bytes** against a **204800-byte** cap; decoding raises `UnicodeDecodeError`. The existing test permits an extra KiB and only tests ASCII.

Fix: reserve room for the notice and truncate to a valid UTF-8 boundary. Test multibyte boundary, exact limit and final emitted size. Prefer retaining the complete immutable artifact if the product requirement really is “full prompt,” with only the displayed preview bounded.

## Suggestions / documentation corrections

- **S1 — Low**, `BRIDGE.md:195`: checklist says add an agent disabled, run a trial exchange, then enable. Both `send` and dispatch refuse disabled agents (`scripts/bridge.py:282`, `:519`). Specify an isolated registry with the trial entry enabled, validate there, then enable the live entry. No general-purpose bypass flag is needed.
- **S2 — Low**, `ARCHITECTURE.md:165`, `BRIDGE.md:164`, `DEEPSEEK-HARNESS-ADOPTIONS.md` §4: remove references to deleted live-login tests and the old `tests/` command; the supported discovery command in this review is under `scripts/`.
- PostToolUse-only capture means a foreground call interrupted before a successful tool response may never save a prompt (`scripts/agent_log.py:325`). Avoid promising “each call” without a pre-dispatch capture mechanism. This was identified by inspection, not a live Claude hook test.

## Review-checklist outcomes

1. **Executor enforcement: findings F2/F3.** Paused-agent refusal is implemented in send and dispatch; thread-from follows that same send check. Gate atomicity and fail-open behavior are tracked separately in reconciliation T-01/T-03.
2. **Final bounds: findings F4/F6.** Packet warning intentionally measures the body only and is advisory; it is not a hard limit on the complete emitted bridge prompt.
3. **Real entry paths: partial.** Both requested public test commands passed. Embedded selftests primarily call functions and launch fake subprocesses; trace tests call hook functions directly. Real Claude hook merging/permission prompts and provider-specific JSONL failure paths are not established by these checks.
4. **Test strength: findings demonstrated above.** Existing assertions verify useful normal-path behavior but miss parser truncation, interrupt-before-registration, repeated extension, repeated IDs and multibyte boundaries. Passing suites do not resolve these findings.
5. **Shared API surface: pass for the reviewed additions.** Interrupt/release are owner-facing operations; hook-guard and hook trace commands are required external hook entry points. `_set_running` and `_clear_running` remain private. No additional public consumer-specific flag is proposed.

Recommended order: F1/F2, F3/F4, F5/F6 and doc corrections; then the live-session work listed in `architecture/RECONCILIATION.md`. No new provider, SQLite runner, or candidate integration machinery is needed for these fixes.
