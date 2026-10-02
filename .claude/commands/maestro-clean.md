Tidy Maestro's own files so they don't pile up (old sessions, logs, bridge messages, caches).

Arguments: $ARGUMENTS  (optional: `workspace` to also delete workspace/ outputs; `restore <session-id>`; `archives`)

---

## Default — tidy .maestro/

1. Dry run: `python3 scripts/maestro_clean.py` and show the output.
2. Ask the user: "Archive and remove these? (yes/no)". Everything goes into `.maestro/archive/` first — nothing is lost.
3. If yes: `python3 scripts/maestro_clean.py --apply` and show the summary.

Useful flags: `--days N` (sessions/plans age, default 30), `--log-days N` (agent log + bridge messages, default 14), `--include-active` (also archive long-stale "active" sessions).

It also runs automatically at most once a week on SessionStart (`--auto`, same defaults), so manual runs are only needed for a deeper clean.

## `restore <session-id>`

Run `python3 scripts/maestro_clean.py restore <session-id>` — puts the session folder and its index entry back (then `/maestro-resume` works again).

## `archives`

Run `python3 scripts/maestro_clean.py archives` to list archive files and sizes.

## `workspace` — delete worker outputs

Only if the user passed `workspace`:
1. List what's in `workspace/` and confirm: "This will permanently delete the `workspace/` directory (worker deliverables). Proceed? (yes/no)"
2. If confirmed, `rm -rf workspace/`.
