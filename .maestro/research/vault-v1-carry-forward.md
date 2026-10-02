# Carry-forward from vault v1 (archived 2026-09-29)

What the previous 375-note build produced, sorted into **keep**, **rebuild**, and **discard**.
Source: `/Users/kirtan/Documents/mcp-vault/Archive/2026-09-29-v1-roadmap/` (185k words).

## KEEP — durable reference, still valid, do not regenerate

These cost ~1.3M tokens to produce and are content, not scheduling. Re-link them from the
new structure rather than rewriting.

| Note | Words | Why it survives |
|---|---|---|
| `01-DSA/PATTERN-TAXONOMY.md` | 8,304 | 19 pattern families: trigger / invariant / template / complexity, plus a 30-row phrasing→pattern decision table. Timeless. |
| `01-DSA/ADVANCED-TOPICS.md` | 5,456 | Segment trees w/ lazy propagation, BIT, sparse tables, rerooting, KMP/Z/rolling-hash/Aho–Corasick, SOS + broken-profile DP, max-flow/König, concurrency. |
| `02-System-Design/DATABASE-INTERNALS.md` | 6,188 | LSM vs B-tree, query planning, MVCC. |
| `02-System-Design/DISTRIBUTED-SYSTEMS-INTERNALS.md` | 6,180 | Consensus, consistency models, CRDTs, partitioning, exactly-once. |
| `02-System-Design/ML-AI-SYSTEM-DESIGN.md` | 4,848 | Feature stores, training/serving skew, vector search, LLM serving, eval infra. **Directly overlaps CMSC828G.** |
| `02-System-Design/CLOUD-AND-PRODUCTION.md` | 4,953 | Cell-based architecture, capacity math, SLOs, DR. **Directly overlaps CSCI 6907 Cloud.** |
| `02-System-Design/CASE-STUDIES/` | 30 notes | Dynamo, Spanner, Kafka, TAO, vLLM-PagedAttention, FlashAttention, Speculative-Decoding, Orca, Ray Serve, Michelangelo, Feast… worked answers. **Several map straight onto CMSC828G paper topics.** |
| `02-System-Design/ANSWER-FRAMEWORK.md` | 2,770 | Repeatable interview answer structure. |
| `03-AI-ML/AGENTS.md` · `HARNESS.md` · `EVALS.md` | 16,433 | The strongest artifact in the whole build. 155 arXiv IDs verified live across the 03-AI-ML track (107 of them in these three files: AGENTS 50, HARNESS 12, EVALS 45; the rest in the supporting notes). Harness note is built on the arXiv:2606.20683 six-responsibility taxonomy. |
| `03-AI-ML/` supporting notes | ~9k | RAG, LLM internals, post-training, inference/serving, classical ML. |
| `04-Projects/IDEAS/` | 11 specs | Architecture + scope tiers + role signal. Grounded in verified-dead repos (GPTCache unpushed since 2025-07-11, RouteLLM since 2024-08-10). |
| `05-Sources/PAPERS/READING-LIST.md` | 3,382 | 17 papers, arXiv IDs verified. |
| `05-Sources/GITHUB-ROADMAPS.md` | 3,001 | Repos with stars + last-push dates. **Staleness data will be ~3 weeks stale — re-verify before reuse.** |
| `05-Sources/PROVENANCE-INDEX.md` | 3,680 | Names the 8 recommendations resting on no primary source. Keep the honesty. |

## REBUILD — was wrong, or is now stale

- **`00-Master/MASTER-TIMELINE.md` + `WEEKLY-CADENCE.md`** — 40 weeks W01–W40 anchored to
  **2026-09-07**, now 3 weeks dead. Budgets (33 h flat, five profiles) never survived contact.
  The whole scheduling layer is replaced.
- **`00-Master/COMPANY-TARGETS.md`** — built before the class schedule was known and with most
  tiers `[UNVERIFIED]` (no reachable primary careers page).
- **All 249 TaskNotes** — archived and tagged `archived`. Superseded.
- **`_questions/OPEN-QUESTIONS.md`** (8,286 words, 26 blocks) — mostly resolved now: GWU
  confirmed, capacity answered (30-35 ramping to 50), class calendar known. Worth one pass to
  lift anything still open, then leave archived.

## DISCARD — assumptions now known false

- **Graduation date was never confirmed**; the whole v1 timeline assumed May 2027 (`Q1/master`).
- **"GWU alumni" referral plan** — he is *also* cross-registered at **UMD** (CMSC828G). v1 had no idea.
- **Exam-week profiles** were guesses at a GWU calendar. Real dates are now known and differ.
- **Phase 0 = application blitz, skill work throttled** — 20 apps/week starting W01. This was
  the most aggressive part of v1 and it is what he never started. Do not reproduce it unchanged.

## The one finding that should shape v2

v1 was not under-researched — it was **over-built**. 375 notes, 249 tasks, 185k words, and the
execution rate was **zero**: no task touched, no time entry, no log line, in three weeks. The
binding constraint is activation, not information. v2 should be small enough to start on a bad
day and ratchet up, and should lean on the KEEP column above rather than regenerating content
that already exists and is already verified.
