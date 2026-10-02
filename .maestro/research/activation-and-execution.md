# Activation and Execution: why elaborate personal plans go unrun

Research report — compiled 2026-09-29.
Question: *what does the evidence actually say about why detailed personal plans get zero
execution, and what structural properties separate plans people run from plans they abandon?*

---

## 0. Sourcing and verification notes (read this before trusting anything below)

**Verification standard used.** Every citation below was checked by fetching either the primary
PDF, the publisher's abstract page, or the Crossref metadata record. Where I could only confirm a
claim through secondary reporting, it is marked. Where a widely-circulated claim could not be
confirmed at all, it is marked `[UNVERIFIED]` with the reason.

**reddit.com is unreachable from this environment.** Both the fetch tool and a direct `curl`
return HTTP 403. This matters, because reddit (r/cscareerquestions, r/leetcode, r/getdisciplined)
is where the richest honest retrospectives live. Section 6 is therefore thinner and
tilted toward Hacker News, which *is* reachable via its API, plus one academic survey.
**I have not invented any reddit threads.**

**A warning about the practitioner literature in this space.** Search results for "study plan
retrospective", "interview prep what I'd do differently" etc. are now dominated by
SEO/AI-generated Medium and dev.to content with no verifiable author, no dates on the underlying
events, and numbers that appear nowhere else. I have excluded those. What survives in Section 6
is small but real.

**The honest bottom line up front.** Sections 1, 3, 4 and 5 rest on reasonably solid ground.
Section 2 (minimum viable daily unit) is the weakest — the "make it tiny" advice is
near-universal among practitioners and is *consistent* with the evidence, but there is no direct
randomised test of floor size that I could find. I say so explicitly there rather than dressing
opinion as science.

---

## 1. Activation energy and the starting problem

### 1.1 The gap is specifically a *starting* gap, and it is the dominant failure mode

Sheeran & Webb's review is the best synthesis. Verified from the author manuscript
(White Rose repository).

- Intentions correlate strongly with later behaviour (r+ = 0.53 across 422 studies;
  Sheeran 2002, reported in Sheeran & Webb).
- But *changing* intentions barely changes behaviour: a medium-to-large change in intention
  produced only a small-to-medium change in behaviour, **d+ = .36** (Webb & Sheeran 2006).
- The gap is almost entirely driven by **"inclined abstainers"** — people who fully intend to act
  and then do not. Not by people who never intended.

> Sheeran, P. & Webb, T. L. (2016). The Intention–Behavior Gap. *Social and Personality
> Psychology Compass*, 10(9), 503–518.
> https://eprints.whiterose.ac.uk/id/eprint/107519/3/The%20Intention-Behavior%20Gap%20R1.pdf

**This is the exact clinical picture described in the brief.** He is a textbook inclined
abstainer: commitment is not in question, hours are not in question, content is not in question.
Motivation-side interventions (better plan, clearer rationale, more compelling goal) target the
part of the system that is already working. They are predicted to do approximately nothing.

### 1.2 What actually goes wrong at the moment of initiation — three distinct mechanisms

Gollwitzer & Sheeran decompose "failing to get started" into three separable problems. Verified
from their NCI chapter PDF (hosted by the US National Cancer Institute).

1. **Remembering to act.** "Forgetting of intentions in demanding situations is rapid."
   70% of participants who intended but failed to perform breast self-examination explained the
   failure as simple forgetting (Orbell, Hodgkins & Sheeran 1997).
2. **Seizing an opportune moment.** Even when remembered, people fail to notice that *now* is the
   moment. 31% of women with strong intentions (M = 4.60 on a 1–5 scale) to attend cervical
   screening never made the appointment (Sheeran & Orbell 2000).
3. **Second thoughts at the critical moment** — reluctance that surfaces only at initiation, not
   at planning time.

> Gollwitzer, P. M. & Sheeran, P. *Implementation Intentions.* NCI/NIH chapter.
> https://cancercontrol.cancer.gov/sites/default/files/2020-06/goal_intent_attain.pdf

Note what this implies. Mechanisms 1 and 2 are *information-routing* failures, not willpower
failures. A 375-note plan does not solve either of them — arguably it worsens #2, because it
never says which single thing is the thing to do at 9:07am on a Tuesday.

### 1.3 Implementation intentions: the actual numbers

The Gollwitzer & Sheeran (2006) meta-analysis, 94 independent studies, is the load-bearing
result. Verified figures (from the NCI chapter, written by the meta-analysis authors):

| Outcome | Effect |
|---|---|
| Overall goal attainment | **d = .65** |
| Alleviating *failure to get started* | **d = .61** |
| Preventing *derailment* mid-pursuit | **d = .77** |

This is a genuinely large effect by social-psychology standards and it survives the usual
publication-bias checks reasonably well. But the **boundary conditions are the important part**,
and they are usually omitted by productivity writers:

- **If-then plans are superfluous when there is no self-regulatory problem.** When barriers are
  low, plain goal intentions suffice. If-then planning pays off specifically when striving is
  hard or chronically difficult. (Gollwitzer & Brandstätter 1997; Sheeran & Orbell 1999.)
- **They require a strong, activated goal intention underneath.** "Strong effects of
  implementation intentions were obtained predominantly when the underlying goal intention was
  strong and activated" (Sheeran, Webb & Gollwitzer 2005). If commitment is weak, plans do
  nothing.
- **Autonomy matters.** Koestner et al. (2002): if-then plans helped personal projects more when
  those projects matched personal interests and values than when driven by social pressure.

Real-world effect sizes are smaller than the lab. Bélanger-Gravel, Godin & Amireault (2013),
meta-analysing implementation intentions for physical activity, report **g = 0.31**
post-intervention and **g = 0.24** at follow-up — small-to-medium, and durable rather than
decaying. *[Partially verified: journal, authors and year confirmed via the Sheeran & Webb
reference list and Health Psychology Review 7(1); the specific g values come from secondary
reporting, not from the paper itself, which I could not fetch.]*

### 1.4 The "mental completion" line — does planning substitute for doing?

This is the part of the brief most worth being careful about, because the pop version
("never tell anyone your goals") is much stronger than the evidence.

**(a) Masicampo & Baumeister (2011) — planning discharges the mental pressure.** Verified from
the author's copy of the JPSP paper. Unfulfilled goals produced intrusive thoughts, heightened
accessibility of goal words, and degraded performance on unrelated tasks. **Making a specific
plan eliminated all of these effects** — without the goal being any closer to done. The authors'
own framing: "Once a plan is made, the drive to attain a goal is suspended."

The paper sells this as a benefit (freed cognitive resources). Read adversarially, it is exactly
the failure mode in the brief: *the 375-note plan performed the psychological work the goal was
generating, and the pressure to act went away.*

Important caveat the authors themselves supply: the reduction was **mediated by the earnestness
of the plans** — "Those who ultimately executed their plans were those who also exhibited no more
intrusions." So plan-making discharges the tension for people who go on to execute. It's a
correlate of execution, not a substitute for it, in their data.

> Masicampo, E. J. & Baumeister, R. F. (2011). Consider It Done! Plan Making Can Eliminate the
> Cognitive Effects of Unfulfilled Goals. *JPSP*, DOI 10.1037/a0024192.
> https://users.wfu.edu/masicaej/MasicampoBaumeister2011JPSP.pdf

**Credibility flag:** this is a Baumeister-lab, 2011-vintage JPSP paper with the small-N
multi-study structure that has fared badly in replication across that literature generally. I
found no direct replication. Treat as suggestive, not settled.

**(b) Gollwitzer, Sheeran, Michalski & Seifert (2009) — "When Intentions Go Public."** Verified
in full from the primary PDF. *Psychological Science*, 20(5), 612–618.

- **Study 1:** N = 49 psychology students, all highly committed. Those whose written study
  intentions were *read by the experimenter* acted on them on fewer days over the next week
  (M = 1.92, SD = 0.78) than those whose intentions were discarded unread (M = 2.70, SD = 1.83).
  F(1,47) = 4.38, p < .05, **d = 0.60**.
- **Study 2:** N = 30 law students. Those whose stated intention was noticed worked on law cases
  for **41.52 min** vs **45.65 min** when ignored. t(29) = 3.26, p < .01, d = 1.10.
- **Study 3:** effect held only among the strongly committed.
- **Study 4:** having the intention noticed gave "a premature sense of possessing the aspired-to
  identity."

> https://pdf.stafforini.com/gollwitzer-2009-when-intentions-go.pdf

**Credibility flag — read this before building anything on it.** N = 49 and N = 30, a
between-subjects design, p just under .05 in the flagship field study, published in 2009 in
*Psychological Science*, the journal and era at the epicentre of the replication crisis. **I
searched specifically for a registered replication and found none — neither a successful nor a
failed one.** `[UNVERIFIED: replication status of Gollwitzer et al. 2009 — no replication
attempt located.]` The effect is *plausible* and theoretically coherent, and the related
symbolic-moral-self-completion work (Frontiers in Psychology, 2020) points the same way. But a
40-week life plan should not be architected around a 2009 n=30 result. Use it as a reason for
mild caution about announcement rituals, not as a law.

**(c) Positive fantasy — this one is stronger and more directly relevant.** Oettingen's line of
work is larger, longitudinal, and has field outcomes.

- **Oettingen & Mayer (2002)**, JPSP 83(5), 1198–1212. Verified from the primary PDF. Positive
  *expectations* (judging success likely) predicted high effort and success. Positive
  *fantasies* (dwelling pleasantly on the imagined outcome) predicted the **opposite**. Across
  graduates job-hunting, students with crushes, undergraduates facing exams, and hip-replacement
  patients, with outcomes measured up to **two years** later. In Study 1, expectations barely
  predicted *active* effort (number of job applications); fantasy positivity predicted a poorer
  transition into work life.
- **Kappes & Oettingen (2011)**, *JESP* 47(4), 719–729. Verified from the LSE accepted
  manuscript. Induced positive fantasies **lowered energy**, measured by systolic blood pressure
  and behavioural output, relative to questioning, negative or neutral fantasies — and the drop
  was *larger* when the fantasy concerned a more pressing need.

> https://researchonline.lse.ac.uk/id/eprint/46284/

**This is the best-supported explanation available for the observed zero.** Building a beautiful
375-note, six-track, 40-week plan is an extended, immersive, pleasurable act of imagining the
successful future. On this evidence that act *consumes* the energy that would have gone into
week one — and does so more forcefully precisely because the job search is urgent.

### 1.5 The Zeigarnik effect — a correction you should act on

The folklore: unfinished tasks nag at you, so leaving things open creates productive tension.

**The 2025 meta-analysis found no such memory effect.** Verified via Crossref metadata,
abstract in full:

> Ghibellini, R. & Meier, B. (2025). Interruption, recall and resumption: a meta-analysis of the
> Zeigarnik and Ovsiankina effects. *Humanities and Social Sciences Communications*.
> DOI 10.1057/s41599-025-05000-w

> "We found **no memory advantage for unfinished tasks** but found a general tendency to resume
> tasks. ... Conclusively, the *Ovsiankina* effect represents a general tendency, whereas the
> *Zeigarnik* effect **lacks universal validity**."

The authors attribute the historic result to experimenter authority, situational demand and task
involvement — conditions common in 1920s labs and rare now.

`[UNVERIFIED: the widely-repeated claim that "the effect vanishes once Zeigarnik's own data are
excluded" — this appears in secondary summaries; the abstract does not state it and I could not
fetch the full text (nature.com returns 403 behind an identity-provider redirect).]`

**Practical consequence:** a backlog of 249 open items does **not** generate useful psychological
tension pulling you toward them. The *resumption* tendency (Ovsiankina) is real, but resumption
is about a task you already started. That is a strong argument for architecting around
**things-in-progress** rather than **things-not-yet-begun**.

---

## 2. Minimum viable daily unit

**Say this first: the specific claim "set a floor so small that skipping is harder than doing" is
practitioner doctrine, not an established experimental finding.** I could not find a randomised
comparison of floor sizes. What follows is the evidence that is *consistent* with it, clearly
labelled as such.

### 2.1 What the habit-formation data actually supports

**Lally, van Jaarsveld, Potts & Wardle (2010)**, *European Journal of Social Psychology*, 40,
998–1009. Verified — full abstract retrieved via Crossref.

Three things in that abstract deserve attention, because two of them are routinely dropped:

1. **The "66 days" figure is not in the abstract.** The abstract reports a **range of 18 to 254
   days** to reach 95% of automaticity asymptote. 66 is the median from the body of the paper,
   computed over a *subsample*.
2. **The subsample is small.** 96 volunteers → 82 gave usable data → the nonlinear model fitted
   for **62** → only **39 showed a good fit**. Any "X days to form a habit" number derived from
   this study describes fewer than half the original participants.
3. **"Performing the behaviour more consistently was associated with better model fit."**
   Consistency, not duration, is the operative variable.
4. Most important for design: **"Missing one opportunity to perform the behaviour did not
   materially affect the habit formation process."**

> https://onlinelibrary.wiley.com/doi/10.1002/ejsp.674 (publisher blocks direct fetch;
> metadata and abstract verified via api.crossref.org/works/10.1002/ejsp.674)

**Singh, Murphy, Maher & Smith (2024)**, *Healthcare*, 12(23), 2488. Verified from PMC full text.
20 studies, 2,601 participants.

- Median time to habit formation across studies: **59–66 days**. Means: **106–154 days**.
  Individual range **4–335 days**.
- Meta-analytic improvement in habit score: **SMD 0.69, 95% CI 0.49–0.88**.
- Significant determinants of habit strength: **frequency, timing, type of habit, individual
  choice, affective judgements, behavioural regulation, preparatory habits.**
- **Morning practices and self-selected habits showed greater habit strength.**
- Simpler, repetitive behaviours (flossing) succeeded more readily than complex ones (diet).
- Caveat the authors give: 11 of 20 studies had high risk of bias.

> https://pmc.ncbi.nlm.nih.gov/articles/PMC11641623/

**What this licenses you to conclude:** simplicity, self-selection, morning placement,
consistency, and preparatory routines are empirically associated with habits that stick. It does
**not** license "two minutes is the magic number." It does support making the daily unit *simple
and short enough to be performed consistently*, because consistency is the variable that tracks.

### 2.2 The tension nobody in the productivity literature acknowledges

Goal-setting theory (Locke & Latham) holds that **specific and difficult** goals produce higher
performance than easy or vague ones. That is one of the most replicated findings in
organisational psychology. It sits in direct tension with "set a trivially easy floor."

The resolution I would defend — and I'll flag it as **my synthesis, not a cited finding** — is
that these operate on different variables. Difficulty drives *performance conditional on
engagement*. Floor-setting drives *probability of engagement*. For someone at an execution rate
of exactly zero, the binding constraint is engagement, and the difficulty literature is
irrelevant until engagement is non-zero. Once the floor is being hit daily, the difficulty
literature becomes the relevant one, and the floor should stop being the target.

### 2.3 The ratchet

There is no direct evidence on optimal ramp rates that I could find. `[UNVERIFIED: any specific
ramp schedule — e.g. "increase 10% per week" — has no research basis I could locate; it is
borrowed from endurance-training folklore, itself weakly evidenced.]`

The one empirically-grounded structural principle available is from the Singh review: **early
repetitions yield the largest automaticity gains, which then plateau.** That argues for holding
the floor constant long enough to capture the early gains before raising it — not for raising it
weekly.

---

## 3. Cue-based vs schedule-based structure

### 3.1 The sharpest evidence: specificity of the cue is what does the work

**Milkman, Beshears, Choi, Laibson & Madrian (2011)**, PNAS. Verified from the NBER working paper
PDF (identical results; published as PNAS 108(26)).

A field experiment mailing vaccination reminders. Three arms:

| Condition | Vaccination rate vs control | Significance |
|---|---|---|
| Control (reminder only) | 33.1% baseline | — |
| Prompt to write down a **date** | **+1.5 pp** (95% CI −3.0 to 6.1) | **p = .51 — not significant** |
| Prompt to write down a **date AND a time** | **+4.2 pp** (95% CI 0.5 to 7.8) | **p = .03** |

> https://www.nber.org/system/files/working_papers/w17183/w17183.pdf

This is the single most useful result in the whole report for plan design. Adding *one field* —
the time — nearly tripled the effect and moved it from null to significant. A plan that says
"Systems Design: 4h/week" is the date-only condition. A plan that says "Tuesday 09:00, systems
design, at the desk" is the date-and-time condition.

### 3.2 Cue-based vs schedule-based: what the evidence actually shows

Productivity writing treats this as a rivalry (calendar people vs trigger people). **The research
does not.** Implementation intentions are formally specified as
*"if situation X arises, I will perform behaviour Y"* — and **X can be a clock time, a place, or
a preceding event.** All three are cues. The meta-analytic d = .65 covers all of them.

Where there *is* a real asymmetry is prospective memory. The event-based vs time-based
distinction (Einstein & McDaniel) is well established: **time-based prospective memory performs
worse than event-based**, because time-based tasks require self-initiated clock-monitoring while
event-based tasks are triggered by an external cue. Cognitive load hurts time-based tasks more.
*[Verified as a standard, uncontested distinction in the prospective-memory literature; I did not
fetch a specific primary paper for the effect size, so treat the direction as solid and any
magnitude as unstated.]*

**Synthesis, stated as synthesis:** a calendar block is a time-based cue and therefore inherits
time-based prospective memory's weakness — it needs you to be watching the clock and available at
that instant. An "after X, I do Y" trigger is event-based and is retrieved by the environment.
**Under disruption, the event-based cue survives and the time block does not**, because the time
block's cue (a specific clock moment) simply passes, whereas the anchor event (finishing
breakfast, closing the laptop, arriving at the library) recurs the next day regardless of when.

### 3.3 Does plan-making work in the field, at scale, for job search specifically?

Yes — this is the closest analogue to the actual use case.

**Abel, Burger, Carranza & Piraino (2019)**, *American Economic Journal: Applied Economics*,
11(2), 284–301. Verified from the AEA abstract page.

Field experiment with unemployed youths in South Africa. Participants completing a detailed job
search plan (a weekly chart with day-by-day entries for *whether, how and where* they would
search):

- **+15%** job applications submitted
- **no change** in time spent searching
- diversified search strategy, more formal channels
- **+30%** job offers, **+26%** employment
- **Weekly reminders and peer-support sub-treatments did not improve on plan-making alone.**

> https://www.aeaweb.org/articles?id=10.1257/app.20170566

Two things to take from this. First, the mechanism was **allocation, not effort** — the same
hours, better routed. Second, the add-ons that people intuitively bolt on (reminders,
accountability partners) added nothing over the plan itself.

### 3.4 Time blocking specifically

**I could not find a randomised controlled trial of time blocking.** Searches for RCT evidence
return productivity-blog content asserting that no RCT exists, which is consistent with my own
inability to find one, but is not itself evidence. `[UNVERIFIED: any claim that time blocking has
been experimentally validated. I also could not verify the "2023 study of 89 office workers with
protected calendar blocks" that appears in several blog posts — no primary source located.]`

**Honest statement: time blocking is practitioner opinion with no controlled evidence base I
could locate.** What *is* evidenced is the narrower component — specifying when and where — and
that comes from the implementation-intention literature, not from anything about calendars.

---

## 4. Why task-count and tracking systems backfire

### 4.1 The direct hit: implementation intentions reverse sign with multiple goals

This is the most important paper in the report for the specific failure being diagnosed.

**Dalton, A. N. & Spiller, S. A. (2012). Too Much of a Good Thing: The Benefits of Implementation
Intentions Depend on the Number of Goals.** *Journal of Consumer Research*, 39(3), 600–614.
DOI 10.1086/664500. Verified abstract from the publisher.

> "Forming implementation intentions for a single goal has been shown to facilitate goal
> achievement, but do such intentions benefit multiple goals? ... the benefits of implemental
> planning for attaining a single goal **do not typically extend to multiple goals**. Instead,
> implemental planning **draws attention to the difficulty of executing multiple goals, which
> undermines commitment to those goals** relative to other desirable activities and thereby
> undermines goal success. Framing the execution of multiple goals as a manageable endeavor,
> however, reduces the perceived difficulty of multiple goal pursuit and helps consumers
> accomplish the various tasks they planned for."

> https://academic.oup.com/jcr/article-abstract/39/3/600/1822636

Read that again against the brief. **Six parallel tracks, planned in detail, is precisely the
condition under which detailed planning has been shown to reduce commitment and reduce
achievement.** The plan did not fail *despite* being detailed and multi-track. On this evidence
the detail and the multi-track structure are the causal mechanism, operating through *perceived
difficulty*.

The paper also names the remedy: **framing execution as manageable** restored the benefit. The
intervention is not fewer goals per se — it is that the plan must *feel* executable at a glance.
249 open items does the opposite.

### 4.2 Goal dilution

**Zhang, Y., Fishbach, A. & Kruglanski, A. W. (2007). The dilution model: How additional goals
undermine the perceived instrumentality of a shared path.** *JPSP*, 92(3), 389–401.
*[Citation metadata verified — journal, volume, issue, pages, authors, year, six experiments.
I verified the record but did not read the full text.]*

Increasing the number of goals a single means serves **weakens the associative strength between
that means and each goal**, so the means is perceived as less effective for each one — and is
therefore less likely to be chosen and pursued.

Applied: if "two hours of systems study" is simultaneously serving interview-prep, coursework,
side-project and general-competence goals, its perceived instrumentality *for any one of them*
drops, and it becomes less likely to be done at all. Multi-purposing a block is demotivating,
not efficient.

### 4.3 Goal conflict

**Emmons, R. A. & King, L. A. (1988). Conflict among personal strivings: immediate and long-term
implications for psychological and physical well-being.** *JPSP*, 54(6), 1040–1048.
DOI 10.1037/0022-3514.54.6.1040. *[Paper existence, authors, journal and DOI verified via
Semantic Scholar; the abstract is elided by the publisher and I could not retrieve it.]*

Confirmed from secondary academic sources: conflict and ambivalence among personal strivings were
associated with negative affect, depression, neuroticism and psychosomatic complaints.

`[UNVERIFIED: the frequently-quoted claim that conflicted strivings were "thought about more but
acted upon less." I could not confirm this sentence in the original. Do not cite it.]`

What *is* confirmable from the adjacent literature: the more participants perceive their goals as
incompatible, the less they plan to invest in pursuing them.

### 4.4 Choice overload — a correction

The popular claim is that more options cause paralysis, citing Iyengar & Lepper's jam study.
**The meta-analysis does not support it as a general effect.**

**Scheibehenne, B., Greifeneder, R. & Todd, P. M. (2010). Can There Ever Be Too Many Options? A
Meta-Analytic Review of Choice Overload.** *Journal of Consumer Research*, 37(3), 409–425.
Verified from the authors' own PDF.

> "In a meta-analysis of **63 conditions from 50 published and unpublished experiments
> (N = 5,036), we found a mean effect size of virtually zero** but considerable variance between
> studies. While further analyses indicated several potentially important preconditions for
> choice overload, **no sufficient conditions could be identified.**"

> https://scheibehenne.com/ScheibehenneGreifenederTodd2010.pdf

They also note the mean effect size is robust and not driven by a few studies.

**So: do not justify cutting the plan down on "choice overload" grounds. That claim does not
hold up.** Cut it down on the Dalton & Spiller grounds (perceived difficulty of multi-goal
execution) and the Zhang/Fishbach grounds (instrumentality dilution), which are specific to
*goals*, not to *options in a choice set*, and which do replicate the direction claimed.

### 4.5 What about tracking itself? Tracking works — the failure is elsewhere

It would be easy to conclude from the above that instrumentation is the enemy. **The evidence
says the opposite about monitoring specifically.**

**Harkin et al. (2016). Does monitoring goal progress promote goal attainment? A meta-analysis of
the experimental evidence.** *Psychological Bulletin*, 142, 198–229. 138 interventions,
N ≈ 19,951. Verified via the Sheeran & Webb review, which reports it in detail:

- A large increase in frequency of progress monitoring (**d+ = 1.98**) produced a
  small-to-medium change in behaviour (**d+ = .40**).
- Effects were **larger when progress was physically recorded** (e.g. in a diary) **or made
  public**.
- Effects were larger when **the focus of monitoring matched the desired outcome** — monitor the
  *behaviour* if you want behaviour change; monitor the *outcome* if you want outcome change.

**The distinction that matters: a monitoring surface is not a backlog.** Harkin's interventions
record *what you did*. A 249-item task list records *what you have not done*. These are different
objects with, as far as the evidence goes, opposite valence. There is no research I found
demonstrating that a large open backlog is aversive — `[UNVERIFIED: "backlog aversion" /
"open-loop anxiety" as a research finding; it is GTD-adjacent practitioner language with no
experimental base I could locate]` — but the Dalton & Spiller *perceived-difficulty* mechanism is
a documented route by which it would operate.

---

## 5. Streaks, ratchets and visible progress

### 5.1 The best evidence on streaks is also the best evidence *against* strict streaks

**Milkman, K. L. et al. (2021). Megastudies improve the impact of applied behavioural science.**
*Nature*. DOI 10.1038/s41586-021-04128-4. Verified from the full PDF (HBS copy). 30 scientists,
15 universities, **61,293** gym members, **54** four-week programmes tested head-to-head against
a placebo control on the same objective outcome.

Verbatim from the abstract:

> "We show that **45% of these interventions significantly increased weekly gym visits by 9% to
> 27%; the top-performing intervention offered microrewards for returning to the gym after a
> missed workout.** Only **8% of interventions induced behaviour change that was significant and
> measurable after the four-week intervention.**"

Three conclusions, all load-bearing:

1. **The single best-performing intervention out of 54 was explicitly designed around the
   lapse.** Not around the streak — around the *return*. The reward was for coming back after
   missing.
2. **Most interventions did not persist past four weeks.** Only 8% produced measurable change
   after the programme ended. Expect the scaffolding to be needed continuously, not for four
   weeks.
3. **Expert forecasters could not predict which interventions would win.** Which is a direct
   warning against trusting anyone's confident design intuition here — including mine.

> https://www.nature.com/articles/s41586-021-04128-4

### 5.2 Missing a day does not damage habit formation

From Lally et al. (2010), verified abstract:

> "**Missing one opportunity to perform the behaviour did not materially affect the habit
> formation process.**"

This is a direct, primary-source refutation of the entire "don't break the chain" premise. The
chain metaphor asserts that a missed day destroys accumulated value. The data say it does not.
**The damage from a missed day is entirely psychological and entirely downstream of the streak
framing itself.** A design that doesn't count consecutive days cannot suffer that damage.

### 5.3 "Don't break the chain" / the Seinfeld method — folklore

The system is universally attributed to Jerry Seinfeld via a 2007 Lifehacker interview with
comedian Brad Isaac. Seinfeld is widely reported to have disclaimed it in a reddit AMA, saying he
was being given credit for a "dopey" non-idea that was not his.

`[UNVERIFIED: the Seinfeld denial quote. It originates in a reddit AMA, and **reddit.com returns
HTTP 403 from this environment** via both the fetch tool and curl, so I cannot confirm the wording
or that the comment exists. Multiple independent secondary sources report it consistently, which
raises confidence but is not verification.]`

Regardless of provenance: **there is no controlled evidence that streak-counting outperforms
non-streak progress recording.** What is evidenced is progress *monitoring* (Harkin, §4.5) and
goal-gradient acceleration (§5.5). Neither requires consecutiveness.

### 5.4 The all-or-nothing collapse, and what to do about it

The mechanism has a name in the eating-behaviour literature — the "what-the-hell effect" /
abstinence violation effect, from Polivy & Herman's dieting work. *[Direction of the effect is
well established in that literature; I did not verify a specific primary paper, so treat it as
well-known rather than precisely quantified here.]*

The actionable, verified counter-finding:

**Wohl, M. J. A., Pychyl, T. A. & Bennett, S. H. (2010). I forgive myself, now I can study: How
self-forgiveness for procrastinating can reduce future procrastination.** *Personality and
Individual Differences*, 48(7), 803–808. Verified from the primary PDF.

119 first-year students, measured immediately before each of two midterm exams. Among students
reporting **high self-forgiveness for having procrastinated before exam 1, procrastination before
exam 2 was reduced**. The relationship was **mediated by negative affect** — self-forgiveness
worked by reducing the bad feeling, which removed the motive to procrastinate again as mood
repair.

**Caveat, stated plainly:** this is a correlational/mediational design in a single sample, not an
experiment. It shows association, not that inducing self-forgiveness causes recovery. It is the
best available evidence for "design the recovery, not the punishment," and it is not strong
evidence.

Note the convergence, though: Milkman's 61,293-person megastudy independently found that the
best-performing of 54 interventions was the one that rewarded *return after a lapse*. Two very
different methods pointing the same way is worth more than either alone.

### 5.5 What visible progress actually does

**Kivetz, R., Urminsky, O. & Zheng, Y. (2006). The Goal-Gradient Hypothesis Resurrected:
Purchase Acceleration, Illusionary Goal Progress, and Customer Retention.** *Journal of Marketing
Research*, 43(1), 39–58. *[Citation verified via publisher and the authors' hosted PDF; findings
from the abstract.]*

> https://home.uchicago.edu/ourminsky/Goal-Gradient_Illusionary_Goal_Progress.pdf

Effort accelerates as the reward approaches: café customers bought coffee more frequently the
closer they were to a free one; website raters rated more songs per visit and persisted longer as
they neared the reward. Critically, **an *illusion* of progress toward the goal also induced
acceleration.**

**Design consequence, and it is a sharp one: goal-gradient motivation requires a visible, near
endpoint.** A 40-week horizon has no gradient — you are always far from the end. 249 items has no
gradient — completing one moves the bar by 0.4%. Short, completable units with a visible finish
line generate acceleration; long open-ended tracks do not.

**Dai, H., Milkman, K. L. & Riis, J. (2014). The Fresh Start Effect: Temporal Landmarks Motivate
Aspirational Behavior.** *Management Science*, 60(10), 2563–2582. *[Citation verified via
publisher INFORMS and the Wharton-hosted PDF; findings from the abstract.]* Google searches for
"diet", gym visits, and goal commitments all rise after temporal landmarks — new week, month,
year, semester, birthday, holiday. The proposed mechanism is mental accounting: the landmark
relegates past failures to a closed period.

Relevant twice over: **1 October 2026 is a genuine landmark** (new month, start of a quarter), and
**each new week is another one** — which means weekly boundaries are a free, recurring,
evidence-backed reset mechanism, and a much better cadence unit than a 40-week arc.

---

## 6. Concrete retrospectives

**Caveat stated up front, per the brief's instruction:** this is the weakest section, for two
structural reasons. (1) **reddit is blocked from this environment** (HTTP 403 confirmed on both
the fetch tool and curl), removing the largest corpus of honest study-cycle retrospectives.
(2) The remaining search surface for "interview prep retrospective" is now dominated by
undated, unattributable SEO content that I have excluded rather than cite. What follows is
small, real, and verifiable.

### 6.1 "5 years of leetcode with no progress. I'm giving up" — Hacker News, 15 March 2021

123 points. https://news.ycombinator.com/item?id=26468248 (verified via the HN API; text retrieved
in full)

Author reports: CS degree, 18 months professional experience ending in being fired for
performance, then five years of near-exclusive LeetCode practice, coaching from a Google
engineer, hundreds of mock interviews including paid professional ones, "100s if not thousands of
hours." Outcome: still unable to pass FAANG interviews.

Honest reading: **this is a failure of a high-volume, high-consistency regimen, not a failure to
start.** The person executed enormously and got nothing. The commenters' focus (talent vs effort)
is a distraction from the structural point, which is that the author spent five years optimising
the *inner loop* (problem-solving drill) while self-identifying as "very bad at networking" — and
never restructured the portfolio. It is the opposite error to the one in the brief, and worth
holding alongside it: **execution rate is not the only thing that can be zero.** An allocation
that is 100% one track can be as fatal as an allocation that never starts. Cf. Abel et al. (§3.3),
where the gain came from *diversifying search channels*, not from more hours.

### 6.2 "Ask HN: How do you manage self-study?" — Hacker News, 3 May 2020

666 points. https://news.ycombinator.com/item?id=23057411 (verified via the HN API)

This is a large, candid practitioner thread. Recurring structures reported by people describing
what actually worked for them:

- **Explicit WIP limits.** One commenter (`s1t5`) keeps a board with Maybe / To Do / In Progress /
  Done and **caps In Progress at 2–3 items**, only working on things that are already In Progress.
  Note this is the Ovsiankina/resumption structure from §1.5 — organise around things already
  started.
- **Hierarchical, short horizons.** `gas9S9zw3P9c` reports personal OKRs at quarterly → monthly →
  weekly, and explicitly: "anything longer than quarterly [was] not ver[y useful]". Also reports
  cycling through many apps and custom tools without success and repeatedly reverting to plain
  text files.
- **Self-compassion as a named mechanism.** `manic85`: journalling + "self-compassion is key for
  picking yourself up after you feel overwhelmed by a topic and quit for the day, **which will
  happen**." That is §5.4 arrived at independently.
- **Project-anchored rather than curriculum-anchored study** (`atemerev`, `mkchoi212`,
  `yumaikas`) — learning attached to something being built, which supplies the cue and the
  gradient for free.
- **Lowered expectations as a stability strategy** (`duxup`): accepting clumsy, partial, tired
  learning sessions and "rather than sweat the outcomes too much and get frustrated and not do
  the thing, I just do the things."

This is practitioner opinion, and I am labelling it as such — but it converges with the
experimental literature on four separate points (WIP limits ≈ Dalton & Spiller; short horizons ≈
goal gradient; self-compassion ≈ Wohl et al.; recorded journalling ≈ Harkin).

### 6.3 An academic survey of streak-driven study, with honest failure reports

**Julkunen, V. (2025). *Keeping the Streak Alive: Motivation and Language Learning in Duolingo.*
Master's thesis, University of Oulu, Faculty of Humanities.** Verified from the full PDF.

> https://oulurepo.oulu.fi/bitstream/handle/10024/54117/nbnfioulu-202502121605.pdf

Small survey of university students, analysed through Self-Determination Theory. The relevant
honest findings:

- The thesis documents the specific failure mode: "**Streaks can be very motivating to learners,
  until a very long Streak is broken due to circumstances outside of the learner's control**
  (such as not having access to internet)." The longer the streak, the more catastrophic its
  loss — the mechanic's value and its fragility scale together.
- Among those who quit, enthusiasm "waned over time" despite initial motivation.
- Of the many motivational features, **"only a few were found to influence the respondents'
  motivation"** — leaderboards were dismissed outright by at least one respondent ("quite
  useless"), and opinions on reminders were evenly split.
- On peer accountability: "the line between peer support and peer pressure appears thin."

Caveat: a small-sample master's thesis. Cited for the *texture* of honest failure reports, not as
quantitative evidence.

### 6.4 The population-scale honest retrospective: self-directed study completion

**Reich, J. & Ruipérez-Valiente, J. A. (2019). The MOOC Pivot.** *Science*, 363(6423), 130–131.
Analysis of the full edX platform, Oct 2012 – May 2018.

Reported figures: roughly **3.13% of participants completed** their courses in 2017–18, down from
~4% in the preceding two years and ~6% in 2014–15; and **52% of those who register never start
the course at all.**

`[Partially verified: the paper, authors, journal and year are confirmed across multiple
independent academic sources. The specific percentages come from secondary reporting
(Inside Higher Ed and others) — Science and the ResearchGate mirror both returned 403, so I could
not read the primary. Treat the exact numbers as approximately right, not as quoted.]`

If even approximately correct, the second number is the single most relevant statistic in this
report: **in large-scale self-directed study, the modal outcome is not "started and faded" — it
is "registered and never began."** A zero-execution outcome is the *normal* result of
self-directed structured study, not an anomaly requiring a personal explanation.

---

## 7. Claims that do not survive checking — state these explicitly

| Claim | Status |
|---|---|
| "It takes 21 days to form a habit" | **False.** Traced to Maxwell Maltz, *Psycho-Cybernetics* (1960), observing that plastic-surgery and amputation patients needed **"a minimum of about 21 days"** to adjust to a new self-image. It was about surgical patients' psychological adjustment, it was a *lower bound*, and the word "minimum" was dropped in transmission. |
| "It takes 66 days to form a habit" | **Overstated.** Lally et al. (2010) report a range of **18–254 days** in the abstract; 66 is a median from a subsample of **39 of 96** original participants whose data fitted the model well. It is not a target. |
| "Unfinished tasks nag at you (Zeigarnik), so an open backlog creates useful pull" | **Not supported.** Ghibellini & Meier (2025) meta-analysis: **no memory advantage for unfinished tasks**; the Zeigarnik effect "lacks universal validity." The *resumption* (Ovsiankina) tendency is real. |
| "Too many choices causes paralysis (choice overload)" | **Not supported as a general effect.** Scheibehenne et al. (2010), 63 conditions, N = 5,036: **mean effect size virtually zero**; no sufficient conditions identified. Use the multi-goal and dilution findings instead — those hold. |
| "Don't break the chain — Jerry Seinfeld's method" | **Attribution disputed** (Seinfeld reportedly disclaimed it — `[UNVERIFIED: source is a reddit AMA and reddit is blocked from this environment]`). Substantively, Lally et al. found **missing one day did not materially affect habit formation**, contradicting the premise. |
| "Never tell people your goals — announcing them kills follow-through" | **Weakly supported, overstated.** Gollwitzer et al. (2009) is real and I verified it in full, but it rests on N = 49 and N = 30 studies from 2009-era *Psychological Science*, and **I found no replication attempt in either direction.** |
| "Duolingo's streak freeze increased retention 23%, presented at CHI 2019" | `[UNVERIFIED — appears in blog posts; I could not locate any CHI 2019 paper or Duolingo publication reporting this. Treat as fabricated until shown otherwise.]` |
| "Two streak freezes increased Duolingo DAU by 0.38%" | `[UNVERIFIED — secondary blog sourcing only; no primary Duolingo publication located.]` |
| "Time blocking is evidence-based" | **No RCT located.** Practitioner opinion. The evidenced component is *specifying when and where*, which is implementation-intention research, not calendar research. A frequently-cited "2023 study of 89 office workers" could not be traced to any primary source. |

---

## 8. Where the evidence is genuinely thin — say so to him

- **Optimal floor size.** No randomised comparison found. "Two minutes" / "one problem" is doctrine.
- **Ramp/ratchet schedules.** No research basis located for any specific rate.
- **Backlog aversion.** No experimental work found showing a large open list is aversive.
- **Streak mechanics per se.** Everything credible is about *progress monitoring* or *goal
  gradient*; the consecutiveness constraint specifically has no supporting evidence I found, and
  Lally's missed-day finding argues against it.
- **Long-horizon (>3 month) personal plans.** I found no controlled evidence on multi-month
  self-directed plan structures at all. The closest analogues — MOOC completion, the Milkman
  megastudy's four-week persistence — both suggest long horizons are where things fail.

---

## Design implications

Prioritised. Each traceable to a specific finding above. This section is opinionated by request.

**Tier 1 — do these or the rest doesn't matter**

1. **Stop planning. The plan is not the bottleneck and further planning is actively harmful.**
   Positive fantasy about an idealised future *lowers* energy — measurably, physiologically — and
   does so *more* when the need is pressing (§1.4c: Kappes & Oettingen 2011; Oettingen & Mayer
   2002, n=4 studies, outcomes to 2 years). Plan-making also discharges the goal's cognitive
   pressure without advancing it (§1.4a). The rebuild should be the shortest artefact that can
   possibly work, produced in one sitting, and then never re-opened as a document. **Budget more
   words for the first week than for the remaining thirty-nine.**

2. **Collapse six parallel tracks to one or two active at a time.** This is the single
   highest-confidence structural change. Dalton & Spiller (2012, JCR) show that detailed
   implemental planning **reverses sign** with multiple goals: it surfaces the difficulty of
   multi-goal execution, undermines commitment, and reduces success (§4.1). Zhang/Fishbach/
   Kruglanski (2007) add that a means serving many goals is perceived as less instrumental for
   each, and is therefore less likely to be chosen (§4.2). **Six tracks × detailed plan is the
   documented recipe for reduced commitment.** Rotate tracks across weeks; do not run them
   concurrently. Explicit WIP cap: 2 (cf. §6.2, independently arrived at by practitioners).

3. **Make the visible artefact a *record of what was done*, not a *list of what is undone*.**
   Harkin et al. (2016), 138 interventions, N≈19,951: increasing progress monitoring produced
   d+ = .40 on behaviour, **larger when physically recorded or made public** (§4.5). That is a
   log. A 249-item backlog is the inverse object and has no evidence behind it. **Delete the task
   count as a surface.** Keep the tasks in a drawer the day's work is drawn from; never render
   the total.

4. **Write the recovery rule before the first day, and make it the centrepiece.** Out of 54
   interventions tested on 61,293 people, the **best performer rewarded returning after a missed
   session** (Milkman et al. 2021, *Nature*, §5.1). Lally et al. found **missing one day did not
   materially affect habit formation** (§5.2). Wohl et al. (2010) found self-forgiveness after
   procrastinating predicted *less* subsequent procrastination, mediated by reduced negative
   affect (§5.4). **Design consequence: no consecutive-day counter anywhere in the system.** Track
   "days done this week, out of 7." A missed day is a 6, not a zero. If there is any bonus or
   ritual in the system, attach it to the day *after* a miss.

**Tier 2 — the mechanics of getting started**

5. **Every recurring commitment gets an if-then with a named time AND a named place.** Not
   "4h systems design this week." The date-only prompt produced +1.5pp, **not significant**; adding
   a time produced **+4.2pp, p = .03** (Milkman et al. 2011, PNAS, §3.1). This is close to free and
   is the highest evidence-per-unit-effort change available.

6. **Anchor to events, not clock times, wherever possible.** Event-based prospective memory
   reliably outperforms time-based, because time-based requires self-initiated clock monitoring
   and degrades under load (§3.2). "After I close my laptop at work, I open the problem file" is
   structurally more robust than "18:00–19:30". Under a disrupted day, the clock moment passes and
   is gone; the anchor event recurs. Use the calendar as a *container*, and the trigger as the
   *starter*.

7. **Solve the three initiation failures separately — they are different problems** (§1.2):
   *remembering* (an external cue that fires without you; 70% of non-enactors cite plain
   forgetting), *seizing the moment* (a pre-decided, unambiguous "the thing to do right now" —
   31% failed here despite strong intentions), and *second thoughts* (the floor, below, exists to
   defeat exactly this). A single reminder addresses only the first.

8. **Set a daily floor that is trivially small, and hold it fixed for at least a month before
   ratcheting.** Flagged honestly: **no direct experimental evidence on floor size exists**
   (§2, §8). What is evidenced is that consistency predicts habit formation better than duration
   (Lally), that simpler behaviours form habits more reliably than complex ones, that
   self-selected and **morning-placed** habits show greater strength (Singh et al. 2024, 20
   studies, N=2,601, §2.1), and that early repetitions produce the largest automaticity gains
   before plateauing — which argues for holding the floor until those gains are captured. My
   recommendation, labelled as judgement: **one small unit, same anchor, every day, before
   anything else in the day, unchanged for 30 days.** The floor is not the work; it is the thing
   that guarantees the day is non-zero.

**Tier 3 — sustaining it**

9. **Make the unit of planning the week, and the unit of completion something you can finish.**
   Goal-gradient effects require a visible, approachable endpoint — and even an *illusion* of
   progress accelerates effort (Kivetz et al. 2006, §5.5). A 40-week arc supplies no gradient at
   any point. Weekly boundaries additionally function as recurring temporal landmarks, which
   independently boost aspirational behaviour by relegating past failure to a closed accounting
   period (Dai, Milkman & Riis 2014, §5.5). **Every week ends in something completed and closed.**

10. **Ramp by outcome, not by calendar.** The 30→35→50 h/week ladder is a plan-side commitment made
    before any execution data exists, and there is no evidence base for any ramp rate (§2.3, §8).
    Make each increase *conditional*: raise the ceiling only after N consecutive weeks of hitting
    the floor. A ramp that is scheduled will be missed and will then function as evidence of
    failure; a ramp that is earned cannot.

11. **Expect the scaffolding to be permanent.** In the megastudy, **only 8% of interventions
    produced measurable change after the four-week programme ended** (§5.1). Do not design the
    system to be dismantled once habits "take." Design it to be cheap enough to keep running for
    forty weeks.

12. **Diversify what the hours buy, not just how many there are.** Abel et al. (2019, AEJ:Applied)
    found plan-making raised applications 15%, offers 30% and employment 26% **with no change in
    time spent searching** — the gain came from *routing hours into more and more formal
    channels*, not from more hours (§3.3). The five-year LeetCode retrospective (§6.1) is the same
    lesson in negative: maximal execution on one track, zero on networking, zero result.
    **A hard cap of 50 h/week is fine; a single-channel 50 h/week is not.**

13. **Be sparing with announcement rituals — but don't over-correct.** Gollwitzer et al. (2009)
    found that having identity-relevant intentions *noticed* reduced enactment (d = 0.60 in the
    field study), and gave "a premature sense of possessing the aspired-to identity" (§1.4b).
    I have flagged that this rests on N=49 and N=30 with no located replication. My reading:
    **announce completed work, not planned work.** That costs nothing if the effect is false, and
    it aligns with the Harkin finding that *publicly recorded progress* strengthens monitoring
    effects. Posting the plan is the risky act; posting the log is the evidenced one.

**One sentence to give him**

The plan didn't fail because it was too big; it failed because building it was the most
satisfying thing he could do about the goal, six simultaneous tracks made any single action feel
futile, and nothing in the system specified what to do at a particular moment in a particular
place — so make the new thing small, single-track, event-triggered, logged rather than listed,
and built to survive a missed day.
