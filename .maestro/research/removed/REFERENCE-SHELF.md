---
title: Reference Shelf
type: reference
updated: 2026-09-30
tags: [plan, reference, archive, pointers]
---

# Reference shelf

The previous build produced ~185,000 words. Its **schedule** was wrong and is gone. Its
**content** was verified and is not. This note points at the content, grouped by the phase
that can actually use it. Nothing here is copied forward; the files stay in the archive.

Archive root — every path below is relative to it:
`Archive/2026-09-29-v1-roadmap/`

> **This is a shelf, not a queue.** Nothing on it is owed. You open a file when a phase in
> [[PHASES]] hits a wall the file answers, and you close it when the wall is gone. Reading
> from it never satisfies [[THE-FLOOR]] and never counts as a study unit in [[LOG]] —
> [[TRACK-ML-SYSTEMS]] only logs a unit that produced a diff, a measurement or a written
> invariant. v1 died of treating exactly this material as a backlog: 375 notes written,
> zero executed. Do not repeat that by reading the shelf front to back.

## P0–P1 · Oct 1 – Nov 1 — diagnostic and applications

| Path | What it is | Open it when |
|---|---|---|
| `05-Sources/GITHUB-ROADMAPS.md` | Job-listing repos and curricula with star counts, `pushed_at` dates and a live/dead verdict per repo. | Choosing where postings come from in P1 — **but see the staleness note below; re-verify first.** |
| `01-DSA/PATTERN-TAXONOMY.md` | 19 pattern families: trigger, invariant, template, complexity, plus a 30-row phrasing→pattern decision table. | After the Oct 2 diagnostic names a weak family — look up that family only, not the file. |
| `05-Sources/PROVENANCE-INDEX.md` | Names the 8 v1 recommendations that rested on no primary source. | Before trusting any other archived file. Read this first, once. |

## P2–P3 · Nov 2 – Jan 11 — build and measure the scheduler

| Path | What it is | Open it when |
|---|---|---|
| `03-AI-ML/INFERENCE-SERVING.md` | Serving-stack mechanics: batching, admission, KV cache, throughput/latency trade. | Writing the failure contract, when a design choice in [[FLAGSHIP]] needs prior art. |
| `02-System-Design/CASE-STUDIES/Orca-Continuous-Batching.md` | Worked study of continuous vs static batching (OSDI '22). | Writing the one paragraph on why continuous batching does or does not apply to a fixed-shape tiny CPU model. |
| `02-System-Design/CASE-STUDIES/vLLM-PagedAttention.md`, `DeepSpeed-FastGen.md`, `Ray-Serve-GPU-Scheduling.md` | Three scheduler designs with their measured trade-offs. | Only when a specific scheduler decision is contested. One file per decision. |
| `02-System-Design/DISTRIBUTED-SYSTEMS-INTERNALS.md` | Consensus, consistency models, partitioning, exactly-once delivery. | Formalising invariant 2 — exactly one terminal outcome per admitted request. |
| `02-System-Design/CASE-STUDIES/Stripe-Idempotency.md`, `Slack-Job-Queue.md` | Queue and idempotency contracts as shipped systems. | Deciding what a request's terminal outcome is on retry, expiry or shutdown. |
| `02-System-Design/CLOUD-AND-PRODUCTION.md` | Capacity math, SLOs, cell architecture, DR. | Setting the latency budget and reporting overload behaviour in P3. |

## P4–P6 · Jan 12 – May 8 — answer, ship, and interview

| Path | What it is | Open it when |
|---|---|---|
| `02-System-Design/ANSWER-FRAMEWORK.md` | A repeatable structure for a system-design answer. | First timed design session of P6 — read once, then practise, do not re-read. |
| `02-System-Design/CASE-STUDIES/` (30 notes + index) | Dynamo, Spanner, Kafka, TAO, Bigtable, Borg, Michelangelo, Feast, HNSW, FAISS, ReAct, and more — each a worked answer. | One per design drill in [[TRACK-CODING-AND-DESIGN]]. Pick the one the drill resembles, after your own attempt. |
| `01-DSA/ADVANCED-TOPICS.md` | Segment trees with lazy propagation, BIT, sparse tables, rerooting, KMP/Z/Aho–Corasick, SOS and broken-profile DP, max-flow. | Only when a timed attempt fails on a technique you do not have. Never as a syllabus. |
| `02-System-Design/DATABASE-INTERNALS.md` | LSM vs B-tree, query planning, MVCC. | A storage question appears in a drill or an interview loop. |
| `02-System-Design/ML-AI-SYSTEM-DESIGN.md` | Feature stores, training/serving skew, vector search, LLM serving, eval infra. | An ML-systems design round, or a CMSC828G paper that touches serving infrastructure. |
| `03-AI-ML/AGENTS.md`, `HARNESS.md`, `EVALS.md` | The strongest artifact of v1: 155 arXiv IDs, each resolved live against the arXiv API. Harness note is built on the six-responsibility taxonomy. | An agent/eval/harness question comes up in an interview loop or a seminar paper. |
| `03-AI-ML/RAG-AND-RETRIEVAL.md`, `LLM-INTERNALS.md`, `POST-TRAINING.md`, `CLASSICAL-ML.md` | Supporting depth, ~9k words total. | A named gap, named by a failed answer. Not otherwise. |
| `05-Sources/PAPERS/READING-LIST.md` | 17 papers, tiered, every arXiv ID resolved and every link HTTP 200 on 2026-09-06. | You need a primary source for one specific claim. Take one paper, not the list. |

## If the flagship needs a fallback

`04-Projects/IDEAS/` — 11 project specs with architecture, scope tiers and role signal,
several grounded in verified-dead upstream repos. Open only if [[FLAGSHIP]]'s Oct 11
fallback also fails. A measured absence of batching benefit is a result, not a trigger.

## Staleness

- **`05-Sources/GITHUB-ROADMAPS.md` is stale.** Every star count, `pushed_at` date and
  live/dead verdict in it came from the GitHub REST API on **2026-09-06** — over three weeks
  ago. One repo had already 404'd at write time and one had changed owner. Treat every row
  as a hypothesis and re-check the repo before using it. The same applies to any repo, star
  or last-push figure anywhere else in the archive.
- **`05-Sources/PAPERS/READING-LIST.md` and the arXiv IDs in `03-AI-ML/` should still
  resolve.** arXiv IDs are permanent; they were verified against the API, not recalled.
- Everything else on this shelf is mechanism, not observation, and does not decay.

## Dead — do not reopen

- **`00-Master/MASTER-TIMELINE.md`** — 40 weeks W01–W40 anchored to 2026-09-07. Superseded by [[PHASES]].
- **`00-Master/WEEKLY-CADENCE.md`** — the 33 h flat budget and five weekly profiles. Superseded by [[CAPACITY-AND-RAMP]].
- **`00-Master/COMPANY-TARGETS.md`** — written before the class schedule was known, tiers mostly `[UNVERIFIED]`, no reachable primary careers page.
- **All 249 v1 task notes** — archived and tagged `archived`. Superseded by the 21 in `TaskNotes/Tasks/`.
- **`_questions/OPEN-QUESTIONS.md`** — 26 blocks, mostly answered since. Left archived.

These are not stale, they are wrong. Reopening one imports the structure that produced zero
execution in three weeks.

---

Back to [[START-HERE]] · map of this folder: [[PLAN-INDEX]] · why v1 failed: [[WHAT-WE-BUILT]]
