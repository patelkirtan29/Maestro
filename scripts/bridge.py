"""
Maestro agent bridge — lets Claude Code, Codex CLI (and later Gemini CLI)
message each other without the owner relaying anything.

How it works
  - Every message is appended to .maestro/bridge/messages.jsonl (only this
    script writes it, under a file lock).
  - `watch` is a small daemon. When a message is addressed to a CLI agent
    (codex, later gemini) it wakes that agent headlessly on its own persistent
    bridge thread, takes the agent's final reply, and posts it back.
  - Claude stays interactive: the Claude Code session tails its inbox with
    `inbox claude --follow` (via the Monitor tool) and replies with `send`.

Exchange budget (dynamic)
  - Each conversation gets a budget = how many more CLI-agent wake-ups it may
    use. The sender picks --effort quick|standard|deep, or `auto` (default),
    which sizes it from the request.
  - Agents end every reply with one directive line:
        BRIDGE: done | BRIDGE: continue | BRIDGE: more <N> <reason>
    `more` extends the budget (up to HARD_CEILING). When the budget runs out
    the conversation pauses and waits for the owner (`extend`).

Usage
    python3 scripts/bridge.py send --from claude --to codex [--conv ID | --thread-from CONV] [--effort auto|quick|standard|deep|N] [--cwd DIR] [MESSAGE | -]
                                                    # --cwd: the repo the agent works in (default: Maestro); fixed per conv
                                                    # each conv has its own agent thread; --thread-from opens a
                                                    # new conv that continues CONV's thread (e.g. an escalation retry)
    python3 scripts/bridge.py watch                 # daemon; wakes CLI agents
    python3 scripts/bridge.py watch --daemon        # detached; no-op if already running
    python3 scripts/bridge.py inbox claude [--follow] [--all]
    python3 scripts/bridge.py inbox claude --unread [--hook]   # new since last check
    python3 scripts/bridge.py show <message-id>
    python3 scripts/bridge.py status
    python3 scripts/bridge.py extend <conv-id> [N]  # owner grants more exchanges
    python3 scripts/bridge.py unpause <agent>       # after a quota/auth pause
    python3 scripts/bridge.py interrupt <conv-id>   # stop its running turn now, hold its queue
    python3 scripts/bridge.py release <conv-id>     # deliver the held queue again
    python3 scripts/bridge.py new-thread <agent>    # forget all of an agent's bridge threads
    python3 scripts/bridge.py selftest              # offline test with a fake agent
"""

import fcntl
import json
import os
import re
import signal
import shlex
import subprocess
import sys
import tempfile
import time
import tomllib
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRIDGE_DIR = Path(os.environ.get("MAESTRO_BRIDGE_DIR", ROOT / ".maestro" / "bridge"))
MESSAGES = BRIDGE_DIR / "messages.jsonl"
STATE = BRIDGE_DIR / "state.json"
AGENTS = BRIDGE_DIR / "agents.json"
LOG_MD = BRIDGE_DIR / "log.md"
LOCK = BRIDGE_DIR / ".lock"
PIDFILE = BRIDGE_DIR / "watch.pid"

EFFORT_BUDGET = {"quick": 2, "standard": 4, "deep": 8}
HARD_CEILING = 12
POLL_SECONDS = 2
AGENT_TIMEOUT_SECONDS = 1800
PRECHECK_TIMEOUT_SECONDS = 10
PACKET_MAX_BYTES = 8000  # handoff-packet budget (~2k tokens)

def _owner_command(command: str) -> bool:
    """Recognize literal shell argv forms; this is an approval aid, not a sandbox."""
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        return False
    return any((token.endswith("bridge.py") or token == "scripts.bridge")
               and tokens[i + 1] in ("extend", "unpause")
               for i, token in enumerate(tokens[:-1]))


# Credentials that would silently switch a CLI from subscription to API billing.
BILLING_ENV = [
    "OPENAI_API_KEY", "CODEX_API_KEY", "CODEX_ACCESS_TOKEN",
    "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN",
    "GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_GENAI_USE_VERTEXAI",
    "GOOGLE_APPLICATION_CREDENTIALS",
]

DEFAULT_AGENTS = {
    "claude": {"kind": "interactive"},
    "codex": {
        "kind": "cli",
        "enabled": True,
        "parser": "codex_jsonl",
        "precheck": ["codex", "login", "status"],
        "precheck_expect": "ChatGPT",
        "tiers": {
            "heavy": {"model": "gpt-6-astra", "effort": "medium"},
            "standard": {"model": "gpt-6.1-sol", "effort": "low"},
            "light": {"model": "gpt-6-luna", "effort": "low"},
        },
        "start": ["codex", "exec", "--json", "--skip-git-repo-check",
                  "-c", "forced_login_method=\"chatgpt\"",
                  "-c", "sandbox_mode=\"workspace-write\"",
                  "-c", "mcp_servers.google.enabled=false",
                  "-c", "mcp_servers.google_personal.enabled=false",
                  "-o", "{out}", "-"],
        "resume": ["codex", "exec", "resume", "{thread}", "--json", "--skip-git-repo-check",
                   "-c", "forced_login_method=\"chatgpt\"",
                   "-c", "sandbox_mode=\"workspace-write\"",
                   "-c", "mcp_servers.google.enabled=false",
                   "-c", "mcp_servers.google_personal.enabled=false",
                   "-o", "{out}", "-"],
    },
    "gemini": {
        "kind": "cli",
        "enabled": False,
        "parser": "gemini_json",
        "_note": "Enable after installing Gemini CLI and signing in with Google. "
                 "Flags below are unverified placeholders; check `gemini --help` first.",
        "start": ["gemini", "--output-format", "json", "-p", "{prompt}"],
        "resume": ["gemini", "--output-format", "json", "--resume", "{thread}", "-p", "{prompt}"],
    },
}

DIRECTIVE_RE = re.compile(r"^\s*BRIDGE:\s*(done|continue|more)\b\s*(\d+)?\s*(.*)$", re.I | re.M)
QUOTA_RE = re.compile(r"usage limit|rate.?limit|quota|too many requests|429|credits", re.I)
AUTH_RE = re.compile(r"\b(401|403)\b|unauthori[sz]ed|forbidden|not logged in|log ?in required|invalid api key|"
                     r"authentication (failed|required)", re.I)
PAYMENT_RE = re.compile(r"\b402\b|payment required", re.I)
SERVICE_RE = re.compile(r"\b50[0-4]\b|internal server error|bad gateway|service unavailable|overloaded", re.I)
TRANSPORT_RE = re.compile(r"connection (reset|refused|closed|aborted)|network (is )?unreachable|timed out while connecting|"
                          r"name or service not known|nodename nor servname|getaddrinfo|ECONN\w+|ETIMEDOUT|EPIPE|"
                          r"tls|ssl", re.I)
PAUSING = ("precheck", "auth", "payment", "limit")  # categories that pause the agent; the rest only fail


def _classify(text: str) -> str:
    """Failure category, decided on the full error text before any truncation.

    Order matters: our own prefixes first, then the most specific provider signals.
    Only called on failed turns, so successful model prose is never scanned.
    """
    t = text or ""
    tagged = re.match(r"\[(\w+)\] ", t)  # already classified by _wake on the untruncated text
    if tagged:
        return tagged.group(1)
    if t.startswith("PRECHECK"):
        return "precheck"
    if t.startswith("AUTH"):
        return "auth"
    if t.startswith("INTERRUPTED"):
        return "interrupted"
    if t.startswith("TIMEOUT"):
        return "timeout"
    if PAYMENT_RE.search(t):
        return "payment"
    if QUOTA_RE.search(t):
        return "limit"
    if AUTH_RE.search(t):
        return "auth"
    if SERVICE_RE.search(t):
        return "service"
    if TRANSPORT_RE.search(t):
        return "transport"
    return "other"


def _run_group(argv, stdin, env, timeout, on_start=None, claim=None, cwd=None):
    """Run argv in its own process group; on timeout kill the whole group (agent CLIs spawn helpers).

    Returns (returncode, stdout, stderr, timed_out).
    """
    def spawn():
        return subprocess.Popen(argv, stdin=subprocess.PIPE if stdin is not None else subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env, cwd=cwd or ROOT,
                                start_new_session=True)
    if claim:
        # Selection, cancellation and PID publication share the state lock. An interrupt
        # either prevents this spawn or sees the published process group.
        with _locked():
            st = _state()
            rec = st["running"].get(claim["id"])
            if not rec or rec.get("interrupted"):
                raise InterruptedError("turn cancelled before spawn")
            p = spawn()
            rec["pgid"] = p.pid
            _write_json(STATE, st)
    else:
        p = spawn()
    if on_start:
        on_start(p.pid)
    try:
        out, err = p.communicate(input=stdin, timeout=timeout)
        return p.returncode, out, err, False
    except subprocess.TimeoutExpired:
        _kill_group(p.pid)
        out, err = p.communicate()
        return p.returncode, out, err, True
    finally:
        if claim:
            with _locked():
                st = _state()
                rec = st["running"].get(claim["id"])
                if rec:
                    rec["pgid"] = None
                    _write_json(STATE, st)


def _kill_group(pgid: int, grace: float = 3.0) -> None:
    """SIGTERM the process group, wait up to `grace` seconds, then SIGKILL whatever is left."""
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(pgid, sig)
        except (ProcessLookupError, PermissionError):
            return
        deadline = time.time() + grace
        while time.time() < deadline:
            try:
                os.killpg(pgid, 0)
            except (ProcessLookupError, PermissionError):
                return
            time.sleep(0.05)


# ---------- storage ----------

def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def _locked():
    BRIDGE_DIR.mkdir(parents=True, exist_ok=True)
    with open(LOCK, "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def _read_json(path: Path, default):
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def _write_json(path: Path, data) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".")
    with os.fdopen(fd, "w") as fh:
        json.dump(data, fh, indent=2)
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def _agents() -> dict:
    if not AGENTS.exists():
        BRIDGE_DIR.mkdir(parents=True, exist_ok=True)
        _write_json(AGENTS, DEFAULT_AGENTS)
    return _read_json(AGENTS, DEFAULT_AGENTS)


def _state() -> dict:
    st = _read_json(STATE, {})
    st.setdefault("threads", {})     # agent -> most recent thread id (display only)
    st.setdefault("convs", {})       # conv -> {budget, status, participants, threads: {agent: id}}
    st.setdefault("delivered", [])   # message ids already delivered to CLI agents
    st.setdefault("paused", {})      # agent -> reason
    st.setdefault("resets", {})      # agent -> new-thread generation; guards in-flight turns
    st.setdefault("running", {})     # msg id -> {conv, agent, pgid, interrupted} while a wake is in flight
    legacy = {cid: c for cid, c in st["convs"].items() if "consumed" not in c}
    if legacy:
        # Old state has no wake counter. Conservatively count completed/claimed CLI
        # deliveries, including disabled/closed deliveries, rather than reset quota.
        attempted = set(st["delivered"]) | set(st["running"])
        counts = {}
        for msg in _messages():
            if msg["id"] in attempted:
                counts[msg["conv"]] = counts.get(msg["conv"], 0) + 1
        for cid, c in legacy.items():
            c["consumed"] = counts.get(cid, 0)
            c["ceiling"] = HARD_CEILING
            c["budget"] = min(max(0, c["budget"]), max(0, HARD_CEILING - c["consumed"]))
            c["granted"] = c["consumed"] + c["budget"]
    return st


def _messages() -> list:
    if not MESSAGES.exists():
        return []
    out = []
    for line in MESSAGES.read_text().splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def _append_message(msg: dict) -> None:
    with open(MESSAGES, "a") as fh:
        fh.write(json.dumps(msg) + "\n")
    body = msg["body"] if len(msg["body"]) < 4000 else msg["body"][:4000] + "\n…(truncated; see messages.jsonl)"
    with open(LOG_MD, "a") as fh:
        fh.write(f"\n### {msg['ts']} · {msg['from']} → {msg['to']} · conv `{msg['conv']}` · `{msg['id']}`\n\n{body}\n")


# ---------- budget ----------

def _auto_budget(text: str) -> int:
    t = text.lower()
    if re.search(r"\b(implement|build|refactor|migrate|design|architect|debug|fix)\b", t) or len(t) > 1500:
        return EFFORT_BUDGET["deep"]
    if re.search(r"\b(review|check|verify|compare|analy[sz]e|plan)\b", t) or len(t) > 400:
        return EFFORT_BUDGET["standard"]
    return EFFORT_BUDGET["quick"]


TIER_NAMES = ("heavy", "standard", "light")
HEAVY_RE = re.compile(r"\b(design|architect\w*|research|review|decide|decision|trade-?offs?|investigate|"
                      r"audit|diagnos\w*|root cause|plan|strategy|evaluate|reconcile)\b")
LIGHT_RE = re.compile(r"\b(rename|typo|format|docstring|comment|lookup|what is|which file|where is|"
                      r"list|count|summari[sz]e|reply with)\b")


TIER_RANK = {"light": 0, "standard": 1, "heavy": 2}
TIER_RE = re.compile(r"^\s*TIER:\s*(heavy|standard|light)\b\s*(.*)$", re.I | re.M)


def _parse_tier(text: str):
    """The agent's own model-tier verdict, `TIER: <tier> <reason>` (last one wins), or None."""
    found = TIER_RE.findall(text or "")
    return (found[-1][0].lower(), found[-1][1].strip()) if found else None


def _auto_tier(text: str) -> str:
    """Model tier for a new conversation: heavy for judgement work, light for small
    lookups/edits, standard (the coding workhorse) otherwise."""
    t = text.lower()
    if HEAVY_RE.search(t):
        return "heavy"
    if re.search(r"\b(implement|build|add|write|fix|refactor|migrate|tests?)\b", t):
        return "standard"
    if len(t) < 400 and (LIGHT_RE.search(t) or len(t) < 120):
        return "light"
    return "standard"


def _tier_args(spec: dict, tier: str) -> list:
    """CLI args selecting the tier's model and reasoning effort (empty if the agent has no tiers)."""
    cfg = (spec.get("tiers") or {}).get(tier or "")
    if not cfg:
        return []
    args = ["-m", cfg["model"]] if cfg.get("model") else []
    if cfg.get("effort"):
        args += ["-c", f'model_reasoning_effort="{cfg["effort"]}"']
    return args


def _build_argv(spec: dict, thread: str, out: Path, prompt: str, tier: str = None) -> list:
    tmpl = spec["resume"] if thread else spec["start"]
    argv = [a.replace("{out}", str(out)).replace("{thread}", thread or "").replace("{prompt}", prompt) for a in tmpl]
    extra = _tier_args(spec, tier)
    if extra:
        i = len(argv) - 1 if argv and argv[-1] == "-" else len(argv)
        argv[i:i] = extra
    return argv


MCP_OVERRIDE_RE = re.compile(r"^mcp_servers\.([^.=]+)\.")


def _codex_mcp_servers(cwd: Path) -> set:
    """MCP server names Codex will load for cwd: user config plus project configs from cwd up to the git root."""
    files = [Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "config.toml"]
    d = Path(cwd)
    while True:
        files.append(d / ".codex" / "config.toml")
        if (d / ".git").exists() or d.parent == d:
            break
        d = d.parent
    names = set()
    for f in files:
        try:
            names |= set(tomllib.loads(f.read_text()).get("mcp_servers", {}))
        except (OSError, tomllib.TOMLDecodeError):
            continue
    return names


def _drop_undefined_mcp_overrides(argv: list, cwd: Path) -> list:
    """Remove `-c mcp_servers.<name>.…` overrides for servers not defined for cwd.

    Codex rejects an override that creates a server with no transport, so a disable
    flag for a Maestro-only server breaks runs in another repo.
    """
    defined, out, i = _codex_mcp_servers(cwd), [], 0
    while i < len(argv):
        m = MCP_OVERRIDE_RE.match(argv[i + 1]) if argv[i] == "-c" and i + 1 < len(argv) else None
        if m and m.group(1) not in defined:
            i += 2
            continue
        out.append(argv[i])
        i += 1
    return out


def _budget_totals(c: dict) -> None:
    c.setdefault("consumed", 0)
    c.setdefault("ceiling", HARD_CEILING)
    c.setdefault("granted", c["consumed"] + max(0, c["budget"]))


def _grant(c: dict, n: int) -> None:
    _budget_totals(c)
    addition = min(max(0, n), max(0, c["ceiling"] - c["consumed"] - c["budget"]))
    c["budget"] += addition
    c["granted"] += addition


def _parse_directive(text: str):
    matches = DIRECTIVE_RE.findall(text or "")
    if not matches:
        return "continue", 0, ""
    kind, n, reason = matches[-1]
    return kind.lower(), int(n or 0), reason.strip()


# ---------- commands ----------

def _resolve_cwd(cwd: str) -> str:
    path = Path(cwd).expanduser().resolve()
    if not path.is_dir():
        sys.exit(f"--cwd {cwd} is not a directory")
    return str(path)


def cmd_send(sender: str, to: str, body: str, conv: str = None, effort: str = "auto",
             thread_from: str = None, tier: str = None, cwd: str = None) -> dict:
    agents = _agents()
    cwd = _resolve_cwd(cwd) if cwd else None
    if to not in agents:
        sys.exit(f"unknown agent '{to}' (known: {', '.join(agents)})")
    if agents[to].get("kind") == "cli" and not agents[to].get("enabled", True):
        sys.exit(f"agent '{to}' is disabled in {AGENTS}")
    if tier and tier not in TIER_NAMES and tier != "auto":
        sys.exit(f"--tier must be one of {', '.join(TIER_NAMES)} or auto")
    with _locked():
        st = _state()
        if agents[to].get("kind") == "cli" and to in st["paused"]:
            sys.exit(f"agent '{to}' is paused ({st['paused'][to][:120]}); the owner decides when to `unpause`")
        if thread_from:
            if conv:
                sys.exit("--thread-from starts a new conversation; drop --conv")
            src = st["convs"].get(thread_from, {}).get("threads", {}).get(to)
            if not src:
                sys.exit(f"conv {thread_from} has no {to} thread to continue")
            src_cwd = st["convs"][thread_from].get("cwd", str(ROOT))
            if cwd and cwd != src_cwd:
                sys.exit(f"conv {thread_from} works in {src_cwd}; a thread can't move to another repo, "
                         "start a new conversation instead")
            cwd = src_cwd
        if conv and conv in st["convs"]:
            c = st["convs"][conv]
            if cwd and cwd != c.get("cwd", str(ROOT)):
                sys.exit(f"conv {conv} works in {c.get('cwd', ROOT)}; start a new conversation for {cwd}")
            kind, n, _ = _parse_directive(body)
            if kind == "done":
                c["status"] = "done"
            elif kind == "more":
                _grant(c, n)
        else:
            conv = conv or datetime.now().strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:4]
            budget = int(effort) if effort.isdigit() else EFFORT_BUDGET.get(effort) or _auto_budget(body)
            st["convs"][conv] = {"budget": min(budget, HARD_CEILING), "status": "open",
                                 "participants": sorted({sender, to}), "created": _now(), "threads": {},
                                 "cwd": cwd or str(ROOT)}
            if thread_from:
                st["convs"][conv]["threads"][to] = src
                st["convs"][conv]["thread_from"] = thread_from
        c = st["convs"][conv]
        if agents[to].get("tiers"):
            if tier and tier != "auto":
                c["tier"] = tier                      # explicit choice also sticks for follow-ups
            elif not c.get("tier"):
                c["tier"] = _auto_tier(body)
        msg = {"id": "m-" + uuid.uuid4().hex[:10], "ts": _now(), "conv": conv,
               "from": sender, "to": to, "body": body}
        if c.get("tier") and agents[to].get("tiers"):
            msg["tier"] = c["tier"]
        _append_message(msg)
        _write_json(STATE, st)
    tier_note = f" tier={msg['tier']} ({agents[to]['tiers'][msg['tier']]['model']})" if msg.get("tier") else ""
    print(f"sent {msg['id']} conv={conv} budget={st['convs'][conv]['budget']} status={st['convs'][conv]['status']}{tier_note}")
    if agents[to].get("kind") == "cli":
        if len(body.encode()) > PACKET_MAX_BYTES:
            print(f"warning: message is {len(body.encode())} bytes (handoff-packet budget {PACKET_MAX_BYTES}); "
                  "cut the repo-map slice, then prose", file=sys.stderr)
        if not _watcher_pid():
            print("warning: watcher is not running; start `python3 scripts/bridge.py watch --daemon`",
                  file=sys.stderr)
    return msg


def _build_prompt(msg: dict, conv: dict, agent: str) -> str:
    return (
        f"[Maestro bridge] Message from {msg['from']} to {agent}. conv={msg['conv']} "
        f"id={msg['id']} remaining_exchanges={conv['budget']}"
        + (f" model_tier={msg['tier']}" if msg.get("tier") else "") + "\n"
        f"Repo: {conv.get('cwd', ROOT)}\n\n"
        f"{msg['body']}\n\n"
        "---\n"
        "Bridge rules: your FINAL message is delivered back automatically — do not run bridge.py yourself. "
        "Google MCP tools are disabled in bridge runs; if the task needs Gmail/Calendar/Drive/Sheets, "
        "say so in your reply and the owner decides. "
        "Keep the reply concise; reference files by path instead of pasting them. "
        "End your final message with exactly one line:\n"
        "BRIDGE: done   (finished, no reply needed)\n"
        "BRIDGE: continue   (you expect a reply)\n"
        "BRIDGE: more <N> <reason>   (task needs N more exchanges than remaining_exchanges)\n"
        + ("Model tiers: light = quick lookups and tiny edits, standard = normal coding, heavy = design, "
           "research, review, hard debugging. Judge the task yourself. If it needs a stronger tier than "
           "model_tier, do no work: reply with one line `TIER: <tier> <reason>` and the bridge re-runs it "
           "on that tier automatically. If a cheaper tier would do for follow-ups in this conversation, "
           "add `TIER: <tier>` on its own line to your normal reply.\n" if msg.get("tier") else "")
    )


def _child_env() -> dict:
    env = {k: v for k, v in os.environ.items() if k not in BILLING_ENV}
    env.pop("CLAUDECODE", None)
    return env


def _parse_codex(stdout: str, out_file: Path):
    thread, completed, errors = None, False, []
    global _LAST_USAGE
    _LAST_USAGE = None
    for line in stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        t = ev.get("type", "")
        if t == "thread.started":
            thread = ev.get("thread_id") or thread
        elif t == "turn.completed":
            completed = True
            u = ev.get("usage") or {}  # cumulative for the whole thread
            # unknown stays unknown: a missing field is None, never a fabricated zero
            _LAST_USAGE = {"input": u.get("input_tokens"), "output": u.get("output_tokens"),
                           "cache_read": u.get("cached_input_tokens")} if u else None
        elif t in ("turn.failed", "error"):
            errors.append(json.dumps(ev))
    reply = out_file.read_text().strip() if out_file.exists() else ""
    ok = completed and not errors and bool(reply)
    return ok, reply, thread, "\n".join(errors)


def _parse_gemini(stdout: str, out_file: Path):
    try:
        data = json.loads(stdout)
    except json.JSONDecodeError:
        return False, "", None, stdout
    reply = (data.get("response") or "").strip()
    thread = data.get("session_id") or data.get("sessionId")
    err = data.get("error")
    return bool(reply) and not err, reply, thread, json.dumps(err) if err else ""


def _parse_fake(stdout: str, out_file: Path):
    return True, stdout.strip(), "fake-thread", ""


_LAST_USAGE = None
AGENT_LOG = ROOT / ".maestro" / "agent_log.jsonl"
CODEX_SESSIONS = Path.home() / ".codex" / "sessions"


def _log_event(rec: dict) -> None:
    """Mirror bridge turns into the shared agent log so the dashboard shows them.
    Appends under .agent_log.lock, the lock agent_log.py and maestro_clean.py compaction use."""
    rec["ts"] = _now()
    try:
        AGENT_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(AGENT_LOG.parent / ".agent_log.lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            with open(AGENT_LOG, "a") as fh:
                fh.write(json.dumps(rec) + "\n")
    except OSError:
        pass


DIAG_MAX_BYTES = 200 * 1024


def _save_diagnostics(mid: str, argv: list, rc, pout: str, perr: str, err: str):
    """Keep a failed turn's full stdout/stderr (bounded, UTF-8 safe) under .maestro/results/.
    Returns the path relative to the repo, or None."""
    try:
        d = AGENT_LOG.parent / "results"
        d.mkdir(parents=True, exist_ok=True)
        text = (f"# bridge turn {mid}\nargv: {' '.join(argv)}\nexit: {rc}\n\n## parsed error\n{err or '-'}\n\n"
                f"## stderr\n{perr}\n\n## stdout\n{pout}\n")
        raw = text.encode("utf-8", "replace")
        if len(raw) > DIAG_MAX_BYTES:  # keep the tail, where the failure usually is
            raw = b"[truncated head]\n" + raw[-(DIAG_MAX_BYTES - 20):].decode("utf-8", "ignore").encode()
        path = d / f"bridge-{mid}.log"
        tmp = d / f".bridge-{mid}.{os.getpid()}.tmp"
        tmp.write_bytes(raw)
        os.replace(tmp, path)
        return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    except OSError:
        return None


def _codex_totals(thread: str) -> dict:
    """Cumulative token usage of a Codex thread, from its latest rollout token_count event."""
    zero = {"input": 0, "output": 0, "cache_read": 0}
    if not thread:
        return zero
    hits = sorted(CODEX_SESSIONS.glob(f"**/rollout-*{thread}.jsonl"))
    if not hits:
        return zero
    for line in reversed(hits[-1].read_text(errors="ignore").splitlines()):
        if '"token_count"' in line:
            try:
                t = (json.loads(line).get("payload", {}).get("info") or {}).get("total_token_usage") or {}
            except json.JSONDecodeError:
                continue
            return {"input": t.get("input_tokens", 0), "output": t.get("output_tokens", 0),
                    "cache_read": t.get("cached_input_tokens", 0)}
    return zero


def _turn_tokens(before: dict, after: dict):
    """Per-turn usage; 'input' excludes cached tokens (Codex counts them inside input_tokens).
    Returns None when the provider did not report a field (unknown, not zero)."""
    if not after or any(after.get(k) is None for k in ("input", "output", "cache_read")):
        return None
    d = {k: max(0, after.get(k, 0) - before.get(k, 0)) for k in ("input", "output", "cache_read")}
    d["input"] = max(0, d["input"] - d["cache_read"])
    return d


def _codex_model(thread: str):
    """Model recorded in the Codex rollout for this thread (falls back to config.toml)."""
    if thread:
        hits = sorted(CODEX_SESSIONS.glob(f"**/rollout-*{thread}.jsonl"))
        if hits:
            # the last turn_context records the model that actually ran (message text can mention others)
            for line in reversed(hits[-1].read_text(errors="ignore").splitlines()):
                if '"turn_context"' in line:
                    try:
                        m = (json.loads(line).get("payload") or {}).get("model")
                    except json.JSONDecodeError:
                        continue
                    if m:
                        return m
    cfg = Path.home() / ".codex" / "config.toml"
    if cfg.exists():
        m = re.search(r'^\s*model\s*=\s*"([^"]+)"', cfg.read_text(), re.M)
        if m:
            return m.group(1)
    return None


PARSERS = {"codex_jsonl": _parse_codex, "gemini_json": _parse_gemini, "fake": _parse_fake}


def _wake(agent: str, spec: dict, msg: dict, conv: dict, thread: str):
    """Run one headless turn. Returns (ok, reply, thread, error_text)."""
    global _LAST_USAGE
    _LAST_USAGE = None  # a turn that fails before parsing must not report the previous turn's tokens
    env = _child_env()
    if spec.get("precheck"):
        try:
            rc, pout, perr, late = _run_group(spec["precheck"], None, env, PRECHECK_TIMEOUT_SECONDS, claim=msg)
        except InterruptedError:
            return False, "", thread, "INTERRUPTED by owner"
        except OSError as e:
            return False, "", thread, f"PRECHECK could not run: {e}"
        if late:
            return False, "", thread, f"PRECHECK timed out after {PRECHECK_TIMEOUT_SECONDS}s: {spec['precheck']}"
        seen = (pout + perr)
        if rc != 0:
            return False, "", thread, f"AUTH precheck failed (exit {rc}): {seen.strip()[:300]}"
        if spec.get("precheck_expect") and spec["precheck_expect"].lower() not in seen.lower():
            return False, "", thread, f"AUTH precheck failed (expected '{spec['precheck_expect']}'): {seen.strip()[:300]}"
    if conv.get("cwd") and not Path(conv["cwd"]).is_dir():
        return False, "", thread, f"CWD {conv['cwd']} no longer exists; start a new conversation"
    prompt = _build_prompt(msg, conv, agent)
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "last.txt"
        tmpl = spec["resume"] if thread else spec["start"]
        argv = _drop_undefined_mcp_overrides(_build_argv(spec, thread, out, prompt, msg.get("tier")),
                                             conv.get("cwd") or ROOT)
        stdin = prompt if "-" in tmpl else None
        try:
            rc, pout, perr, late = _run_group(argv, stdin, env, AGENT_TIMEOUT_SECONDS,
                                              claim=msg, cwd=conv.get("cwd"))
        except InterruptedError:
            return False, "", thread, "INTERRUPTED by owner"
        except OSError as e:
            return False, "", thread, f"PRECHECK could not run: not installed: {e}"
        if late:
            return False, "", thread, f"TIMEOUT after {AGENT_TIMEOUT_SECONDS}s; process group killed"
        ok, reply, new_thread, err = PARSERS[spec.get("parser", "fake")](pout, out)
        if rc != 0 or not ok:
            ok = False
            cat = _classify((err or "") + "\n" + perr)
            diag = _save_diagnostics(msg["id"], argv, rc, pout, perr, err)
            err = f"[{cat}] " + ((err + "\n") if err else "") + f"exit {rc}: {perr.strip()}"
            err = err[:1000] + (f"\n(full output: {diag})" if diag else "")
        return ok, reply, new_thread or thread, err


def _process_one() -> bool:
    """Deliver the oldest deliverable message to a CLI agent. Returns True if work was done."""
    agents = _agents()
    with _locked():
        st = _state()
        pending = [m for m in _messages()
                   if agents.get(m["to"], {}).get("kind") == "cli"
                   and m["id"] not in st["delivered"] and m["id"] not in st["running"]]
        msg = None
        for m in pending:
            spec = agents[m["to"]]
            conv = st["convs"].setdefault(m["conv"], {"budget": 0, "status": "open"})
            if m["to"] in st["paused"]:
                continue  # held until owner runs `unpause`
            if conv.get("status") == "interrupted":
                continue  # held until `release <conv>`
            if not spec.get("enabled", True) or conv["status"] == "done":
                st["delivered"].append(m["id"])
                _append_message({"id": "m-" + uuid.uuid4().hex[:10], "ts": _now(), "conv": m["conv"],
                                 "from": "bridge", "to": m["from"],
                                 "body": f"not delivered to {m['to']}: agent disabled or conv closed."})
                continue
            if conv["budget"] <= 0:
                if conv["status"] != "awaiting_owner":
                    conv["status"] = "awaiting_owner"
                    _append_message({"id": "m-" + uuid.uuid4().hex[:10], "ts": _now(), "conv": m["conv"],
                                     "from": "bridge", "to": m["from"],
                                     "body": f"conv {m['conv']} used its exchange budget; message {m['id']} is held. "
                                             f"Owner: `python3 scripts/bridge.py extend {m['conv']} [N]` to continue."})
                continue  # stays pending until `extend`
            msg = m
            break
        if msg is None:
            _write_json(STATE, st)
            return False
        agent, conv, spec = msg["to"], st["convs"][msg["conv"]], agents[msg["to"]]
        _budget_totals(conv)
        conv["budget"] -= 1
        conv["consumed"] += 1
        st["running"][msg["id"]] = {"conv": msg["conv"], "agent": agent,
                                      "pgid": None, "interrupted": False}

        thread = conv.get("threads", {}).get(agent)  # each conversation has its own thread
        reset_gen = st["resets"].get(agent, 0)
        _write_json(STATE, st)

    log_id = f"{agent}:{msg['id']}"
    tier_model = ((spec.get("tiers") or {}).get(msg.get("tier") or "") or {}).get("model")
    model = tier_model or (_codex_model(thread) if agent == "codex" else None)
    _log_event({"event": "start", "provider": agent, "agent_id": log_id, "session_id": f"bridge:{msg['conv']}",
                "role": f"bridge-worker{(':' + msg['tier']) if msg.get('tier') else ''}", "project": msg["conv"], "model": model,
                "description": f"from {msg['from']}: " + " ".join(msg["body"].split())[:80],
                "task": " ".join(msg["body"].split())[:200]})
    before = _codex_totals(thread) if agent == "codex" else {}
    ok, reply, thread, err = _wake(agent, spec, msg, conv, thread)
    failure = None if ok else _classify(err)
    end = {"event": "end", "agent_id": log_id, "status": "completed" if ok else "failed"}
    if failure:
        end["failure"] = failure
    model = (_codex_model(thread) if agent == "codex" else None) or tier_model or model
    if model:
        end["model"] = model
    if _LAST_USAGE:
        tok = _turn_tokens(before, _LAST_USAGE) if agent == "codex" else _LAST_USAGE
        if tok and all(v is not None for v in tok.values()):
            end["tokens"] = tok
        else:
            end["tokens_unknown"] = True

    with _locked():
        st = _state()
        st["delivered"].append(msg["id"])
        c = st["convs"][msg["conv"]]
        rec = st["running"].pop(msg["id"], {})
        if rec.get("interrupted") or c["status"] == "interrupted":
            ok, failure, err = False, "interrupted", "INTERRUPTED by owner"
            c["status"] = "interrupted"
        if failure == "interrupted":
            end.update(status="failed", failure="interrupted")
        _log_event(end)
        if thread and st["resets"].get(agent, 0) == reset_gen:  # a new-thread during the turn wins
            c.setdefault("threads", {})[agent] = thread
            st["threads"][agent] = thread
        sender_override = None
        verdict = _parse_tier(reply) if ok and spec.get("tiers") else None
        cur = msg.get("tier") or "standard"
        if verdict and TIER_RANK[verdict[0]] > TIER_RANK.get(cur, 1) and not msg.get("escalated_from"):
            # the agent judged the task too hard for this model: re-run it once on the tier it asked for
            c["tier"] = verdict[0]
            rerun = {"id": "m-" + uuid.uuid4().hex[:10], "ts": _now(), "conv": msg["conv"],
                     "from": msg["from"], "to": agent, "body": msg["body"], "tier": verdict[0],
                     "escalated_from": msg["id"]}
            _append_message(rerun)
            body = (f"[bridge] {agent} judged {msg['id']} needs the {verdict[0]} tier "
                    f"({verdict[1] or 'no reason given'}); re-running it as {rerun['id']}.")
            sender_override = "bridge"
        elif ok:
            if verdict and TIER_RANK[verdict[0]] < TIER_RANK.get(cur, 1):
                c["tier"] = verdict[0]  # cheaper model for follow-ups, as the agent suggested
            kind, n, reason = _parse_directive(reply)
            if kind == "done":
                c["status"] = "done"
            elif kind == "more":
                _grant(c, n)
            body = reply
        else:
            cat = failure
            if cat in PAUSING:
                st["paused"][agent] = err[:300]
                why = {"limit": "quota/limit"}.get(cat, cat)
                body = (f"{agent} paused ({why}; category inferred from the error text — heuristic). "
                        f"No automatic retry. Owner: `python3 scripts/bridge.py unpause {agent}` when ready.\n\n{err}")
            else:
                how = "" if cat in ("interrupted", "timeout", "precheck") else "; category inferred from the error text — heuristic"
                body = f"{agent} failed on {msg['id']} ({cat}{how}); nothing retried.\n\n{err}"
            if c["status"] != "interrupted":
                c["status"] = "error"
        _append_message({"id": "m-" + uuid.uuid4().hex[:10], "ts": _now(), "conv": msg["conv"],
                         "from": sender_override or (agent if ok else "bridge"), "to": msg["from"], "body": body,
                         "reply_to": msg["id"], "budget_left": c["budget"], "conv_status": c["status"]})
        _write_json(STATE, st)
    return True


def _recover_inflight() -> None:
    """Abandoned attempts are charged once, held and reported, never replayed."""
    with _locked():
        st = _state()
        messages = _messages()
        by_id = {m["id"]: m for m in messages}
        for mid, rec in st["running"].items():
            c = st["convs"][rec["conv"]]
            c["status"] = "interrupted"
            if mid not in st["delivered"]:
                st["delivered"].append(mid)
            msg = by_id.get(mid)
            if msg and "recovery-" + mid not in by_id:
                _append_message({"id": "recovery-" + mid, "ts": _now(), "conv": rec["conv"],
                                 "from": "bridge", "to": msg["from"], "reply_to": mid,
                                 "body": "Turn interrupted by watcher restart; no replay. "
                                         "Previous process completion is unknown. Inspect its effects before resubmitting.",
                                 "budget_left": c["budget"], "conv_status": "interrupted"})
            _log_event({"event": "end", "agent_id": f"{rec['agent']}:{mid}",
                        "status": "failed", "failure": "interrupted"})
        st["running"] = {}
        _write_json(STATE, st)


def cmd_watch(once: bool = False) -> None:
    BRIDGE_DIR.mkdir(parents=True, exist_ok=True)
    watch_lock = open(BRIDGE_DIR / "watch.lock", "a")
    try:
        fcntl.flock(watch_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        watch_lock.close()
        sys.exit("watcher already running (watch.lock held)")
    try:
        if PIDFILE.exists():
            try:
                pid = int(PIDFILE.read_text())
                os.kill(pid, 0)
                sys.exit(f"watcher already running (pid {pid})")
            except (ProcessLookupError, ValueError):
                pass
        if not once:
            PIDFILE.write_text(str(os.getpid()))
        _recover_inflight()
        while True:
            worked = _process_one()
            if once and not worked:
                return
            if not worked:
                time.sleep(POLL_SECONDS)
    except KeyboardInterrupt:
        pass
    finally:
        if not once and PIDFILE.exists() and PIDFILE.read_text().strip() == str(os.getpid()):
            PIDFILE.unlink()
        watch_lock.close()


def _watcher_pid():
    try:
        pid = int(PIDFILE.read_text())
        os.kill(pid, 0)
        return pid
    except (FileNotFoundError, ProcessLookupError, ValueError, PermissionError):
        return None


def cmd_daemon() -> None:
    """Start the watcher detached (for the SessionStart hook). No-op if already running."""
    pid = _watcher_pid()
    if pid:
        print(f"bridge watcher already running (pid {pid})")
        return
    BRIDGE_DIR.mkdir(parents=True, exist_ok=True)
    log = open(BRIDGE_DIR / "watch.log", "a")
    p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "watch"], cwd=ROOT,
                         stdout=log, stderr=log, stdin=subprocess.DEVNULL, start_new_session=True)
    print(f"bridge watcher started (pid {p.pid})")


def _fmt(m: dict) -> str:
    body = " ".join(m["body"].split())
    extra = f" [budget_left={m['budget_left']} status={m['conv_status']}]" if "budget_left" in m else ""
    return f"BRIDGE {m['id']} conv={m['conv']} {m['from']}→{m['to']}{extra}: {body[:400]}" + (
        f" … (full: python3 scripts/bridge.py show {m['id']})" if len(body) > 400 else "")


def cmd_unread(agent: str, hook: bool) -> None:
    """Print messages for `agent` not yet shown, then mark them read."""
    with _locked():
        st = _state()
        read = set(st.setdefault("read", {}).setdefault(agent, []))
        new = [m for m in _messages() if m["to"] == agent and m["id"] not in read]
        if new:
            st["read"][agent] = (list(read) + [m["id"] for m in new])[-500:]
            _write_json(STATE, st)
    if not new:
        return
    if hook:
        print(f"[Maestro bridge] {len(new)} unread message(s) for {agent} (handle them if relevant; "
              f"full text: python3 scripts/bridge.py show <id>):")
    for m in new:
        print(_fmt(m))


def cmd_inbox(agent: str, follow: bool, show_all: bool) -> None:
    seen = set() if show_all else {m["id"] for m in _messages()} if follow else set()
    while True:
        for m in _messages():
            if m["to"] == agent and m["id"] not in seen:
                seen.add(m["id"])
                print(_fmt(m), flush=True)
        if not follow:
            return
        time.sleep(POLL_SECONDS)


def cmd_show(mid: str) -> None:
    for m in _messages():
        if m["id"] == mid:
            print(json.dumps({k: v for k, v in m.items() if k != "body"}))
            print(m["body"])
            return
    sys.exit(f"no message {mid}")


def cmd_status() -> None:
    st, agents = _state(), _agents()
    running = False
    if PIDFILE.exists():
        try:
            os.kill(int(PIDFILE.read_text()), 0)
            running = True
        except (ProcessLookupError, ValueError):
            pass
    print(f"watcher: {'running pid ' + PIDFILE.read_text().strip() if running else 'NOT running'}")
    for name, spec in agents.items():
        if spec.get("kind") != "cli":
            print(f"agent {name}: interactive")
            continue
        state = "disabled" if not spec.get("enabled", True) else ("PAUSED: " + st["paused"][name]) if name in st["paused"] else "ready"
        print(f"agent {name}: {state}; last thread={st['threads'].get(name, '-')}")
    for cid, c in list(st["convs"].items())[-10:]:
        print(f"conv {cid}: status={c['status']} budget_left={c['budget']} participants={c.get('participants')}")


def cmd_extend(conv: str, n: int) -> None:
    with _locked():
        st = _state()
        if conv not in st["convs"]:
            sys.exit(f"no conv {conv}")
        c = st["convs"][conv]
        _budget_totals(c)
        c["ceiling"] = max(c["ceiling"], c["consumed"] + c["budget"]) + max(0, n)
        if n >= 0:
            _grant(c, n)
        else:
            c["budget"] = max(0, c["budget"] + n)
        if c["status"] in ("awaiting_owner", "error"):
            c["status"] = "open"
        _write_json(STATE, st)
    print(f"conv {conv}: budget_left={c['budget']} status={c['status']}")


def cmd_interrupt(conv: str) -> None:
    """Stop a conversation now: kill its in-flight turn (whole process group) and hold its queue."""
    with _locked():
        st = _state()
        if conv not in st["convs"]:
            sys.exit(f"no conv {conv}")
        st["convs"][conv]["status"] = "interrupted"
        hits = [r for r in st["running"].values() if r["conv"] == conv]
        for r in hits:
            r["interrupted"] = True
        _write_json(STATE, st)
    for r in hits:
        if r.get("pgid"):
            _kill_group(r["pgid"])
    print(f"conv {conv}: interrupted; {len(hits)} running turn(s) stopped; queued messages held "
          f"(`release {conv}` to continue)")


def cmd_release(conv: str) -> None:
    with _locked():
        st = _state()
        c = st["convs"].get(conv)
        if not c or c.get("status") != "interrupted":
            sys.exit(f"conv {conv} is not interrupted")
        c["status"] = "open"
        _write_json(STATE, st)
    print(f"conv {conv}: released; queued messages will be delivered")


def cmd_hook_guard() -> None:
    """Claude Bash approval aid for literal extend/unpause invocations."""
    try:
        cmd = (json.load(sys.stdin).get("tool_input") or {}).get("command", "")
    except (json.JSONDecodeError, ValueError, AttributeError):
        return
    if _owner_command(cmd or ""):
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "ask",
            "permissionDecisionReason": "bridge extend/unpause are owner-only: they spend the owner's quota."}}))


def cmd_unpause(agent: str) -> None:
    with _locked():
        st = _state()
        st["paused"].pop(agent, None)
        _write_json(STATE, st)
    print(f"{agent} unpaused")


def cmd_new_thread(agent: str) -> None:
    with _locked():
        st = _state()
        st["threads"].pop(agent, None)
        st["resets"][agent] = st["resets"].get(agent, 0) + 1
        for c in st["convs"].values():
            c.get("threads", {}).pop(agent, None)
        _write_json(STATE, st)
    print(f"{agent}: every conversation's next message starts a fresh thread")


def cmd_selftest() -> None:
    global BRIDGE_DIR, MESSAGES, STATE, AGENTS, LOG_MD, LOCK, PIDFILE, AGENT_LOG, PRECHECK_TIMEOUT_SECONDS, _LAST_USAGE
    global AGENT_TIMEOUT_SECONDS
    with tempfile.TemporaryDirectory() as td:
        BRIDGE_DIR = Path(td)
        AGENT_LOG = BRIDGE_DIR / "agent_log.jsonl"
        MESSAGES, STATE, AGENTS = BRIDGE_DIR / "messages.jsonl", BRIDGE_DIR / "state.json", BRIDGE_DIR / "agents.json"
        LOG_MD, LOCK, PIDFILE = BRIDGE_DIR / "log.md", BRIDGE_DIR / ".lock", BRIDGE_DIR / "watch.pid"
        fake = [sys.executable, "-c",
                "import sys; p=sys.stdin.read(); "
                "print('echo: ' + p.splitlines()[2][:40]); "
                "print('BRIDGE: done' if 'FINISHNOW' in p else 'BRIDGE: more 5 need room' if 'GROWNOW' in p else 'BRIDGE: continue')", "-"]
        kidpid = BRIDGE_DIR / "kid.pid"
        noisy = [sys.executable, "-c", "import sys; sys.stderr.write('HTTP 429 rate limit reached\\n' + 'x' * 3000); sys.exit(1)"]
        flaky = [sys.executable, "-c", "import sys; sys.stderr.write('503 service unavailable'); sys.exit(1)"]
        slowkid = [sys.executable, "-c", "import subprocess, sys, time; "
                   f"k = subprocess.Popen(['sleep', '60']); open({str(kidpid)!r}, 'w').write(str(k.pid)); time.sleep(60)"]
        sleeper = [sys.executable, "-c", "import time; time.sleep(30)"]
        pwd = [sys.executable, "-c", "import os, sys; sys.stdin.read(); print('cwd=' + os.getcwd()); print('BRIDGE: continue')", "-"]
        _write_json(AGENTS, {"claude": {"kind": "interactive"},
                             "fake": {"kind": "cli", "enabled": True, "parser": "fake", "start": fake, "resume": fake},
                             "off": {"kind": "cli", "enabled": False, "parser": "fake", "start": fake, "resume": fake},
                             "nocmd": {"kind": "cli", "enabled": True, "parser": "fake", "start": fake, "resume": fake,
                                       "precheck": ["/nonexistent/maestro-precheck"]},
                             "hang": {"kind": "cli", "enabled": True, "parser": "fake", "start": fake, "resume": fake,
                                      "precheck": [sys.executable, "-c", "import time; time.sleep(30)"]},
                             "loggedout": {"kind": "cli", "enabled": True, "parser": "fake", "start": fake, "resume": fake,
                                           "precheck": [sys.executable, "-c", "print('sign in with ChatGPT'); raise SystemExit(1)"],
                                           "precheck_expect": "ChatGPT"},
                             "noisy": {"kind": "cli", "enabled": True, "parser": "fake", "start": noisy, "resume": noisy},
                             "flaky": {"kind": "cli", "enabled": True, "parser": "fake", "start": flaky, "resume": flaky},
                             "slowkid": {"kind": "cli", "enabled": True, "parser": "fake", "start": slowkid, "resume": slowkid},
                             "sleeper": {"kind": "cli", "enabled": True, "parser": "fake", "start": sleeper, "resume": sleeper},
                             "pwd": {"kind": "cli", "enabled": True, "parser": "fake", "start": pwd, "resume": pwd}})
        checks = []
        m = cmd_send("claude", "fake", "hello", effort="quick")
        conv = m["conv"]
        cmd_watch(once=True)
        st = _state()
        replies = [x for x in _messages() if x["to"] == "claude"]
        checks.append(("reply delivered", len(replies) == 1 and replies[0]["body"].startswith("echo")))
        checks.append(("budget decremented", st["convs"][conv]["budget"] == 1))
        checks.append(("thread remembered", st["convs"][conv]["threads"].get("fake") == "fake-thread"))
        cmd_send("claude", "fake", "please GROWNOW", conv=conv)
        cmd_watch(once=True)
        checks.append(("agent can extend budget", _state()["convs"][conv]["budget"] == 5))
        cmd_extend(conv, -5)
        cmd_send("claude", "fake", "over budget", conv=conv)
        cmd_watch(once=True)
        st = _state()
        checks.append(("pauses at zero budget", st["convs"][conv]["status"] == "awaiting_owner"))
        cmd_extend(conv, 1)
        cmd_watch(once=True)
        checks.append(("resumes after extend", _messages()[-1]["from"] == "fake"))
        cmd_send("claude", "fake", "FINISHNOW", conv=conv, effort="quick")
        cmd_extend(conv, 1)
        cmd_watch(once=True)
        checks.append(("done closes conv", _state()["convs"][conv]["status"] == "done"))
        other = cmd_send("claude", "fake", "unrelated", effort="quick")["conv"]
        checks.append(("new conv starts without a thread", _state()["convs"][other]["threads"] == {}))
        cont = cmd_send("claude", "fake", "retry", thread_from=conv)["conv"]
        st = _state()
        checks.append(("--thread-from continues that thread",
                       cont != conv and st["convs"][cont]["threads"].get("fake") == "fake-thread"))
        for dest in (conv, "unknown-conv-id"):
            try:
                cmd_send("claude", "fake", "x", conv=dest, thread_from=conv)
                checks.append((f"--thread-from with --conv {dest[:7]} refused", False))
            except SystemExit:
                checks.append((f"--thread-from with --conv {dest[:7]} refused", True))
        global _wake
        real_wake = _wake
        def _wake_with_reset(agent, spec, msg, c, thread):
            cmd_new_thread(agent)  # owner resets while the turn is in flight
            return real_wake(agent, spec, msg, c, thread)
        _wake = _wake_with_reset
        mid = cmd_send("claude", "fake", "reset mid-turn", thread_from=conv)["conv"]
        cmd_watch(once=True)
        _wake = real_wake
        st = _state()
        checks.append(("new-thread during a turn is not undone",
                       not st["convs"][mid]["threads"].get("fake") and "fake" not in st["threads"]))
        try:
            cmd_send("claude", "fake", "x", thread_from=other)
            checks.append(("--thread-from without a thread refused", False))
        except SystemExit:
            checks.append(("--thread-from without a thread refused", True))
        repo = BRIDGE_DIR / "other-repo"
        repo.mkdir()
        rconv = cmd_send("claude", "pwd", "where", effort="quick", cwd=str(repo))["conv"]
        cmd_watch(once=True)
        last = [x for x in _messages() if x["conv"] == rconv][-1]
        checks.append(("--cwd runs the agent in that repo", f"cwd={repo.resolve()}" in last["body"]))
        checks.append(("--cwd is named in the prompt",
                       f"Repo: {repo.resolve()}" in _build_prompt(last, _state()["convs"][rconv], "pwd")))
        dconv = cmd_send("claude", "pwd", "where", effort="quick")["conv"]
        cmd_watch(once=True)
        last = [x for x in _messages() if x["conv"] == dconv][-1]
        checks.append(("no --cwd runs in Maestro", f"cwd={ROOT}" in last["body"]))
        for label, kwargs in (("--cwd change within a conv refused", {"conv": rconv, "cwd": str(ROOT)}),
                              ("--cwd that isn't a directory refused", {"cwd": str(repo / "missing")})):
            try:
                cmd_send("claude", "pwd", "x", **kwargs)
                checks.append((label, False))
            except SystemExit:
                checks.append((label, True))
        _state_now = _state()
        _state_now["convs"][rconv]["threads"]["pwd"] = "pwd-thread"
        _write_json(STATE, _state_now)
        try:
            cmd_send("claude", "pwd", "x", thread_from=rconv, cwd=str(ROOT))
            checks.append(("--thread-from into another repo refused", False))
        except SystemExit:
            checks.append(("--thread-from into another repo refused", True))
        inherit = cmd_send("claude", "pwd", "x", thread_from=rconv)["conv"]
        st_legacy = _state()
        st_legacy["convs"]["legacy-conv"] = {"budget": 2, "status": "open", "participants": ["claude", "pwd"],
                                             "created": _now(), "threads": {}}
        _write_json(STATE, st_legacy)
        cmd_send("claude", "pwd", "where", conv="legacy-conv")
        cmd_watch(once=True)
        last = [x for x in _messages() if x["conv"] == "legacy-conv"][-1]
        checks.append(("conv without cwd runs in Maestro", f"cwd={ROOT}" in last["body"]))
        gone = BRIDGE_DIR / "gone-repo"
        gone.mkdir()
        gconv = cmd_send("claude", "pwd", "where", effort="quick", cwd=str(gone))["conv"]
        gone.rmdir()
        cmd_watch(once=True)
        last = [x for x in _messages() if x["conv"] == gconv][-1]
        checks.append(("deleted cwd fails the turn without pausing the agent",
                       last["from"] == "bridge" and "no longer exists" in last["body"] and "pwd" not in _state()["paused"]))
        home, proj, bare = BRIDGE_DIR / "codex-home", BRIDGE_DIR / "proj", BRIDGE_DIR / "bare"
        for d in (home, proj / ".codex", proj / ".git", bare / ".git"):
            d.mkdir(parents=True)
        (proj / ".codex" / "config.toml").write_text('[mcp_servers.google]\ncommand = "node"\n')
        old_home = os.environ.get("CODEX_HOME")
        os.environ["CODEX_HOME"] = str(home)
        try:
            flags = ["codex", "-c", "mcp_servers.google.enabled=false", "-c", 'sandbox_mode="workspace-write"', "-"]
            checks.append(("mcp disable kept where the server is defined",
                           _drop_undefined_mcp_overrides(flags, proj) == flags))
            checks.append(("mcp disable dropped where the server is undefined",
                           _drop_undefined_mcp_overrides(flags, bare) == ["codex", "-c", 'sandbox_mode="workspace-write"', "-"]))
        finally:
            if old_home is None:
                os.environ.pop("CODEX_HOME", None)
            else:
                os.environ["CODEX_HOME"] = old_home
        checks.append(("--thread-from keeps the source repo", _state()["convs"][inherit]["cwd"] == str(repo.resolve())))
        checks.append(("auto effort sizes budget", _auto_budget("implement the parser") == 8 and _auto_budget("hi") == 2))
        PRECHECK_TIMEOUT_SECONDS = 1
        for name in ("nocmd", "hang", "loggedout"):
            _LAST_USAGE = {"input": 99, "output": 99, "cache_read": 0}  # left over from an earlier turn
            m = cmd_send("claude", name, "x", effort="quick")
            try:
                cmd_watch(once=True)
                survived = True
            except Exception:
                survived = False
            st = _state()
            end = [json.loads(l) for l in AGENT_LOG.read_text().splitlines()][-1]
            checks.append((f"precheck {name}: watcher survives, agent paused, msg delivered",
                           survived and name in st["paused"] and m["id"] in st["delivered"]))
            checks.append((f"precheck {name}: no stale tokens logged", "tokens" not in end))
        checks.append(("classifier categories",
                       [_classify(t) for t in ("PRECHECK timed out", "AUTH precheck failed", "402 Payment Required",
                                               "You've hit your usage limit", "401 Unauthorized",
                                               "502 Bad Gateway", "connection reset by peer", "something odd",
                                               "[limit] exit 1: xxxx")]
                       == ["precheck", "auth", "payment", "limit", "auth", "service", "transport", "other", "limit"]))
        cmd_send("claude", "noisy", "x", effort="quick")
        cmd_watch(once=True)
        checks.append(("limit text beyond the truncation window still pauses", "noisy" in _state()["paused"]))
        cmd_send("claude", "flaky", "x", effort="quick")
        cmd_watch(once=True)
        end = [json.loads(l) for l in AGENT_LOG.read_text().splitlines()][-1]
        checks.append(("service failure fails without pausing",
                       "flaky" not in _state()["paused"] and end.get("failure") == "service"))
        saved_timeout, AGENT_TIMEOUT_SECONDS = AGENT_TIMEOUT_SECONDS, 1
        cmd_send("claude", "slowkid", "x", effort="quick")
        t_wake = time.time()
        cmd_watch(once=True)
        t_wake = time.time() - t_wake  # a surviving grandchild holds the pipes open and stalls the wake
        AGENT_TIMEOUT_SECONDS = saved_timeout
        kid_dead = False
        if kidpid.exists():
            pid = int(kidpid.read_text())
            for _ in range(40):
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    kid_dead = True
                    break
                time.sleep(0.05)
        end = [json.loads(l) for l in AGENT_LOG.read_text().splitlines()][-1]
        checks.append(("timeout kills the whole process group",
                       kid_dead and t_wake < 10 and end.get("failure") == "timeout"
                       and "slowkid" not in _state()["paused"]))
        import threading
        m1 = cmd_send("claude", "sleeper", "first", effort="quick")
        cmd_send("claude", "sleeper", "second", conv=m1["conv"])
        worker = threading.Thread(target=cmd_watch, kwargs={"once": True})
        worker.start()
        for _ in range(100):
            if any(r["conv"] == m1["conv"] for r in _state()["running"].values()):
                break
            time.sleep(0.05)
        t0 = time.time()
        cmd_interrupt(m1["conv"])
        worker.join(timeout=10)
        st = _state()
        held = [m for m in _messages() if m["conv"] == m1["conv"] and m["to"] == "sleeper" and m["id"] not in st["delivered"]]
        checks.append(("interrupt stops the running turn and holds the queue",
                       not worker.is_alive() and time.time() - t0 < 8 and st["convs"][m1["conv"]]["status"] == "interrupted"
                       and len(held) == 1 and "sleeper" not in st["paused"] and not st["running"]))
        try:
            cmd_send("claude", "noisy", "again")
            checks.append(("send to a paused agent refused", False))
        except SystemExit:
            checks.append(("send to a paused agent refused", True))
        checks.append(("owner-only guard matches extend/unpause only",
                       bool(_owner_command("python3 scripts/bridge.py extend 2026 4"))
                       and bool(_owner_command('python3 "$D/scripts/bridge.py" unpause codex'))
                       and not _owner_command("python3 scripts/bridge.py send --to codex 'please extend it'")))
        cmd_release(m1["conv"])
        checks.append(("release reopens the conversation", _state()["convs"][m1["conv"]]["status"] == "open"))
        os.environ["OPENAI_API_KEY"] = "x"
        checks.append(("billing env scrubbed", "OPENAI_API_KEY" not in _child_env()))
        os.environ.pop("OPENAI_API_KEY")
        try:
            cmd_send("claude", "off", "x")
            checks.append(("disabled agent refused", False))
        except SystemExit:
            checks.append(("disabled agent refused", True))
        # Regressions use only this private registry, storage and local Python children.
        from unittest.mock import patch
        import io
        from contextlib import redirect_stdout
        with _locked():
            st = _state()
            st["convs"][m1["conv"]]["status"] = "interrupted"
            _write_json(STATE, st)
        for parser in ("codex_jsonl", "gemini_json"):
            for rc in (0, 1):
                for signal_text, category in (("HTTP 429 rate limit", "limit"), ("401 Unauthorized", "auth")):
                    name = f"json-{parser}-{rc}-{category}"
                    payload = {"error": {"message": "x" * 900 + signal_text}}
                    if parser == "codex_jsonl":
                        payload["type"] = "turn.failed"
                    argv = [sys.executable, "-c", f"import sys; print({json.dumps(payload)!r}); sys.exit({rc})"]
                    agents = _agents()
                    agents[name] = {"kind": "cli", "parser": parser, "start": argv, "resume": argv}
                    _write_json(AGENTS, agents)
                    cmd_send("claude", name, "x")
                    cmd_watch(once=True)
                    checks.append((f"full structured {parser} {category} exit {rc} pauses",
                                   _state()["paused"].get(name, "").startswith(f"[{category}]")))
        for boundary in ("selected", "precheck", "completion"):
            marker = BRIDGE_DIR / f"{boundary}.ran"
            argv = [sys.executable, "-c", f"from pathlib import Path; Path({str(marker)!r}).touch(); print('BRIDGE: done')"]
            agents = _agents()
            agents[boundary] = {"kind": "cli", "parser": "fake", "start": argv, "resume": argv,
                                "precheck": [sys.executable, "-c", "print('ready')"]}
            _write_json(AGENTS, agents)
            msg = cmd_send("claude", boundary, "x")
            real_group = _run_group
            def interrupt_group(*args, **kwargs):
                cmd_interrupt(msg["conv"])
                return real_group(*args, **kwargs)
            def interrupt_wake(*args):
                if boundary == "selected":
                    cmd_interrupt(msg["conv"])
                result = real_wake(*args)
                if boundary == "completion":
                    cmd_interrupt(msg["conv"])
                return result
            with patch.dict(globals(), {"_run_group": interrupt_group} if boundary == "precheck" else {"_wake": interrupt_wake}):
                cmd_watch(once=True)
            st = _state()
            checks.append((f"interrupt at {boundary} holds turn and suppresses success",
                           st["convs"][msg["conv"]]["status"] == "interrupted"
                           and msg["id"] in st["delivered"] and boundary not in st["paused"]
                           and "interrupted" in _messages()[-1]["body"].lower()
                           and (boundary == "completion" or not marker.exists())))
        for command in ('python3 scripts/bridge.py "unpause" codex',
                        'python3 -m scripts.bridge extend abc 2',
                        'python3 "$D/scripts/bridge.py" "extend" abc 2',
                        "python3 scripts/bridge.py send --to codex 'please extend it'"):
            output = io.StringIO()
            with patch.object(sys, "stdin", io.StringIO(json.dumps({"tool_input": {"command": command}}))), redirect_stdout(output):
                cmd_hook_guard()
            checks.append((f"hook guard parses {command}", bool(output.getvalue()) == ("send --to" not in command)))
        capconv = None
        for _ in range(HARD_CEILING + 2):
            capconv = cmd_send("claude", "fake", "GROWNOW", conv=capconv)["conv"]
            cmd_watch(once=True)
        starts = [json.loads(l) for l in AGENT_LOG.read_text().splitlines()]
        count = sum(e.get("event") == "start" and e.get("project") == capconv for e in starts)
        checks.append(("automatic grants cap lifetime wakes", count == HARD_CEILING
                       and _state()["convs"][capconv]["status"] == "awaiting_owner"))
        cmd_send("fake", "claude", "BRIDGE: more 12 more", conv=capconv)
        checks.append(("send directives cannot refill spent lifetime allowance", _state()["convs"][capconv]["budget"] == 0))
        cmd_extend(capconv, 1)
        cmd_watch(once=True)
        starts = [json.loads(l) for l in AGENT_LOG.read_text().splitlines()]
        checks.append(("owner extension authorizes exactly one additional wake",
                       sum(e.get("event") == "start" and e.get("project") == capconv for e in starts) == HARD_CEILING + 1
                       and _state()["convs"][capconv]["budget"] == 0))
        fresh = cmd_send("claude", "fake", "new allowance", thread_from=capconv)["conv"]
        checks.append(("thread-from has independent allowance", _state()["convs"][fresh]["budget"] == 2))
        cmd_watch(once=True)
        crash = cmd_send("claude", "fake", "crash after selection")
        try:
            with patch.dict(globals(), {"_wake": lambda *args: (_ for _ in ()).throw(RuntimeError("simulated watcher death"))}):
                cmd_watch(once=True)
        except RuntimeError:
            pass
        before_budget = _state()["convs"][crash["conv"]]["budget"]
        cmd_watch(once=True)
        cmd_watch(once=True)
        st = _state()
        notices = [m for m in _messages() if m.get("reply_to") == crash["id"]]
        checks.append(("restart interrupts claimed turn once without replay or extra debit",
                       st["convs"][crash["conv"]]["status"] == "interrupted" and not st["running"]
                       and crash["id"] in st["delivered"] and st["convs"][crash["conv"]]["budget"] == before_budget
                       and len(notices) == 1 and "interrupted" in notices[0]["body"].lower()))
        # A spawn callback checks the exact Popen -> PID-publication window.
        for phase in ("precheck", "worker"):
            marker = BRIDGE_DIR / f"registered-{phase}.ran"
            argv = [sys.executable, "-c", f"from pathlib import Path; Path({str(marker)!r}).touch(); print('BRIDGE: done')"]
            agents = _agents()
            agents["registration"] = {"kind": "cli", "parser": "fake", "start": sleeper if phase == "worker" else argv,
                                      "resume": sleeper if phase == "worker" else argv}
            if phase == "precheck":
                agents["registration"]["precheck"] = sleeper
            _write_json(AGENTS, agents)
            msg = cmd_send("claude", "registration", "x")
            observed = []
            real_popen = subprocess.Popen
            def spawn_boundary(*args, **kwargs):
                process = real_popen(*args, **kwargs)
                with open(LOCK, "a") as probe:
                    try:
                        fcntl.flock(probe, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        observed.append(False)
                    except BlockingIOError:
                        observed.append(True)
                return process
            real_group = _run_group
            def registered_group(*args, **kwargs):
                def stop(pid):
                    observed.append(_state()["running"].get(msg["id"], {}).get("pgid") == pid)
                    cmd_interrupt(msg["conv"])
                kwargs["on_start"] = stop
                return real_group(*args, **kwargs)
            with patch.object(subprocess, "Popen", spawn_boundary), patch.dict(globals(), {"_run_group": registered_group}):
                cmd_watch(once=True)
            checks.append((f"{phase} spawn and PID publication atomic with cancellation",
                           observed == [True, True] and not marker.exists()
                           and _state()["convs"][msg["conv"]]["status"] == "interrupted"
                           and "registration" not in _state()["paused"]))
        # Simulate a crash after the reply append but before removing the claim.
        msg = cmd_send("claude", "fake", "FINISHNOW")
        real_write = _write_json
        def crash_commit(path, data):
            if path == STATE and msg["id"] in data.get("delivered", []):
                raise RuntimeError("crash before result commit")
            return real_write(path, data)
        try:
            with patch.dict(globals(), {"_write_json": crash_commit}):
                cmd_watch(once=True)
        except RuntimeError:
            pass
        cmd_watch(once=True)
        cmd_watch(once=True)
        replies = [m for m in _messages() if m.get("reply_to") == msg["id"]]
        checks.append(("restart after reply append reports interruption once without replay",
                       len(replies) == 2 and replies[0]["from"] == "fake"
                       and replies[1]["id"] == "recovery-" + msg["id"]
                       and _state()["convs"][msg["conv"]]["status"] == "interrupted"))
        with _locked():
            st = _state()
            c = st["convs"][capconv]
            for field in ("consumed", "granted", "ceiling"):
                c.pop(field, None)
            c["budget"] = HARD_CEILING
            _write_json(STATE, st)
        c = _state()["convs"][capconv]
        checks.append(("legacy conversations retain consumed lifetime wakes",
                       c["consumed"] == HARD_CEILING + 1 and c["budget"] == 0))
        cmd_extend(capconv, 1)
        cmd_watch(once=True)
        checks.append(("owner can extend a legacy conversation already beyond ceiling",
                       _state()["convs"][capconv]["consumed"] == HARD_CEILING + 2
                       and _state()["convs"][capconv]["budget"] == 0))
        # Recovery cannot run concurrently with another watcher, including --once.
        with open(BRIDGE_DIR / "watch.lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            try:
                cmd_watch(once=True)
                checks.append(("second watcher cannot recover a live claim", False))
            except SystemExit:
                checks.append(("second watcher cannot recover a live claim", True))
        # Model tiers: auto choice, explicit override sticks, argv carries -m and effort.
        checks.append(("auto tier: judgement work is heavy", _auto_tier("Review the design and decide") == "heavy"))
        checks.append(("auto tier: short lookup is light", _auto_tier("Reply with just ok") == "light"))
        checks.append(("auto tier: implementation is standard",
                       _auto_tier("Implement the parser for the new event format and add unit tests " * 3) == "standard"))
        spec_t = {"start": ["x", "exec", "-o", "{out}", "-"], "resume": ["x", "exec", "resume", "{thread}", "-"],
                  "tiers": {"heavy": {"model": "big", "effort": "medium"}, "light": {"model": "small"}}}
        argv_h = _build_argv(spec_t, None, Path("o"), "p", "heavy")
        checks.append(("tier adds -m and effort before stdin marker",
                       argv_h == ["x", "exec", "-o", "o", "-m", "big", "-c", 'model_reasoning_effort="medium"', "-"]))
        checks.append(("resume keeps the tier", _build_argv(spec_t, "T1", Path("o"), "p", "light")
                       == ["x", "exec", "resume", "T1", "-m", "small", "-"]))
        checks.append(("untiered agent argv unchanged", _build_argv({"start": ["x", "-"]}, None, Path("o"), "p", "heavy")
                       == ["x", "-"]))
        ag = _read_json(AGENTS, {})
        ag["tiered"] = {"kind": "cli", "enabled": True, "parser": "fake", "start": fake, "resume": fake,
                        "tiers": spec_t["tiers"]}
        _write_json(AGENTS, ag)
        tm = cmd_send("claude", "tiered", "Reply with just ok", effort="quick")
        checks.append(("message records auto tier", tm.get("tier") == "light"))
        tm2 = cmd_send("claude", "tiered", "now go deeper", conv=tm["conv"], tier="heavy")
        tm3 = cmd_send("claude", "tiered", "follow-up", conv=tm["conv"])
        checks.append(("explicit tier sticks for follow-ups", tm2.get("tier") == "heavy" and tm3.get("tier") == "heavy"))
        # The agent judges its own tier: an upgrade verdict re-runs once automatically; a downgrade applies to follow-ups.
        judge = [sys.executable, "-c",
                 "import sys; p=sys.stdin.read(); "
                 "print('heavy answer\\nTIER: light\\nBRIDGE: continue' if 'model_tier=heavy' in p "
                 "else 'TIER: heavy needs a design decision')", "-"]
        ag = _read_json(AGENTS, {})
        ag["judge"] = {"kind": "cli", "enabled": True, "parser": "fake", "start": judge, "resume": judge,
                       "tiers": spec_t["tiers"]}
        _write_json(AGENTS, ag)
        jm = cmd_send("claude", "judge", "Reply with just ok", effort="standard")
        cmd_watch(once=True)
        jmsgs = [x for x in _messages() if x["conv"] == jm["conv"]]
        rerun = [x for x in jmsgs if x.get("escalated_from") == jm["id"]]
        checks.append(("upgrade verdict re-runs once on the requested tier",
                       len(rerun) == 1 and rerun[0]["tier"] == "heavy"
                       and any("re-running" in x["body"] for x in jmsgs if x["to"] == "claude")))
        cmd_watch(once=True)
        jmsgs = [x for x in _messages() if x["conv"] == jm["conv"]]
        checks.append(("heavy re-run answers without another escalation",
                       sum(1 for x in jmsgs if x.get("escalated_from")) == 1
                       and any(x["body"].startswith("heavy answer") for x in jmsgs if x["to"] == "claude")))
        checks.append(("missing usage field stays unknown, not zero",
                       _turn_tokens({}, {"input": 5, "output": None, "cache_read": 0}) is None))
        dpath = _save_diagnostics("m-diagtest", ["x"], 1, "out" * 10, "€" * 200000, "boom")
        dfile = (ROOT / dpath) if dpath and not Path(dpath).is_absolute() else Path(dpath or "")
        checks.append(("failed turn keeps bounded UTF-8 diagnostics",
                       bool(dpath) and dfile.exists() and dfile.stat().st_size <= DIAG_MAX_BYTES
                       and dfile.read_bytes().decode("utf-8") is not None))
        checks.append(("downgrade verdict applies to follow-ups",
                       _state()["convs"][jm["conv"]]["tier"] == "light"))
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
    sys.exit(0 if all(ok for _, ok in checks) else 1)


def main(argv: list) -> None:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, rest = argv[0], argv[1:]

    def opt(name, default=None):
        if name in rest:
            i = rest.index(name)
            val = rest[i + 1]
            del rest[i:i + 2]
            return val
        return default

    def flag(name):
        if name in rest:
            rest.remove(name)
            return True
        return False

    if cmd == "send":
        sender, to = opt("--from", "claude"), opt("--to")
        conv, effort, thread_from = opt("--conv"), opt("--effort", "auto"), opt("--thread-from")
        tier, cwd = opt("--tier"), opt("--cwd")
        if not to:
            sys.exit("send needs --to")
        body = sys.stdin.read() if rest == ["-"] or not rest else " ".join(rest)
        cmd_send(sender, to, body.strip(), conv, effort, thread_from, tier, cwd)
    elif cmd == "watch":
        if flag("--daemon"):
            cmd_daemon()
        else:
            cmd_watch(once=flag("--once"))
    elif cmd == "inbox":
        follow, show_all, unread, hook = flag("--follow"), flag("--all"), flag("--unread"), flag("--hook")
        if unread:
            cmd_unread(rest[0] if rest else "claude", hook)
        else:
            cmd_inbox(rest[0] if rest else "claude", follow, show_all)
    elif cmd == "show":
        cmd_show(rest[0])
    elif cmd == "status":
        cmd_status()
    elif cmd == "extend":
        cmd_extend(rest[0], int(rest[1]) if len(rest) > 1 else EFFORT_BUDGET["standard"])
    elif cmd == "unpause":
        cmd_unpause(rest[0])
    elif cmd == "hook-guard":
        cmd_hook_guard()
    elif cmd == "interrupt":
        cmd_interrupt(rest[0])
    elif cmd == "release":
        cmd_release(rest[0])
    elif cmd == "new-thread":
        cmd_new_thread(rest[0])
    elif cmd == "selftest":
        cmd_selftest()
    else:
        sys.exit(f"unknown command '{cmd}'. Run with --help.")


if __name__ == "__main__":
    main(sys.argv[1:])
