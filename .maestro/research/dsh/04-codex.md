# Codex-side adoption review

2026-10-02. **Keep `codex exec --json`; adopt selected contracts and shared skill authoring.** Recommendations below are judgement, not measured performance claims. Read-only inspection except this report; no inference calls, installations or test execution.

## Evidence and scope

Inspected the supplied local dsh clone at **639ed015397290b3745d163aafe02ffee4aa3f84** (verified with `git rev-parse HEAD`), including all three adapter source files and selected real assertion bodies. Links below pin that revision. Official DeepSeek repository and official OpenAI docs only; no third-party popularity claims or star counts. Maestro observations come from [bridge.py](../../../scripts/bridge.py), especially `_parse_codex`, `_wake`, `_process_one`, and a directory comparison of `.agents/skills` / `.claude/skills`. Local `codex app-server --help` confirms `--stdio` on installed 0.159.3; dsh pins 0.153.4. [Manifest][manifest]

## App-server versus today's bridge

| Dimension | Inspected dsh implementation | Maestro / decision |
|---|---|---|
| Lifecycle and context | Starts a package-local app-server child for **each** run; initialize → ephemeral thread/start → turn/start. Text-only task; `inheritsParentContext=false`; no resume implementation. [run][run], [index][index], [wire][wire] | Maestro starts exec per wake and resumes its saved thread. Its state is **per agent, not per conversation**: `threads[agent]`. Copying dsh would discard accumulated bridge context. Neither implementation earns a persistent-daemon startup advantage. Keep exec; consider `(agent, conversation)` thread scope separately when unrelated work contaminates context. [bridge][bridge] |
| Protocol control | Matches thread/turn identities, buffers early notifications, selects final-answer text, handles unattended server requests, sends best-effort turn/interrupt. [wire][wire] | Maestro waits for `subprocess.run`, then parses JSONL and `-o` output. App-server enables richer live interaction; exec already provides machine-readable terminal events. Switch only for a concrete interactive requirement. [bridge][bridge], [official protocol][app] |
| Terminal correctness | Requires terminal completion plus nonempty final output; wrong associations and unknown message phases fail closed. [wire][wire] | Maestro already requires completed + no parsed errors + nonempty reply, and checks process exit. Preserve this; add adversarial fixtures, not a redundant output subsystem. [bridge][bridge] |
| Permissions | Default `never` sets approval policy but **does not explicitly set sandbox**; other modes include workspace-write or danger-full-access. Unattended requests are declined/empty, not approved by the adapter. [wire][wire] | Do not copy permission presets wholesale. Preserve Maestro's explicit sandbox and subscription-only policy; a shared skill cannot enforce either. [bridge][bridge] |
| Failure and cleanup | Structured stage/category/HTTP facts; remote interrupt followed by managed subprocess termination and awaited cleanup. These depend on dsh subprocess and protocol services. [run][run], [wire][wire] | Exec can retain structured failure facts without RPC. Current timeout path does not explicitly own/reap an entire descendant process group. Add a bounded process-group cleanup contract and prove it with a fixture before claiming no leaked children. [bridge][bridge] |
| Maintenance | Three adapter modules plus workspace service dependencies; exact Codex package pin and version-specific protocol parsing. Tests assert handshake fields, final selection and interrupt association. [manifest][manifest], [tests][tests] | Importing the package brings Cordis/dsh service contracts. Reimplementing RPC adds request correlation, event ordering and server-request handling. For a personal message bridge this cost exceeds demonstrated benefit. Tests were inspected, **not run**. |

**Migration trigger:** an accepted feature needs live steering, user approval interaction or multiplexed persistent sessions that incremental exec handling cannot supply simply. App-server supports thread resume and steering, but the inspected dsh provider does not expose them. A future implementation must retain Maestro budgets, quota/auth pauses, no fallback and explicit conversation ownership; changing transport does not supply these policies. [Official protocol][app], [index][index], [bridge][bridge]

## One skill source for Claude and Codex

The clone actually has `.claude/skills -> ../.agents/skills`. Codex officially discovers repository `.agents/skills`, supports symlinked skill folders, and does not merge duplicate names. Maestro currently has **two real directories**: the three route-task/handoff-packet/escalate copies compare equal; `.agents/skills` additionally contains `source-command-maestro-status`. [dsh layout][layout], [Codex skills][skills]

Recommended migration: make `.agents/skills` canonical; after reviewing the extra Codex-specific command, replace each of the three duplicate Claude skill directories with a relative link to its canonical counterpart. This shares the portable subset without exposing every harness-specific command to both clients. A whole-directory link can follow if all contents are deliberately portable. Verify both clients discover each shared skill once; file equality alone does not prove runtime discovery. [layout][layout], [skills][skills]

Keep portable `name`/`description` front matter, Markdown instructions, relative references and optional scripts. Write workflow outcomes and evidence requirements in the shared body; put Claude `Agent`/bridge-leader details and Codex native tool details in small role-specific references. Preserve route-task's existing rule that a bridge worker does not act as the leader. Do not assume matching YAML means matching tools or enforcement. [skills][skills], [existing routing](../../../.agents/skills/route-task/SKILL.md)

Use root `AGENTS.md` for short repository-wide invariants; keep tool-specific invocation details in the relevant entrypoint and skills. Codex loads AGENTS files along the root-to-working-directory path, with nearer guidance overriding broader instructions; `CLAUDE.md` is not automatically an additional Codex instruction file by that name. Avoid copying dsh's monorepo map, permission escalation rules or commands into Maestro. [Codex instructions][agents], [dsh instructions][dshagents]

## Candidates

| Name | What it is | Source URL(s) | Adopt as | Why / concrete scope | Effort |
|---|---|---|---|---|---|
| Shared skill source | One physical portable skill body, with harness-specific entrypoints. | [layout][layout], [skills][skills] | tiny code/config | Link only the existing three shared skills initially; prevent future drift without a sync generator. | S |
| Agent-experience | Progressive disclosure, bounded output, explicit retrieval paths; evaluate total work instead of token count alone. | [skill][experience] | edit existing skill | Tighten handoff-packet: scope, evidence, paths and next action; details behind references. Measure repeated reads as well as prompt size. | S |
| Structured run failures | Preserve stage/category/status separately from human-facing diagnostics. | [wire][wire], [run][run] | tiny code | Parse supported exec error facts before truncation; unknown remains unknown. Keep pause policy separate: context exhaustion is not automatically account quota; policy denial is not automatically expired login. | S–M |
| Lifecycle regression fixtures | Deterministic assertions for terminal results, cancellation, cleanup and isolation. | [tests][tests], [CI skill][ci] | tiny code + edit existing skill | Add keyless Python/fake-child fixtures; use temp directories and explicit readiness signals. Include descendants on timeout, empty completion, quota failure, resume identity and stale usage. Keep the recently added precheck timeout/return-code/reset fixes. | M |
| Scoped validation | Pick checks for the actual changed surface; repeat only when evidence is invalidated. | [pre-push skill][checks] | edit existing skill | Add Maestro-specific command selection to handoff/verification guidance; do not duplicate installed TDD or verification plugins, adopt dsh's pnpm commands, or require a full suite for prose. | S |
| Durable decision notes | Record rationale only when code/tests do not explain a lasting decision; consolidate superseded rationale. | [note rules][notes] | edit existing skill | Use existing ADR/domain-modeling workflow; at most a short trigger/reference. Skip bilingual triplets, frozen manifests and note catalogs. | S |
| Simplification audit | Trace producer → consumer; delete maintained obligations rather than count deleted lines. | [simplification skill][simple] | edit existing skill | Incorporate into existing architecture-review practice. No new overlapping reviewer skill or mandatory broad fan-out. | S |
| App-server provider import | RPC lifecycle adapter integrated with dsh services and pinned Codex. | [manifest][manifest], [run][run] | skip | No present requirement offsets loss of bridge resume behavior and added integration surface. | L |
| Cordis preset skills | Teach dsh composition/plugin development. | [preset skills][preset] | skip | They target dsh's runtime, which Maestro is not adopting. | — |

## Ranked top five

1. **Canonical shared skill bodies** — three links after content/discovery checks; no duplicated authoring.
2. **Bounded handoff and retrieval** — edit handoff-packet using agent-experience; no new orchestration layer.
3. **Structured failure classification** — improve existing exec parsing and pause decisions before considering RPC.
4. **Lifecycle fixtures and descendant cleanup** — prove terminal/timeout behavior with keyless tests; port contracts, not the dsh runtime.
5. **Diff-scoped validation guidance** — reuse installed verification/TDD workflows and add only Maestro-specific command selection.

Acceptance for subsequent implementation: both clients load shared skills once; a fake quota failure pauses only its target; a completed event without output fails; cancellation leaves no fixture descendant; separate conversations obey the explicitly chosen thread-sharing policy; existing bridge success/resume behavior remains intact. These are proposed checks, not claimed results.

[bridge]: ../../../scripts/bridge.py
[app]: https://developers.openai.com/codex/app-server
[skills]: https://developers.openai.com/codex/skills
[agents]: https://developers.openai.com/codex/guides/agents-md
[run]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/packages/subagent/subagent-codex/src/run.ts
[wire]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/packages/subagent/subagent-codex/src/wire.ts
[index]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/packages/subagent/subagent-codex/src/index.ts
[manifest]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/packages/subagent/subagent-codex/package.json
[tests]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/packages/subagent/subagent-codex/tests/subagent-codex.spec.ts
[layout]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/.claude/skills
[dshagents]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/AGENTS.md
[experience]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/packages/preset/agent-preset/skills/agent-experience/SKILL.md
[ci]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/.agents/skills/dsh-ci-test-reliability/SKILL.md
[checks]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/.agents/skills/dsh-pre-push-checks/SKILL.md
[notes]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/.agents/notes/README.md
[simple]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/.agents/skills/dsh-find-simplifications/SKILL.md
[preset]: https://github.com/deepseek-ai/deepseek-harness/blob/639ed015397290b3745d163aafe02ffee4aa3f84/packages/preset/agent-preset/skills
