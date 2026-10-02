# Training plan design — Claude draft
_2026-09-29. Independent draft; Codex is drafting the same brief separately. Written to be
reconciled, so positions are stated sharply rather than hedged._

**Design stance in one sentence:** the binding constraint is initiation, not information, so this
plan spends its entire budget on (a) one daily action that cannot be skipped, (b) one artifact
carried to completion, and (c) a review loop that runs with nobody's cooperation — and it
deliberately under-specifies everything after March.

**Assumptions I had to make** (flagged here, not buried):
- A1. Spring 2027 term runs ~Jan 12 – May 8; its one course is ~3 h/week of fixed time. No
  spring calendar was on disk. If the real start date differs, P5 slides but nothing else changes.
- A2. He is physically at a desk with the Mac most mornings and drinks a first coffee/tea. The
  floor's anchor depends on this; if false, substitute "after the first meal of the day" and
  nothing else changes.
- A3. `hnswlib`, `numpy`, and `pytest` install cleanly on Apple Silicon. Verified by the Oct 3–4
  probe, not assumed past it.
- A4. The Dec 18 – Jan 11 gap has some travel/family load. I've designed it assuming ~60% of it
  is usable, not 100%.
- A5. The CSCI 6907 Cloud midterm/final and CSCI 6431 final land somewhere in Oct–Dec and are TBD.
  Every phase below has ≥1 week of slack for exactly this; when the dates land they consume slack,
  they do not move phase boundaries.

---

## 1. Phase structure — Oct 2026 → May 2027

Seven phases. Each has exactly ONE objective and ONE exit condition. Hours follow the
load-shaping ladder (25 → 34 → 41.5 → 49) but **advance only through the ramp gate in §8** — the
dates below are the earliest a stage may begin, never a schedule.

| # | Phase | Dates | THE ONE OBJECTIVE | Exit condition | Hours |
|---|---|---|---|---|---|
| **P0** | **Ignition** | Oct 1 – Oct 11 | Produce a **score**, not a system. The floor fires daily and a timed diagnostic exists on disk. | `DIAGNOSTIC-2026-10-02.md` exists with three numbers, AND `FEASIBILITY-2026-10-04.md` contains a written go/no-go, AND the floor was logged on ≥5 of the 8 non-blackout days. | ~25 |
| **P1** | **Packaging** | Oct 12 – Nov 1 | Stop being a person who has never applied. Fix the **channel** before the polish. | 30 applications submitted, ≥70% through the employer's own careers site, each logged with its channel. Resume v2 exists. | 28 → 34 |
| **P2** | **Flagship build** | Nov 2 – Nov 30 | One artifact reaches a **measured result** that answers its question. | A results table in the repo comparing ≥3 strategies on recall and p99, reproducible by one command, plus a README stating the question, method, result and limits. | 34 → 41.5 |
| **P3** | **Finals trough** | Dec 1 – Dec 17 | Do not lose the floor. Nothing else. | Dec 17 passes with the floor logged on ≥10 of 17 days. No other exit criterion exists for this phase. | ~10 |
| **P4** | **The gap** | Dec 18 – Jan 11 | Make the flagship **interview-grade** — hardened, fault-tested, explainable in 10 minutes. | A recorded 10-minute walkthrough exists, fault-injection tests pass, and one PR is open against a live external repo. | 3 → 35 |
| **P5** | **Interview-grade craft** | Jan 12 – Mar 15 | Convert. Volume of timed, defended reps at interview intensity; applications at full rate. | 10 timed implement-and-defend sessions scored against the rubric, AND cumulative applications ≥120. | 41.5 → 49 |
| **P6** | **Endgame** | Mar 16 – May 8 | **Deliberately unplanned.** | — one task note exists for this phase, and it is "decide P6 on Mar 1 from the funnel data." | 49 cap |

**Why P1 precedes P2, and this is a real position.** The intuition is to build the artifact first
and apply with it. I'm rejecting that. 2027-titled postings peaked ISO week 33 and have fallen
~68%; it is week 40. Greenhouse's 640M-application dataset says the same resume converts ~3×
better on a company careers page than on LinkedIn, and that company careers boards are the #1
hire source outright at 34.4%. So the highest-value available move requires **no artifact at
all** — it is a channel change. Holding applications behind a semester of building spends the
scarce resource (open reqs) to buy the abundant one (weeks). He applies in October with a
mediocre-but-honest resume.

**Why the fall never exceeds 41.5 h.** Three courses plus ten blackout days plus two TBD exams.
Peak load is back-loaded into P5, where there is one course, per the constraint.

### Dec 18 → Jan 11, explicitly

This is the single most valuable block in the eight months — 3.5 weeks with zero coursework — and
it is **the most likely thing in this plan to silently produce nothing**, because it arrives right
after the finals trough, when the floor is the only thing still running, and it contains
Christmas. Positions:

1. **It is split, not uniform.** Dec 18–25 is a **scheduled full stop**: floor only, explicitly
   planned as zero, so that the low week is a plan output rather than a plan failure. Dec 26 –
   Jan 11 is the **Deep Block**: ~35 h/week, one track (flagship hardening), nothing else.
2. **It is pre-committed in writing by Nov 30**, before the trough starts — task note
   `gap-commit-letter.md`. Named dates, named sessions, one paragraph. A plan written *during*
   the gap will not exist, because the trough will have eroded the habit of planning. Writing it
   on Nov 30 costs 30 minutes and is the highest-leverage 30 minutes in the whole fall.
3. **Its objective is not new scope.** It hardens and explains what P2 already built. New scope
   in the gap is how the gap gets wasted — the work never reaches a demonstrable state and January
   inherits a half-thing.
4. It is not peak hours. 35, not 49, because A4.

---

## 2. Week 1, concretely — Thu Oct 1 to Sun Oct 4

This is the week the previous plan died in, so it gets more words than the following thirty. Three
rules govern it:

- **Week 1 produces a measurement, not a system.** No vault structure, no kanban configuration,
  no reading of a roadmap. If week 1's output is a tidy workspace, the plan has already failed the
  same way v1 did — building the plan was the most satisfying available action.
- **The floor starts on the worst day**, Oct 1, the midterm blackout. Starting the floor on a good
  day proves nothing. Starting it on the worst day proves it survives the worst day, which is the
  only property that matters.
- **Everything below is ≤90 minutes and has a named place.** Milkman 2011: date-only +1.5 pp
  (n.s.), date-and-time +4.2 pp (p=.03).

### Thu Oct 1 — CMSC828G Midterm 1. Blackout. Total: 15 minutes.

One action, and it happens **after he closes the laptop on the midterm**, at his desk, before
anything else:

- Create `LOG.md`. Write the first line: `2026-10-01 | midterm day | ran nothing | next: diagnostic tomorrow 09:30`.
- Read one page of `stas00/ml-engineering` and add one sentence about it.
- Stop. 15 minutes. Do not open anything else.

This is the whole day's plan and it is not a token gesture — it is the load-bearing act of the
entire design. Day one is the day with the highest excuse density available all semester, and the
floor clearing it is the evidence that the floor is real.

### Fri Oct 2 — heavy daytime, class 7:10pm. Total: ~4 h 15.

**The diagnostic. No curriculum is written until this produces numbers.** He is "knowledgeable but
not practised"; "advanced" describes his background, not today's performance, and every content
decision downstream depends on knowing the gap. Three timed blocks, one scoring block, all in one
sitting at the desk, wrapped by 15:00.

| Time | Block | Rules |
|---|---|---|
| 09:30–11:00 | **A — Coding, 90 min, hard stop.** Three problems he has not seen, one easy / one medium / one hard, from a source he does not choose himself (pick by a seeded random from a list). | Timer visible. **No AI, no search** beyond official language docs. Code in a file, not a web IDE. Record: solved y/n, wall-clock to first *correct* submission, and whether a test existed before he called it correct. |
| 11:15–12:00 | **B — Written design, 45 min, hard stop.** One prompt, written out longhand or typed, no research: *"Design a service that answers 200 nearest-neighbour queries/second over 10M vectors with a p99 under 50 ms, on a budget of 3 machines. State what you are trading away."* | The deliverable is **prose**, ~600 words, not a diagram. Diagrams let you skip the part that is being measured. |
| 13:30–15:00 | **C — Cold-start build, 90 min, hard stop.** From an empty directory, with no template: a bounded-queue producer/consumer in Python with a test proving FIFO order under 4 concurrent producers. | This measures **current fluency** — does he still remember how to start a project from nothing — which is the exact skill 2 years of application work and 6 months of coursework erodes. |
| 15:15–16:00 | **Score.** Against `RUBRIC-CODE.md` and `RUBRIC-DESIGN.md` (written before Oct 1 — see §7). Write `DIAGNOSTIC-2026-10-02.md`: three scores, three sentences, one line naming the craft starting tier. | The scores go in the log. This file is never revised; it is the baseline he is measured against in January. |

Then close the laptop for the 7:10 class. **No project work Friday evening, ever.**

### Sat Oct 3 — heavy, free evening. Total: ~5 h.

**Flagship feasibility probe, part 1.** Hard cap 3.5 h today. Three numbers (§4). Evening 1 h:
write what the probe showed, including if it showed the thing is infeasible. Nothing else today —
no repo scaffolding beyond what the probe needs, no README, no plan.

### Sun Oct 4 — heavy, free evening. Total: ~5 h.

| Block | Duration | Content |
|---|---|---|
| Morning (after coffee, desk) | 20 min | Floor. |
| Morning | 2 h 30 | **Feasibility probe, part 2.** The concurrency question specifically (§4). At the 6-hour cumulative cap the probe stops whether or not it is finished — an unfinished probe is itself a go/no-go input. |
| Afternoon | 45 min | Write `FEASIBILITY-2026-10-04.md`: the three numbers and a **one-word verdict, GO or NO-GO**, with the fallback named if NO-GO. |
| Afternoon | 30 min | **Resume top-patch only.** Rewrite the summary paragraph and reorder the skills list. That is all. Delete "Claude / ChatGPT / Copilot" from skills. Do not touch the bullets — that is P1's job. |
| Evening | 30 min | **Submit application #1**, on a company's own careers site, logged with company + channel + date. First application of his life. Do it with the patched resume, not a good one. |
| Evening | 20 min | **Week close.** Three lines in `LOG.md`: what was done, one thing he now believes that he did not on Thursday, and next week's single theme. |

Mon Oct 5 and Tue Oct 6 are two days before the Oct 7 Networks midterm: **floor only**, by rule.

**What week 1 is NOT allowed to contain:** reading the archived v1 vault, configuring TaskNotes
views, choosing a curriculum, writing a schedule for November, or any "setup" task whatsoever. The
task notes are created by the builder before Oct 1, not by him during week 1.

---

## 3. The daily floor

**Name:** one rep. **Duration:** 20 minutes, hard stop on a timer. He may continue past it; the
obligation discharges at 20.

**Anchor (event, not clock):** *after he finishes his first coffee or tea of the day, he sits at
the desk and opens the current artifact.* Event-based, because his availability varies and a clock
cue simply passes when the day is disrupted while an anchor event recurs regardless. Morning
placement, because Singh et al. 2024 (20 studies, N=2,601) found morning and self-selected habits
show greater habit strength. Before anything else in the day.

**Exact content — and this is the part that makes it not a token:**

1. Open the repo of the **currently active artifact** (P0/P5: the craft repo; P1: the application
   log; P2/P4: the flagship).
2. Run **the one command that reproduces the last result** — `make repro`, a single pytest
   invocation, whatever it is. Every artifact in this plan must have exactly one such command from
   its first commit; this is a build requirement, not a nicety.
3. Append one line to `LOG.md` with four fields: `date | command run | one observed fact | next
   smallest action (≤1 sentence)`.

**What counts as done:** the four-field line exists. Nothing else is required — no progress, no
commit, no insight. **If the command errored, the error IS the observed fact and the day counts
in full.** A red test at 07:40 is a better day than a tidy file.

**Why this content and not "open a file for 2 minutes":** running the reproduce command puts the
real problem in front of him in its current broken state, which is the moment second thoughts
either win or lose. Opening a file defeats only the *remembering* failure; running the command
also attacks the *seizing-the-moment* failure, because the next action is now visibly determined
by what just printed rather than chosen from a menu. Those are two of the three distinct
initiation failures and a single reminder addresses only the first. [judgement — no direct
experimental evidence on floor content; this is reasoning from the initiation-failure taxonomy]

**The miss-recovery rule, written before day one, non-negotiable:**

- **There is no streak counter anywhere in this system.** The log tracks *days done this week, out
  of 7*. A missed day makes the week a 6. It does not make it a zero.
- **The day after any miss, the floor is 10 minutes, not 20**, and the log line is tagged
  `returned`.
- **The weekly review counts `returned` markers as a positive line item** — returns are reported
  alongside completions, not as a deficit. Of 54 interventions tested on 61,293 people, the single
  best performer rewarded *returning after a missed session*. The return is the rewarded event.
- Missing one day does not damage habit formation (Lally et al.). This sentence goes in the log
  file's header so it is read on the day it is needed.

---

## 4. The flagship

### 4.0 What I rejected, and why it matters for reconciliation

My first pick was a continuous-batching LLM inference server with a token-exactness oracle. **I
killed it after checking his live coursework folder**, which contains
`Reliable-LLM-Inference.md` and `Speculative-Decoding.md` as seminar paper-selection topics. The
anti-influence rule says do not copy his existing project's topics, and an inference-serving
reliability project copies two of eight. **I expect Codex to propose something in the
inference-serving space; if it does, this collision is the reason to prefer mine.** The pick below
is checked against all eight of his seminar topics (attention approximation, compilers/MLIR, AI
chips, pipeline/hybrid parallel training, reliable LLM inference, sparsity in training,
speculative decoding) and overlaps none.

### 4.1 The pick

**`vectorlag` — a concurrent vector index that must stay correct while it is being written to.**

Most RAG systems build an index once and pretend it is static. In production it is not: vectors
are inserted, deleted and compacted while queries are being served, and almost nobody measures
what that does. This is a data-plane concurrency problem wearing an ML hat — which is exactly the
bridge from his real credential (backend, Postgres/Mongo, distributed systems) to the unevidenced
one (ML systems), under the single-identity rule: **backend/platform engineer with ML-systems
depth**, not "ML person."

**The question it answers:**
> *When a vector index is written to while it is being read, how much recall do you lose, how long
> is a newly-inserted vector invisible, and what does each of the three standard concurrency
> strategies actually cost at the tail?*

**Baselines — three, all real, none a strawman:**
1. **Exact brute-force KNN** over the same vectors — the ground-truth oracle recall is measured against.
2. **Static read-only index**, built once, never written — the control that isolates the cost of concurrency.
3. **Global-lock / stop-the-world rebuild** — what most teams actually ship. The thing to beat.

Against these he implements and measures two more: **copy-on-write snapshot** and **fine-grained
locking with epoch-based reclamation**.

**What correctness means — two properties, both mechanically testable:**
- **Recall@10 ≥ 0.95 against the exact-KNN oracle**, sustained *under write load*, not just at rest.
- **The acknowledgement invariant:** a vector whose insert was acknowledged at time *t* must be
  returned by any query that *starts* after *t*; a vector whose delete was acknowledged must never
  be returned again. This is a real linearizability-flavoured property, real vector stores violate
  it, and it is checkable by a property-based test over randomised interleavings.

**What is measured:**
| Metric | Why |
|---|---|
| recall@10 vs. write rate (0, 10, 100, 1000 inserts/s) | The headline curve. This is the result. |
| p50 / p95 / **p99** query latency per strategy | Where the strategies actually differ. |
| **Staleness window** — insert-ack → first findable, distribution not mean | The number nobody publishes. |
| Query throughput at fixed recall | The honest trade-off axis. |
| Peak RSS | Because the constraint is 8 GB, and saying so is part of the result. |

**The bounded feasibility check — Oct 3–4, hard cap 6 hours, stops at the cap finished or not:**
1. Build an HNSW index over **100k × 384-dim** vectors (≈154 MB fp32). Record peak RSS and build
   time. **Must be < 2 GB and < 10 min.**
2. Exact-KNN oracle over the same set, 1,000 queries in numpy. **Must be < 60 s** or the
   experiment loop is too slow to iterate on.
3. **The real risk:** 4 reader threads + 1 writer thread against the index — does *any* metric
   move? If Python's GIL flattens every strategy into the same number, the experiment has no
   resolution and the implementation must move to processes with shared memory, or to Rust/C++
   via a thin binding. **This is the question the probe exists to answer**; items 1 and 2 are
   warm-up.

Written go/no-go in `FEASIBILITY-2026-10-04.md`. NO-GO is a legitimate, non-shameful outcome and
the fallback is named in the same file.

**Kill criterion — a date and an observable, decided in advance:**
> **By Nov 16**, if the harness cannot reproducibly show a measurable difference between at least
> two concurrency strategies on at least one metric, the flagship is killed.

Also kill if peak RSS drives the Mac into swap at the target dataset size (measured, not felt), or
if the property-based test cannot be made to run in under 5 minutes.

**The pre-declared fallback** (named on Oct 4, so that killing is a decision and not a collapse):
drop to **single-writer / multi-reader only**, and measure staleness window and recall against
rebuild cadence. Same question, one dimension smaller, still a real published-nowhere result,
still finishable by Nov 30.

**Anti-influence check, stated so it can be audited:** not an extension of his distributed-systems
reference project (different domain, different problem), not distributed training (single node),
not an LLM serving system, and not any of the eight seminar topics. The only model involvement is
that embeddings were produced once, offline, by something tiny — or taken from a public vector
dataset, in which case no model runs at all.

---

## 5. The 1/3 shared track — "Craft"

He has knowledge without recent practice, so the design problem is **re-fluencing**, not teaching.
The highest-leverage activity available is timed implement-and-defend on a bounded unfamiliar
problem with a requirement changed mid-way. He has no reviewer, so the mid-way change and the
defence both have to be manufactured. They can be.

**Cadence — 4 h 15 / week in the fall, ~7 h in P5. Three components:**

**A — Timed implement. Saturday morning, 90 min, hard stop. Weekly.**
One unfamiliar bounded problem. Timer visible. No AI. A failing test is written before the
implementation is claimed correct. **At the 60-minute mark he draws a mutation card** from a
pre-written deck of 20 (written once, before Oct 1): *"now it must be thread-safe" / "now the
input arrives as an unbounded stream" / "now it must handle 10× the input in the same memory" /
"now a caller can cancel mid-operation" / "now it must be correct if the process dies between any
two lines."* He has 30 minutes to absorb the change. **This is the reviewer-changes-a-requirement
mechanic, obtained without a reviewer.** Randomised draw, so it is not pre-optimised against.

**B — Defend. Sunday, 45–60 min. Weekly.**
He records himself for **10 minutes**, audio or video, explaining Saturday's design: what it does,
its complexity, its two worst failure modes, and what he would change at 100×. Then he plays back
**the first three minutes only** and scores it against `RUBRIC-DEFENCE.md`. Playback is what makes
this work — the defence is worthless as a private mumble and transformative when he has to listen
to himself hedge. The recordings are kept; January's is compared to October's.

**C — Light-day rep. Tue / Wed / Thu, 45 min, untimed.**
One problem, no stopwatch, no scoring. Volume, not intensity. These are the first thing cut (§10).

**Plus D — written design answer. Friday daytime, 60 min. Weekly.**
One prompt, ~600 words of prose, scored against `RUBRIC-DESIGN.md`, reusing the existing
`ANSWER-FRAMEWORK.md` from the v1 keep-column rather than regenerating it. Prose, not diagrams —
diagrams let you skip the reasoning being measured.

**Difficulty ramp, which is where most plans get this wrong:** he does **not** start at easy. He
starts at **the hardest tier where his Oct 2 diagnostic accuracy was ≥50%**, and moves up one tier
when **4 of 5 consecutive timed sessions** finish inside the box. Moves *down* one tier after 3
consecutive misses. The diagnostic exists precisely so this number is observed rather than guessed.

**In P5 this becomes the main track:** 3 timed sessions/week, two of them back-to-back to simulate
a loop, plus one mock with a stranger (§7d).

---

## 6. The WIP cap in practice

Three tracks exist: **F** (flagship), **C** (craft), **P** (packaging/applications). Never more
than two are active. The floor and the weekly review are not tracks — they are the chassis.

| Phase | Active | Inactive | Floor points at |
|---|---|---|---|
| P0 Oct 1–11 | **C** only | F (a bounded 6 h probe is not a track), P (not begun) | craft repo |
| P1 Oct 12–Nov 1 | **P + C** | F | applications log |
| P2 Nov 2–30 | **F + C** | P → maintenance chore | flagship repo |
| P3 Dec 1–17 | **none** | all | flagship repo (reproduce only) |
| P4 Dec 18–Jan 11 | **F** only | C, P → chore | flagship repo |
| P5 Jan 12–Mar 15 | **C + P** | F — frozen, finished, not touched | craft repo |
| P6 Mar 16+ | decided Mar 1 | — | — |

**What "inactive" concretely means — four rules, all mechanical:**
1. **No task note for that track appears in the current-week view.** Its recurring tasks are set to
   `status: none`, which the plugin honours, and are flipped back to `open` at the phase boundary.
   The point is that inactivity is enforced by what he can see, not by willpower.
2. **No hours are logged against it.** If he notices himself working on an inactive track, that is
   not free initiative — it is the signal to ask whether the phase is wrong. Either change the
   phase deliberately or stop. Drifting into a third track is precisely the failure mode:
   detailed implemental planning reverses sign across multiple goals, and six parallel tracks with
   249 tasks is the documented recipe.
3. **One exception, and only one: the floor keeps the inactive flagship warm.** During P3 the floor
   runs the flagship's reproduce command and logs what it printed. The repo never goes cold; no new
   work is done on it. This is why the floor always points at *one named artifact* per phase.
4. **A maintenance chore is not a track.** After P1, applications drop to 5/week, one 60-minute
   Monday block, pure checklist execution with no learning curve and no design decisions. It does
   not contend for the WIP cap. [judgement — the distinction is real but the line is mine]

**Future phases are one line each, never tasks.** Only the current week is ever rendered. A backlog
exerts no useful pull — the 2025 meta-analysis found no memory advantage for unfinished tasks — so
a visible total of remaining work is inert at best and discouraging at worst. There is no place in
this system that displays a task count.

---

## 7. The feedback mechanism

The identified missing piece, and the part most likely to be fudged: without it he can meet the
floor indefinitely while rehearsing what he is already good at. **It must work with zero
cooperation from anyone**, because he has contacted nobody. Four layers, ordered by how reliably
they are available.

### (a) The written standard — exists before Oct 1, or nothing else works

Three files, each **one page, five criteria, scored 0/1/2, with the observable that earns each
score written out**. Not adjectives.

- `RUBRIC-CODE.md` — e.g. *"Did a failing test exist before the implementation was claimed
  correct? 0 = no test at all. 1 = test written after the code. 2 = a failing test written
  first."* Also: did he state the complexity unprompted; did he name a failure case the problem
  did not mention; did it run first try; did he handle the mutation card without rewriting from
  scratch.
- `RUBRIC-DESIGN.md` — did he state what he traded away; did he give a number (capacity, latency
  budget, cost) rather than an adjective; did he name the thing that breaks first at 10×.
- `RUBRIC-DEFENCE.md` — did he get to the mechanism within 60 seconds; did he say "I don't know"
  where he doesn't; did he state a limit of his own design without prompting.

**These are frozen for the duration of a phase.** A standard he can edit mid-session is not a
standard. Self-review without a pre-written standard is just mood.

### (b) The machine reviewer — the primary one, not a fallback. This is a position.

Every timed session and every flagship milestone ends by running a **fixed, stored, adversarial
prompt** — `REVIEW-PROMPT.md` in the repo, never improvised — against Claude, with the relevant
rubric and the diff attached:

> *"You are a staff engineer reviewing this for production. Find the three ways it breaks under
> load, concurrency, or partial failure. Do not compliment anything. Score it against the attached
> rubric and justify every score with a specific line. If you cannot find three problems, say the
> code is too trivial to review and stop."*

He already has this, it is available at 02:00 on a Sunday, it never gets busy, and it is better
than a distracted human at the mechanical failures — which is what he needs at this stage. Its
known weakness is agreeableness; the fixed adversarial framing, the attached rubric, the
line-number requirement and the "too trivial to review" escape hatch are all there to counter it.
**Storing the prompt in the repo matters**: an improvised review prompt drifts toward flattery
week over week without anyone noticing.

### (c) Delayed self-review — Sunday, 20 minutes

The Sunday review reads **last Sunday's** work, not today's. A seven-day delay largely removes the
author's-eye problem at zero cost, and it is the only reviewer that is guaranteed to show up.
Output: one line per rubric criterion, and the **"changed my mind" field** (see §8).

### (d) Human reviewers — pursued as bounded one-off tasks, never depended on

Three specific asks, each a single task note, each with a deadline, **none of which anything else
blocks on**:

1. **Yafan Huang, CMSC828G office hours, once** (target: Feb, or the Dec gap if hours run). The ask
   is **not** "can I do research with you" — that is a high-cost question with a low reply rate.
   It is: *"Here is a two-page result from a concurrent-index experiment. Is the measurement
   methodology sound?"* A methodology question is answerable in ten minutes, flatters the
   respondent's expertise, and is the ask most likely to get a real answer. [judgement]
2. **One merged PR against a live external repo** by Jan 11 — a doc fix or small patch on something
   with recent commits. The review arrives free, from strangers with no social obligation to be
   kind. This also converts "0 stars, 0 followers, 0 OSS contributions" into a non-zero, which is
   the single cheapest profile fix available.
3. **One mock interview with a stranger** by Feb 1 (free tiers exist). One-off, booked, not recurring.

**The rule that makes this operable: if all three of (d) fail entirely, the plan does not slip by
one day.** (a)–(c) are the mechanism; (d) is upside. A design that requires a reply from a
professor he has never emailed is a design that stops in October.

---

## 8. The ramp gate

Hours rise through the ladder (25 → 34 → 41.5 → 49) **only** when all three of these hold across
**two consecutive weeks**. Attendance is not among them.

1. **Substantive completion.** Each of the two weeks closed with at least one *finished and
   closed* unit: a commit that moved a measured number, a timed session solved inside the box, or a
   results row added. "Worked on" does not qualify. Goal-gradient effects need a visible, reachable
   endpoint, so every week must end in something closed.
2. **Actual learning.** The Sunday review's **"changed my mind" field** is non-empty in both weeks
   — one thing he believed on Monday and no longer believes, written down. **If two consecutive
   reviews have an empty field, hours do not rise no matter how much was produced.** This is the
   sharpest cheap proxy available for learning versus rehearsal, and rehearsal-of-strengths is the
   named risk. [judgement — a proxy, not a measurement]
3. **Tolerable fatigue.** Floor hit ≥5 of 7 days in each week, *and* the floor was not the only
   thing done on ≥4 days of either week. Both halves matter: the first is capacity, the second
   catches "technically attended, actually collapsed."

**The trigger to lower hours** — one stage down, immediately, on **either**:
- the floor missed on **3 or more days in one week** (total, not consecutive); or
- **two consecutive weeks closing with no finished unit despite hours being logged.** This is the
  busy-but-not-shipping signature and it means difficulty outran capacity, which is the *intended*
  reading, not a moral one.

**Three properties this gate is designed to have:**
- **Attendance can only ever lower the load, never raise it.** Six twenty-minute starts is not
  evidence of readiness for more hours. That asymmetry is the whole point.
- **Lowering is automatic, pre-agreed and costs nothing.** It is written down before day one
  precisely so that taking it is compliance with the plan rather than defeat. Returning upward uses
  the same gate — there is no penalty period.
- **The ramp is earned, not scheduled.** A scheduled ramp will be missed and will then function as
  standing evidence of failure; there is no evidence base for any particular ramp rate anyway.

---

## 9. The task notes — 24 total

All live in `TaskNotes/Tasks/`. **Every one has `tags: [task, ...]`** — the plugin identifies tasks
by the literal `task` tag and nothing else. `status` ∈ `none|open|in-progress|done`, `priority` ∈
`none|low|normal|high`, `timeEstimate` is an **integer of minutes**, `recurrence` is a raw **RRULE
string**, `projects` are bare wikilink strings. Plain markdown only — the API and MCP are both off.

Canonical frontmatter for a recurring note:

```yaml
---
tags: [task, craft]
status: open
priority: high
timeEstimate: 20
recurrence: "FREQ=DAILY"
recurrence_anchor: 2026-10-01
projects: ["[[PLAN-INDEX]]"]
contexts: [desk]
---
```

### Recurring — 7

| # | Filename | R/1 | Purpose | est | RRULE |
|---|---|---|---|---|---|
| 1 | `daily-floor.md` | **R** | The 20-minute rep: run the reproduce command, write the four-field log line. The one thing that never stops. | 20 | `FREQ=DAILY` |
| 2 | `weekly-review.md` | **R** | Sunday close: score last week against the rubrics, count days-done-out-of-7 and `returned` markers, fill the "changed my mind" field, name next week's one theme. | 30 | `FREQ=WEEKLY;BYDAY=SU` |
| 3 | `timed-implement.md` | **R** | 90-minute timed build, mutation card at 60 min, no AI. Add `BYDAY=WE` in P5. | 90 | `FREQ=WEEKLY;BYDAY=SA` |
| 4 | `defend-recording.md` | **R** | Record a 10-minute spoken defence of Saturday's build; play back 3 min; score against `RUBRIC-DEFENCE.md`. | 60 | `FREQ=WEEKLY;BYDAY=SU` |
| 5 | `design-written-answer.md` | **R** | One ~600-word written system-design answer, Friday daytime, scored. | 60 | `FREQ=WEEKLY;BYDAY=FR` |
| 6 | `light-day-rep.md` | **R** | One untimed problem on each light day. Volume only. | 45 | `FREQ=WEEKLY;BYDAY=TU,WE,TH` |
| 7 | `applications-batch.md` | **R** | 5 applications, **employer careers sites only**, each logged with company + channel + date. Monday daytime. | 60 | `FREQ=WEEKLY;BYDAY=MO` |

### One-off — 17

| # | Filename | Phase | Purpose | est |
|---|---|---|---|---|
| 8 | `w1-diagnostic-run.md` | P0 · Oct 2 | The three timed blocks — coding, written design, cold-start build. | 225 |
| 9 | `w1-diagnostic-score.md` | P0 · Oct 2 | Score against the rubrics; write `DIAGNOSTIC-2026-10-02.md`; set the craft starting tier. | 45 |
| 10 | `flagship-feasibility-probe.md` | P0 · Oct 3–4 | Three numbers: index build RSS/time, oracle speed, whether concurrency is even measurable in Python. Ends by writing `FEASIBILITY-2026-10-04.md` — verdict plus the named fallback. **Hard cap 360 min.** | 360 |
| 11 | `w1-first-application.md` | P0 · Oct 4 | Patch the resume summary + skills order (remove AI tools; do not touch bullets), then submit application #1 of his life on a company careers site. | 60 |
| 12 | `resume-rebuild-swe.md` | P1 · by Oct 18 | Rewrite every bullet to lead with an engineering verb and a number. SWE emphasis. | 180 |
| 13 | `resume-variant-mlsys.md` | P1 · by Oct 25 | Second variant, ML-systems emphasis, different project ordering. Two resumes, one preparation — never one resume claiming both. | 90 |
| 14 | `findability-pass.md` | P1 · by Nov 1 | LinkedIn + GitHub profile so the recruiter-sourced channel can find him; pin the flagship repo; write real repo READMEs. | 120 |
| 15 | `flagship-scaffold.md` | P2 · by Nov 8 | Repo, one-command `make repro`, the exact-KNN oracle, the property-based acknowledgement test. Oracle before index — the baseline is built first. | 300 |
| 16 | `flagship-kill-check.md` | P2 · **Nov 16** | The kill gate: do two strategies differ measurably? Written GO / FALLBACK / STOP. | 60 |
| 17 | `flagship-measure.md` | P2 · by Nov 30 | The results table: 3+ strategies × recall / p99 / staleness, reproducible by one command. | 480 |
| 18 | `flagship-writeup.md` | P2 · by Nov 30 | README: question, baseline, method, result, **limits**. The limits section is not optional. | 120 |
| 19 | `gap-commit-letter.md` | P2 · **by Nov 30** | Pre-commit the Dec 18 – Jan 11 block in writing, with dates and sessions, *before* the trough. | 30 |
| 20 | `flagship-fault-injection.md` | P4 · Dec 26 – Jan 4 | Kill the compactor mid-merge; crash between ack and commit; assert no acknowledged insert is lost and no deleted vector resurfaces. | 600 |
| 21 | `oss-pull-request.md` | P4 · by Jan 11 | One PR against a live repo (check `pushed_at` first). Free external review; converts 0 contributions to 1. | 180 |
| 22 | `mock-interview-stranger.md` | P5 · by Feb 1 | One mock with a stranger. | 90 |
| 23 | `methodology-ask-huang.md` | P5 · by Feb 15 | Office hours, methodology question only, two-page result in hand. Nothing blocks on the reply. | 45 |
| 24 | `plan-phase6-decision.md` | P6 · **Mar 1** | The only P6 note that exists. Decide March–May from the funnel data, then write at most 4 more notes. | 60 |

That is **7 recurring + 17 one-off = 24 task notes**, inside the 15–25 ceiling.

**Not task notes, and therefore not counted** — created before Oct 1 by the builder, never by him:
`PLAN-INDEX.md`, `LOG.md` (with the miss-recovery rule in its header), `RUBRIC-CODE.md`,
`RUBRIC-DESIGN.md`, `RUBRIC-DEFENCE.md`, `REVIEW-PROMPT.md`, `MUTATION-CARDS.md`. The four existing
`.base` kanban views in `TaskNotes/Views/` are reused, not recreated.

---

## 10. What I would cut first, ranked

Cut from the top. Each line is a real deletion, not a deferral.

1. **`light-day-rep.md`** (135 min/wk) — lowest marginal value per minute, and Tue/Wed/Thu are the
   days that break first anyway. Cutting it makes the light days genuinely light, which protects
   the floor.
2. **`design-written-answer.md` → biweekly** (saves 30 min/wk) — written design is the one piece
   his coursework partially exercises, so it is the most redundant.
3. **`resume-variant-mlsys.md`** — ship one resume. Cutting the variant also drives dual-identity
   risk to zero, so this cut *improves* the plan on one axis.
4. **`methodology-ask-huang.md`** — depends entirely on another person's behaviour, with no
   guaranteed return and a real cost in dread.
5. **`oss-pull-request.md`** — genuine value (0 → 1 contributions) but the most externally blocked
   and the easiest to stall on indefinitely.
6. **`flagship-fault-injection.md`** — the Dec-gap hardening. Painful to cut because it is the most
   ML-systems-flavoured piece, but the flagship is **complete and defensible with measurement
   alone**. This is the largest single block of hours available (600 min) and it is cuttable
   without breaking the artifact.
7. **`defend-recording.md` → 15 minutes folded into `weekly-review.md`** — keep the recording, drop
   the scored playback.
8. **`findability-pass.md`** — real, but its payoff is a channel he cannot control.

**Never cut, in any circumstance — these four *are* the plan:**
`daily-floor.md` · `weekly-review.md` · `timed-implement.md` · `applications-batch.md`.

Everything above them is elaboration on those four. If the plan degrades to only those four plus
the floor pointing at a half-finished flagship, it is still a functioning plan — and still
strictly better than v1, which had 249 tasks and an execution rate of zero.

---

## Where I expect to disagree with Codex

Recorded now, before seeing its draft, so the reconciliation is honest:

1. **P1 before P2** — applications start in week 1–3, *before* the flagship exists. I expect Codex
   to build first and apply later. I think that spends open reqs to buy weeks.
2. **The flagship domain** — concurrent vector index, not LLM inference serving. My reason is the
   seminar-topic collision (§4.0), which is checkable.
3. **The machine reviewer is primary, not a fallback** (§7b). I expect a hedge toward "find a human
   mentor." He has contacted nobody and the plan cannot depend on a reply.
4. **Attendance may only lower hours, never raise them** (§8). This is a stronger asymmetry than a
   ramp gate usually gets.
5. **The floor runs a command and may report a failure as success.** Most floors are "open the
   file"; mine requires the artifact to actually execute.
