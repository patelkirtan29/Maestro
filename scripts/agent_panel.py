"""
Maestro agent panel — a live, tiled terminal view of every agent.

    python3 scripts/agent_panel.py            # live, refreshes every second (Ctrl+C to quit)
    python3 scripts/agent_panel.py --once     # print one frame
    python3 scripts/agent_panel.py 2          # refresh every 2 seconds
    python3 scripts/agent_panel.py --recent 3 # also show the 3 most recently finished agents

Only running agents get tiles (as many as are running — the grid grows). An agent
still marked running but silent for 10 minutes is treated as stale and hidden
(counted in MONITOR). Leader tiles appear for main sessions active in the last 5 min.

Tiles: LEADER (this project's main Claude Code session), one tile per running or
recently finished agent (Claude subagents, Codex/Copilot/Gemini bridge turns),
then SYSTEM // MONITOR and QUEUE. Two tiles per row. No history: finished agents vanish.

Reads only local files (agent transcripts, Codex rollouts, .maestro/agent_log.jsonl,
.maestro/bridge/). It never calls a model, so watching it costs no tokens.
"""

import json
import os
import re
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent_log as AL  # noqa: E402

ROOT = AL.ROOT
BRIDGE = ROOT / ".maestro" / "bridge"
CODEX_SESSIONS = Path.home() / ".codex" / "sessions"
PROJECT_TX_DIR = AL.CLAUDE_PROJECTS / ("-" + str(ROOT).lstrip("/").replace("/", "-"))
TAIL_BYTES = 400_000
TILE_LINES = 10
SHOW_RECENT = 0
TASK_WRAP = 70  # --recent N also shows the N most recently finished agents

COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
ESC = {"dim": "2", "bold": "1", "green": "32", "yellow": "33", "red": "31", "cyan": "36",
       "magenta": "35", "blue": "34", "white": "37", "grey": "90"}
TAG_COLOR = {"INIT": "grey", "READ": "cyan", "SCAN": "cyan", "EDIT": "yellow", "RUN": "white",
             "TEST": "blue", "WEB": "magenta", "SPAWN": "magenta", "SKILL": "magenta", "PLAN": "grey",
             "SAY": "white", "TASK": "bold", "DONE": "green", "FAIL": "red", "WAIT": "grey", "ASK": "yellow"}
PROV_COLOR = {"claude": "magenta", "codex": "green", "copilot": "blue", "gemini": "blue"}


def c(text, color):
    return f"\033[{ESC[color]}m{text}\033[0m" if COLOR and color else text


def clip(s, n):
    s = " ".join(str(s or "").split())
    return s if len(s) <= n else s[: max(0, n - 1)] + "…"


# ---------- incremental jsonl tail ----------

class Tail:
    """Parses new lines of a growing JSONL file; keeps only the last `keep` items."""
    cache = {}

    def __init__(self, path: Path, parse, keep=40):
        self.path, self.parse, self.keep = path, parse, keep
        self.offset, self.items, self.meta = 0, [], {}

    @classmethod
    def get(cls, path: Path, parse, keep=40):
        key = (str(path), parse.__name__)
        if key not in cls.cache:
            cls.cache[key] = Tail(path, parse, keep)
        return cls.cache[key].update()

    def update(self):
        try:
            size = self.path.stat().st_size
        except FileNotFoundError:
            return self
        if size < self.offset:
            self.offset, self.items = 0, []
        if size == self.offset:
            return self
        start = self.offset
        if start == 0 and size > TAIL_BYTES:
            start = size - TAIL_BYTES
        with self.path.open("rb") as fh:
            fh.seek(start)
            data = fh.read(size - start)
        skip = 0
        if start and start != self.offset:          # first read from the middle: drop partial line
            skip = data.find(b"\n") + 1
        end = data.rfind(b"\n") + 1                 # only complete lines
        if end <= skip:
            return self
        chunk = data[skip:end]
        self.offset = start + end
        for line in chunk.decode("utf-8", "ignore").splitlines():
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            for item in self.parse(rec, self.meta) or []:
                self.items.append(item)
        self.items = self.items[-self.keep:]
        return self


# ---------- Claude transcript → tagged lines ----------

def _claude_tool_line(block):
    name, inp = block.get("name", ""), block.get("input") or {}
    if name == "Read":
        return "READ", inp.get("file_path", "")
    if name in ("Grep", "Glob"):
        return "SCAN", f"{inp.get('pattern', '')} {inp.get('path', '')}".strip()
    if name in ("Edit", "Write", "NotebookEdit", "MultiEdit"):
        return "EDIT", inp.get("file_path") or inp.get("notebook_path", "")
    if name == "Bash":
        cmd = inp.get("description") or inp.get("command", "")
        raw = inp.get("command", "").split("<<")[0][:200]  # ignore heredoc bodies
        tag = "TEST" if re.search(r"\b(test|pytest|selftest|jest|vitest|unittest)\b", raw) else "RUN"
        return tag, cmd
    if name in ("WebSearch", "WebFetch"):
        return "WEB", inp.get("query") or inp.get("url", "")
    if name == "Agent":
        return "SPAWN", f"{inp.get('description', '')} ({inp.get('model', 'inherit')})"
    if name == "Skill":
        return "SKILL", inp.get("skill", "")
    if name in ("TodoWrite", "TaskCreate", "TaskUpdate"):
        return "PLAN", "updated task list"
    if name == "AskUserQuestion":
        return "ASK", (inp.get("questions") or [{}])[0].get("question", "")
    if name in ("ToolSearch", "Monitor", "SendMessage"):
        return None
    return "RUN", name


def parse_claude(rec, meta):
    msg = rec.get("message") or {}
    if msg.get("role") != "assistant":
        return []
    if msg.get("model"):
        meta["model"] = msg["model"]
    meta["ts"] = rec.get("timestamp") or meta.get("ts")
    out = []
    for b in msg.get("content") or []:
        if b.get("type") == "tool_use":
            line = _claude_tool_line(b)
            if line:
                out.append(line)
        elif b.get("type") == "text" and b.get("text", "").strip():
            out.append(("SAY", b["text"]))
    return out


# ---------- Codex rollout → tagged lines (current turn only) ----------

def parse_codex(rec, meta):
    t, p = rec.get("type"), rec.get("payload") or {}
    pt = p.get("type")
    if t == "event_msg" and pt == "task_started":
        meta["turn_start"] = meta.get("n", 0)
        return [("INIT", "turn started")]
    if t == "event_msg" and pt == "thread_settings_applied":
        meta["model"] = (p.get("thread_settings") or {}).get("model") or meta.get("model")
    if t == "event_msg" and pt == "task_complete":
        return [("DONE", p.get("last_agent_message", "") or "turn complete")]
    if t != "response_item":
        return []
    if pt == "custom_tool_call":
        s = p.get("input", "")
        files = re.findall(r"\*\*\* (?:Update|Add|Delete) File: (\S+)", s)
        if "apply_patch" in s or files:
            return [("EDIT", ", ".join(files) or "apply_patch")]
        cmds = re.findall(r'cmd:\s*"((?:[^"\\]|\\.)*)"', s)
        if cmds:
            cmd = cmds[0].encode().decode("unicode_escape", "ignore")
        else:
            m = re.search(r"tools\.(\w+)\((.{0,120})", s, re.S)
            cmd = f"{m.group(1)} {m.group(2)}" if m else (s.strip()[:120] or p.get("name", "tool"))
            if m and m.group(1).startswith("web"):
                return [("WEB", m.group(2))]
        tag = "TEST" if re.search(r"\b(test|pytest|selftest|jest)\b", cmd) else (
            "SCAN" if re.match(r"\s*(rg|grep|find|ls|cat|sed -n|head|tail)\b", cmd) else "RUN")
        return [(tag, cmd)]
    if pt == "function_call":
        if p.get("name") == "spawn_agent":
            try:
                return [("SPAWN", json.loads(p.get("arguments") or "{}").get("task_name", "subagent"))]
            except json.JSONDecodeError:
                return [("SPAWN", "subagent")]
        return [("RUN", p.get("name", "tool"))]
    if pt in ("web_search_call",):
        return [("WEB", (p.get("action") or {}).get("query", "web search"))]
    if pt == "message" and p.get("role") == "assistant":
        txt = " ".join(x.get("text", "") for x in p.get("content") or [] if isinstance(x, dict))
        return [("SAY", txt)] if txt.strip() else []
    return []


def codex_rollout(thread):
    if not thread:
        return None
    hits = sorted(CODEX_SESSIONS.glob(f"**/rollout-*{thread}.jsonl"))
    return hits[-1] if hits else None


def codex_turn_lines(tail):
    items = tail.items
    idx = max((i for i, it in enumerate(items) if it[0] == "INIT"), default=0)
    return items[idx:]


# ---------- tiles ----------

class Tile:
    def __init__(self, title, color="white", live=False, lines=None, dot=None):
        self.title, self.color, self.live, self.lines = title, color, live, lines or []
        self.dot = dot or ("green" if live else "grey")


STALE_SECONDS = 600  # a "running" agent with no file activity for 10 min is treated as stale


def _started(a):
    try:
        return datetime.fromisoformat(a["started"]).timestamp()
    except (KeyError, ValueError):
        return 0


def codex_rollout_for(a):
    """The rollout of *this* Codex invocation. Running: the newest rollout written since the
    turn started (the bridge runs one Codex turn at a time). Finished: its conversation's thread."""
    if a.get("running"):
        start, best = _started(a) - 5, None
        days = {datetime.fromtimestamp(t).strftime("%Y/%m/%d") for t in (start, time.time())}
        for d in days:
            for f in (CODEX_SESSIONS / d).glob("rollout-*.jsonl"):
                try:
                    m = f.stat().st_mtime
                except OSError:
                    continue
                if m >= start and (best is None or m > best[0]):
                    best = (m, f)
        return best[1] if best else None
    mid = str(a.get("agent_id", "")).split(":", 1)[-1]
    try:
        for line in (BRIDGE / "messages.jsonl").read_text().splitlines():
            if f'"id": "{mid}"' in line:
                conv = json.loads(line).get("conv")
                thread = _read_json(BRIDGE / "state.json", {}).get("convs", {}).get(conv, {}).get("threads", {}).get("codex")
                return codex_rollout(thread)
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    return None


def _last_activity(a, threads=None):
    """Epoch seconds of the agent's latest sign of life: its start, or its own transcript /
    rollout if written later (never another invocation's file)."""
    path = None
    if a.get("provider", "claude") == "claude":
        path = AL._find_transcript(a["agent_id"])
    elif a.get("provider") == "codex":
        path = codex_rollout_for(a)
    t = _started(a)
    try:
        if path:
            t = max(t, path.stat().st_mtime)
    except OSError:
        pass
    return t


def running_agents():
    """(live, stale) running agents. Stale = marked running but silent for STALE_SECONDS."""
    threads = _read_json(BRIDGE / "state.json", {}).get("threads", {})
    live, stale = [], []
    for a in AL._agents().values():
        if not a.get("running"):
            continue
        a = AL._enrich(a)
        (live if time.time() - _last_activity(a, threads) < STALE_SECONDS else stale).append(a)
    return sorted(live, key=lambda a: a.get("started", "")), stale


def agent_tiles(show_recent=0):
    live, _ = running_agents()
    picked = list(live)
    if show_recent:
        done = sorted([AL._enrich(a) for a in AL._agents().values() if not a.get("running") and a.get("ended")],
                      key=lambda a: a["ended"], reverse=True)
        picked += done[:show_recent]
    threads = _read_json(BRIDGE / "state.json", {}).get("threads", {})
    tiles = []
    for n, a in enumerate(picked, 1):
        prov = a.get("provider", "claude")
        role = a.get("role") or "agent"
        title = f"{prov.upper()}-{n:02d} // {clip(a.get('description') or role, 28).upper()}"
        task = " ".join(str(a.get("task") or a.get("description") or "-").split())
        lines = [("TASK", task[:TASK_WRAP]), ("", task[TASK_WRAP:TASK_WRAP * 2])] if len(task) > TASK_WRAP \
            else [("TASK", task)]
        if prov == "claude":
            tx = AL._find_transcript(a["agent_id"])
            if tx:
                lines += Tail.get(tx, parse_claude).items[-(TILE_LINES - 2):]
        elif prov == "codex":
            ro = codex_rollout_for(a)
            if ro:
                lines += [x for x in codex_turn_lines(Tail.get(ro, parse_codex, keep=200))
                          if x[0] != "DONE"][-(TILE_LINES - 2):]
        model = AL.pretty_model(a.get("model"))
        if a.get("running"):
            lines.append(("WAIT", f"{model} · {AL._dur(a['started'])} · {AL._tok(a.get('tokens'))}"))
        else:
            ok = a.get("status", "completed") in ("completed", "ok")
            dur = AL._dur(a["started"], a["ended"]) if a.get("started") else "-"
            lines.append(("DONE" if ok else "FAIL", f"{model} · {dur} · {AL._tok(a.get('tokens'))}"))
        tiles.append(Tile(title, PROV_COLOR.get(prov, "cyan"), a.get("running"), lines,
                          dot="green" if a.get("running") else ("grey" if a.get("status", "completed") in ("completed", "ok") else "red")))
    return tiles


LEADER_ACTIVE_SECONDS = 300


def leader_tiles():
    """One tile per main Claude Code session in this project active in the last 5 minutes."""
    if not PROJECT_TX_DIR.exists():
        return []
    now = time.time()
    txs = [p for p in PROJECT_TX_DIR.glob("*.jsonl") if now - p.stat().st_mtime < LEADER_ACTIVE_SECONDS]
    return [t for t in (leader_tile(p) for p in sorted(txs, key=lambda p: p.stat().st_mtime, reverse=True)) if t]


def leader_tile(tx):
    t = Tail.get(tx, parse_claude, keep=60)
    age = time.time() - tx.stat().st_mtime
    live = age < 90
    model = AL.pretty_model(t.meta.get("model"))
    lines = t.items[-(TILE_LINES - 1):]
    lines.append(("WAIT" if live else "DONE", f"{model} · session {tx.stem[:8]} · "
                  f"{'active' if live else 'idle ' + AL._dur(datetime.fromtimestamp(tx.stat().st_mtime, timezone.utc).isoformat())}"))
    return Tile(f"LEADER // {model.upper()}", "magenta", live, lines)


def _read_json(path, default):
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def system_tiles():
    agents = [AL._enrich(a) for a in AL._agents().values()]
    n_claude = sum(1 for a in agents if a.get("running") and a.get("provider", "claude") == "claude")
    today = datetime.now(timezone.utc).date().isoformat()
    tot = {}
    for a in agents:
        if (a.get("started") or "").startswith(today) and a.get("tokens"):
            p = tot.setdefault(a.get("provider", "claude"), [0, 0])
            p[0] += 1
            p[1] += a["tokens"].get("input", 0) + a["tokens"].get("output", 0)
    st = _read_json(BRIDGE / "state.json", {})
    cfg = _read_json(BRIDGE / "agents.json", {})
    watcher = AL.bridge_running()

    live, stale = running_agents()
    mon = [("", f"Active agents: {len(live)}" + (f"  (stale hidden: {len(stale)})" if stale else "")),
           ("", f"Claude slots: {n_claude}/{AL._max_parallel_workers()}"),
           ("", f"Bridge watcher: {'running' if watcher else 'NOT running'}")]
    for name, spec in cfg.items():
        if spec.get("kind") == "cli":
            state = "disabled" if not spec.get("enabled", True) else ("PAUSED" if name in st.get("paused", {}) else "ready")
            mon.append(("", f"{name}: {state}"))
    for p, (n, t) in tot.items():
        mon.append(("", f"Σ today {p}: {n} runs · {t/1000:.1f}k tok"))

    ev = []
    names = {a["agent_id"]: a.get("description") or a.get("role") for a in agents}
    for r in AL._read_records()[-60:]:
        if r.get("event") not in ("start", "end"):
            continue
        ts = _local(r.get("ts"))
        who = clip(names.get(r.get("agent_id")) or r.get("description") or r.get("agent_id"), 30)
        if r["event"] == "start":
            ev.append(("", f"[{ts}] {r.get('provider', 'claude')} {who} started"))
        else:
            mark = "✓" if r.get("status", "completed") in ("completed", "ok") else "✗"
            ev.append(("", f"[{ts}] {clip(names.get(r.get('agent_id')) or r.get('agent_id'), 30)} done {mark}"))
    ev = ev[-TILE_LINES:]

    msgs = []
    try:
        for line in (BRIDGE / "messages.jsonl").read_text().splitlines():
            msgs.append(json.loads(line))
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    delivered = set(st.get("delivered", []))
    pending = [m for m in msgs if cfg.get(m.get("to"), {}).get("kind") == "cli" and m["id"] not in delivered]
    convs = st.get("convs", {})
    open_c = [(k, v) for k, v in convs.items() if v.get("status") in ("open", "awaiting_owner")]
    q = [("", f"Pending deliveries: {len(pending)}"),
         ("", f"Open conversations: {len(open_c)}"),
         ("", f"Conversations total: {len(convs)}")]
    for k, v in open_c[-3:]:
        q.append(("", f"conv …{k[-4:]} budget {v.get('budget')} {v.get('status')}"))
    for name, why in st.get("paused", {}).items():
        q.append(("FAIL", f"{name} paused: {why}"))
    return [Tile("SYSTEM // MONITOR", "cyan", True, mon),
            Tile("SYSTEM // QUEUE", "cyan", watcher, q, dot="green" if watcher else "yellow")]


def _local(iso):
    try:
        return datetime.fromisoformat(iso).astimezone().strftime("%H:%M:%S")
    except (TypeError, ValueError):
        return "--:--:--"


# ---------- render ----------

def render_tile(t: Tile, w: int):
    inner = w - 4
    head_plain = f" {t.title} "
    head = "┌" + c(clip(head_plain, inner - 2), "bold") + "─" * max(0, inner - len(clip(head_plain, inner - 2))) + c("●", t.dot) + "─┐"
    rows = [head]
    body = t.lines[-TILE_LINES:]
    for tag, text in body:
        if tag:
            label = f"[{tag}] "
            txt = clip(text, inner - len(label))
            plain = label + txt
            colored = c(label, TAG_COLOR.get(tag, "white")) + (c(txt, "dim") if tag in ("WAIT", "INIT", "PLAN") else txt)
        else:
            plain = clip(text, inner)
            colored = plain
        rows.append("│ " + colored + " " * max(0, inner - len(plain)) + " │")
    while len(rows) < TILE_LINES + 1:
        rows.append("│ " + " " * inner + " │")
    rows.append("└" + "─" * (w - 2) + "┘")
    return rows


def frame():
    cols_total = shutil.get_terminal_size((150, 40)).columns
    ncols = 2 if cols_total >= 80 else 1
    w = cols_total // ncols
    tiles = leader_tiles() + agent_tiles(SHOW_RECENT)
    if not tiles:
        tiles.append(Tile("NO AGENTS RUNNING", "grey", False, [("", "Nothing is running right now."),
                          ("", "Tiles appear here as agents start and vanish when they finish.")]))
    while len(tiles) % ncols:
        tiles.append(None)
    tiles += system_tiles()
    while len(tiles) % ncols:
        tiles.append(None)
    out = [c(f" MAESTRO // AGENT PANEL   {datetime.now().strftime('%H:%M:%S')}", "bold")
           + c("   reads local files only · 0 tokens · Ctrl+C to quit", "grey")]
    for i in range(0, len(tiles), ncols):
        row = [render_tile(t, w) if t else [" " * w] * (TILE_LINES + 2) for t in tiles[i:i + ncols]]
        for parts in zip(*row):
            out.append("".join(parts))
    return "\n".join(out)


def main(argv):
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return
    global SHOW_RECENT
    if "--recent" in argv:
        i = argv.index("--recent")
        SHOW_RECENT = int(argv[i + 1]) if i + 1 < len(argv) and argv[i + 1].isdigit() else 3
        argv = argv[:i] + argv[i + 2:]
    if "--once" in argv:
        print(frame())
        return
    interval = next((float(a) for a in argv if a.replace(".", "", 1).isdigit()), 1.0)
    if COLOR:
        sys.stdout.write("\033[?1049h\033[?25l")
    try:
        while True:
            f = frame()
            sys.stdout.write("\033[H\033[J" + f)
            sys.stdout.flush()
            time.sleep(interval)
    except KeyboardInterrupt:
        pass
    finally:
        if COLOR:
            sys.stdout.write("\033[?25h\033[?1049l")
            sys.stdout.flush()


if __name__ == "__main__":
    main(sys.argv[1:])
