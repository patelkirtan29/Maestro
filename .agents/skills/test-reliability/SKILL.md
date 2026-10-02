---
name: test-reliability
description: Use when adding or changing a test that touches concurrency, subprocesses, ports or sockets, temp paths, env vars, cwd, clocks, module globals or async teardown; when reviewing test isolation; or when diagnosing a test that fails intermittently or only under load.
---

# Test reliability

Adapted from DeepSeek Harness `dsh-ci-test-reliability` (MIT).

Covers only the nondeterminism part of testing. For red-green workflow use `superpowers:test-driven-development` or `mattpocock-skills:tdd`; for the general root-cause loop use `superpowers:systematic-debugging` or `mattpocock-skills:diagnosing-bugs`. For an existing intermittent failure, follow [references/flake-diagnosis.md](references/flake-diagnosis.md).

## Run commands

- Full suite: `python3 -m unittest discover -s scripts -p 'test_*.py'` plus `python3 scripts/bridge.py selftest` (stdlib; pytest is not installed here).
- One module or case: `cd scripts && python3 -m unittest test_agent_log_trace` or `test_agent_log_trace.<Class>.<name>`.
- Bridge offline check: `python3 scripts/bridge.py selftest` (prints `PASS ...` lines).

Report the exact command and its observed result; reruns that happened to pass and unrun checks are not passing evidence.

## 1. Map what can overlap

List, for the test at hand, which of these can run at the same time: cases in one process, several test processes (two terminals, a hook plus a manual run), the watcher or hooks running live while the test runs, other agents in parallel worktrees.

Separate processes still share ports, predictable paths, `.maestro/` files, and inherited child processes. Done when each acquired resource has an owner, an atomic allocation, a readiness signal, a registered cleanup, and a completion signal.

## 2. Allocate atomically

- Private directory per test: `tempfile.TemporaryDirectory()` or `mkdtemp`, with cleanup registered in `setUp`/`addCleanup`.
- Loopback listeners: bind port `0`, then read the assigned port from `getsockname()` once the socket is listening.
- Exclusive creation where a path must be new: `open(path, "x")` or `os.open(..., O_CREAT | O_EXCL)`.
- Shared files (`messages.jsonl`, agent log, lock files) get a per-test location; point the code at it through its documented override (for example `MAESTRO_BRIDGE_DIR`) or an injected path.
- Literal paths used only as parser input or expected values are not acquired resources.

Done when two copies of the test can run side by side without sharing any path, port, or file.

## 3. Contain process-global state

Treat `os.environ`, `os.getcwd()`, `sys.path`, module-level constants, `time.time`/`time.sleep` patches, `sys.stdout`, locale, and `unittest.mock.patch` targets as exclusive mutable resources. `scripts/bridge.py selftest` rebinds module globals (`BRIDGE_DIR`, `MESSAGES`, `LOCK`, ...) inside one temporary directory and then exits, so it needs no restore; an in-process test that rebinds globals restores them with `patch.object` or `addCleanup`.

Prefer an injected dependency or constructor argument. When mutation is required:

- capture whether the original was absent or present, and restore exactly that;
- register restoration at the moment of mutation: `patch.dict(os.environ, {...})`, `patch.object(...)` as a context manager or with `addCleanup`;
- scope the mutation to the smallest block;
- scrub inherited variables for subprocess tests (the bridge's `BILLING_ENV` scrub is the pattern).

Done when the test passes alone, in reverse order (`python3 -m unittest -v` on a module shuffled by hand), and after the rest of the suite.

## 4. Synchronize on state

A fixed `time.sleep` proves nothing about setup or cleanup.

- Wait for a readiness event: a line on stdout, a file appearing, `threading.Event`, `Queue.get(timeout=...)`, or a poll loop on an observable condition with a deadline.
- Use a timeout only to bound the wait; assertion correctness comes from the awaited state.
- Place a race at a deterministic point with `threading.Barrier` or `Event` so the overlap is proven.
- Keep the outer wait far larger than any deadline under test (a 0.05 s subprocess timeout inside a 0.1 s harness wait lets load pick the winner).
- When time is the subject, inject a clock or patch it and restore it.
- Assert scheduling order only when that order is the product behavior.

## 5. Dispose to quiescence

Register cleanup right after acquisition so assertion failures also release the resource. Cleanup stops new work, then waits for the completion signal:

- subprocess: `terminate()` then `wait(timeout)`, escalating to `kill()` and `wait()`; close its pipes; for process groups signal the group;
- thread: `join(timeout)` and assert it exited;
- server or socket: `close()` and confirm the listener is gone;
- file lock (`fcntl.flock`): released in `finally` before the temp directory is removed.

`terminate()` or `close()` without the wait is incomplete teardown. Done when no child, thread, or open handle from the test survives its `tearDown` (`ps` or `threading.enumerate()` shows none).

## 6. Prove the regression

- Watch the test fail without the fix, or add the rejected case temporarily to a new guard and see the intended failure.
- For a race, show overlap with a barrier; looping the test is a supplement, not a race test.
- For ports, shared paths, or locks, run two independent test processes at once when cross-process isolation is the claim.
- For a subprocess with its own deadline, assert that no timeout or signal ended it before asserting its exit status.
- Check external effects (files written, log lines, exit codes) instead of the component's own report.

## 7. Treat these as symptoms, not fixes

Longer timeouts without a named awaited state, blind retries, running everything serially, swallowing exceptions, weakening assertions, normalizing unstable output, and sleeping before assert or cleanup all hide the cause. Retry at the genuine external boundary (a live API with a documented transient policy) is the one exception. Restoring a budget the lane already had, or sizing a bounded retry to measured contention, names the awaited work and is legitimate.

Catalog of Maestro-flavored hazards and their fixes: [references/hazards.md](references/hazards.md).

## Report

State the failure class (see the reference list), the owner fixed, the exact command run, and the observed result, including how many tests ran.
