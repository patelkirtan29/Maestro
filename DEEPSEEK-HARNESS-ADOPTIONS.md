# DeepSeek Harness → Maestro: what we adopt

**Status:** finalized and built 2026-10-02 (A–N); living list, upgraded as we go.
The 2026-10-02 additions (G, I, J, K, L, M, N) await an independent review.
**Source:** [`deepseek-ai/deepseek-harness`](https://github.com/deepseek-ai/deepseek-harness)
(MIT) at commit `639ed01`, plus official OpenAI Codex docs. Research and
reasoning: [`.maestro/research/dsh/`](.maestro/research/dsh/) (synthesis in
[`00-synthesis.md`](.maestro/research/dsh/00-synthesis.md)).

We borrow **ideas and skills**, not the runtime. DeepSeek Harness itself and the
DeepSeek model are not part of Maestro (no free tier for agent use; see
[`BRIDGE.md` §10](BRIDGE.md#10-considered-and-not-adopted)).

---

## 1. Adopted (live)

| # | What | Maestro location | From DeepSeek Harness |
|---|---|---|---|
| A | One skill source, shared by Claude and Codex | `.agents/skills/` → symlinks in `.claude/skills/`, `.agents/skills/` | `.claude/skills -> .agents/skills` layout (Maestro already had it) |
| B | Posture (read-only / workspace-write / full-access), blocked-not-waiting, bounded results (head/tail + path) | `handoff-packet`, `route-task` | permission presets; `agent-experience` skill |
| C | `fresh-loop`: capped rounds of fresh agents, leader re-runs the check, stop on cap / repeated blocker / quota | `.agents/skills/fresh-loop/` | `ralph` tool; goal round allowance |
| D | `test-reliability`: nondeterministic test design and diagnosis | `.agents/skills/test-reliability/` | `dsh-ci-test-reliability` |
| E | `find-simplifications`: evidence-backed deletion surveys, report before implementing | `.agents/skills/find-simplifications/` | `dsh-find-simplifications` |
| F | `prose-hygiene`: remove leaked-reasoning prose from committed text | `.agents/skills/prose-hygiene/` | `dsh-trim-cot-leakage` |
| H | One Codex thread per bridge conversation, `--thread-from`, reset guard | `scripts/bridge.py` ([`BRIDGE.md` §4](BRIDGE.md#4-threads-decision-h)) | continuable-subagent model (per-child conversations) |
| G | Failure categories decided before truncation; only precheck/auth/payment/limit pause; whole process group killed on timeout | `scripts/bridge.py` ([`BRIDGE.md` §5](BRIDGE.md#5-wake-precheck-and-failure-handling)) | subprocess providers' failure classification and dispose-to-quiescence |
| I | `bridge.py interrupt <conv>` / `release <conv>`: stop the running turn, hold the queue | `scripts/bridge.py` | `tool-subagent-control` interrupt |
| J | `review-checklist`: five generic review checks + finding format | `.agents/skills/review-checklist/` | `dsh-code-review` |
| K | Hooks-not-prose audit; implemented: owner-only guard on `extend`/`unpause` (PreToolUse Bash hook) and pre-send checks in `send` (paused agent refused, oversize packet and stopped watcher warned) | [`05-hooks-audit.md`](.maestro/research/dsh/05-hooks-audit.md), `scripts/bridge.py`, `.claude/settings.local.json` | top Hacker News critique of skill-heavy harnesses |
| L | Prompt trace: each Agent call's full prompt saved to `.maestro/results/agent-<id>.prompt.md` and referenced by path in the agent log; final message and transcript path recorded at SubagentStop when the hook provides them | `scripts/agent_log.py`, `scripts/test_agent_log_trace.py` | append-only session log invariant |
| M | `decision-records`: Status line, mandatory alternatives, supersede-not-rewrite, decisions live in the owning doc | `.agents/skills/decision-records/` | Agent Notes rules (`.agents/notes/README.md`) |
| N | Checklist for adding a new CLI agent | [`BRIDGE.md` §11](BRIDGE.md#11-adding-a-new-cli-agent-checklist) | `nexu-io/open-design` runtime adapters (Apache-2.0) |

Each adopted skill carries the credit line "Adapted from DeepSeek Harness `<skill>` (MIT)."

## 2. Next to add

Everything finalized on 2026-10-02 is built (§1). Open candidates:

| # | What | Type | Effort | Notes |
|---|---|---|---|---|
| O | PostToolUse(Write) hook running `validate_spec.py` on `.maestro/plans/*.json` | hook | S | from the K audit; `/maestro-planner` already validates in its loop |
| P | `bridge.py scope-diff <conv>`: git-status snapshot at send, list new/changed files after | code | S–M | from the K audit; build only if scope violations happen |

## 3. Decided against

| What | Why |
|---|---|
| Running DeepSeek Harness / the DeepSeek model as a bridge agent | credit-only for agent use (free 6 CNY ≈ a few builds); pre-release CLI with weekly breaking changes |
| Codex `app-server --stdio` (JSON-RPC) transport | no gain over `codex exec` + resume for personal use |
| Workflow engine (sandboxed orchestration scripts) | large; Claude Code's `Agent` tool covers fan-out |
| Agent Notes lifecycle + sealed archive | thousands of files of process for one person |
| Plan mode, hooks bridge, jobs / scheduling | native in Claude Code |
| Repo-specific skills (bilingual docs, stacked PRs, upgrade guides, UI, perf, Cordis plugins, pre-push gates) | tied to the dsh codebase; covered by installed superpowers / mattpocock skills |

## 4. How to add one

1. Write `.agents/skills/<name>/SKILL.md`: frontmatter `name` + `description`
   ("Use when …", each trigger once), the MIT credit line, steps with "Done when"
   criteria; long material in `references/`. Follow
   `mattpocock-skills:writing-for-agents`.
2. Strip DeepSeek-specific paths and commands; re-ground examples in Maestro
   (`python3 -m unittest discover -s tests -t .`, `python3 scripts/bridge.py selftest`).
   Point to an installed skill instead of duplicating it.
3. Link it: `ln -s ../../.agents/skills/<name> .claude/skills/<name>` and the
   same under `.agents/skills/`.
4. Verify frontmatter parses and every cited path, command and name exists.
5. Ask Codex for a review when the change touches the bridge or routing.
6. Update [`ARCHITECTURE.md`](ARCHITECTURE.md) (§5 skills) and move the row here
   from §2 to §1.

## 5. Keeping this current

- Re-check the dsh repo's `.agents/skills/` and `packages/` when it ships a
  release; candidates go into §2 only after the same source rule as the research
  brief: official sources, established publications, or well-known (≥5k-star)
  repos; no SEO or review-farm sites.
- When an item ships, move it to §1 with its location; when one is dropped, move
  it to §3 with the reason.
