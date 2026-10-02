# Diagnosing an intermittent test failure

Use for an existing probabilistic failure. A diagnosis-only request stays read-only: report cause and evidence, change nothing unless a fix is also requested.

## 1. Freeze the evidence

Record the commit, exact test or command, platform and Python version, timestamps, concurrent activity (watcher, hooks, other agents), and the first stable failure signature. Keep infrastructure messages apart from test output.

Compare several failing and passing runs, ideally on the same commit. One passing rerun does not clear anything; one timeout does not prove a product race.

## 2. Classify from the evidence

- **Host-resource collision**: two processes acquire the same port, path, lock, or `.maestro/` file.
- **Incomplete lifecycle**: teardown returned before children, threads, or sockets finished; late output or mutation appears in another test.
- **Process-global contamination**: result depends on test order or a leaked env var, cwd, module global, patch, or clock.
- **Load-sensitive synchronization**: a sleep, poll interval, or assumed ordering stands in for observable readiness.
- **Platform or entry-path mismatch**: failure follows the OS, shell, filesystem rule, or how the script is launched (`python3 scripts/x.py` vs imported, hook environment vs terminal).
- **Product concurrency defect**: resources are controlled, a barrier reproduces it deterministically, and shipped code is wrong.
- **External transience**: a live API or network boundary with a known retry policy.
- **Runner or host fault**: disk full, killed process, sandbox limit; require direct evidence.

Report each independent fact (timeout, signal, exit code, assertion) separately instead of collapsing them into one inferred outcome.

## 3. Reproduce on the smallest topology

Climb only as far as needed to reproduce the signature:

1. one test, one process;
2. the module, then the whole suite in one process;
3. several independent test processes at once;
4. the test while the real watcher or hooks run.

Match environment, launch mode, and platform. If the signature belongs to a platform you cannot run, record that limit rather than substituting a pass elsewhere. For a suspected race, replace timing luck with a barrier at the contested step; for a suspected collision, show two acquisitions of one identifier, or show unique allocation removes it.

## 4. Fix at the owner

Fix whatever allocates, announces readiness, mutates global state, or owns teardown, not a retry wrapper or broader timeout. Keep stable fixture data separate from live allocation (a recorded URL can stay while the fixture binds an OS-assigned port).

## 5. Close

Finished when: the signature has a supported class; the smallest topology reproduces it or the reproduction limit is stated; any fix fails before and passes after under the same topology; required concurrent-process, restoration, or teardown proof passes. Stop once the evidence settles the question; a test passing eventually is not stability.
