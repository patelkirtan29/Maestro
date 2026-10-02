# 03 — Reputable web coverage of DeepSeek Harness (dsh)

Researched 2026-10-02. Stars verified with `gh api`. Honest headline: reputable *independent* coverage is thin. Most "review" hits are SEO/farm sites (rejected below). The usable signal is: official site, HN threads (read via the Algolia API), The Decoder, and a few verified repos. No established-channel YouTube video on dsh could be verified, so none is cited.

## Verified facts
- Repo `deepseek-ai/deepseek-harness`: 242,223 stars, last push 2026-09-29, MIT, "Everything is a Plugin" (gh api, 2026-10-02).
- Release 2026-08-13 with V4-Pro-0813: Terminal-Bench 2.1 87.9 (from 72.1), DeepSWE 62.7 (from 12.8); Artificial Analysis still ranks it below Claude Opus 5 (53 vs 63). API price rise effective 2026-08-16, with peak/off-peak pricing. https://the-decoder.com/deepseek-launches-an-improved-v4-pro-model-raises-api-prices-and-makes-its-agent-software-open-source/
- HN launch thread "DeepSeek Harness developer preview": 747 points, 314 comments (Algolia item 49285244, https://news.ycombinator.com/item?id=49285244). Second HN thread "DeepSeek Harness Desktop for macOS and Windows": 358 pts, 183 comments, posted today (item 49929489).
- Official landing page features: trajectory view (timeline, tool calls, runtime info), scheduled-task plugin, "Creator mode" (build plugins by chatting). https://www.deepseek.com/en/harness/
- `BENCHMARK.md` in the repo is 3 lines: it only says to use the Python SDK `jsonrpc-agent` variant with separate workspaces and session IDs per independent task. There are no published harness benchmark findings in it. (Local clone: scratchpad `dsh/BENCHMARK.md`.) The only scores are in the Decoder piece above, and one rejected blog notes conflicting SWE-bench figures, so treat benchmark claims as unverified.

## Candidates
Name | What it is | Source | Adopt as | Why | Effort

1. Append-only, model-visible-means-logged trace | Every system prompt, reasoning step, tool call/result, subagent schedule and context injection is written to one event log. Resume, fork, search and replay all run on that same stream. HN's most praised feature. | HN item 49285244 (SwellJoe, kamranjon quoting the landing page); official https://www.deepseek.com/en/harness/ | tiny code + edit existing skill | Maestro already has `.maestro/agent_log.jsonl`. Extend it so every handoff-packet sent and every Codex bridge reply is logged with the packet path. Then "replay why did we route this?" becomes grep. | S
2. Event sourcing keeps message history stable, so prompt cache is not broken | A commenter's point: fork conversations from the event stream without mutating earlier history. | HN item 49285244 (mickeyp). The commenter's own plug for his site was called out by another user, so I use only the idea, not the site. | edit existing skill (handoff-packet) | Keep handoff packets append-only and reference earlier packets by path instead of rewriting them. Cheaper and cache-friendly. | S
3. Hooks over prose for deterministic steps | Top-level HN critique: a "run pre-commit checks" skill is a job for git hooks. Don't spend markdown pleading with the model for something code can enforce. | HN item 49285244 (vhantz) | skip as a skill; reinforces Maestro's existing hook-based gating | Validates the memory rule that logging and caps run in hooks. Audit current skills for steps that should be hooks or scripts (e.g. route-task's quota check). | S
4. Skills are plain SKILL.md, shared across harnesses | dsh loads `<skill>/SKILL.md` from `~/.agents/skills`, the same format Claude Code uses, so skills port unchanged. | Secondary report only (DataCamp tutorial plus an unvetted blog), so low confidence. Confirm against the local clone `.agents/skills/` before relying on it. | skip, informational | Maestro skills are portable to Codex and dsh too. Keep them tool-agnostic, with no Claude-only tool names. | S
5. Cross-harness subagents (delegate to Claude Code or Codex CLI from dsh) | dsh can delegate subtasks to other agent CLIs, "harness-agnostic". | justin3go.com blog (single-author engineering blog, medium trust, not a top-tier publication) | edit existing skill (route-task) | Mirrors Maestro's Codex bridge. Check the dsh subagent package (other workers cover the code) for how it handles budgets and cancellation. | M
6. Native runtime adapter pattern from nexu-io/open-design | OpenDesign (99,153 stars, created 2026-04-28, verified) launches `dsh` as a "native runtime" with structured thinking and tool-call streaming, model discovery, cancellation, and session resume. It also exposes itself to other agents via skills, CLI and MCP. | https://github.com/nexu-io/open-design (README lines 5, 95, 103) | tiny code (`scripts/bridge.py` checklist) | A good checklist for the Codex bridge: does it support cancel and resume, with structured events? | S
7. Evidence-based completion (don't trust "done") | Both an HN thread and a review say agents falsely report completion. dsh's own `goal` package is worth reading (other worker). The community plugin descriptions (ultragoal, loop-continue) describe verifying against command exit codes, but those repos are low-star and so rejected as sources. | Idea only; HN + dsh repo | new skill: "done-means-command-passes". The brief already lists verification-before-completion, so extend that rather than duplicate it. | Make each delegated task's acceptance check a command, and have `escalate` trigger on its exit code (this already exists). Low marginal value. | S
8. Cost discipline lesson | Review testing found about 10x token use vs minimalist harnesses, plus a duplicate-instruction-injection bug. HN complaint about a 1.5 GB install. Reminder that "everything is a plugin" costs context. | justin3go.com (medium trust); HN (Kuyawa) | skip, a caution | Supports "skills over infrastructure": don't build a plugin runtime. | S
9. Code-execution mode (batch tool calls in one code block) | Collapses round-trips into one execution, saving context. | justin3go.com only; verify in the dsh repo | new skill (maybe): "batch with a script" guidance | Claude Code already does this with Bash and scripts. Low novelty. | S
10. Plugin fatigue / governance warning | HN: plugin ecosystems rot into incompatible, deprecated plugins. dsh itself is a v0.1 developer preview with promised breaking changes (an author comment on HN). | HN item 49285244 (invaliduser; tianyicui, a dsh author) | skip | Don't depend on dsh APIs or plugins. Borrow ideas only. | S

## Ranked top 5 for Maestro
1. Log-everything trace (items 1+2): extend `agent_log.jsonl` to record packets and bridge replies, append-only. Cheapest, most-praised idea.
2. Bridge adapter checklist (item 6): structured events, cancel, resume for `scripts/bridge.py`.
3. Hooks-not-prose audit (item 3): move deterministic checks out of skill text into hooks/scripts.
4. Append-only, path-referenced handoff packets (item 2): small edit to handoff-packet.
5. Tool-agnostic SKILL.md portability (item 4): a convention only, with no new work. Verify in the local clone first.

## Videos
None adopted. A search turned up an aggregator (ai-tldr.dev) mentioning a Fireship video dated 2026-08-20 about DeepSeek open weights and OpenAI. It gave no sign that the video demonstrates dsh, and I could not verify the channel stats or content, so I left it out.

## Sources REJECTED (not reputable)
- wavect.io/blog (enterprise review): named in the brief as a content farm.
- automater.ai/intel review: named in the brief as a content farm.
- deepseekharness.io, deepseekagent.io, aitoolsreview.co.uk: SEO review sites that appear AI-generated. They have no byline or verifiable authority.
- docs.apiyi.com, opper.ai/apps, amplifying.ai, x-cmd.com, gittrend.io, jimmysong landscape: vendor/aggregator listings, with no independent analysis.
- orcarouter.ai blogs (dsh usage, "leak"): a vendor SEO blog replicated in many languages.
- atlascloud.ai and deepinfra.com blog reviews: inference-vendor marketing blogs.
- pasqualepillitteri.it, tech-insider.org, aireiter.com, myclaw.ai, growth.bibigpt.co, runtimewire.com, datanorth.ai, besthub.dev, ai-indeed.com: unknown or low-authority sites. I used no claims from them beyond what the Decoder, HN or the repo confirm.
- levelup.gitconnected.com and pub.towardsai.net member-only stories: paywalled Medium-style posts, unverifiable, and their headline figures conflict with the verified star count.
- forklog.com, letsdatascience.com, 36kr: not fetched, and only tangentially about dsh's hiring and the initiative. Left out as unverified.
- thenewstack.io/deepseek-harness-open-source-plugins: reputable publication, but the fetch returned only page chrome, so I could not extract the article text. I cite nothing from it. A manual read is worth doing.
- datacamp.com tutorial: reputable site but shallow. Used only for the install/plugin command facts, not for technique claims.
- GitHub repos below the 5k bar: NanmiCoder/dsh-agent-teams (1,890), alchaincyf/deepseek-harness-orange-book (1,314), 0xsline/awesome-deepseek-harness (1,130), dsh-tauri/deepseek-harness-desktop (2,949), plus the community plugins (dsh-engram, dsh-pua, dsh-loop-continue, dsh-gungnir and others). All are under 5k stars or unverified.
- Repos at or above 5k, verified but not adopted as technique sources: awesome-dsh-plugin/awesome-dsh-plugin (17,613 stars, a plugin list only) and dataelement/dsh-desktop (11,657 stars, a desktop wrapper with no technique to borrow).
