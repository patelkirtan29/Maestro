"""
Maestro agent instance logger — records when agents start and finish, which
provider/model they run on, and what they are doing, so you can see at a
glance what is running right now.

Log file: .maestro/agent_log.jsonl (one JSON event per line, append-only).
Sources feeding it:
  - Claude Code subagents, via hooks (hook-start / hook-describe / hook-stop).
  - Codex (and later Gemini) turns run by the agent bridge (scripts/bridge.py),
    which appends start/end events with provider, model and token usage.
Models and live activity for Claude subagents are read from their transcripts
under ~/.claude/projects/*/<session>/subagents/agent-<id>.jsonl.

Usage:
    python3 scripts/agent_log.py panel [--once] [interval]       # tiled live panel (scripts/agent_panel.py)
    python3 scripts/agent_log.py dashboard [--once] [interval]   # compact live list (alias: top)
    python3 scripts/agent_log.py status [--watch [interval]]
    python3 scripts/agent_log.py history [limit]
    python3 scripts/agent_log.py reap [agent-id ...]   # close starts silent past the TTL (or given ids)
    python3 scripts/agent_log.py start <session-id> <agent-id> <role> <project> [description]
    python3 scripts/agent_log.py end <agent-id> [status]

Hook-native commands (read the Claude Code hook JSON payload from stdin;
wired up in .claude/settings*.json):
    hook-start     (SubagentStart)
    hook-stop      (SubagentStop)
    hook-describe  (PostToolUse, matcher "Agent")
    gate           (PreToolUse, matcher "Agent" — blocks new Claude spawns past
                    max_parallel_workers)
"""

import json
import re
import os
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG_PATH = ROOT / ".maestro" / "agent_log.jsonl"
CONFIG_PATH = ROOT / ".maestro" / "config.json"
RESULTS_DIR = ROOT / ".maestro" / "results"
MAX_SAVED_BYTES = 200 * 1024
BRIDGE_PID = ROOT / ".maestro" / "bridge" / "watch.pid"
CLAUDE_PROJECTS = Path.home() / ".claude" / "projects"
DEFAULT_MAX_PARALLEL_WORKERS = 5

MODEL_ALIASES = {
    "opus": "claude-opus-5-5",
    "sonnet": "claude-sonnet-5",
    "haiku": "claude-haiku-4-5",
    "fable": "claude-fable-5-1",
}

USE_COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
C = {"dim": "2", "bold": "1", "green": "32", "yellow": "33", "red": "31",
     "cyan": "36", "magenta": "35", "blue": "34"}
PROVIDER_COLOR = {"claude": "magenta", "codex": "green", "gemini": "blue"}


def _c(text: str, color: str) -> str:
    return f"\033[{C[color]}m{text}\033[0m" if USE_COLOR else text


# ---------- storage ----------

def _append(record: dict) -> None:
    """Append one event under .agent_log.lock (shared with bridge.py and maestro_clean.py
    compaction, so a compaction never drops a concurrent append)."""
    import fcntl
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    record["ts"] = datetime.now(timezone.utc).isoformat()
    with open(LOG_PATH.parent / ".agent_log.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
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


def _agents() -> dict:
    """Fold events per agent in log order. The latest start/end decides whether
    an agent is running, so resumed agents are counted again."""
    agents = {}
    for r in _read_records():
        aid = r.get("agent_id")
        if not aid:
            continue
        a = agents.setdefault(aid, {"agent_id": aid, "provider": "claude"})
        ev = r.get("event")
        if ev == "start":
            a.update({k: v for k, v in r.items() if k not in ("event", "ts") and v not in (None, "", "-", "?")})
            a["started"] = r["ts"]
            a["running"] = True
            a.pop("ended", None)
        elif ev == "end":
            a["running"] = False
            a["ended"] = r["ts"]
            for k in ("status", "tokens", "model"):
                if r.get(k):
                    a[k] = r[k]
        elif ev == "describe":
            for k in ("description", "role", "model_hint", "task", "background"):
                if r.get(k) not in (None, ""):
                    a[k] = r[k]
    return agents


def _running_agents(provider: str = None, include_expired: bool = False) -> list:
    """Agents whose latest event is a start. Starts silent for longer than the TTL
    (orphaned by a crash or a lost stop event) are excluded unless include_expired."""
    ttl = _ttl_seconds()
    return [a for a in _agents().values()
            if a.get("running") and (provider is None or a.get("provider", "claude") == provider)
            and (include_expired or not _expired(a, ttl))]


# ---------- models & transcripts ----------

def pretty_model(model_id: str) -> str:
    if not model_id:
        return "?"
    m = MODEL_ALIASES.get(model_id, model_id)
    parts = m.split("-")
    if len(parts) >= 2 and parts[0] in ("claude", "gpt", "gemini"):
        vendor = {"claude": "Claude", "gpt": "GPT", "gemini": "Gemini"}[parts[0]]
        words, nums = [], []
        for p in parts[1:]:
            if p.isdigit() and len(p) <= 2:
                nums.append(p)
            elif p.isdigit():
                continue  # date stamp, e.g. 20251001
            else:
                if nums:
                    words.append(".".join(nums))
                    nums = []
                words.append(p.capitalize())
        if nums:
            words.append(".".join(nums))
        if vendor == "GPT" and words:
            return f"GPT-{words[0]} " + " ".join(words[1:]) if words[0][0].isdigit() else "GPT " + " ".join(words)
        return f"{vendor} " + " ".join(words)
    return m


_TX_CACHE = {}


def _find_transcript(agent_id: str):
    hits = list(CLAUDE_PROJECTS.glob(f"*/*/subagents/agent-{agent_id}.jsonl"))
    return hits[0] if hits else None


def _transcript_info(agent_id: str) -> dict:
    """Model, token totals and latest activity from a Claude subagent transcript."""
    path = _find_transcript(agent_id)
    if not path:
        return {}
    st = path.stat()
    key = (str(path), st.st_mtime, st.st_size)
    if _TX_CACHE.get(agent_id, (None,))[0] == key:
        return _TX_CACHE[agent_id][1]
    info = {"model": None, "tokens": {"input": 0, "output": 0, "cache_read": 0}, "activity": None}
    seen_msgs = set()
    with path.open() as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            msg = rec.get("message") or {}
            if msg.get("role") != "assistant":
                continue
            if msg.get("model"):
                info["model"] = msg["model"]
            u = msg.get("usage") or {}
            if u and msg.get("id") not in seen_msgs:
                seen_msgs.add(msg.get("id"))
                info["tokens"]["input"] += u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                info["tokens"]["output"] += u.get("output_tokens", 0)
                info["tokens"]["cache_read"] += u.get("cache_read_input_tokens", 0)
            for block in msg.get("content") or []:
                if block.get("type") == "tool_use":
                    inp = block.get("input") or {}
                    arg = (inp.get("description") or inp.get("command") or inp.get("file_path")
                           or inp.get("pattern") or inp.get("query") or inp.get("url") or "")
                    info["activity"] = f"{block.get('name')}: {' '.join(str(arg).split())}"
                elif block.get("type") == "text" and block.get("text", "").strip():
                    info["activity"] = "writing: " + " ".join(block["text"].split())
    meta = path.parent / (path.name[:-len(".jsonl")] + ".meta.json")
    if meta.exists():
        try:
            info["meta"] = json.loads(meta.read_text())
        except json.JSONDecodeError:
            pass
    _TX_CACHE[agent_id] = (key, info)
    return info


def _enrich(a: dict) -> dict:
    a = dict(a)
    if a.get("provider", "claude") == "claude":
        tx = _transcript_info(a["agent_id"])
        a["model"] = tx.get("model") or a.get("model") or MODEL_ALIASES.get(a.get("model_hint", ""), a.get("model_hint"))
        if tx.get("tokens", {}).get("output"):
            a["tokens"] = tx["tokens"]
        a["activity"] = tx.get("activity")
        meta = tx.get("meta") or {}
        a.setdefault("description", meta.get("description"))
        if meta.get("agentType") and a.get("role") in (None, "", "claude"):
            a["role"] = meta["agentType"]
    return a


# ---------- hooks ----------

def _read_hook_json() -> dict:
    data = sys.stdin.read()
    if not data.strip():
        return {}
    try:
        return json.loads(data)
    except json.JSONDecodeError:
        return {}


def _save_text(name: str, text: str):
    """Atomically write text (capped at MAX_SAVED_BYTES) to RESULTS_DIR/name.
    Returns the path relative to ROOT when possible, or None on any failure."""
    try:
        raw = text.encode("utf-8", "replace")
        if len(raw) > MAX_SAVED_BYTES:
            note = f"\n\n[truncated: original {len(raw)} bytes]\n".encode()
            # cut on a character boundary and keep the whole file within the cap
            raw = raw[:MAX_SAVED_BYTES - len(note)].decode("utf-8", "ignore").encode("utf-8") + note
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        dest = RESULTS_DIR / name
        tmp = RESULTS_DIR / f".{name}.{os.getpid()}.tmp"
        tmp.write_bytes(raw)
        os.replace(tmp, dest)
        try:
            return str(dest.relative_to(ROOT))
        except ValueError:
            return str(dest)
    except Exception:
        return None


def _invocation_id(payload: dict) -> str:
    """Unique per hook invocation: the tool_use_id when the hook provides one, else a timestamp."""
    tid = payload.get("tool_use_id")
    return _safe_id(tid) if tid else datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")


def _safe_id(agent_id) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", str(agent_id))[:100]


DEFAULT_AGENT_TTL_MINUTES = 120
RESERVATIONS = ROOT / ".maestro" / "gate_reservations.json"
GATE_LOCK = ROOT / ".maestro" / ".gate.lock"
RESERVATION_SECONDS = 120


def _session_cfg(strict: bool = False) -> dict:
    """The `session` block of .maestro/config.json. strict=True raises on an unreadable file."""
    if not CONFIG_PATH.exists():
        return {}
    try:
        return json.loads(CONFIG_PATH.read_text()).get("session", {})
    except (json.JSONDecodeError, OSError):
        if strict:
            raise
        return {}


def _max_parallel_workers(strict: bool = False) -> int:
    return int(_session_cfg(strict).get("max_parallel_workers", DEFAULT_MAX_PARALLEL_WORKERS))


def _ttl_seconds(strict: bool = False) -> int:
    return int(_session_cfg(strict).get("agent_ttl_minutes", DEFAULT_AGENT_TTL_MINUTES)) * 60


def _last_seen(a: dict) -> float:
    """Latest sign of life: the agent's last start, or its transcript's mtime if newer."""
    try:
        t = datetime.fromisoformat(a["started"]).timestamp()
    except (KeyError, ValueError):
        t = 0
    if a.get("provider", "claude") == "claude":
        tx = _find_transcript(a["agent_id"])
        if tx:
            try:
                t = max(t, tx.stat().st_mtime)
            except OSError:
                pass
    return t


def _expired(a: dict, ttl: int) -> bool:
    return time.time() - _last_seen(a) > ttl


def cmd_start(args: list) -> None:
    if len(args) < 4:
        print("Usage: start <session-id> <agent-id> <role> <project> [description]")
        sys.exit(1)
    session_id, agent_id, role, project = args[0], args[1], args[2], args[3]
    description = args[4] if len(args) > 4 else ""
    _append({"event": "start", "session_id": session_id, "agent_id": agent_id,
             "role": role, "project": project, "description": description})
    print(f"logged start: {agent_id} ({role} / {project})")


def cmd_end(args: list) -> None:
    if not args:
        print("Usage: end <agent-id> [status]")
        sys.exit(1)
    status = args[1] if len(args) > 1 else "completed"
    _append({"event": "end", "agent_id": args[0], "status": status})
    print(f"logged end: {args[0]} ({status})")


def cmd_hook_start(args: list) -> None:
    """SubagentStart hook: logs the moment a Claude subagent actually begins."""
    payload = _read_hook_json()
    agent_id = payload.get("agent_id")
    if not agent_id:
        return
    _append({"event": "start", "provider": "claude", "session_id": payload.get("session_id", "?"),
             "agent_id": agent_id, "role": payload.get("agent_type", "?"), "project": "-"})
    _confirm_reservation(payload.get("session_id", "?"))


def cmd_hook_stop(args: list) -> None:
    """SubagentStop hook: logs the moment a Claude subagent finishes."""
    payload = _read_hook_json()
    agent_id = payload.get("agent_id")
    if not agent_id:
        return
    rec = {"event": "end", "agent_id": agent_id, "status": "completed"}
    # Fields as provided by the SubagentStop hook input; absent ones are skipped.
    if payload.get("agent_transcript_path"):
        rec["transcript_path"] = payload["agent_transcript_path"]
    final = payload.get("last_assistant_message")
    if isinstance(final, str) and final:
        saved = _save_text(f"agent-{_safe_id(agent_id)}.{_invocation_id(payload)}.result.md", final)
        if saved:
            rec["result_path"] = saved
    tx = _transcript_info(agent_id)
    if tx.get("model"):
        rec["model"] = tx["model"]
    if tx.get("tokens", {}).get("output"):
        rec["tokens"] = tx["tokens"]
    _append(rec)


def cmd_hook_describe(args: list) -> None:
    """PostToolUse hook (matcher: Agent): attaches description, subagent type,
    requested model and the task's first line to the agent's record."""
    payload = _read_hook_json()
    tool_response = payload.get("tool_response") or {}
    tool_input = payload.get("tool_input") or {}
    agent_id = tool_response.get("agentId")
    if not agent_id:
        return
    full_prompt = tool_input.get("prompt") or ""
    prompt = " ".join(full_prompt.split())
    prompt_path = None
    if full_prompt:
        header = (f"# Delegated prompt for agent {agent_id}\n\n"
                  f"- description: {tool_input.get('description', '')}\n"
                  f"- subagent_type: {tool_input.get('subagent_type', '')}\n"
                  f"- model: {tool_input.get('model', '')}\n\n---\n\n")
        prompt_path = _save_text(f"agent-{_safe_id(agent_id)}.{_invocation_id(payload)}.prompt.md",
                                 header + full_prompt)
    extra = {"prompt_path": prompt_path} if prompt_path else {}
    if payload.get("tool_use_id"):
        extra["tool_use_id"] = payload["tool_use_id"]
    _append({"event": "describe", "agent_id": agent_id, **extra,
             "description": tool_input.get("description", ""),
             "role": tool_input.get("subagent_type", ""),
             "model_hint": tool_input.get("model", ""),
             "background": bool(tool_input.get("run_in_background")),
             "task": prompt[:200]})


def _deny(reason: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                             "permissionDecision": "deny",
                                             "permissionDecisionReason": reason}}))


def _load_reservations() -> dict:
    """Missing file = no reservations. A malformed file raises, so the gate denies
    (with a reason naming the file) instead of treating corruption as free capacity."""
    try:
        r = json.loads(RESERVATIONS.read_text())
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError as e:
        raise ValueError(f"corrupt {RESERVATIONS.name} ({e}); delete it to reset reservations") from e
    if not isinstance(r, dict) or not all(isinstance(v, dict) and isinstance(v.get("ts"), (int, float))
                                          for v in r.values()):
        raise ValueError(f"malformed {RESERVATIONS.name}; delete it to reset reservations")
    return r


def _save_reservations(r: dict) -> None:
    tmp = RESERVATIONS.with_name(f".{RESERVATIONS.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(r))
    os.replace(tmp, RESERVATIONS)


def _gate_decision(payload: dict) -> str:
    """Returns None to allow (after reserving a slot) or a deny reason.
    Runs under an exclusive lock so parallel Agent calls in one message cannot all pass."""
    import fcntl
    max_workers = _max_parallel_workers(strict=True)
    GATE_LOCK.parent.mkdir(parents=True, exist_ok=True)
    with open(GATE_LOCK, "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        now = time.time()
        res = {k: v for k, v in _load_reservations().items() if now - v.get("ts", 0) < RESERVATION_SECONDS}
        running = _running_agents("claude")
        used = len(running) + len(res)
        if used >= max_workers:
            _save_reservations(res)
            ids = ", ".join([r["agent_id"] for r in running] + [f"reserved:{k[:12]}" for k in res])
            return (f"Maestro concurrency cap reached: {used}/{max_workers} slots in use ({ids}). "
                    f"Wait for one to finish, or batch remaining work, before spawning another. "
                    f"Stuck entries: `python3 scripts/agent_log.py reap`.")
        key = payload.get("tool_use_id") or f"anon-{now}"
        res[key] = {"ts": now, "session_id": payload.get("session_id", "?")}
        _save_reservations(res)
        return None


def _confirm_reservation(session_id: str) -> None:
    """SubagentStart: the agent now counts as running, so release its reservation
    (the oldest one from the same session)."""
    import fcntl
    try:
        with open(GATE_LOCK, "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            try:
                res = _load_reservations()
            except ValueError:
                return  # the gate reports the corruption on the next spawn
            mine = sorted((v["ts"], k) for k, v in res.items() if v.get("session_id") == session_id)
            if mine:
                res.pop(mine[0][1], None)
                _save_reservations(res)
    except OSError:
        pass


def cmd_gate(args: list) -> None:
    """PreToolUse hook (matcher: Agent): denies a new Claude subagent once
    max_parallel_workers are running or reserved. Bridge (Codex/Gemini) turns don't
    count. Fails closed: any internal error denies with a reason instead of allowing."""
    payload = _read_hook_json()
    try:
        reason = _gate_decision(payload)
    except Exception as e:  # noqa: BLE001 — fail closed, but say why and how to fix
        reason = (f"Maestro gate error ({type(e).__name__}: {e}). Check .maestro/config.json, "
                  f"then run `python3 scripts/agent_log.py gate < /dev/null` to test.")
    if reason:
        _deny(reason)


def cmd_reap(args: list) -> None:
    """Close running entries older than the TTL (or the given agent ids) with status 'reaped'."""
    ttl = _ttl_seconds()
    targets = [a for a in _running_agents(include_expired=True)
               if (args and a["agent_id"] in args) or (not args and _expired(a, ttl))]
    for a in targets:
        _append({"event": "end", "agent_id": a["agent_id"], "status": "reaped"})
        print(f"reaped {a['agent_id']} ({a.get('provider', 'claude')}, {_cut(a.get('description') or a.get('role'), 50)})")
    if not targets:
        print(f"nothing to reap (TTL {ttl // 60} min)")


# ---------- views ----------

def _dur(start_iso: str, end_iso: str = None) -> str:
    start = datetime.fromisoformat(start_iso)
    end = datetime.fromisoformat(end_iso) if end_iso else datetime.now(timezone.utc)
    s = max(0, int((end - start).total_seconds()))
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}h{m:02d}m" if h else f"{m}m{s:02d}s"


def _tok(t) -> str:
    if not t:
        return "-"
    total = t.get("input", 0) + t.get("output", 0)
    k = lambda n: f"{n/1e6:.1f}M" if n >= 1e6 else f"{n/1000:.1f}k" if n >= 1000 else str(n)
    s = f"{k(total)} ({k(t.get('output', 0))} out"
    if t.get("cache_read"):
        s += f", {k(t['cache_read'])} cached"
    return s + ")"


def _cut(s, n: int) -> str:
    s = " ".join(str(s or "-").split())
    return s if len(s) <= n else s[:n - 1] + "…"


def bridge_running() -> bool:
    """True only if the bridge watcher's PID file names a live process."""
    try:
        os.kill(int(BRIDGE_PID.read_text()), 0)
        return True
    except (FileNotFoundError, ProcessLookupError, PermissionError, ValueError, OSError):
        return False


def _bridge_status() -> str:
    return _c("bridge watcher: running", "green") if bridge_running() else _c("bridge watcher: not running", "yellow")


def _label(a: dict) -> str:
    """Human label for an agent: its description without the bridge's 'from claude:' prefix."""
    d = a.get("description") or a.get("task") or a.get("role") or a.get("agent_id")
    return re.sub(r"^from \w+:\s*", "", " ".join(str(d).split()))


def _ago(iso: str) -> str:
    try:
        s = int((datetime.now(timezone.utc) - datetime.fromisoformat(iso)).total_seconds())
    except (TypeError, ValueError):
        return "?"
    return f"{s}s ago" if s < 60 else f"{s // 60}m ago" if s < 3600 else f"{s // 3600}h{(s % 3600) // 60:02d}m ago"


def _render(width: int = 150, recent_minutes: int = 0, recent_max: int = 5) -> str:
    import agent_panel as P  # shares the panel's running / stale / leader detection
    width = shutil.get_terminal_size((width, 40)).columns
    live, stale = P.running_agents()
    leaders = []
    if P.PROJECT_TX_DIR.exists():
        now = time.time()
        for tx in sorted(P.PROJECT_TX_DIR.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True):
            age = now - tx.stat().st_mtime
            if age < P.LEADER_ACTIVE_SECONDS:
                t = P.Tail.get(tx, P.parse_claude, keep=60)
                last = next((f"{tag}: {txt}" for tag, txt in reversed(t.items) if tag != "SAY"), "")
                leaders.append((tx.stem[:8], pretty_model(t.meta.get("model")), int(age), last))
    cutoff = datetime.now(timezone.utc).timestamp() - recent_minutes * 60
    done = sorted([_enrich(a) for a in _agents().values() if not a.get("running") and a.get("ended")
                   and datetime.fromisoformat(a["ended"]).timestamp() > cutoff],
                  key=lambda a: a["ended"], reverse=True)[:recent_max]

    out, rule = [], _c("─" * min(width, 100), "dim")
    watcher = bridge_running()
    head = (f"{_c('MAESTRO', 'bold')}  {datetime.now().strftime('%H:%M:%S')}   "
            f"{_c(str(len(live)) + ' running', 'green' if live else 'dim')}   "
            f"bridge {_c('✓', 'green') if watcher else _c('✗ down', 'yellow')}")
    if stale:
        head += _c(f"   ({len(stale)} stale hidden)", "dim")
    out += [head, rule, _c("NOW RUNNING", "bold")]
    if not live:
        out.append(_c("  nothing running", "dim"))
    for a in live:
        prov = a.get("provider", "claude")
        out.append(f"  {_c('●', 'green')} {_c(prov.upper().ljust(7), PROVIDER_COLOR.get(prov, 'cyan'))}"
                   f"{pretty_model(a.get('model')).ljust(18)} {_dur(a['started']).rjust(7)}   "
                   f"{_c(_cut(_label(a), width - 40), 'bold')}")
        if a.get("activity"):
            out.append(_c(f"      doing:  {_cut(a['activity'], width - 16)}", "cyan"))
        if a.get("tokens"):
            out.append(_c(f"      tokens: {_tok(a['tokens'])}", "dim"))
    if leaders:
        out += ["", _c("ACTIVE CHATS (leaders)", "bold")]
        for sid, model, age, last in leaders:
            out.append(f"  {_c('●', 'magenta')} {_c('CHAT'.ljust(7), 'magenta')}{model.ljust(18)} "
                       f"{('now' if age < 15 else str(age) + 's ago').rjust(7)}   session {sid}"
                       + (_c(f"  · {_cut(last, width - 60)}", 'dim') if last else ""))
    if recent_minutes:
        out += ["", _c(f"FINISHED (last {recent_minutes} min)", "bold")]
    for a in (done if recent_minutes else []):
        prov = a.get("provider", "claude")
        ok = a.get("status", "completed") in ("completed", "ok")
        out.append(f"  {_c('✓', 'green') if ok else _c('✗', 'red')} {_ago(a['ended']).rjust(8)}  "
                   f"{_c(prov.upper().ljust(7), PROVIDER_COLOR.get(prov, 'cyan'))}"
                   f"{('took ' + _dur(a['started'], a['ended'])).ljust(12)} {_cut(_label(a), width - 40)}")
    today = datetime.now(timezone.utc).date().isoformat()
    tot = {}
    for a in _agents().values():
        a = _enrich(a) if a.get("provider", "claude") == "claude" else a
        if (a.get("started") or "").startswith(today) and a.get("tokens"):
            t = tot.setdefault(a.get("provider", "claude"), [0, 0])
            t[0] += 1
            t[1] += a["tokens"].get("input", 0) + a["tokens"].get("output", 0)
    if tot:
        out += ["", rule, _c("TODAY  ", "bold") + "   ".join(
            f"{_c(p, PROVIDER_COLOR.get(p, 'cyan'))} {n} runs · {t / 1000:.1f}k tok" for p, (n, t) in tot.items())]
    return "\n".join(out)


def cmd_dashboard(args: list) -> None:
    once = "--once" in args
    interval = next((int(a) for a in args if a.isdigit()), 2)
    minutes = int(args[args.index("--minutes") + 1]) if "--minutes" in args else 0  # 0 = live only, no history
    if once:
        print(_render(recent_minutes=minutes))
        return
    alt = sys.stdout.isatty()
    if alt:
        sys.stdout.write("\033[?1049h\033[?25l")  # alternate screen: frames replace, never stack
    try:
        while True:
            rows = shutil.get_terminal_size((150, 40)).lines
            lines = (_render(recent_minutes=minutes) + "\n" + _c(f"refresh {interval}s · Ctrl+C to quit", "dim")).split("\n")
            sys.stdout.write("\033[H\033[J" + "\n".join(lines[: rows - 1]))
            sys.stdout.flush()
            time.sleep(interval)
    except KeyboardInterrupt:
        pass
    finally:
        if alt:
            sys.stdout.write("\033[?25h\033[?1049l")
            sys.stdout.flush()


def cmd_panel(args: list) -> None:
    import agent_panel
    agent_panel.main(args)


def cmd_status(args: list) -> None:
    if "--watch" in args:
        cmd_dashboard([a for a in args if a != "--watch"])
    else:
        cmd_dashboard(["--once"])


def cmd_history(args: list) -> None:
    limit = int(args[0]) if args and args[0].isdigit() else 20
    records = _read_records()[-limit:]
    if not records:
        print("No agent activity logged yet.")
        return
    for r in records:
        ev = r.get("event", "?").upper()
        prov = r.get("provider", "")
        extra = r.get("description") or r.get("task") or r.get("project") or r.get("status") or ""
        model = pretty_model(r.get("model") or r.get("model_hint")) if (r.get("model") or r.get("model_hint")) else ""
        print(f"{r.get('ts','?')[:19]}  {ev:<9} {r.get('agent_id','?'):<22} {prov:<7} {model:<18} {_cut(extra, 70)}")


COMMANDS = {
    "start": cmd_start,
    "end": cmd_end,
    "status": cmd_status,
    "dashboard": cmd_dashboard,
    "top": cmd_dashboard,
    "panel": cmd_panel,
    "history": cmd_history,
    "hook-start": cmd_hook_start,
    "hook-stop": cmd_hook_stop,
    "hook-describe": cmd_hook_describe,
    "gate": cmd_gate,
    "reap": cmd_reap,
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        sys.exit(1)
    COMMANDS[sys.argv[1]](sys.argv[2:])
