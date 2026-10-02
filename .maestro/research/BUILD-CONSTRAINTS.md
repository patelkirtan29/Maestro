# Build constraints — v2 training plan (authoritative, 2026-09-29)

## Deliverable
A **training plan** — what to practise, build and study, week by week, starting **2026-10-01**.
NOT career-services research, NOT employer mapping, NOT company lists. Those are out of scope
(the owner corrected this twice).

## Who
Kirtan Patel. GWU MS Computer Science, **3rd of 4 semesters**, graduating **~May 2027**.
Focus on transcript: "Machine Intelligence and Cognition". GPA 3.47.
Bachelor's: Gujarat Technological University, 2019-2023.
**2 years professional software development — Shaligram Infotech, Ahmedabad, India, 02/2023-04/2025.**
Application-layer fullstack: Nest, Next, React, Angular, Express, Postgres, Mongo, AWS.
**No US work history. No Summer 2026 internship.** F-1, will need H-1B sponsorship.

## THE HORIZON IS ~8 MONTHS, NOT 18
Sept 2026 -> May 2027. Fall term ends ~Dec 17. Do not write a 40-week plan.

## Capacity and load shape
- Starts **30-35 h/week**, ramps up, **hard cap 50 h/week**. Difficulty ramps with hours.
- **Heavy days: Mon, Fri, Sat, Sun.** Light days: Tue, Wed, Thu.
- **Only Sat and Sun have free evenings.** Mon and Wed evenings have a reading report due 10pm.
  Friday evening is class 7:10-9:40pm. So Mon and Fri deep work is DAYTIME only.
- **Spring 2027 = only ONE course** -> capacity opens up; back-load the ramp into spring.
- **Coursework generates NO tasks.** It only shapes daily load. Absolutely out of scope.
- Blackout (prep ~0): **Oct 1, Oct 7, Oct 18, Oct 20, Nov 17, Dec 2, Dec 3, Dec 8, Dec 10, Dec 17.**
  Two days before each: daily floor only. Cloud midterm/final + Networks final TBD.
- Fall classes (context only, never a task): CMSC828G Tue+Thu 2:00-3:15 (UMD, Yafan Huang);
  CSCI 6431 Wed 3:30-6:00 (GWU, Tim Wood); CSCI 6907 Fri 7:10-9:40 (GWU).

## Direction: ~2/3 ML-systems, ~1/3 shared
Explicitly a design choice, not a research finding. Rationale: ML-systems depth is the
**unevidenced** part; the fullstack credential is real but private, application-layer, and
non-US. Do NOT reason from "SWE is already bought" — that was withdrawn.
- Target identity: **ONE** identity — backend/platform engineer with ML-systems depth.
  Dual-*identity* on one resume is the fatal failure mode; dual-targeting is fine.
- **Research Scientist is NOT a dependable spring-2027 target** (needs original ML
  contributions + independent research capability). **ML Systems / AI Infrastructure /
  ML Engineering IS credible**, conditional on demonstrating the skills.
- Do NOT promise "ML expert by spring 2027". The defensible claim is "strong systems engineer
  with demonstrable ML-systems depth".

## Hard compute constraint
**Apple Silicon Mac, 8 GB RAM. This is the only compute.** No cluster, no GPU, no credits.
=> Rules out distributed training work (AxoNN etc.) and any meaningful local LLM.
=> The flagship MUST be CPU-feasible: concurrency, fault injection, distributed correctness,
   measurement, with models stubbed/mocked or tiny. A bounded feasibility check comes FIRST.

## Starting state
- **Has never applied.** No applications out. 2027-titled postings spiked Aug 2026, peaked
  ISO week 33, then fell ~68%. It is now week 40 — the densest window has passed, so
  resume/packaging cannot wait behind a semester of study.
- **Coding: "knowledge of things but not practised."** => Week 1 takes a TIMED DIAGNOSTIC
  before any curriculum is written. "Advanced" describes background, not current performance.
- Resume exists (`~/Downloads/k_resume.pdf`) but **reads as a data analyst** — summary leads
  with PCA/Pearson/normality testing; professional bullets lead with "Authored technical
  documentation" and "Coordinated across teams"; lists AI tools (Claude, ChatGPT, Copilot) as skills.
- GitHub `patelkirtan29`: 15 repos, **0 stars, 0 followers, no OSS contributions.** Several
  recent repos are a single `feat: initial commit` — the same non-completion pattern that
  killed v1. Argues for ONE artifact taken to completion.
- Has **not** contacted Yafan Huang / Abhinav Bhatele about research.
- Daily availability **varies** -> anchor the floor to an existing daily event, NOT a clock time.

## Evidence that must shape the design (from 4 verified research reports on disk)
1. **Dalton & Spiller 2012 (JCR 39:600-614): detailed implemental planning REVERSES SIGN across
   multiple goals** — it surfaces execution difficulty, undermines commitment, reduces success.
   v1's six parallel tracks + 249 tasks is the documented failure recipe. => **WIP cap: 1-2
   ACTIVE tracks at a time.**
2. **Milkman et al. 2021 (Nature), 54 interventions / 61,293 people: the best-performing one
   REWARDED RETURNING AFTER A MISSED SESSION.** Only 8% of interventions persisted past 4 weeks.
   => **No consecutive-day counter anywhere. No streaks. Returning is the rewarded event.**
3. **Milkman et al. 2011 (PNAS): date-only planning prompt +1.5pp (ns); date AND TIME +4.2pp
   (p=.03).** => the floor needs a concrete anchor, not a vague day.
4. **Harkin et al., 138 RCTs, N=19,951: progress monitoring d=.40, larger when recorded.**
   => **the artefact is a LOG of what was DONE, not a backlog of what is planned.**
5. **Lally et al.: missing one day did not materially disrupt habit formation.** (Range 18-254
   days; "66 days" is a median over 39 of 96 participants, and "21 days" is 1960 folklore
   about surgical patients.) => miss-recovery rule written BEFORE day one.
6. **Zeigarnik effect: a 2025 meta-analysis found NO memory advantage for unfinished tasks**
   => a large backlog exerts no useful pull; it is inert.
7. **Choice overload: mean effect ~zero across 63 conditions (Scheibehenne 2010)** => do NOT
   justify cutting scope on choice-overload grounds. The valid reason is #1 (multiple goals).
8. **Positive fantasy about an idealised future measurably lowers energy** (Kappes & Oettingen
   2011) => the plan must not read as an inspiring vision document.
9. **The failure mode is "inclined abstainer"** (Sheeran & Webb 2016) — intention intact,
   initiation absent. Motivation-side fixes target the part already working.
10. **Feedback, not motivation, is the missing piece** (Codex): needs baseline attempts,
    explicit standards for what counts as good, and periodic independent review — otherwise
    he can meet the floor indefinitely while rehearsing strengths.
11. **Ramp gate:** increase load on evidence of completing substantive work + tolerable fatigue
    + actual learning. NOT on attendance. Six 20-minute starts is not readiness for more hours.
12. **Highest-leverage activity** (Codex): timed implement-and-defend on a bounded unfamiliar
    problem — implement independently, test failure cases, explain design and limits aloud,
    with a reviewer changing a requirement mid-way.

## Scale ceiling
**15-25 task notes TOTAL.** Not 249. v1 cost ~1.3-1.6M tokens and produced zero execution.
Only the current week is ever visible; future weeks are a one-line theme, not tasks.

## Where it goes
Vault: `/Users/kirtan/Documents/mcp-vault/`. Currently contains only
`04-Projects/Paper-Selection-ML-Systems-Seminar/` (live coursework, do not touch),
`Archive/2026-09-29-v1-roadmap/` (old vault — DO NOT READ while designing, to avoid anchoring),
`TaskNotes/Archive/` (249 archived+hidden task notes), `TaskNotes/Views/` (11 .base files),
and some stray root files (`Untitled*.base`, `mern/`, `Welcome.md`).

## TaskNotes plugin facts (v4.12.5) — tasks must be recognised
- Tasks folder `TaskNotes/Tasks`. Archive folder `TaskNotes/Archive`.
- **Identification is by TAG: a note is only a task if `tags` contains the literal `task`.**
- `status` closed list: `none|open|in-progress|done` (default `open`).
- `priority` closed list: `none|low|normal|high` (default `normal`).
- `timeEstimate` = **integer MINUTES**. `recurrence` = **RRULE string** (e.g.
  `FREQ=WEEKLY;BYDAY=MO,TU,WE,TH`). `projects` = bare wikilink strings e.g. `"[[PLAN-INDEX]]"`
  (`useFrontmatterMarkdownLinks` is false). Also available: `contexts`, `blockedBy`,
  `dateCreated`, `dateModified`, `complete_instances`, `skipped_instances`, `recurrence_anchor`.
- `enableAPI` and `enableMCP` are **false** -> write plain markdown files only.
- 4 roadmap kanban .base views already exist in `TaskNotes/Views/` — do not recreate or overwrite.

## Anti-influence rule
The owner supplied his resume, GitHub, and a distributed-systems project **as references only**:
*"you should not take the influence from these ones."* Use them to calibrate his current level.
Do NOT build the flagship as an extension of his existing project, and do not copy its topics.
Likewise do NOT read `Archive/2026-09-29-v1-roadmap/` while designing — it is reviewed only at
the very end, deliberately, to avoid anchoring.
