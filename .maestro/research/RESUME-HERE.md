# Resume state — paused 2026-09-29 19:41, waiting on Codex quota (resets 19:46)

## Why we stopped
Codex hit its **ChatGPT usage limit** (separate from the Claude quota). Bridge shows
`agent codex: PAUSED`. Resume with:

    python3 scripts/bridge.py unpause codex

## What is DONE and verified in the vault
- `PLAN/` — 16 notes: START-HERE, PLAN-INDEX, PHASES, CAPACITY-AND-RAMP, THE-FLOOR, WEEK-01,
  LOG, FLAGSHIP, DIAGNOSTIC, REVIEW-PROMPT, RUBRICS, HUMAN-ASKS, WIP-CAP, TRACK-ML-SYSTEMS,
  TRACK-CODING-AND-DESIGN, WHAT-WE-BUILT.
- `LEARN/` — 7 notes: SERVING-INTERNALS, QUEUEING-AND-LATENCY, MEASUREMENT, DESIGN-METHOD,
  SYSTEMS-DEPTH, SOURCES, PARALLEL-ALGORITHMS (last one landing as we paused).
- `TaskNotes/Tasks/` — 21 live task notes, all validated (task tag, closed-list status/priority,
  integer minutes, valid RRULEs, nothing on a blackout date, nothing before Oct 1).
- `Archive/2026-09-29-v1-roadmap/` (108 notes) + `TaskNotes/Archive/` (249 notes) — intact,
  tagged `archived` so the plugin hides them. **Nothing was deleted at any point.**

## Three defects Codex caught — FIXED
1. Oct 4 arithmetic: Oct 7's two preceding days are Oct 5-6, not Oct 4. WEEK-01 corrected.
2. "Artifact done before spring" contradicted the phase table (ships Mar 22). Corrected.
3. The 2:1 ML/shared split was unsatisfiable against phase WIP. CAPACITY-AND-RAMP now makes
   phase WIP authoritative and forbids inventing filler study to hit the ratio.

## OUTSTANDING — pick up here
1. **Diagnostic mismatch (Codex flagged, NOT yet fixed).** `WEEK-01.md` describes a different
   diagnostic from the 75-minute `/36` rubric in `DIAGNOSTIC.md`. Two agents wrote them
   independently. Reconcile — `DIAGNOSTIC.md` is the more precise of the two.
2. **Codex needs commit SHAs to pin its citations.** It refuses to "manufacture immutable links
   from dates" — correctly. `.maestro/research/api-audit-for-codex.md` has dates but no SHAs.
   Re-run the audit capturing `sha` per repo, LOC totals with method, Triton's Sept 2/17 commit
   titles + SHAs, and one Triton test file's fetched contents showing assertions.
3. **Codex's two unanswered questions** (sent, quota hit before reply): where parallel algorithms
   sequence in P0-P6 (my argument: a slice belongs in P0, because the week-1 feasibility probe's
   real question is whether the GIL flattens the batching strategies), and whether a genuinely
   SUBSTANTIVE CPU-parallel reference exists worth adding — with instruction to say "nothing
   clears the bar" rather than pad the shelf.
4. **`LEARN/` index note** — flagged missing by an agent; the folder has no MOC.
5. **Final verification pass** — frontmatter, wikilinks, task validity across all 44 new notes.
6. **Archive review** — last, for GAPS ONLY. The owner explicitly rejected using v1 material as
   the reference layer; `REFERENCE-SHELF.md` was built, rejected, and removed to
   `.maestro/research/removed/`. Do not reinstate it.

## Standing constraints (do not re-litigate)
~8-month horizon Oct 1 2026 -> May 8 2027 · 8 GB Apple Silicon Mac is the only compute ·
30-35 h/wk ramping to a hard 50 h cap · heavy Mon/Fri/Sat/Sun, only Sat/Sun evenings free ·
blackouts Oct 1, 7, 18, 20, Nov 17, Dec 2, 3, 8, 10, 17 · coursework generates ZERO tasks ·
~2/3 ML-systems / ~1/3 shared, subordinate to phase WIP · **15-25 task notes, never more** ·
no streak counter anywhere · two-track WIP cap.

## Research on disk (all verified, do not redo)
`hiring-reality-2026-27.md` (42 KB) · `activation-and-execution.md` (52 KB) ·
`codex-2026-09-29-career-research.md` (28 KB) · `local-dc-gwu-umd-surface.md` (36 KB, out of
scope, kept) · `codex-roadmap-and-verified-refs.md` (Codex's roadmap + 6-repo audit) ·
`api-audit-for-codex.md` · `RECONCILED-DESIGN.md` · `BUILD-CONSTRAINTS.md` · `REQUIREMENTS.md` ·
`load-shaping-rules.md` · `vault-v1-carry-forward.md`
