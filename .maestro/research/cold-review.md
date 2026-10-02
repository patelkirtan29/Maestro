# Cold review — PLAN / LEARN / TaskNotes

Reviewer context: none. Read `PLAN/` (16 notes), `LEARN/` (11 notes), `TaskNotes/Tasks/` (21 notes) only.

---

## Verdict

This is a good plan with a broken execution layer bolted to it. The `PLAN/` folder is disciplined, internally near-consistent, and its mechanisms (the floor, the WIP cap, the attendance-asymmetric ramp gate, the log-not-backlog rule) are real countermeasures to a named failure, not decoration. `LEARN/` is short, dense and unusually honest — `SOURCES.md` alone is worth more than most of what it replaces. But `TaskNotes/Tasks/` was written against a **different, earlier version of Friday Oct 2** and was never reconciled: the task notes and the plan notes disagree on the diagnostic's length, structure, blocks, scoring rubric, output filename, and which day the resume and probe happen on. He cannot open both and act. Worse, the one task formally blocking the diagnostic (`TASK-REVIEW-PROMPT-SETUP`) tells him to write three files, one of which already exists in `PLAN/` and two of which the plan replaced. Layered on top: the two-preceding-days blackout rule was never cross-checked against the task calendar, so at least three scheduled tasks land on days the plan says have no hours; the P1 application rate is arithmetically short of the P1 exit condition by ~40%; a "seeded list" of coding problems is referenced three times and does not exist; and the 32 h/week capacity is backed by roughly 10–25 h/week of actually-defined work. The flagship is achievable, but not as currently scoped, and its stated fallback would produce a measurement that means nothing.

---

## 1. Could he start on Oct 2 using only these files?

**The next 20 minutes: no.** `START-HERE` §3 says do the floor, and the floor's first two minutes are "open the current acceptance failure — the specific thing that is not yet passing." On Oct 2 nothing has been written, no repo exists, there is no acceptance failure. Saturday's floor is defined (`WEEK-01`: "run yesterday's reproduce command"); Friday's is not defined anywhere. And `WEEK-01`'s Friday table — the day-by-day note `START-HERE` §4 sends him to — **contains no floor block at all**. Sat and Sun both list it explicitly; Friday starts cold at 09:30 with Diagnostic Block A. So the first day of an eight-month plan built around a daily minimum omits the daily minimum, and the one version of it that does apply is undefined. He resolves this in 90 seconds by skipping it, but it is the plan's own load-bearing ritual failing on day one.

**The next 5 hours: no — he stalls at 09:30, before writing a line.** Three independent blockers fire at once:

**(a) Two irreconcilable schedules for the same morning.** He has `PLAN/WEEK-01.md` and `TaskNotes/Tasks/TASK-DIAGNOSTIC-WEEK1.md`, both dated Oct 2, and they are different exercises:

| | `WEEK-01` / `DIAGNOSTIC` | `TASK-DIAGNOSTIC-WEEK1` |
|---|---|---|
| Coding | Block A 35 min (map/queue) + Block B 25 min (bounded queue + tests) | one 90-min block, three problems, easy/medium/hard |
| Explain aloud | Block C, 15 min, recorded | **absent** |
| Written design | 30 min, ~500 words | 45 min, ~600 words |
| Cold-start queue | — | 13:30–15:00, 90 min, FIFO under 4 producers |
| Scored against | the 12-row /36 table in `DIAGNOSTIC` — `WEEK-01` says explicitly **"not [[RUBRICS]]"** | "the frozen rubrics" (i.e. `RUBRICS`) |
| Output | "three scores"? `WEEK-01` says /36 total + minutes-to-first-code + 3 sentences + tier | "three scores, three sentences, one line naming the starting tier" |
| Total | 165 min | 270 min (`timeEstimate: 270`) |

The task note also occupies **13:30–16:00**, colliding head-on with `WEEK-01`'s 13:30–14:30 resume, 14:35–15:05 contract, 15:10–15:40 probe. Both are `status: open`, both `scheduled: 2026-10-02`. TaskNotes is the thing that surfaces in his today-view. This is the stall.

**(b) The diagnostic is formally blocked by a stale task with no time budget.** `TASK-DIAGNOSTIC-WEEK1` carries `blockedBy: [[TASK-REVIEW-PROMPT-SETUP]]`, which is itself `scheduled: 2026-10-02`, `timeEstimate: 45`. `WEEK-01`'s Friday has no slot for it. And its content is obsolete: it says "Write REVIEW-PROMPT.md" — `PLAN/REVIEW-PROMPT.md` already exists, finished — and "Write RUBRIC-CODE.md and RUBRIC-DESIGN.md", two files referenced nowhere else in the vault, superseded by `PLAN/RUBRICS.md`. A dependency edge from the most important task of week 1 to a task that should have been deleted.

**(c) There are no problems to solve.** `TASK-DIAGNOSTIC-WEEK1`: "three unseen problems … **chosen by seed from a list he did not pick**." `TASK-TIMED-ATTEMPT-BLOCK`: "Problem chosen by a seed from **a list he did not curate**." `TASK-P6-EXIT-TRANSFER`: "Pick the first unfamiliar problem from **the seeded list**." No such list exists in `PLAN/`, `LEARN/` or `SOURCES.md`, and no procedure for building one is given. `DIAGNOSTIC.md` meanwhile says "**Pick** problems you have not seen" — he picks — which directly contradicts the "did not pick" constraint and is also self-defeating, since selecting an unseen problem requires surveying problems.

So: 09:30 Friday, timer running, no problem set, two conflicting scripts, one bogus blocker. The only recoverable path is to ignore TaskNotes entirely and run `WEEK-01` — which is the right answer, and nothing in the vault tells him that.

Secondary stall at 11:35: `WEEK-01` requires "one line naming the **starting tier** for `TRACK-CODING-AND-DESIGN`". `TRACK-CODING-AND-DESIGN` says "start at the **hardest tier where diagnostic accuracy was ≥ 50%**". The diagnostic has no tiers, produces no per-tier accuracy, and returns a /36 with three bands. The rule cannot be executed against the instrument that is supposed to feed it. The tier is then "a number in `LOG`" that moves by a 4-of-5 / 3-consecutive rule — a whole mechanism resting on a quantity nothing defines.

---

## 2. What is missing and needed

**Missing and needed:**

1. **A problem source.** The single highest-frequency dependency in the vault (3 task notes, the diagnostic, the weekly A-block, P6's exit) and it is not named once. One line — a book, a repo, a site, a seeding rule — unblocks Oct 2.
2. **A tier ladder.** Either define 3–4 named tiers with example problems, or delete the tier mechanism and its move-up/move-down rules from `TRACK-CODING-AND-DESIGN`. As written it is an unexecutable rule that will be quietly abandoned in week two, which is how plans start rotting.
3. **The flagship's implementation language, decided.** `TRACK-CODING-AND-DESIGN` declares TypeScript/JS and says "the flagship's implementation language is a **separate** decision and does not change this one." The probe is a "NumPy classifier" — Python. So the hardest, longest, most concurrency-sensitive component of an eight-month plan gets built in his *second* language, and the plan disposes of that in one sentence while elsewhere insisting "there is no language-learning track". Either commit to Python and say so, with the cost acknowledged, or drop NumPy.
4. **Machine-noise controls for the 8 GB Mac.** The plan sets a 15% throughput-variation threshold and a P3 exit of "reproducible latency/throughput/memory", on a fanless-or-thermally-limited consumer laptop with asymmetric E/P cores and no usable core pinning on macOS. `LEARN-MEASUREMENT` names E/P core scheduling once and prescribes nothing. Needed: AC power, Low Power Mode off, no other apps, `OMP_NUM_THREADS`/`VECLIB_MAXIMUM_THREADS` pinned and recorded, long windows, median-of-N. `TRACK-ML-SYSTEMS` §4 mentions pinning BLAS threads — it should be a hard precondition of every run, not a study topic.
5. **What a week looks like after Oct 4.** `WEEK-01` is the only day-level note. From Oct 5 he has a phase objective ("applications flowing through the right channel"), a weekly cadence A–E, and one recurring TU/TH/SA task. Against a 32 h/week base that leaves ~17 h/week unassigned in P1. Not a schedule — a gap.
6. **A rule for what the ramp gate does in short weeks.** See §4.

**Missing and correctly omitted** — these are deliberate and right:
- **No DSA curriculum.** Stated three times, with the reason (it waits on the measurement). Correct. The absence of a *tier ladder* is a different, accidental gap.
- **No company target list.** `WHAT-WE-BUILT` argues it: v1's list was mostly `[UNVERIFIED]` guesses. The P1 channel rule does the work. Right call.
- **No coursework tasks.** Enforced in five separate notes. Right.
- **No human-reviewer dependency.** `HUMAN-ASKS` is genuinely optional and `REVIEW-PROMPT` is genuinely the primary reviewer. One crack: `RUBRICS` P6 row 7 — "**The reviewer changes one requirement partway through**" — is the pass-critical row of the phase whose exit gates the whole plan. `TRACK-CODING-AND-DESIGN` §D resolves it (the machine reviewer issues the change), so it holds, but it holds by one sentence in a note P6 does not link.
- **No v1 material.** Correct, and enforced.

---

## 3. What is here that should not be

- **`TASK-REVIEW-PROMPT-SETUP` — delete.** Obsolete, instructs him to author files that exist or were superseded, and blocks the diagnostic.
- **`TaskNotes/Tasks/TASK-DIAGNOSTIC-WEEK1` — delete or rewrite to a pointer.** It is a stale draft of Friday that actively fights `WEEK-01`.
- **The seven `TASK-P*-EXIT-*` notes — cut to one.** Each is ~29 lines restating the exit condition already in `PHASES` (table), `RUBRICS` (satisfactory line), `WIP-CAP` (phase table), and the relevant track note. Five copies of the same sentence. They exist so the phase table has a checkbox; they carry no information a reader cannot get from `PHASES`. They are also the clearest instance of "quantity performing thoroughness" — they are what gets the task count from 14 to 21, and `WIP-CAP`'s ceiling is "15–25 task notes", so they are literally padding the plan into its own stated range.
- **`LEARN-AGENTS-AND-EVALS` — delete.** Its own first line indicts it: "**Named in the original brief, missing from the rest of the build.**" It is referenced by no phase, no track, no task, no rubric row. Its "open it when" is "an agent or eval question appears in an interview" — i.e. never, on this plan's schedule. It is high-quality writing in service of nothing. (`LEARN-SYSTEMS-DEPTH` is in the same position but earns its place: `TRACK-CODING-AND-DESIGN` §C runs weekly design prompts and `LEARN-CASE-STUDIES` explicitly leans on it.)
- **`WHAT-WE-BUILT` — trim hard or archive.** It is a build-record and rationale doc for a plan that already explains its own mechanisms inline (`WIP-CAP` carries its own Dalton & Spiller citation, `LOG` carries its own d=.40 citation, `THE-FLOOR` carries its own reasoning). It also **states its own inventory wrong**: "14 notes in `PLAN/`" — the table beneath it lists 16, and there are 16 on disk. A note whose job is to be the record of what exists, miscounting what exists.
- **The three-way duplication of the Sunday review.** `LOG.md` has a 9-field template, `TASK-REVIEW-WEEKLY-SUNDAY` has a 6-line spec (dropping "changed my mind" to a sub-clause, dropping rubric scores and hours-logged entirely), and `WEEK-01` Oct 4 asks for "3 lines". Three specs, two durations (30 min in `LOG`, 45 in the task). One should survive.
- **Over-engineering, specifically:** `LOG.md`'s "format contract" is 9 numbered rules governing a 4-field pipe-delimited line, justified as staying "parseable by eye and by script a year from now" — for a file nobody will script. Rules 1–4 and 8 would do.

**What is not over-engineered, checked:** `SOURCES.md` looks like padding and is the opposite — it carries a rejected list with file/test counts and a push-date-vs-last-commit trap, and explicitly flags what it could not verify (Reddit 403, `[UNVERIFIED]` blog). `LEARN-CASE-STUDIES` is directly consumed by `TRACK-CODING-AND-DESIGN` §C as design prompts. `LEARN/` is 15,300 words across 11 notes — against v1's 185,000. The restraint is real.

---

## 4. Where the plan contradicts itself

Ordered by how much damage each does.

**A. TaskNotes vs PLAN on week 1 — the whole table in §1(a), plus:**
- **Output filename.** `WEEK-01` defines week-1 success as two files, one of them `FEASIBILITY-2026-10-03.md`. `TASK-FEASIBILITY-PROBE-SCHEDULER` says `FEASIBILITY-2026-10-04.md`, three times, and `TASK-FEASIBILITY-FALLBACK-OCT11` and `TASK-P0-EXIT-BASELINE` both chase the Oct 4 name. The success criterion and the artifact disagree on their own filename.
- **Probe day and size.** `WEEK-01`: entire probe on **Sat Oct 3**, ~4 h 45 m of the 7 h gate; **Oct 4 is floor-only plus the application**. `TASK-FEASIBILITY-PROBE-SCHEDULER`: `timeEstimate: 420` (7 h), `scheduled: 2026-10-03`, `due: 2026-10-04`, "hard cap 7 hours total **across Oct 3–4**". The task spends Sunday that `WEEK-01` reserves.
- **Resume patch.** `WEEK-01`: **Fri Oct 2, 13:30–14:30, 60 min**. `TASK-RESUME-TOP-PATCH`: `scheduled: 2026-10-04`, `timeEstimate: 30`. `TASK-FIRST-APPLICATION` compounds it — "goes out with the patched resume **from earlier today**" — which is only true under the task calendar, not `WEEK-01`'s. `LEARN-INDEX` independently says open `RESUME-POSITIONING` "before the **Oct 4** resume patch". Two days, two durations, three notes.

**B. WIP-CAP's P0 row is false.** `WIP-CAP`: P0 active = **Coding and design**; inactive = **ML systems, Packaging**. `TRACK-CODING-AND-DESIGN` agrees: P0, "the **only** active track". But P0's exit condition (`PHASES`, `RUBRICS`, `TASK-P0-EXIT-BASELINE`) is four items, **two of which are Packaging** — resume patched, first application sent — and a third is the ML-systems feasibility verdict. `WEEK-01` spends 90 minutes of an 11-hour week on Packaging. The carve-out for the probe is explicit and defensible ("a hard-capped probe with a written verdict is a measurement, not an open workstream"); there is **no** equivalent carve-out for Packaging, and none is possible, because sending applications is the definition of that track. P0 runs three streams under a two-stream cap and the cap table says otherwise.

**C. "Replacement hours" exist and do not exist.** `CAPACITY-AND-RAMP`, bolded: "**No replacement hours.** Those hours are not moved to the weekend, not added to the following week, and not owed anywhere." `TRACK-CODING-AND-DESIGN`, parallel-algorithms table, P4: "Scan, sort, work stealing — The substantive block, **inside the replacement hours**." A whole content block scheduled into a bucket the capacity note abolishes by name.

**D. The two-preceding-days rule was never run against the task calendar.** It says the two days before each blackout are floor-only: the floor applies, **the scheduled hours do not**. Then:
- `TASK-DEC-BLOCK-PRECOMMIT`: `scheduled: 2026-11-30`, 30 min of writing. Nov 30 is two days before the Dec 2 blackout → floor-only. And writing a pre-commitment is not floor-qualifying work (the floor requires a diff, a test, a failing example or a timed solution; `THE-FLOOR` explicitly excludes planning-shaped work). `PHASES`, `WIP-CAP` and `RUBRICS` all repeat "pre-commit it in writing by **Nov 30**" — four notes naming a date the capacity rule empties.
- `TASK-P2-EXIT-BUILD`: `scheduled: 2026-12-16`, 45 min, reasoning "Checked on Dec 16 because Dec 17 is a blackout." Dec 16 is one of the two days before Dec 17 → also floor-only. The workaround lands on a day the rule already closed.
- `TASK-TIMED-ATTEMPT-BLOCK` recurs TU/TH/SA from **Oct 6** — two days before the Oct 7 blackout, floor-only. The first instance of the core weekly practice unit is unrunnable.

**E. P1's application rate cannot reach P1's exit condition.** Exit: **20+** applications, Oct 12 – Nov 1. `TASK-APPLICATION-BATCH-P1`: "Rate: roughly **1 per weekday**, not a Sunday batch of 20." Oct 12 – Nov 1 holds 15 weekdays; Oct 20 is a blackout → 14; Oct 16 and Oct 19 are floor-only under rule D → **12 usable weekdays**. One per weekday yields 12 against a target of 20 — short by 40%, and the note's own "blackout days Oct 18 and Oct 20 are skipped with no make-up" shows the author checked the blackouts and not the arithmetic. (Also: `WEEK-01` carves applications out of the floor-only rule as "packaging, not training time" — but only for Oct 4, as a one-off. If that carve-out is general, say so in `CAPACITY-AND-RAMP` and the count becomes 14, still short.)

**F. The ramp gate breaks in short weeks, in both directions.** Raise requires "floor hit **≥5 of 7 days** in each week". Lower is automatic on "the floor missed on **3 or more days in one week**". Neither says whether blackout days count in the denominator. `LOG`'s review block says "Floor days: N of 7 (blackout/exempt days: N — **not counted either way**)", which is not a rule, it is a shrug. Consequences:
- Week of **Dec 14–20**: Dec 15, 16 floor-only (floor owed), Dec 17 blackout, Dec 18–20 full stop. At most **4 eligible floor days of 7**. The raise gate is mathematically unreachable regardless of performance.
- Week of **Dec 21–27**: Dec 21–25 is the full stop, no floor owed. Five days with no floor line. Read naively, the automatic *lower* trigger (3+ missed floors) fires on the week the plan **ordered** him to rest — converting compliance into a demotion. That is precisely the failure the full stop was designed to prevent, re-entering through the gate.
- Also unresolvable: `CAPACITY-AND-RAMP` requires "the floor was **not** the only thing done on ≥4 days of either week" while `LOG` phrases the same condition as "**without** the floor being the only thing done on ≥4 days" and the review block asks "was the floor the only thing done on **more than 3** days?". These three happen to coincide at 7 eligible days and diverge at 4.

**G. Dec 21 – Jan 3 is simultaneously zero hours and 20–25 h/week.** `PHASES`: "Dec 21 – Jan 3 runs at a reduced 20–25 h/week once work resumes on Dec 26." `CAPACITY-AND-RAMP` repeats it verbatim. But Dec 21–25 is inside the full stop: no floor, no hours. The window should read Dec 26 – Jan 3. `TASK-DEC-BLOCK-PRECOMMIT` inherits it ("20-25 per week over Dec 21 - Jan 3") and its title compounds the error: "Pre-commit the **Dec 18 - Jan 11** block", merging the full stop and P3 into one object, which `WHAT-WE-BUILT` then repeats in its task inventory. Everywhere else the full stop is Dec 18–25 and P3 is Dec 26 – Jan 11.

**H. P2's active-track count.** `TASK-SCHEDULER-SINGLE-REQUEST`: "**Only one active track this phase.**" `WIP-CAP` P2: ML systems **+** Coding and design. `TRACK-CODING-AND-DESIGN` P2: "A and B only" — reduced, not inactive.

**I. Hours promised vs work defined.** The fall base is 32 h/week and the ramp climbs toward a 50 h/week cap. `TRACK-CODING-AND-DESIGN`'s full cadence totals 9 h 45 m. In **P1** (Oct 12 – Nov 1) ML systems is inactive, so defined work is ~9 h 45 m coding + ~1 per weekday of applications ≈ **12 h against 32**. In **P2** the single flagship task carries `timeEstimate: 1800` = **30 h** across Nov 9 – Dec 16, a window holding ~152 h of scheduled capacity (~120 h of it ML). In **P6** ML is frozen and the plan describes three timed sessions plus two exercises against spring capacity that `PHASES` says is the densest of the year. The ramp gate is a carefully-built mechanism for earning hours the plan has nothing to spend on — and 30 h is a serious underestimate for a service, worker, bounded queue, admission control, expiry, shutdown, load generator and a full invariant suite, written by someone who has not built one.

**Minor, checked and consistent (credit where due):** the blackout list is identical in all four notes that state it. The no-streak rule holds in all five notes that mention it. `PHASES`, `RUBRICS`, `WIP-CAP` and the seven exit tasks agree on every phase date boundary. The floor's 2/15/3 split, anchor, what-counts list and 10-minute return are stated identically in `START-HERE`, `THE-FLOOR` and `TASK-FLOOR-DAILY-REP`. The five flagship invariants appear identically in `FLAGSHIP`, `RUBRICS` P2 and `TASK-SCHEDULER-CONTRACT-WRITTEN`. That is real discipline; it makes the TaskNotes drift look like a one-time reconciliation failure rather than general sloppiness.

---

## 5. Is the flagship achievable?

**Position: the correctness half is achievable and the measurement half, as scoped, is not — for reasons of instrument validity, not laptop RAM.**

**What is fine.** The 8 GB constraint is the wrong thing to worry about. A fixed-weight NumPy classifier, a bounded queue, an asyncio service and an open-loop generator will sit far under 1 GB; the <1 GB / no-swap thresholds will pass on Oct 3 almost trivially. P2 is a correctness phase with no performance requirement, and ~120 h of ML capacity across Nov 2 – Dec 17 is enough for a competent fullstack engineer to build a service with a bounded queue, admission control, expiry and a deterministic-stub failure suite. Two years of Express/Nest work is genuine preparation for request lifecycle, backpressure and shutdown semantics. **P2 will land.**

**What will not.** Three specific problems:

1. **The tiny model destroys the question.** The flagship asks when microbatching improves *sustainable throughput* under a latency budget. With a "tiny fixed-weight NumPy classifier", per-request compute is on the order of microseconds while Python function-call, asyncio-scheduling and queue-handoff overhead is tens of microseconds. Batching will show a large, clean win — and it will be a measurement of **Python interpreter overhead amortisation**, not of the batching trade. The queueing reason (`RUBRICS` P4 row 3) will be "per-request overhead dominates", which is a statement about CPython, not about inference. Nothing in `FLAGSHIP`, `TRACK-ML-SYSTEMS` or `LEARN-MEASUREMENT` names this threat, and it is the one that decides whether the artifact says anything.
2. **The stated fallback is worse than the problem.** `TASK-FEASIBILITY-FALLBACK-OCT11` lists as a candidate simplification: "**replace the model call with a fixed-cost sleep**." A sleep consumes no CPU, contends for nothing, and has zero service-time variance — so batching under a sleep-based worker measures nothing at all and would produce a confidently favourable result with no physical content. This contradicts `FLAGSHIP`'s own insistence that a result obtained by making things look good scores `0`. That option must be struck.
3. **Reproducibility on this machine.** P3's exit is "repeated runs produce reproducible latency/throughput/memory" and the 15% stability threshold is declared in force "for the life of the repo". On an Apple Silicon laptop with E/P core migration, thermal management and no reliable core affinity, holding p99 within 15% across runs requires controls the vault never prescribes. This is the threshold most likely to fail repeatedly and silently eat P3's 17 days.

Add the language risk (§2.3): the highest-concurrency, highest-measurement-rigour component of the plan gets written in his second language.

**What I would cut, to make it land:**
- **Fix the workload before anything else.** Replace "tiny classifier" with a synthetic worker whose per-request service time is *tunable and non-trivial* — a matmul sized so one request costs ~1–5 ms — and make service-time variability (CV²) an explicit sweep parameter. `TRACK-ML-SYSTEMS` already names CV² as "the term that actually drives queueing delay"; make it a knob, not a reading. This costs nothing and converts the result from an artifact of CPython into an answer to the stated question.
- **Cut the two-parameter sweep to one.** `TRACK-ML-SYSTEMS` §1 asks for "`max_batch_size` and `max_wait` as a two-parameter family, and the sweep over both". Fix `max_batch_size` at 2–3 values and sweep `max_wait` only. A 2-D sweep with 10⁴–10⁵ completions per cell, at 3+ repeats per cell (P3 row 1), on one laptop, is many hours of wall clock spent on cells that will not appear in the report.
- **Cut the parallel-algorithms component entirely.** It is spread across all seven phases in `TRACK-CODING-AND-DESIGN`, it is scheduled partly into "replacement hours" that do not exist (§4C), and its P0 slice is a 10-minute GIL question inside an already-capped 7-hour gate. It is the plan's third track wearing a costume, in a vault whose central mechanism is a two-track cap.
- **Cut P6's second implement-and-defend to one**, or accept that P6 slips. Two full exercises (2 h 30 m each plus review) plus "three timed sessions/week, two back-to-back" plus interviews plus a course, in 47 days, with `RUBRICS` P6 requiring 21+/27 with row 7 at 3 and no row at 0 — that is a demanding bar applied twice at the most distracted point of the year.

Keep: the five invariants, the open-loop generator, lateness reporting, rejections-beside-latency, the negative-result clause. Those are what make it credible and they cost little.

---

## 6. The single highest-value change, and the single deletion

**Highest-value change: reconcile `TaskNotes/Tasks/` to `PLAN/`, and put one line in `START-HERE` naming which wins.**

Every §1 stall and half of §4 comes from the same root: TaskNotes encodes a superseded draft and `START-HERE` never says which surface is authoritative. Concretely — delete `TASK-REVIEW-PROMPT-SETUP` and its `blockedBy` edge; reduce `TASK-DIAGNOSTIC-WEEK1` to a pointer at `PLAN/WEEK-01.md` and `PLAN/DIAGNOSTIC.md`; move the resume patch to Oct 2 / 60 min; settle the probe on Oct 3 with the filename `FEASIBILITY-2026-10-03.md`; move `TASK-TIMED-ATTEMPT-BLOCK`'s anchor off Oct 6, `TASK-DEC-BLOCK-PRECOMMIT` off Nov 30, `TASK-P2-EXIT-BUILD` off Dec 16; raise P1's rate to ~2/weekday; and add to `START-HERE`: *"`PLAN/` is authoritative. A task note that disagrees with it is stale — fix the task note."* This is perhaps two hours of work and it is the difference between a plan he can run on Oct 2 and a plan he abandons on Oct 2 — which, per `WHAT-WE-BUILT`, is exactly how v1 died, in exactly this week.

(Second, if there is room for one more: name the problem source. One line.)

**Single deletion: the seven `TASK-P*-EXIT-*` notes** — 203 lines restating exit conditions that `PHASES` already holds in one table, `RUBRICS` restates as a "Satisfactory =" line, and `WIP-CAP` restates a third time. They are the only thing in the vault that exists purely to make the plan look complete: they are what carries the task count into `WIP-CAP`'s own stated 15–25 range, and seven of the twenty-one tasks are copies of a table. Replace all seven with one recurring "phase exit check — read the row in `PHASES`, write one paragraph in `LOG`" task. If only one file may go instead, delete `LEARN-AGENTS-AND-EVALS`, which tells you in its own first sentence that it belongs to a brief and not to this plan.

---

## Prioritised change list

| # | Change | Why | Cost |
|---|---|---|---|
| 1 | Reconcile TaskNotes to PLAN; add "PLAN/ is authoritative" to `START-HERE` | Unblocks Oct 2; kills ~8 contradictions at the root | ~2 h |
| 2 | Delete `TASK-REVIEW-PROMPT-SETUP` and the `blockedBy` edge on the diagnostic | A stale task formally blocks day one | 2 min |
| 3 | Name the problem source for timed attempts; delete "seed from a list he did not pick" or define the list | Referenced 4×, exists 0× | 10 min |
| 4 | Add a floor block to `WEEK-01`'s Friday, and define what Oct 2's floor opens on | The daily minimum is undefined on day one | 10 min |
| 5 | Define the tier ladder, or delete tiers from `TRACK-CODING-AND-DESIGN` | An unexecutable rule feeding a scored mechanism | 20 min |
| 6 | State how blackout/full-stop days count in the ramp gate — eligible days, not calendar days | Otherwise the full stop auto-demotes him in the Dec 21 week | 15 min |
| 7 | Replace the tiny classifier with a tunable ~1–5 ms synthetic worker; strike "fixed-cost sleep" from the fallback list | Decides whether the flagship answers its own question | 30 min to decide |
| 8 | Move Nov 30 / Dec 16 / Oct 6 task dates off floor-only days; raise P1 to ~2 applications/weekday | Four scheduled tasks currently land on days with no hours; P1 misses its own exit by 40% | 20 min |
| 9 | Fix P0's row in `WIP-CAP` — Packaging is active in P0 | The cap table misstates the phase it is describing | 5 min |
| 10 | Fix "Dec 21 – Jan 3" → "Dec 26 – Jan 3" in `PHASES`, `CAPACITY-AND-RAMP`, `TASK-DEC-BLOCK-PRECOMMIT` | Zero hours and 20–25 h/week over the same five days | 5 min |
| 11 | Delete "inside the replacement hours" from `TRACK-CODING-AND-DESIGN` | Cites a bucket `CAPACITY-AND-RAMP` abolishes by name | 2 min |
| 12 | Collapse the seven phase-exit tasks into one recurring task | 203 lines of restatement; pads the task count into its own ceiling | 20 min |
| 13 | Cut the 2-D sweep to 1-D; cut parallel algorithms; cut P6 to one implement-and-defend | Scope that will not survive contact with one laptop and one spring | decision only |
| 14 | Write the 8 GB run-hygiene preconditions into `FLAGSHIP` (AC power, thread pinning, no Low Power Mode, median-of-N) | P3's exit depends on them and nothing prescribes them | 20 min |
| 15 | Delete `LEARN-AGENTS-AND-EVALS`; pick one Sunday-review spec of the three; trim `WHAT-WE-BUILT` (and fix "14 notes" → 16) | Unused, duplicated, and a build record that miscounts the build | 30 min |
