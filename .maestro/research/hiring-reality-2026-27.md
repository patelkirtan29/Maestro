# Hiring Reality: the 2026–27 cycle for a 2027 start

**For:** Kirtan Patel — MS CS, George Washington University (cross-registered UMD) · targeting full-time 2027 · fullstack/backend SWE **and** AI/ML · sponsorship probable
**Compiled:** 2026-09-29 · every citation below was fetched live unless tagged `[UNVERIFIED]`

---

## Sourcing notes (read first)

- **reddit.com is unreachable from this environment** — `https://www.reddit.com/r/cscareerquestions/top.json` returned **HTTP 403**. No Reddit thread is cited anywhere in this report. Anything you see elsewhere claiming to quote r/cscareerquestions threads from this run is fabricated.
- **layoffs.fyi and trueup.io both refused fetches** (403). Layoff totals below are `[SECONDARY]`.
- **No major employer publishes its AI-engineer loop structure.** This is itself a finding — see §3.
- Primary sources used: USCIS, Federal Register API, FRED/Indeed Hiring Lab, NY Fed, Stanford Digital Economy Lab, Greenhouse's own benchmark PDF, GitHub API, arXiv API, Crossref API, and the raw `listings.json` behind the SimplifyJobs new-grad tracker (19,671 records, 2,993 active).

---

## 1. The 2026–27 cycle: timing, and what sponsorship actually costs you

**Finding: the 2027 wave opened in August 2026 and is already past peak. The binding constraint on your list is not the calendar — it's the H-1B weighted-selection rule, which structurally penalizes exactly your wage band.**

### When postings actually opened — measured, not asserted

I pulled the raw dataset behind `SimplifyJobs/New-Grad-Positions` (`.github/scripts/listings.json`, 19,671 records, 2,993 active at fetch time) and counted postings whose **title names a start year**:

| Month posted | titles saying "2027" | titles saying "2026" |
|---|---|---|
| 2026-02 | 1 | 54 |
| 2026-06 | 5 | 0 |
| 2026-07 | 2 | 1 |
| **2026-08** | **23** | 3 |
| 2026-09 (to 29th) | 16 | 1 |

And total new-grad postings per ISO week since June 2026:

```
W23 558   W27 754   W31 530   W35 597   W39 289
W24 695   W28 615   W32 772   W36 608   W40  24 (partial)
W25 542   W29 598   W33 904 ← peak   W37 359
W26 387   W30 773   W34 700   W38 416
```

**The peak was ISO week 33 — mid-August 2026.** Volume has fallen ~68% from that peak by week 39. The "apply August through October" advice that circulates is half right: August is correct, October is late. By the time most people act on the advice, the curve has already rolled over.

Caveat I'd flag honestly: this tracker covers all new-grad roles, not only 2027-start ones, and the September decline could partly be repo-maintenance lag rather than pure market signal. The direction is clear; the magnitude is soft.

**Has timing shifted vs 2024–25?** I could not measure this — the tracker prunes old records and its history only reaches back to 2026-02. Any claim I made about a shift would be invention. `[UNVERIFIED — dataset does not extend far enough back]`

**NACE Job Outlook 2027 has not been published** as of today. The most recent is the **Job Outlook 2026 Spring Update** (survey run 2026-02-12 to 2026-03-17, 185 respondents), projecting **+5.6%** hiring for the Class of 2026. Small sample, self-selected respondents, and a full class-year behind you. Treat as weak.

### Sponsorship: the honest answer, then the structural one

First, what the data **cannot** tell you. The tracker has a `sponsorship` field. It is useless:

```
Other: 19,575   |   U.S. Citizenship is Required: 65
Does Not Offer Sponsorship: 17   |   Offers Sponsorship: 14
```

99.5% unlabeled. **No one can tell you the true sponsorship rate across new-grad postings from public data.** Anyone quoting you a percentage is guessing.

What I *can* measure is how much of the board is structurally closed to a visa candidate. Of 2,993 active listings:

| Segment | Count | % of active |
|---|---|---|
| Known defense / cleared employers (RTX, Northrop, L3Harris, CACI, General Dynamics, JHU APL, Leidos, Booz Allen, MITRE…) | 254 | 8.5% |
| ByteDance / TikTok | 309 | 10.3% |
| Data-annotation & staffing vendors (Innodata, TSMG, Welo, Invisible, Jobsbridge…) | 166 | 5.5% |
| **Remainder** | **2,263** | **75.6%** |

The cleared 8.5% is a hard no. Add SpaceX (29 active) and parts of Palantir (13) which are ITAR / US-person gated, and the real closed fraction is higher. This matters disproportionately for you because **the DC metro's employer base is unusually concentrated in exactly that cleared segment** — the geography that's convenient for you is the geography most closed to you.

### The rule that actually matters: H-1B weighted selection

This is the single most consequential fact in this report, and it is under-discussed.

**Primary source — USCIS H-1B Cap Season page, fetched today:**

> "Starting in fiscal year (FY) 2027, USCIS has implemented a weighted selection process which favors the allocation of H-1B visas to higher skilled and higher paid aliens."

Registrations are entered into the lottery **once for OEWS wage level I, twice for level II, three times for level III, four times for level IV.**

**Federal Register, verified via API:** *"Weighted Selection Process for Registrants and Petitioners Seeking To File Cap-Subject H-1B Petitions"* — document **2025-23853**, published **2025-12-29**, **effective 2026-02-27**. Type: Rule (final).
<https://www.federalregister.gov/documents/2025/12/29/2025-23853/weighted-selection-process-for-registrants-and-petitioners-seeking-to-file-cap-subject-h-1b>

**Why this is the finding.** A new-grad SWE offer lands at OEWS wage level I or II almost by definition — the levels are keyed to experience and responsibility. Under the old uniform lottery, your odds equalled everyone else's. Under weighted selection, a level-I registration competes against level-IV registrations that each hold **four** tickets. You are not merely in a crowded lottery; you are in a lottery that has been deliberately reweighted against your exact profile.

**This changes what "target list" means.** The relevant question is no longer "does this company sponsor?" but **"will this company's offer for this role clear wage level II or III?"** Two employers can both sponsor and have very different real odds for you. High-comp employers — quant/HFT (Citadel Securities, SIG, Jane Street), top-tier product companies, frontier labs — put you in a materially better lottery position than a mid-market employer at the same nominal willingness to sponsor. **Compensation and immigration odds are now the same variable.** Most advice still treats them as separate.

### The rest of the immigration stack (all Federal Register API-verified)

| Doc | Date | Type | What it does |
|---|---|---|---|
| **2026-14439** — *Establishing a Fixed Time Period of Admission…for Nonimmigrant Academic Students* | pub 2026-07-17, **effective 2026-09-15** | **Final Rule** | Ends "duration of status" for F/J/I; F-1s admitted to a **fixed end date** and must file extensions of stay |
| **2026-18631** — *Eliminating the Discretionary 60-Day Grace Period* | pub 2026-09-11, comments close **2026-11-10** | Proposed | Would remove the 60-day post-employment grace period at 8 CFR 214.1(l)(2) |
| **2026-17324** — *Fee for Certain H-1B Petitions* | pub 2026-08-25, comments closed 2026-09-24 | Proposed | **$103,265** fee on *all* cap-subject H-1B petitions — explicitly **including the advanced-degree (master's) exemption** |
| **2026-19554** — *Restriction on Entry of Certain Nonimmigrant Workers* | signed 2026-09-18, pub 2026-09-23 | Presidential | Extends the $100k H-1B entry-payment policy |

USCIS's cap-season page states the $100,000 payment requirement applies to certain petitions filed at or after **12:01 a.m. ET on Sept. 21, 2025**.

`[SECONDARY]` Yale OISS and several immigration firms report the agency policy implementing the $100k fee was **vacated by the D. Mass. district court on 2026-06-08**, that the **First Circuit denied a stay on 2026-07-24**, and that **the fee is not currently being collected**. I could not confirm the docket from a primary court source, and USCIS's own page still describes the requirement without stating collection status. **Treat the $100k as legally unsettled, not as dead.** The separate **$103,265 DHS fee rule is a different instrument** — a notice-and-comment rule, harder to enjoin on the same grounds, comments already closed, and it deliberately strips the master's exemption that is currently your main edge.

**Net effect on your target list:** the cleared segment (~8.5%+) is out. The list does not shrink as dramatically as doom-posting implies — 75%+ of postings remain nominally open. But the *effective* list narrows much harder once you filter for employers whose offers clear wage level II+, since that is now what determines whether a sponsored offer converts into actual work authorization.

---

## 2. What has genuinely changed since 2024

**Finding: the market bottomed in mid-2025 and has been recovering for about sixteen months. The volume story and the AI story are both real, but they are not the same story, and the evidence for "AI ate junior SWE jobs" is much weaker than its popularity suggests.**

### Volume: measured, and it is up

Indeed Hiring Lab's software-development postings index via FRED (`IHLIDXUSTPSOFTDEVE`, 2,422 observations, Feb 2020 = 100), parsed from the raw CSV:

| Date | Index |
|---|---|
| 2020-02-01 (baseline) | 100.00 |
| **2022-02-28 (all-time peak)** | **233.84** |
| 2023-01-01 | 130.29 |
| 2024-01-01 | 72.59 |
| 2024-09-01 | 68.57 |
| **2025-05-17 (trough)** | **61.12** |
| 2025-09-01 | 65.04 |
| 2026-06-01 | 73.42 |
| **2026-09-18 (latest)** | **77.32** |

Read this carefully, because both popular narratives misread it:

- **+26.5% off the trough.** **+15.2% year-over-year** (65.04 → 74.86 at the same calendar point). The recovery is real, sustained over sixteen months, and not a blip.
- **Still 23% below February 2020** and **67% below the 2022 peak.** Anyone anchoring to 2021–22 is anchoring to a bubble that will not return.

The honest framing: **this is a market that is normalizing from a crash, not one in ongoing collapse.** That is materially different from what most 2026 career content says.

### The funnel: this is where the pain actually is

Greenhouse, *"The Hire Standard"* benchmark report, March 2026 — **6,000+ companies, 640M+ applications, 2022–2025**. Extracted directly from their PDF:

| Metric | 2025 | Change since 2022 |
|---|---|---|
| Applications per hire | **203** | **+157.7%** |
| Applications per job | **244** (from ~115) | **+111%** |
| Annual applications per organization | 41,422 | +128.1% |
| Annual applications *per recruiter* | — | **+411.8%** |
| Recruiters per organization | 5 | **−55.6%** |
| Days to fill | 56.7 | −8.7% |
| Jobs closed with a hire | 69.8% | +5.7% |
| **Stage-1 progression rate** | **7.6%** | +4.4% |
| Stage-2 progression rate | 22.0% | −14.8% |

**This is the real change since 2024, and it is not about the bar rising.** Applications per hire more than doubled while recruiting headcount halved. Note what *didn't* get worse: days-to-fill fell, jobs-closed-with-a-hire rose, and stage-1 progression actually *improved*. Companies are still hiring at a normal clip and closing roles successfully. What collapsed is **your probability of being read**.

The mechanism is AI, but not the mechanism people name: **AI made applying free, so everyone applies everywhere, so the top of the funnel is noise and the screen got brutal.** That is a distribution problem, not a competence problem — and it has a completely different solution than "grind more LeetCode."

### Graduate outcomes

**NY Fed, "The Labor Market for Recent College Graduates," 2026:Q2 (primary, fetched):** unemployment for recent grads **~5.6%**, underemployment **42%** ("edged up").

`[SECONDARY]` Multiple outlets citing the NY Fed's by-major table report **CS ~6.1%** and **computer engineering ~7.5%** unemployment for recent grads, against ~5.6% for all majors. I attempted to download the NY Fed's `compare-majors.xlsx` directly and the server returned an HTML page rather than the spreadsheet at every URL variant I tried, so **I could not verify the by-major figures from primary source.** They are widely repeated and plausible; they are not confirmed here.

If roughly right, the finding is uncomfortable but modest: **CS grads are somewhat worse off than the average grad, not catastrophically so.** A ~0.5pp gap over the all-major rate does not support "worst job market in decades" framing.

### Layoffs

`[SECONDARY]` — layoffs.fyi and trueup.io both blocked. Figures attributed to layoffs.fyi across several outlets:

| Year | Employees | Companies |
|---|---|---|
| 2023 | 429,608 | — |
| 2024 | 152,922 | 551 |
| 2025 | 122,549 | 257 |
| 2026 (to Sept 10) | 128,536 | 299 |

2026 has already passed 2025's full-year total, but **across fewer companies than 2024** — consistent with a few very large cuts rather than broad distress. Well below the 2023 peak.

### The AI-and-junior-hiring question: what the data does and does not support

The most-cited study is Brynjolfsson, Chandar & Chen, **"Canaries in the Coal Mine?"** (Stanford Digital Economy Lab, ADP payroll microdata). Their **August 12, 2026 update** — fetched from the primary source:

> Employment among workers aged 22–25 in highly AI-exposed occupations "now stands about **19% below** where it would be if it had kept pace with employment among similarly aged workers in less-exposed occupations." The gap widened from **15% in July 2025 to 19% by June 2026.**

Now the part that almost never gets quoted, **in the authors' own words on that same page**:

1. These are **"descriptive patterns, not causal estimates."**
2. **"Gaps between more- and less-exposed young workers shrink when we account for education."**
3. **"Some differential trends are visible before the widespread use of generative AI"** — i.e. there are pre-trends, which is exactly what would undermine a causal AI reading.
4. The authors stress **no single study should be viewed as definitive.**
5. Critically: their findings **"remain when we exclude technology firms and computer occupations."**

**Point 5 deserves to be shouted.** The headline result *survives removing software entirely*. That means it is **not primarily a story about software engineering** — it is an economy-wide young-worker pattern. Using this paper as evidence that AI is destroying junior SWE jobs is a direct misreading of the source, and it is the single most common misuse of research in this entire discourse.

**What the data actually supports:** young workers in AI-exposed occupations broadly are doing worse than their peers; the effect is partly confounded by education and pre-existing trends; software-specific causation is not established.

**What it does not support:** "AI has eliminated entry-level software engineering." Software-dev postings are up 15% year-over-year. Both facts are true at once.

### Role mix

`[SECONDARY]` Google's Sundar Pichai is widely reported to have said in an **April 22, 2026** blog post that **75% of new code at Google is AI-generated and engineer-approved**, up from 50%. I could not locate the primary post on blog.google (site search returned nothing parseable). Even taken at face value, "AI writes the code, engineers approve it" describes a **shift in what the job is**, not a reduction in how many people do it — and it is an argument for review/judgment/systems skill over typing speed.

---

## 3. The AI-engineer / ML-systems loop as it exists now

**Finding: "AI engineer" is not yet a stable role with a stable interview, and — this is the important part — essentially no employer publishes its loop. Every confident loop breakdown you will find online is produced by a company selling interview prep.**

### What I could verify from primary sources

I probed company career pages directly:

| Source | Result |
|---|---|
| `anthropic.com/careers` | **200 — publishes partial process** |
| `google.com/about/careers/applications/how-we-hire` | 200, but the fetch returned only navigation; no extractable loop detail |
| `amazon.jobs/.../interviewing-at-amazon` | 200 — names stages only (Application → Assessments → Phone Screen → Interview Loop); **no round count, no per-round criteria, no gen-AI policy** |
| `openai.com/careers/interviewing-at-openai/` | **403 Forbidden** |
| `metacareers.com` interview-prep paths (3 variants tried) | **404** |

**The only substantive primary text I found is Anthropic's**, and it is thin:

> "We use live coding tools like Colab and CodeSignal. You can look things up—just be comfortable with basic syntax and standard libraries so it doesn't eat up your time."

and on AI use by candidates:

> "Where it makes sense, we invite you to use Claude to show us more of you: your unique perspective, skills, and experiences."

Two things worth extracting. **Colab, not a whiteboard** — the format is a notebook, which rewards fluent iteration over memorized patterns. And **look-up is explicitly permitted**, which quietly deletes the entire "memorize the standard library" prep genre for this employer.

### What I found but will not dress up as fact

Searches for AI-engineer loop structure returned **only** coaching companies, Substacks, and content-marketing blogs — Exponent, InterviewKickstart, IGotAnOffer, Prepfully, HelloInterview, MockExperts, assorted Medium posts. These recycle each other. The oddly precise numbers that circulate — *"40% RAG/evals/agents, 30% production systems, 20% LLM internals, 10% behavioral,"* *"roughly one in three AI roles includes a take-home,"* *"the loop is ~60% GenAI-focused"* — have **no stated methodology, no sample, and no named source.** `[UNVERIFIED — aggregator content with commercial incentive; no primary basis located]`

Likewise `[SECONDARY]`: reports that **Google is piloting a Gemini-assisted coding round** replacing one of two onsite coding interviews for junior/mid US roles, plus a new "code comprehension" round, evaluating "AI fluency, including prompt engineering, output validation, and debugging." And `[SECONDARY]`: that **Meta is piloting an AI-enabled coding interview** and added a monitored 90-minute CodeSignal OA. Both are plausible and directionally consistent with Anthropic's published stance. **Neither is confirmed by a primary employer source.** I tried.

### What the job postings actually say — the substitute for a published loop

Since loops aren't published, I went to the next-best primary evidence: **the employers' own live postings.** From 2,993 active new-grad listings, **168 carry an AI-engineer-family title** (AI engineer / MLE / applied AI / GenAI / LLM engineer / forward-deployed).

The pattern in those 168 is the finding:

- **TikTok's MLE graduate roles are uniformly `PhD`-flagged** — "Machine Learning Engineer Graduate – Global E-commerce Recommendation," "CV/NLP/Multimodal LLM Machine Learning Engineer Graduate," all PhD.
- The **non-PhD "AI Engineer" roles cluster at enterprise IT, healthcare payers, and consulting** — Excellus BCBS ("AI Engineer 1/2"), Evolver, Guidehouse ("Border Security AI/ML Engineer"), ShyftLabs, Sajix ("Machine Learning Engineer Trainee"), Innodata, Tax Relief Advocates.
- The genuinely interesting bachelor's/master's-accessible applied-AI product roles are a **short list**: **Palantir Forward Deployed Software Engineer** (multiple openings, the largest single cluster), SpaceX Applied AI–Starlink, Lightfield, NewsBreak, JP Morgan Applied AI, Tesla Optimus.

**So: "AI engineer" at the new-grad level currently bifurcates into (a) PhD research-adjacent roles you are not eligible for, and (b) enterprise integration roles with ordinary SWE loops and a GenAI veneer** — with a thin, high-quality middle. The role is not yet stable, and neither is its interview.

**Practical read:** for (b) and for the good middle, **the loop is a SWE loop.** Palantir FDE screens for systems + product judgment + client-facing communication, not for attention-mechanism trivia. Which sets up the next section.

---

## 4. Dual-targeting: viable or fatal?

**Position: viable — and for your specific profile, the *split is mostly illusory*, because the two loops share ~80% of their surface. The genuinely fatal version is different from the one people warn about.**

### First, the honest disclosure

**There is no credible study on whether splitting interview preparation across SWE and AI/ML works at the new-grad level.** I searched the labor-economics literature. What comes back is the generalist-vs-specialist literature — Custódio/Ferreira/Matos on **CEO** pay, Molina-Domene (IZA) on **labor specialization as a market friction**, ScienceDirect on **multitasking efficiency**, and an HBR piece on generalist offers. None of it is about early-career technical hiring, none of it is about interview preparation, and **applying it here would be a category error.** Anyone who cites "the research says generalists get better offers" at you is stretching a CEO-compensation finding past breaking point.

So I'll argue from the structural evidence I actually collected.

### The structural evidence

From the 2,993 active listings:

| Segment | Roles | PhD-flagged |
|---|---|---|
| AI/ML titled (excl. annotation gig work) | 603 | **234 (38.8%)** |
| SWE titled | 799 | **62 (7.8%)** |
| All active | 2,993 | 465 (15.5%) |

**AI/ML new-grad roles are five times more likely to be PhD-gated than SWE roles.**

Now strip out what you can't or shouldn't target — cleared employers, annotation vendors, ByteDance/TikTok — and the AI/ML side collapses:

> **235** AI/ML roles remain. **60** are PhD-flagged. **→ 175 realistically-accessible AI/ML new-grad roles**, versus **~799 SWE roles.**

**The AI/ML new-grad market accessible to a non-PhD master's student is roughly one-fifth the size of the SWE market.** That is the number that should drive your allocation, and I have not seen it quoted anywhere.

### Why the "split" is less costly than it sounds

The standard warning — *you'll clear neither bar* — assumes two disjoint preparation surfaces. Look at what each loop actually contains:

- **Shared, and dominant in both:** data structures & algorithms; distributed systems; system design; databases; cloud; debugging; communication. Anthropic's published format is a **Colab coding round with look-up allowed** — that is a general engineering screen.
- **AI-specific increment:** retrieval/RAG design, evaluation methodology, LLM serving and cost/latency reasoning, agent failure modes.
- **SWE-specific increment:** classic product/API design, frontend depth if you target fullstack.

You are described as already advanced in LLMs, fullstack, system design, distributed systems, cloud and databases. **The shared core is the bulk of both loops, and you already hold it.** The marginal cost of covering both is the *increment*, not two full preparations. For someone at your level the increment is small.

### The version that IS fatal

Not "preparing for both." **Presenting as both.** One resume that says "fullstack and AI/ML" reads as unfocused to both screens — and at 203 applications per hire with a 7.6% stage-1 progression rate, an ambiguous resume dies at the top of the funnel where nobody is reading charitably.

**The resolution is positioning, not preparation.** Prepare one merged core. Maintain **two resumes** with different emphasis and project ordering, each targeted at its own req. This costs you almost nothing and removes the actual failure mode.

### Where I'd allocate

Roughly **70% SWE / 30% AI-engineer**, and let the AI 30% be **applied/product AI** (Palantir FDE, applied-AI product teams) rather than research-adjacent ML. Reasons: the SWE pool is ~4.5x larger; the AI research pool is PhD-gated against you; the applied-AI roles interview as SWE roles anyway, so the 30% is largely covered by the 70%; and — the wage-level point from §1 — **SWE roles at high-comp employers put you in a better H-1B lottery bracket than mid-market "AI engineer" titles do.** The title "AI Engineer" at Excellus BCBS is worth less to you on every axis, including immigration, than "Software Engineer" at Citadel Securities.

**Dual-targeting is viable. Dual-*identity* is fatal.**

---

## 5. What converts

**Finding: the best-evidenced lever is not referrals and not projects — it is applying through the company's own careers site instead of an aggregator. The data on this is strong, specific, and almost universally ignored.**

### The one genuinely good dataset

Greenhouse, March 2026 benchmark (6,000+ companies, 640M+ applications). **Application share vs. hire share, 2025** — extracted from their PDF:

| Channel | % of applications | % of hires | Conversion ratio |
|---|---|---|---|
| External job boards (LinkedIn, Indeed…) | **49.9%** | **22.6%** | **0.45×** |
| **Company job boards (own careers site)** | **23.8%** | **34.4%** | **1.45×** |
| Referrals | *not in top 5 (<2.9%)* | **11.6%** | **>4×** |
| Recruiter-sourced | 2.9% | 9.7% | **3.3×** |
| Social media | 5.6% | — | — |
| Other | 3.2% | 10.6% | — |

Greenhouse's own commentary:

> "External job boards contribute less than a quarter of hires despite driving half of all applications. In 2024, they accounted for only 17% of hires while generating nearly half of all applications."

> "Company job boards are the top source of hires. They account for 34% of hires while generating only 24% of applications."

> Recruiters "source nearly 10% of hires despite contributing only 3% of applications. This is the highest conversion rate of any channel."

**The actionable finding: the same application submitted on a company's own careers page converts roughly 3x better than via LinkedIn/Indeed.** Company careers site is the **#1 hire source outright** — bigger than referrals, bigger than external boards. This is free, requires no network, and takes an extra two minutes per application. It is the highest-ROI behavioral change available to you and I have never seen it in a new-grad advice thread.

Second-order: **recruiter-sourced is the highest-converting channel.** You cannot apply into it — but you can become *findable*. That reframes LinkedIn/GitHub presence from "personal brand" fluff into the mechanism that feeds the best-converting channel in the funnel.

### Referrals: real, but oversold by roughly an order of magnitude

Referrals produce **11.6% of hires** in the Greenhouse data. From <2.9% of applications, that is a strong per-application multiplier — call it 4–8x. **Real and worth pursuing.**

But compare the widely-circulated vendor claims: *"28.2% apply-to-hire conversion for referrals vs 2–5% from job boards"*; *"7% of applicants, 40% of hires."* These come from **referral-software vendors marketing referral software** (Eqo, ERIN, Jobvite, Hellora). The 40%-of-hires figure is **3.4x higher than what a 640M-application ATS dataset shows**. `[SECONDARY — vendor marketing, contradicted by better data]`

The peer-reviewed anchor, verified via Crossref:

- **Burks, Cowgill, Hoffman & Housman (2015), "The Value of Hiring through Employee Referrals,"** *Quarterly Journal of Economics* **130(2): 805–839**, DOI `10.1093/qje/qjv010` — ✅ verified.
- **Hoffman (2017), "The value of hiring through employee referrals in developed countries,"** *IZA World of Labor*, DOI `10.15185/izawol.369` — ✅ verified.

Note what the QJE paper is: referral value studied in **trucking, call centers and IT** at specific firms. It finds referred workers are somewhat more productive and much less likely to quit. **It does not measure new-grad SWE application conversion**, and citing it as if it did would be dishonest.

### Portfolio vs. open source vs. competitive programming

**There is no good data.** I looked. No controlled study, no ATS-scale dataset, no employer publication measures the offer-rate effect of portfolio projects vs. OSS contributions vs. Codeforces rating for new-grad SWE.

Everything asserting otherwise is a blog post with a prior. **Anyone giving you a confident ranking here is making it up**, including anyone who tells you competitive programming is useless and anyone who tells you it's decisive.

The only defensible inferences, both weak:
- `[SECONDARY]` NACE reports **70% of employers use skills-based hiring, up from 65%**, and screen resumes for "evidence of teamwork, problem-solving, and communication." Generic, self-reported, 185 respondents.
- Structural, from §5's funnel data: at **203 applications per hire** and **7.6% stage-1 progression**, a resume signal's value is almost entirely in whether it survives a ~10-second screen. That favors **one legible, specific, verifiable artifact** over a long list. It does not tell you which kind.

### Resume signals that measurably matter

**Honestly: I found no measurement.** The Greenhouse dataset measures channels, not content. NACE measures employer self-report, which is famously disconnected from behavior.

What I will say is derived rather than measured: the funnel data says **distribution beats polish**. Doubling your resume's quality does nothing if it arrives through the 0.45x channel. Moving the same resume to the 1.45x channel triples it. Optimize the channel first.

---

## 6. Live, high-signal sources

All figures below from the **GitHub API** on **2026-09-29** (stars, `pushed_at`, `archived`). Staleness is flagged because staleness is signal.

### Job trackers — the ones that matter for your cycle

| Repo | Stars | Last push | Status |
|---|---|---|---|
| `SimplifyJobs/Summer2027-Internships` | 47,774 | 2026-09-29 | ✅ live today |
| `SimplifyJobs/New-Grad-Positions` | 18,124 | 2026-09-29 | ✅ live today — **raw JSON at `.github/scripts/listings.json` on the `dev` branch**; this is the dataset behind §1/§3/§4 |
| `speedyapply/2027-SWE-College-Jobs` | 9,394 | 2026-09-29 | ✅ live today |
| `vanshb03/New-Grad-2027` | 2,680 | 2026-08-21 | ⚠️ 5 weeks stale |
| `zapplyjobs/New-Grad-Jobs-2027` | 1,564 | 2026-09-29 | ✅ live today, small |
| `jobright-ai/2026-Software-Engineer-New-Grad` | 488 | 2026-09-29 | ✅ live, small, vendor-run |
| `poteto/hiring-without-whiteboards` | 52,252 | 2026-09-24 | ✅ live |

Note: `SimplifyJobs/Summer2026-Internships`, `coderQuad/New-Grad-Positions` and `Pitt-CSC/Summer2025-Internships` returned **redirect or 404** — superseded, don't bookmark them.

### SWE / system design

| Repo | Stars | Last push | Verdict |
|---|---|---|---|
| `donnemartin/system-design-primer` | 372,518 | 2026-09-15 | ✅ live — still the canonical reference |
| `yangshun/tech-interview-handbook` | 143,032 | 2026-08-07 | ✅ live |
| `codecrafters-io/build-your-own-x` | 550,621 | 2026-07-14 | ✅ live |
| `karanpratapsingh/system-design` | 46,377 | 2026-07-08 | ✅ live |
| `ashishps1/awesome-system-design-resources` | 41,898 | 2026-02-16 | ⚠️ 7 months |
| `ashishps1/awesome-low-level-design` | 27,134 | 2026-08-19 | ✅ live |
| `InterviewReady/system-design-resources` | 18,515 | 2025-07-16 | ⚠️ 14 months |
| `greatfrontend/awesome-front-end-system-design` | 8,537 | 2026-03-03 | ⚠️ 7 months |
| `ashishps1/awesome-behavioral-interviews` | 8,879 | 2025-08-19 | ⚠️ 13 months |
| **`jwasham/coding-interview-university`** | **362,132** | **2025-08-28** | 🔴 **13 months stale** — enormous star count, no longer maintained. Stars are a lagging indicator; don't mistake them for currency. |
| `ByteByteGoHq/system-design-101` | 90,099 | 2025-04-04 | 🔴 **18 months stale** |
| `kdn251/interviews` | 65,262 | 2025-05-12 | 🔴 16 months stale |
| `checkcheckzz/system-design-interview` | 23,803 | 2023-04-03 | 🔴 **3.5 years dead** |

### AI / ML engineering

| Repo | Stars | Last push | Verdict |
|---|---|---|---|
| `Shubhamsaboo/awesome-llm-apps` | 140,221 | 2026-09-29 | ✅ live today |
| `microsoft/generative-ai-for-beginners` | 120,786 | 2026-09-24 | ✅ live |
| `rasbt/LLMs-from-scratch` | 105,758 | 2026-09-22 | ✅ live — best for LLM internals depth |
| `punkpeye/awesome-mcp-servers` | 95,681 | 2026-09-27 | ✅ live |
| `vllm-project/vllm` | 92,945 | 2026-09-29 | ✅ live — **read the code; this is ML-systems interview material** |
| `openai/openai-cookbook` | 76,265 | 2026-09-29 | ✅ live |
| `microsoft/AI-For-Beginners` | 69,261 | 2026-09-16 | ✅ live |
| `NirDiamant/RAG_Techniques` | 29,631 | 2026-09-21 | ✅ live — most directly loop-relevant for RAG rounds |
| `aishwaryanr/awesome-generative-ai-guide` | 29,638 | 2026-09-17 | ✅ live |
| `NirDiamant/GenAI_Agents` | 24,420 | 2026-09-28 | ✅ live |
| `stas00/ml-engineering` | 19,062 | 2026-09-23 | ✅ live — best single ML-systems/infra resource |
| `google-gemini/cookbook` | 17,802 | 2026-09-29 | ✅ live |
| `DataTalksClub/machine-learning-zoomcamp` | 14,628 | 2026-09-23 | ✅ live |
| `mlabonne/llm-course` | 83,228 | 2026-02-05 | ⚠️ 8 months |
| `huggingface/smol-course` | 6,760 | 2026-09-17 | ✅ live |
| `karpathy/nanoGPT` | 63,452 | 2025-11-12 | ⚠️ 10 months (stable by design) |
| `hijkzzz/Awesome-LLM-Strawberry` | 6,907 | 2025-12-17 | ⚠️ 9 months |
| **`anthropics/courses`** | **22,865** | **2026-08-28** | 🔴 **ARCHIVED** — read-only |
| `khangich/machine-learning-interview` | 12,827 | 2023-08-31 | 🔴 **3 years dead** — pre-LLM era, actively misleading now |
| `chiphuyen/machine-learning-systems-design` | 10,681 | 2023-04-15 | 🔴 **3.5 years dead** |
| `eugeneyan/applied-ml` | 30,458 | 2024-07-18 | 🔴 26 months stale |
| `ray-project/llm-numbers` | 4,319 | 2024-01-16 | 🔴 32 months — **numbers are wrong now**; costs have moved an order of magnitude |
| `SkalskiP/courses` | 6,487 | 2024-04-22 | 🔴 29 months |

**The staleness pattern is the finding.** Four of the most-recommended ML-interview repos — Chip Huyen's, Khang Pham's, `applied-ml`, `llm-numbers` — have been dead for 2–3.5 years and describe a pre-LLM world. They still top every recommendation list because star counts don't decay. **Their combined 58k stars are a trap.** Check `pushed_at` on anything anyone recommends to you.

### Newsletters & blogs — last-post dates verified via RSS today

| Source | Last post | Verdict |
|---|---|---|
| **The Pragmatic Engineer** (Gergely Orosz) | 2026-09-29 | ✅ best single source on hiring-market reality |
| **Latent Space** (swyx) | 2026-09-29 | ✅ the AI-engineer beat, by the people who coined the title |
| **Simon Willison** | 2026-09-29 | ✅ highest-signal daily applied-LLM notes |
| **ByteByteGo** | 2026-09-29 | ✅ system design |
| **MarkTechPost** | 2026-09-29 | ✅ volume over depth |
| **Import AI** (Jack Clark) | 2026-09-28 | ✅ policy + capability trends |
| **System Design One** | 2026-09-28 | ✅ |
| **Julia Evans** | 2026-09-27 | ✅ debugging/systems fundamentals |
| **Interconnects** (Nathan Lambert) | 2026-09-22 | ✅ best on post-training/RLHF |
| Eugene Yan | 2026-06-21 | ⚠️ slowed to quarterly |
| **Chip Huyen's blog** | **2025-01-16** | 🔴 **20 months stale** — the book stands; the blog does not |
| The Batch (DeepLearning.AI) | no RSS found | — site is live (200), feed not discoverable |

### Papers — every arXiv ID below resolved via the arXiv API to the title shown

| ID | Title | Published |
|---|---|---|
| `1706.03762` | Attention Is All You Need | 2017-06-12 |
| `2005.14165` | Language Models are Few-Shot Learners | 2020-05-28 |
| `2005.11401` | Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks | 2020-05-22 |
| `2203.02155` | Training language models to follow instructions with human feedback | 2022-03-04 |
| `2308.11432` | A Survey on Large Language Model based Autonomous Agents | 2023-08-22 |
| `2312.10997` | Retrieval-Augmented Generation for Large Language Models: A Survey | 2023-12-18 |
| `2404.16130` | From Local to Global: A Graph RAG Approach to Query-Focused Summarization | 2024-04-24 |

Non-arXiv, verified: **Brynjolfsson, Chandar & Chen, "Canaries in the Coal Mine? Six Facts about the Recent Employment Effects of Artificial Intelligence"** — Stanford Digital Economy Lab, August 2026 update at <https://digitaleconomy.stanford.edu/news/canariesaug26/>, with a live **Canaries Dashboard**. Track the dashboard, not the headlines about it.

### Things to track through 2027

- **Federal Register API** for RIN **1653-AA97** (the OPT/STEM-OPT rulemaking) and the fate of proposed rules **2026-18631** (60-day grace period) and **2026-17324** ($103,265 fee). The API is free, unauthenticated, and more reliable than any immigration-news site.
- **FRED series `IHLIDXUSTPSOFTDEVE`** — one curl gives you the real state of software hiring demand, updated continuously.
- **NACE Job Outlook 2027**, expected around November 2026.
- **NY Fed college labor market page**, updated quarterly.

---

## Where I'd push back

**1. "Referrals are everything."** They're 11.6% of hires. The conventional advice has you spending weeks cold-messaging strangers on LinkedIn for a 4–8x per-application multiplier on a channel you can barely scale — while ignoring that **applying on the company's own careers site instead of LinkedIn is a ~3x multiplier that costs two minutes and requires no one's permission.** Company job boards are the **#1 source of hires outright (34.4%)**. Fix your channel before you farm your network. The referral-industrial complex's numbers come from companies selling referral software, and they're off by ~3.4x versus a 640-million-application dataset.

**2. "AI killed entry-level SWE."** The single most-cited study **explicitly says its result survives excluding computer occupations and tech firms.** It is not a software finding. Meanwhile software-dev postings are **+15% year-over-year and +26% off the trough.** The people telling you the door is closed are reading a paper that says something else, about other occupations, and whose authors call it descriptive rather than causal with visible pre-trends. Believe the gloom and you'll under-apply into a recovering market — which is the actual risk here, not over-optimism.

**3. "The bar went up."** The Greenhouse data says otherwise on every metric that would show a rising bar: stage-1 progression **improved** (+4.4%), days-to-fill **fell**, jobs-closed-with-a-hire **rose**. What changed is **203 applications per hire, up 158%**, against **55% fewer recruiters**. You are not being judged more harshly. You are **not being read.** These call for opposite responses — the first says "get better," the second says "get seen" — and almost everyone is optimizing the wrong one.

**4. The sponsorship conversation is aimed at the wrong question.** Everyone asks "does this company sponsor?" The rule that will actually decide your outcome is **weighted selection**: wage level I gets **one** lottery entry, level IV gets **four**. A new-grad offer is level I–II by construction. **This means compensation *is* your immigration strategy** — a higher-paying offer isn't just more money, it's materially better odds of being allowed to work at all. Nobody frames it this way. It should change your target list: a $200k quant or top-tier product offer at level III beats a $120k "AI Engineer" title at level I on an axis most candidates never consider. And if the **$103,265 fee rule** finalizes, it strips the **advanced-degree exemption** — which is to say it specifically deletes the edge your master's currently buys you. Watch that docket more closely than you watch any job board.

**5. "Pick a lane — you can't do both SWE and AI/ML."** Half-right, wrongly aimed. **Preparing for both is cheap** because the loops overlap heavily and you already hold the shared core; Anthropic's own published format is a Colab coding round with look-up allowed, which is a general engineering screen. What's fatal is **presenting as both on one resume** into a funnel where 7.6% survive stage one. Two resumes, one preparation. And note the number nobody quotes: after removing cleared employers, annotation vendors and ByteDance/TikTok, there are **~175 realistically-accessible non-PhD AI/ML new-grad roles versus ~799 SWE roles.** The "AI/ML is where the jobs are" premise is **backwards at your degree level** — AI/ML roles are **5x more likely to be PhD-gated** (38.8% vs 7.8%).

**6. "AI Engineer is the hot role — chase the title."** At new-grad level the title currently splits into PhD research roles you're ineligible for and **enterprise-IT integration work at health insurers and government consultancies**. The live postings show it plainly. A "Software Engineer" req at a high-comp product company beats an "AI Engineer" req at a mid-market firm on compensation, on learning, on career optionality, **and on H-1B lottery weighting.** The title is worth less than it sounds; the wage level is worth more.

**7. Stop trusting star counts.** `jwasham/coding-interview-university` has **362k stars and hasn't been touched in 13 months.** Four of the most-recommended ML-interview repos have been **dead for 2–3.5 years** and describe a pre-LLM world — `llm-numbers` (4.3k stars) is quoting cost figures that are off by an order of magnitude. GitHub stars never decay, so the recommendation lists never update. **Check `pushed_at` before you trust anything**, including anything in this report a month from now.

**8. On this report itself.** The two loudest claims in circulation — that Google now runs Gemini-assisted interviews, and that 75% of Google's code is AI-written — I could **not** confirm from primary sources despite direct attempts (OpenAI careers 403'd, Meta's interview pages 404'd, Google's returned only navigation). They may well be true. But notice that **the entire "how interviews work in 2026" genre rests on sources that are selling you interview prep**, and that when you go to the employers themselves, almost none of them publish anything. Calibrate accordingly — including about the parts of this document I've labelled `[SECONDARY]`.
