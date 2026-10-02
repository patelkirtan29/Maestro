---
description: Talk to Codex (and later Gemini) through the Maestro agent bridge — no manual relaying.
---

Arguments: $ARGUMENTS  (optional: `<agent> <message>`, e.g. `codex review scripts/bridge.py`; or `status`)

The bridge is `scripts/bridge.py`. Messages live in `.maestro/bridge/` (human-readable log: `.maestro/bridge/log.md`). A watcher daemon wakes CLI agents (Codex) headlessly on that conversation's own thread (`send --thread-from <conv>` opens a new conversation continuing an earlier one's thread) and posts their final reply back to Claude's inbox.

## Step 1 — Make sure the bridge is live

1. Run `python3 scripts/bridge.py status`.
2. If it says `watcher: NOT running`, start it with Bash `run_in_background: true`: `python3 scripts/bridge.py watch`.
3. If no inbox monitor is running in this session yet, start one with the Monitor tool (timeout max, re-arm on expiry):
   `python3 scripts/bridge.py inbox claude --follow`
   Each line is one incoming message (`BRIDGE <id> conv=<conv> <from>→claude ...`).

## Step 2 — Send

- If `$ARGUMENTS` is `status`, print the status output and stop.
- Otherwise send: `python3 scripts/bridge.py send --from claude --to <agent> --effort auto "<message>"`
  - `--effort`: `quick` (2 exchanges) / `standard` (4) / `deep` (8) / a number / `auto` (sized from the request). Pick deliberately: a yes/no check is `quick`, a review is `standard`, implementation or design work is `deep`.
  - To continue an existing conversation add `--conv <conv-id>`.
  - For long messages, write the request to a file and reference its path in the message instead of pasting it.

## Step 3 — Handle replies (whenever a monitor event arrives)

1. Read the full message if truncated: `python3 scripts/bridge.py show <id>`.
2. Act on it using your normal tools and skills (review, run commands, edit files) as the owner's standing instructions allow.
3. Reply in the same conv with `send --conv <conv-id>`. End your message with one directive line, same as the CLI agents:
   `BRIDGE: done` · `BRIDGE: continue` · `BRIDGE: more <N> <reason>`
4. If a `bridge → claude` note says the conv is out of budget or an agent is paused (quota/auth), tell the owner and stop. Never run `extend` or `unpause` yourself unless the owner asked — those spend their quota.

## Using each other's skills

Delegate by asking: e.g. "Codex: implement ticket T-01 in a worktree and report the diff" or, from Codex, "Claude: review this diff / run /maestro-status". The receiving agent uses its own tools and skills and replies with a result, not a transcript.

## Adding Gemini later

Install Gemini CLI, sign in with Google, check `gemini --help`, then edit the `gemini` entry in `.maestro/bridge/agents.json` (fix the flags, set `"enabled": true`) and run `python3 scripts/bridge.py send --to gemini --effort quick "handshake"`.
