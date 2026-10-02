# Brief: add DeepSeek V4 as a bridge worker via Ollama Cloud

## Goal
Add a `deepseek` agent to the Maestro bridge so Claude (leader) can hand work to
DeepSeek V4-Flash, with NO paid API and NO OpenRouter. Owner is on free tiers only.
This is a design discussion — do NOT edit files yet. Reply with a reviewed plan.

## Proposed connection
- Model: `deepseek-v4-flash:cloud` served by Ollama Cloud (runs on Ollama's servers;
  free Ollama account via `ollama signin`; free-tier usage limits, exact numbers unknown).
- Runtime: Codex CLI 0.159.3 with its built-in Ollama support:
  `codex exec --oss --local-provider ollama -m deepseek-v4-flash:cloud --json --skip-git-repo-check -c sandbox_mode="workspace-write" -o {out} -`
- Bridge entry: copy of the `codex` entry in `.maestro/bridge/agents.json`, named `deepseek`,
  `enabled: false` until verified, reusing parser `codex_jsonl`. Drop `forced_login_method="chatgpt"`
  and the `codex login status` precheck; replace precheck with something like
  `ollama list` / `curl -s 127.0.0.1:11434/api/tags` expecting the model tag.

## Current machine state
- `ollama` client 0.13.5 at /opt/homebrew/bin/ollama; server/app NOT running. Likely needs `brew upgrade ollama`.
- Model tag `deepseek-v4-flash:cloud` comes from a third-party guide — unverified.

## Relevant code
- `scripts/bridge.py` — agent registry (~L74), `_parse_codex` (~L243), `_codex_totals`/`_codex_model`
  (~L298-340, read ~/.codex/sessions + ~/.codex/config.toml), token accounting (~L409-421, codex-only branches).
- `.maestro/bridge/agents.json` — live registry.
- `.claude/skills/route-task/SKILL.md` — routing table (new row needed).

## Open questions for you (Codex)
1. Does `codex exec --oss --local-provider ollama` work with `:cloud` models, and does `codex exec resume <thread>` keep the same provider/model, or must `--oss -m ...` be repeated on resume?
2. Do thread IDs/sessions for the deepseek agent collide with the codex agent's in ~/.codex/sessions, and does `_codex_totals`/`_codex_model` (agent == "codex" checks) need to generalize to `deepseek`? Would a separate `CODEX_HOME` (e.g. `.maestro/bridge/codex-deepseek-home`) be cleaner?
3. Tool-calling reliability of DeepSeek through Codex's Ollama path (Responses vs chat wire API) — known issues?
4. Precheck + pause semantics: how should Ollama free-tier quota errors (HTTP 429 / limit messages) map to the bridge's existing quota-pause detection so the agent shows `paused` instead of failing silently?
5. Anything wrong or missing in this plan.

## Constraints
- No paid APIs, no keys committed. No silent fallback to another agent when deepseek is unavailable.
- Keep it small (skills over infrastructure): config + minimal bridge.py generalization only.
