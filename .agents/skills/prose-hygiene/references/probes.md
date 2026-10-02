# Probe battery

Probes find candidates; they over-match by design and miss by nature. Every hit needs a semantic judgment.

## Invocation

- Name the scope explicitly. `S="scripts orchestrator CLAUDE.md AGENTS.md .claude/commands"` is a typical scope.
- Exclude this skill's folder with `-g '!**/prose-hygiene/**'`. `.maestro/research/` is a working-note area; add it to the scope only on request and judge change-story sections as sanctioned.
- Natural-language probes take `-i`; the code-label probe stays case-sensitive so `\bT\d\b` is not noise.
- If `rg` is missing, use `grep -rnE` (with `-i` where noted) over the same scope, replacing `\d` with `[0-9]`.
- Calibrate each probe before trusting it: it must hit a known positive and reject a near-miss ("this project" must not match `this PR`).

## Probes

```sh
rg -n  '\(decision [0-9]|\(audit [A-Z][0-9]|design §|plan §|\bW[0-9]\b|\bT[0-9]\b|\(ruling\)' $S -g '!**/prose-hygiene/**'
rg -n -i '\bthis (PR|branch|commit)\b|\blater PRs?\b|\bprevious commits?\b|\bin this (stack|conversation|chat)\b|\bas discussed\b' $S -g '!**/prose-hygiene/**'
rg -n -i '\bused to\b|\bno longer\b|\bpreviously\b|\bthe old\b|\bwas (renamed|moved)\b|\bnow (uses|returns|does)\b' $S -g '!**/prose-hygiene/**'
rg -n -i '\bv[0-9]\b|\bfor now\b|\bthis cut\b' $S -g '!**/prose-hygiene/**'
rg -n -i 'rejected in review|review round|\bthe reviewer\b|\bthe (user|owner) (said|asked)\b' $S -g '!**/prose-hygiene/**'
rg -n -i 'probably |should be enough|should suffice|\bit simply\b|is safe (—|--)|\bI think\b|\bwait,' $S -g '!**/prose-hygiene/**'
rg -n -i '^\s*(#|//)\s*(first|then|next|finally),? we\b' $S -g '!**/prose-hygiene/**'
rg -n  '§[0-9]' $S -g '!**/prose-hygiene/**'
```

## Known false-positive families (seen on this repo)

- Temporal "used to" needs a subject state before it ("colors used to come from..."); "the key used to sign" is instrumental.
- `no longer exists` in a conditional rule (`maestro_clean.py`: entries whose folder "no longer exists" are dropped) describes runtime state, not history.
- `today` in `agent_panel.py` is runtime date logic; "previously-blocked tasks" in `maestro-run.md` names a runtime task state.
- `reviewer` in `route-task` ("Reviewer != author") is a role in a routing rule.
- `v1` inside paths or wire formats is an identifier.
- `$S` expands unquoted in zsh only with `setopt shwordsplit`; in zsh pass the paths literally.

## Verified on this repo (rg, scope above)

Probe 1 and the `§`, hedge, and control-flow probes return 0 hits; the PR-vantage probe returns 0; the change-narration, version-stamp, and reviewer probes return a handful of hits, all in the false-positive families above. Positive and near-miss controls behaved as expected.
