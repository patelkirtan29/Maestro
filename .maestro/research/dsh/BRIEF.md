# Research brief: what Maestro can adopt from DeepSeek Harness (dsh)

## Goal
Find techniques, skills and patterns from DeepSeek Harness (released 2026-08-13, `deepseek-ai/deepseek-harness`, MIT)
that Maestro can adopt **as Claude Code skills** (`.claude/skills/<name>/SKILL.md`) plus minimal code.
Owner rule: skills over infrastructure — small, evolving skills; no heavy runtime.
We are NOT running the DeepSeek model (it costs credits). We are borrowing ideas.

## Maestro in one paragraph
Claude Code is the leader; parallel work goes to `Agent` subagents; Codex CLI is a second agent reached via
`scripts/bridge.py` (headless `codex exec`, per-conversation exchange budget, pause on quota/auth, no silent fallback).
Existing skills: `.claude/skills/route-task`, `handoff-packet`, `escalate`. Hooks log agents to `.maestro/agent_log.jsonl`.
Plugins already installed (don't duplicate them): superpowers (brainstorming, TDD, systematic-debugging, writing-plans,
subagent-driven-development, code review, verification-before-completion, git worktrees), mattpocock-skills (tdd, diagnosing-bugs,
research, domain-modeling/ADRs, codebase-design, code-review, grilling, writing-for-agents).

## Local clone (read this instead of fetching GitHub pages)
`/private/tmp/claude-501/-Users-kirtan-Projects-Maestro/48545857-7d5e-46de-bc2b-e7351482262d/scratchpad/dsh` (commit 639ed01, 2026-09-29)
Key places: `.agents/skills/`, `.agents/notes/`, `packages/preset/agent-preset/skills/`, `packages/{subagent,workflow,goal,plan,compaction,session,sandbox,hooks,guard}/`,
`docs/architecture.md`, `docs/subsystems/`, `docs/defensive-patterns.md`, `docs/testing.md`, `AGENTS.md`.

## Source-quality rule (hard)
Only use sources that are reputable:
- Official: the dsh repo/docs, DeepSeek's own site/API docs/announcements, OpenAI Codex official docs/repo, Anthropic docs.
- Established publications / known practitioners: e.g. The New Stack, InfoQ, Ars Technica, The Verge, VentureBeat, TechCrunch,
  Simon Willison, Latent Space, Hacker News front-page threads, well-known engineering blogs.
- Videos: only from established channels (state channel name + approx subscriber count / view count).
- GitHub repos: only well-known orgs or **≥5k stars verified with `gh api repos/<owner>/<repo> --jq .stargazers_count`**.
Exclude SEO / content-farm / AI-generated review sites (e.g. deepseek.day, wavect.io, automater.ai, apidog blog, typingmind guides,
"how to use X for free" pages) and low-star or unknown repos. If unsure, leave it out and say so.

## Output (each worker)
Write ONE markdown file in `.maestro/research/dsh/` (filename given in your task). For each candidate:
`Name | What it is (2 lines) | Source URL(s) | Adopt as: new skill / edit existing skill / tiny code / skip | Why | Effort (S/M/L)`.
End with a ranked top-5 for Maestro. Cite every claim. Do not edit anything outside `.maestro/research/dsh/`.
Return a ≤200-word summary as your final message.
