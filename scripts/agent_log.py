"""
Maestro agent instance logger — records when leader/worker agents start and
finish, so you can see how many are running at any given moment.

Log file: .maestro/agent_log.jsonl (one JSON event per line, append-only)

Usage:
    python3 scripts/agent_log.py start <session-id> <agent-id> <role> <project> [description]
    python3 scripts/agent_log.py end <agent-id> [status]
    python3 scripts/agent_log.py status
    python3 scripts/agent_log.py status --watch [interval-seconds]
    python3 scripts/agent_log.py history [limit]

`status --watch` refreshes in place like `watch` — run it in its own terminal
tab for a live dashboard while Maestro sessions run.
"""

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

LOG_PATH = Path(".maestro/agent_log.jsonl")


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
    for r in _read_records():
        if r.get("event") == "start" and r.get("agent_id"):
            starts[r["agent_id"]] = r
        elif r.get("event") == "end" and r.get("agent_id"):
            ended.add(r["agent_id"])
    return [starts[aid] for aid in starts if aid not in ended]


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
        if r.get("event") == "start":
            print(f"{r['ts']}  START  {r['agent_id']:<20} {r.get('role','?'):<18} {r.get('project','?')}")
        else:
            print(f"{r['ts']}  END    {r['agent_id']:<20} status={r.get('status','?')}")


COMMANDS = {
    "start": cmd_start,
    "end": cmd_end,
    "status": cmd_status,
    "history": cmd_history,
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        sys.exit(1)
    COMMANDS[sys.argv[1]](sys.argv[2:])
