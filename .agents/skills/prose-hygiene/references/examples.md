# Leakage examples

Each pair: leaked wording, then the repaired wording.

## Taxonomy

- Class 1: "Retries three times (decision 7)." -> "Retries three times; the third failure marks the task blocked." If `docs/retry.md` owns the decision, cite that path instead.
- Class 2: "This PR adds the gate; a later PR wires the cap." -> "The gate denies spawns past `max_parallel_workers`. TODO: wire the cap into `/maestro-run`."
- Class 3: "The cleaner used to delete logs immediately." -> "Logs are archived, never deleted; deleting would break `restore`."
- Class 4: "Rejected in review: a global lock." -> "No global lock: workers write disjoint paths, so none is needed."
- Class 5: "This cast is safe - it simply reads the field." -> "`started` is always an ISO string once `hook-start` has run."
- Class 6: "First we load the index, then we filter, then we save." -> delete; keep only "Index writes are atomic (temp file + rename)."
- Class 7: "Probably fine for now." -> "TODO(name): cap is 5; revisit if workers exceed it."
- Class 8: "Hmm, wait, this needs the lock." -> "Hold the lock while writing."

## Keeps

- "`# noqa: BLE001 -- best-effort cleanup, failures are logged`" stays; fix the reason if false.
- "The ceiling is measured: the largest archive is 3.1 MiB." stays whole.
- "The old process drains before the new one accepts." is lifecycle.

## Overcorrection traps

Enumerate propositions before trimming.

- **Obligation flipped to endorsement.** "These direct calls are exceptions pending migration." Wrong: "...are sanctioned exceptions." Right: keep "pending migration".
- **Hypothetical promoted to shipped.** "A future remote worker would subclass the runner." Wrong: "A remote worker subclasses the runner." Right: "A hypothetical remote worker - none exists - would subclass the runner."
- **True fact deleted with the transcript.** "The log narrates the check order; it is also what `agent_log.py gate` reads." Wrong: delete all. Right: "`agent_log.py gate` reads the log."
- **Measurement source dropped.** "The cap is measured: peak was 3.1 MiB." Wrong: "The cap is 4 MiB; peak is 3.1 MiB." Right: keep "measured".
