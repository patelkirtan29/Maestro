---
name: prose-hygiene
description: Use when auditing or fixing committed prose that reads like a leaked reasoning transcript - dead session citations such as "(decision 7)" or "plan §2", change narration ("used to", "no longer"), PR or session vantage ("this PR", "as discussed"), reviewer-addressed justifications, control-flow narration, or hedged planning residue - in code comments, docstrings, READMEs, CLAUDE.md/AGENTS.md, skills, plans, or research docs.
---

Adapted from DeepSeek Harness `dsh-trim-cot-leakage` (MIT).

Leakage is prose whose vantage is the authoring session instead of the repository: it cites artifacts only that session could see, narrates the change instead of the state, or argues with a reviewer who has left. For skill and CLAUDE.md structure use `mattpocock-skills:writing-for-agents`; this skill covers leakage only. It is guidance, not a script.

## The one test

For each suspect passage ask: could a reader at HEAD, with no session transcript, PR thread, or uncommitted draft, resolve every reference and verify every claim? If no, restate the surviving facts from the repository's vantage, then delete the rest. If yes, it is not leakage, even when it sounds historical. On current-state surfaces (READMEs, CLAUDE.md, skills, docstrings) a resolvable change story is still class 3.

## Taxonomy

Examples for each class: [references/examples.md](references/examples.md).

1. **Dead session citations** - `(decision 7)`, `(audit C2)`, `plan §4`, phase labels (`T4`, `W3`), "as discussed", "the earlier plan". If a committed file owns the decision, cite it by path; otherwise delete the citation and restate its facts standalone.
2. **PR and session vantage** - "this PR adds", "a later commit", "in this conversation". State the shipped mechanism; move deferred work to a `TODO` or issue reference.
3. **Change narration and version stamps** - "used to", "no longer", "the old X", "v1", "now" contrasting a past state. State present behavior; a fixed bug becomes a present-tense counterfactual ("without X, Y happens").
4. **Review choreography** - "rejected in review", "the reviewer confirmed", draft ordinals, who-said-when. Keep the decision and its rationale as plain fact.
5. **Reviewer-addressed justification** - "this is safe because it simply...", "correct because...". State the invariant that makes the code safe, or delete the comment when the code shows it.
6. **Restatement and derivation transcripts** - "first we X, then we Y", test walkthroughs, proofs of obvious branches. Keep only a non-obvious contract or invariant.
7. **Hedges and planning residue** - "probably fine for now", "should be enough", deferrals with no marker. Promote to `TODO`/`FIXME` or restate as the actual bound.
8. **Voice slips** - first-person working-session voice ("I think", "wait,", "let me") in prose written for readers.

## What is not leakage

- Issue and PR references (`#123`, `TODO(name):`) that resolve at HEAD.
- Suppression justifications (`# noqa: E501 -- reason`, `# type: ignore[...]` reasons): fix a false reason, never delete one.
- Counterfactual-present regression pins: "without X, Y happens".
- Measured bounds: "(measured: 512 items ~0.15s)"; "measured" is load-bearing.
- Runtime old/new states: "the old process drains before the new one starts" is lifecycle, not history.
- "session" as the Maestro domain noun (`.maestro/sessions/`, session IDs), and "today" as runtime date logic.
- External references that resolve outside the repo (RFC sections, vendor docs) and committed docs that own their `§` numbering.
- Project voice ("we") and Alternatives-considered sections.
- Working notes under `.maestro/research/`: history is allowed inside their own change-story or log sections; the one test applies to the rest of the note.

## Steps

1. **Scope.** Name the explicit paths (for example `scripts/ orchestrator/ CLAUDE.md AGENTS.md .claude/commands/`). Exclude `.maestro/sessions/`, logs, archives, fixtures, and this skill's own folder, which quotes leaked wording as calibration. Done when the scope list is written down.
2. **Audit read-only.** Run the [probe battery](references/probes.md) over the scope, calibrating each probe on a known positive and a near-miss negative. Judge every hit semantically, then read the densest prose in scope unaided, because probes miss cases. Done when each hit is labelled leak, keep (name the keep-list entry), or unsure, and no file has been edited.
3. **Enumerate propositions.** For each leak, list its facts: actor, action, condition, ordering, modality (must/may/never), exception, consequence. Check the [overcorrection traps](references/examples.md#overcorrection-traps). Done when every fact has a place in the replacement.
4. **Fix.** Restate each surviving fact at HEAD, then delete the transcript around it; delete a passage outright only when it carries no fact. Delete clauses, not whole sentences, when facts share a line. Done when each edited passage passes the one test.
5. **Verify.** Re-run the battery over the same scope and expect only keep-list hits; confirm every remaining citation resolves with `ls`/`rg`; run the repo checks the touched files already have (`python3 scripts/validate_spec.py` for plan specs, tests for code). Done when the diff changes prose only and the report lists leaks fixed, keeps left, and unsure items.
