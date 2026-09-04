"""
Maestro agent instance logger — records when leader/worker agents start and
finish, so you can see how many are running at any given moment.

Log file: .maestro/agent_log.jsonl (one JSON event per line, append-only)

Manual usage (for narration / richer labels — optional, see hook-* below):
    python3 scripts/agent_log.py start <session-id> <agent-id> <role> <project> [description]
    python3 scripts/agent_log.py end <agent-id> [status]
    python3 scripts/agent_log.py status
    python3 scripts/agent_log.py status --watch [interval-seconds]
    python3 scripts/agent_log.py history [limit]

Hook-native commands — read the Claude Code hook JSON payload from stdin, so
every Agent tool call is logged automatically without the model having to
remember to run `start`/`end` itself. Wired up in .claude/settings*.json:
    python3 scripts/agent_log.py hook-start     (SubagentStart hook)
    python3 scripts/agent_log.py hook-stop      (SubagentStop hook)
    python3 scripts/agent_log.py hook-describe  (PostToolUse hook, matcher "Agent")
    python3 scripts/agent_log.py gate           (PreToolUse hook, matcher "Agent" —
                                                  blocks new spawns past the
                                                  max_parallel_workers cap)

`status --watch` refreshes in place like `watch` — run it in its own terminal
tab for a live dashboard while Maestro sessions run.
"""

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

LOG_PATH = Path(".maestro/agent_log.jsonl")
CONFIG_PATH = Path(".maestro/config.json")
DEFAULT_MAX_PARALLEL_WORKERS = 5


def _append(record: dict) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    record["ts"] = datetime.now(timezone.utc).isoformat()
    with LOG_PATH.open("a") as f:
        f.write(json.dumps(record) + "\n")


def _read_records() -> list:
    if not LOG_PATH.exists():
        return []
    records = []
    for line in LOG_PATH.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return records


def _running_agents() -> list:
    starts = {}
    ended = set()
    describes = {}
    for r in _read_records():
        aid = r.get("agent_id")
        if not aid:
            continue
        event = r.get("event")
        if event == "start":
            starts[aid] = r
        elif event == "end":
            ended.add(aid)
        elif event == "describe":
            describes[aid] = r

    running = []
    for aid, rec in starts.items():
        if aid in ended:
            continue
        merged = dict(rec)
        d = describes.get(aid)
        if d:
            if d.get("description"):
                merged["project"] = d["description"]
            if d.get("role"):
                merged["role"] = d["role"]
        running.append(merged)
    return running


def _read_hook_json() -> dict:
    data = sys.stdin.read()
    if not data.strip():
        return {}
    try:
        return json.loads(data)
    except json.JSONDecodeError:
        return {}


def _max_parallel_workers() -> int:
    if not CONFIG_PATH.exists():
        return DEFAULT_MAX_PARALLEL_WORKERS
    try:
        cfg = json.loads(CONFIG_PATH.read_text())
        return cfg.get("session", {}).get("max_parallel_workers", DEFAULT_MAX_PARALLEL_WORKERS)
    except (json.JSONDecodeError, OSError):
        return DEFAULT_MAX_PARALLEL_WORKERS


def cmd_start(args: list) -> None:
    if len(args) < 4:
        print("Usage: start <session-id> <agent-id> <role> <project> [description]")
        sys.exit(1)
    session_id, agent_id, role, project = args[0], args[1], args[2], args[3]
    description = args[4] if len(args) > 4 else ""
    _append({
        "event": "start",
        "session_id": session_id,
        "agent_id": agent_id,
        "role": role,
        "project": project,
        "description": description,
    })
    print(f"logged start: {agent_id} ({role} / {project})")


def cmd_end(args: list) -> None:
    if not args:
        print("Usage: end <agent-id> [status]")
        sys.exit(1)
    agent_id = args[0]
    status = args[1] if len(args) > 1 else "completed"
    _append({"event": "end", "agent_id": agent_id, "status": status})
    print(f"logged end: {agent_id} ({status})")


def cmd_hook_start(args: list) -> None:
    """SubagentStart hook: logs the moment an agent actually begins."""
    payload = _read_hook_json()
    agent_id = payload.get("agent_id")
    if not agent_id:
        return
    _append({
        "event": "start",
        "session_id": payload.get("session_id", "?"),
        "agent_id": agent_id,
        "role": payload.get("agent_type", "?"),
        "project": "-",
    })


def cmd_hook_stop(args: list) -> None:
    """SubagentStop hook: logs the moment an agent finishes (any mode)."""
    payload = _read_hook_json()
    agent_id = payload.get("agent_id")
    if not agent_id:
        return
    _append({"event": "end", "agent_id": agent_id, "status": "completed"})


def cmd_hook_describe(args: list) -> None:
    """PostToolUse hook (matcher: Agent): attaches the human-written
    description/subagent_type to the matching start record, so the status
    table shows something more useful than the raw agent_type."""
    payload = _read_hook_json()
    tool_response = payload.get("tool_response") or {}
    tool_input = payload.get("tool_input") or {}
    agent_id = tool_response.get("agentId")
    if not agent_id:
        return
    _append({
        "event": "describe",
        "agent_id": agent_id,
        "description": tool_input.get("description", ""),
        "role": tool_input.get("subagent_type", ""),
    })


def cmd_gate(args: list) -> None:
    """PreToolUse hook (matcher: Agent): blocks new spawns once
    max_parallel_workers agents are already running, so the cap is enforced
    by the harness instead of relying on the model to count and self-limit."""
    _read_hook_json()  # drain stdin; payload isn't needed for the decision
    max_workers = _max_parallel_workers()
    running = _running_agents()
    if len(running) < max_workers:
        return
    ids = ", ".join(r["agent_id"] for r in running)
    reason = (
        f"Maestro concurrency cap reached: {len(running)}/{max_workers} agents already running "
        f"({ids}). Wait for one to finish, or batch remaining work, before spawning another. "
        f"Run `python3 scripts/agent_log.py status` for details."
    )
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }))


def _print_status() -> None:
    running = _running_agents()
    now = datetime.now(timezone.utc)
    print(f"Instances running right now: {len(running)}")
    if not running:
        return
    print()
    header = f"{'AGENT ID':<20} {'SESSION':<34} {'ROLE':<18} {'PROJECT':<25} {'RUNNING FOR'}"
    print(header)
    print("-" * len(header))
    for r in sorted(running, key=lambda x: x["ts"]):
        started = datetime.fromisoformat(r["ts"])
        elapsed = now - started
        mins, secs = divmod(int(elapsed.total_seconds()), 60)
        print(
            f"{r['agent_id']:<20} {r.get('session_id', '?'):<34} "
            f"{r.get('role', '?'):<18} {r.get('project', '?'):<25} {mins}m{secs}s"
        )


def cmd_status(args: list) -> None:
    watch = "--watch" in args
    interval = 3
    for a in args:
        if a.isdigit():
            interval = int(a)

    if not watch:
        _print_status()
        return

    try:
        while True:
            print("\033[H\033[J", end="")
            print(f"Maestro instance monitor — refreshing every {interval}s (Ctrl+C to stop)")
            print(f"Updated: {datetime.now(timezone.utc).isoformat()}\n")
            _print_status()
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nStopped.")


def cmd_history(args: list) -> None:
    limit = int(args[0]) if args and args[0].isdigit() else 20
    records = _read_records()[-limit:]
    if not records:
        print("No agent activity logged yet.")
        return
    for r in records:
        event = r.get("event")
        if event == "start":
            print(f"{r['ts']}  START     {r['agent_id']:<20} {r.get('role','?'):<18} {r.get('project','?')}")
        elif event == "describe":
            print(f"{r['ts']}  DESCRIBE  {r['agent_id']:<20} {r.get('role','?'):<18} {r.get('description','?')}")
        else:
            print(f"{r['ts']}  END       {r['agent_id']:<20} status={r.get('status','?')}")


COMMANDS = {
    "start": cmd_start,
    "end": cmd_end,
    "status": cmd_status,
    "history": cmd_history,
    "hook-start": cmd_hook_start,
    "hook-stop": cmd_hook_stop,
    "hook-describe": cmd_hook_describe,
    "gate": cmd_gate,
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        sys.exit(1)
    COMMANDS[sys.argv[1]](sys.argv[2:])
