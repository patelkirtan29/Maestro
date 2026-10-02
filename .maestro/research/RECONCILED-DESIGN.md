# Reconciled design — v2 training plan (orchestrator's call, 2026-09-29)

Two independent designs: `design-claude.md` (mine) and Codex's (bridge m-de5576779b).
Where they disagreed, the call and the reason:

## 1. Order — applications first. **[Claude wins]**
Claude: package + apply Oct, build Nov. Codex: build Oct-Mar, artifact finished mid-April.
**Call: applications first.** He has never applied; 2027 postings peaked ISO wk33 and fell ~68%;
the Greenhouse 640M-application dataset shows the channel change (company careers site 1.45x vs
job boards 0.45x) needs no artifact at all. Codex's structure finishes the artifact in
mid-April — after the spring cycle it is meant to support. That is the single biggest flaw in
either design.

## 2. Flagship — CPU inference scheduler. **[Codex wins]**
Claude proposed `vectorlag` (concurrent vector index) and killed its own inference pick on
anti-influence grounds, because the seminar folder lists `Reliable-LLM-Inference.md` and
`Speculative-Decoding.md`.
**Call: over-applied.** The anti-influence rule the owner set covers his *existing* work —
resume, GitHub, the distributed-systems project. The seminar papers are *future* coursework he
has not yet presented. Building an inference scheduler while presenting an inference paper is
**synergy, not duplication** — it makes both stronger and gives him one coherent story.
Inference scheduling is also the more interview-relevant ML-systems topic in 2026, and Codex
specified sharper correctness invariants. **Flagged to the owner, since my own agent argued
against it.**

Adopt Codex's specification verbatim:
- Question: when does microbatching improve sustainable throughput for tiny CPU inference under
  a fixed latency budget, and when does waiting to form batches make it worse?
- Baseline: identical service/worker/model/load generator at batch size 1.
- Correctness: outputs match scalar reference within declared tolerance; each admitted request
  gets exactly one terminal outcome; queues never exceed bound; expired requests never return
  successful late responses; worker exceptions/cancellation/shutdown follow a written contract.
- Measure: offered/admitted/completed rates; p50/p95/p99 successful latency; rejection,
  expiration, error rates; queue depth; batch sizes; CPU + aggregate memory. Arrival schedule
  independent of responses; report load-generator lateness. Never hide rejections behind
  successful-request latency.
- **Feasibility gate: 7 h max in week 1.** Thresholds: aggregate prototype memory < 1 GB, no
  sustained swap growth, throughput variation within 15%.
- Fallback: one 3-h simplification by Oct 11; persistent failure -> bounded admission-control
  benchmark in the same repo. **A measured absence of batching benefit is a valid result, not a kill.**

## 3. Daily floor — merge. **[Codex's anchor + Claude's return rule]**
- Anchor (Codex): **immediately after clearing the first meal's dishes, before opening messages.**
  Event-based, because his availability varies.
- 20 min: 2 min open the current acceptance failure; 15 min attempt real implementation/test/
  timed exercise; 3 min record command, result, exact next action.
- Done = a visible attempt WITH evidence: a diff, an executed test, a failing example, a timed
  solution. **Reading, reorganising notes and choosing resources do not count.**
- A failed attempt satisfies the floor but **cannot** satisfy a milestone or ramp gate.
- Blackout days exempt the floor entirely. No debt, no catch-up.
- After a miss (Claude): next eligible anchor runs a **10-minute** floor, gets a `returned`
  marker, and the weekly review **counts returning as a positive**. No streak counter anywhere.

## 4. Ramp gate — Claude's asymmetry, Codex's evidence bar. **[merge]**
- **Attendance may only LOWER hours, never raise them.**
- Raising requires, over 2 weeks: a finished closed unit each week + a non-empty "changed my
  mind" field + floor >=5/7 **without the floor being the only thing done on >=4 days**.
- Lowering is automatic on 3 missed floors in a week, or 2 weeks of logged hours with nothing finished.

## 5. Feedback — machine reviewer is PRIMARY. **[Claude]**
Fixed adversarial prompt in the repo (`REVIEW-PROMPT.md`), run with rubric + diff attached after
every timed session. Three human asks exist (a methodology question for Yafan Huang, one merged
OSS PR, one stranger mock) but **nothing blocks on any of them** — he has contacted nobody.
Rubrics frozen per phase. Sunday review reads *last* Sunday's work.

## 6. Phases — restructured, because spring is ONE course
Owner confirmed 2026-09-29: spring is a single course — *"you can have intense planning."*
So the artifact ships by **Mar 22** (P5) and spring runs interview execution at high intensity
alongside it. NOTE: an earlier draft of this line said "done before spring" — that contradicted
the phase table and was wrong. The table is authoritative.

| Phase | Dates | One objective | Exit condition |
|---|---|---|---|
| **P0 Baseline** | Oct 1-11 | Know where he actually stands | Diagnostic scored; feasibility verdict recorded; resume patched; **first application sent** |
| **P1 Channel** | Oct 12-Nov 1 | Applications flowing through the right channel | 20+ applications out via company careers sites; resume re-angled to backend/platform + ML-systems |
| **P2 Build** | Nov 2-Dec 17 | Scheduler correct | Single-request service passes the written functional + failure contract from a clean checkout |
| **P3 Deep Block** | Dec 26-Jan 11 | Trustworthy measurement | Repeated runs produce reproducible latency/throughput/memory. **Dec 18-25 is a scheduled FULL STOP — no floor, no catch-up.** |
| **P4 Answer** | Jan 12-Feb 22 | Answer the flagship question | Baseline vs batching completed incl. negative results and overload behaviour |
| **P5 Ship** | Feb 23-Mar 22 | Finish the artifact | Tagged release reproduces the report from documented commands |
| **P6 Transfer** | Mar 23-May 8 | Prove independent transfer | Two unfamiliar implement-and-defend exercises pass the rubric; interview execution at spring intensity |

**Dec 18-25 full stop must be pre-committed in writing by Nov 30** — flagged by both designs as
the most likely point to silently produce nothing.

## 7. Hours
Fall base **32 h/wk**: Mon 6, Tue 2, Wed 2, Thu 2, Fri 6, Sat 7, Sun 7 (Mon/Fri daytime only;
only weekend evenings free). ~21 h ML-systems / ~11 h shared, assessed over 4 weeks.
Dec 21-Jan 3 at 20-25 h. Spring rises toward the 50 h cap **only through the gate in §4** —
one course makes it feasible; it is still earned, never automatic.
Blackouts override everything; the 2 preceding days get floor only; **no replacement hours.**

## 8. Shared third
Strongest existing language only — **no language-learning track.** Weekly: three 45-min timed
coding attempts, each followed by 30 min correcting and explaining errors aloud.

## 9. WIP cap
1-2 active tracks per phase. "Inactive" is mechanical: `status: none` so it leaves the week
view, no hours logged. One exception — the floor keeps the inactive flagship warm.

## 10. Scale
**~20 task notes.** Only the current week is visible. Future phases are a one-line theme.
The artefact is a LOG of what was done, not a backlog.
