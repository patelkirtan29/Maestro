# Final review — archive gap-check + thread sweep (2026-09-29)

Done **last**, deliberately, so neither could anchor the build. The archive was compared for
**gaps only** — no v1 material was imported.

## Verification (all pass)
21 task notes (3 recurring) · 24 PLAN+LEARN notes · 214 wikilinks, **0 broken** · no note
wrongly tagged `task` · nothing scheduled on a blackout or before Oct 1 · no streak counter
(the only "streak" mentions are prohibitions). The one duplicate filename
(`Speculative-Decoding.md`) is the owner's live seminar note vs an **archived** v1 case study —
different trees, one inert. Not a live conflict.

## What v1 covered that v2 does not

| v1 material | v2 status | Verdict |
|---|---|---|
| DSA: ADVANCED-TOPICS, PATTERN-TAXONOMY, PROBLEM-SETS, COMPANY-SETS | absent | **Correct.** Deferred to the Oct 2 diagnostic by design; writing it first means drilling strengths. |
| 30 system-design case studies (Dynamo, Kafka, TAO, Bigtable, Borg, Dapper, FlashAttention, FAISS, Feast…) | absent | **Accepted.** `LEARN-DESIGN-METHOD` carries one annotated bad answer instead. Thinner on purpose — length is a defect. Revisit only if design drills stall. |
| Trackers: APPLICATION-TRACKER, DRILL-LOG, FAILURE-LOG, DAILY-LOG (4 separate logs) | one `LOG.md` | **Correct.** Four logs is four places to not write. |
| FEEDS-AND-SUBSCRIPTIONS, GITHUB-ROADMAPS | `SOURCES.md`, rebuilt from first-hand inspection | **Improved.** v1 cited by name and star count; v2 opened 18 repos and rejected 9. |
| COMPANY-TARGETS, DEMO-AND-RESUME, FLAGSHIP-PLAN | absent | **Correct.** Out of scope — the owner ruled company/career material out twice. |
| **AI agents, harness, evals** (AGENTS, HARNESS, EVALS, CLASSICAL-ML, AI-INTERVIEW-LOOP) | **absent** | **OPEN DECISION — flagged to the owner.** See below. |

## The one genuine open question

v1's strongest artifact was its agents/harness/evals material, and the **original** brief named
those explicitly. v2 has none: it is aimed at ML-systems *serving* (scheduling, batching,
queueing, measurement), which is a different subfield.

This is defensible — the flagship is an inference scheduler, and his coursework points at
systems — but it is a real narrowing of the original ask and should be the owner's call, not a
silent omission. **Not fixed; surfaced.**

## Thread sweep — items raised and their disposition

- Backlinks toggle (`backlinkInDocument: false`) — **still the owner's call**; not changed,
  because Obsidian overwrites config edits while running.
- Breadcrumbs plugin — not installed; recommended against for a flat task folder.
- Spring 2027 term dates — **assumed Jan 12 – May 8**; unconfirmed.
- Cloud midterm/final and Networks final — **TBD**; inherit the blackout rules once supplied.
- Vault root clutter (`Untitled.base`, `1.base`, `2.base`, `mern/`, `mern.zip`) — untouched.
- `REFERENCE-SHELF.md` — built, rejected by the owner, removed to `.maestro/research/removed/`.
  **Do not reinstate.**
- Which repos he owned in the distributed-systems project — asked, then explicitly mooted when
  he said the references were context only.
- Free-threaded Python (PEP 703) — cut from the parallel note for the line cap; costs one line.

## Corrections made to my own work this session
1. Told him "~18 months of runway"; it is **~8**. Codex caught it.
2. Attributed "155 arXiv IDs" to three files; **107** are in those three.
3. Wrong path for the v1 reading list.
4. Wired the archive in as the content layer after being told to keep it as archive only.
5. Argued the feasibility probe is primarily a GIL test; Codex showed it is not.
6. "Pin the cores" — macOS has no core-affinity API; corrected to thread-count control.
