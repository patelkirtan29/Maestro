# Maestro hazards and fixes

| Hazard | Where it shows up | Fix |
|---|---|---|
| Module globals hold paths | `scripts/bridge.py` (`BRIDGE_DIR`, `LOCK`, `MESSAGES`) | `cmd_selftest` rebinds them inside one temp dir in a throwaway process that exits, with no restore, so copy it only for subprocess-isolated checks. In-process tests restore with `patch.object(module, NAME, value)` or `addCleanup`; or add an override env var and use `patch.dict`. |
| Real `.maestro/` state touched | bridge, `agent_log.py`, `maestro_clean.py`, session scripts | Point at a temp dir; assert the real directory's mtime or contents are unchanged for risky cases. |
| `fcntl.flock` contention | bridge `LOCK` | Release in `finally`; test contention with two processes and a readiness file, not a sleep. |
| Subprocess left running | bridge watcher, fake agents, `fresh-loop` rounds | `terminate` -> `wait(timeout)` -> `kill` -> `wait` in `addCleanup`; close pipes. |
| Hung child | agent timeout, precheck | Test with a tiny child that sleeps and a short deadline; keep the harness wait much longer than that deadline. |
| Inherited env | billing or auth variables reaching a child | Build the child env explicitly; assert the scrubbed variables are absent in the child. |
| cwd dependence | scripts that use relative paths or `ROOT` | Run the script by absolute path from a different cwd; never `os.chdir` without restoring in cleanup. |
| Hook scripts | `scripts/agent_log.py hook-start/hook-stop/gate` | They run concurrently when agents start together: test concurrent appends to the JSONL log yield whole, parseable lines. |
| Wall-clock assertions | `time.time()` comparisons, "ran for >= N s" | Inject the clock or compare against a value read from the same source; allow only the monotonic guarantee. |
| `tempfile` cleanup order | open handle or running child inside a temp dir | Stop the child and close handles before the directory cleanup runs (register the directory cleanup first so it runs last). |
| Pause or rate-limit state files | bridge pause logic | Seed state in the temp dir; never read or flip the real pause file. |
