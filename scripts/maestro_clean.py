"""
Maestro housekeeping — keeps .maestro/ from piling up.

Nothing is thrown away: old material is packed into
.maestro/archive/<kind>-<YYYYMMDD>.tar.gz (or .jsonl.gz) before being removed,
and any archived session can be brought back with `restore`.

What it tidies
  sessions   completed sessions older than --days (default 30) -> archived,
             removed from index.json. Stale "active" sessions are only reported
             unless --include-active.
  index      entries whose session folder no longer exists are dropped.
  plans      .maestro/plans/*.json older than --days that no kept session uses.
  agent log  .maestro/agent_log.jsonl lines older than --log-days (default 14),
             except records of agents still running.
  bridge     messages of closed conversations older than --log-days; log.md is
             rebuilt from what is kept; watch.log trimmed to its last 500 lines.
  caches     __pycache__/ folders and .DS_Store files anywhere in the repo.

Usage
    python3 scripts/maestro_clean.py                 # dry run: show what would happen
    python3 scripts/maestro_clean.py --apply         # do it
    python3 scripts/maestro_clean.py --apply --days 14 --log-days 7
    python3 scripts/maestro_clean.py --apply --include-active
    python3 scripts/maestro_clean.py --auto          # SessionStart hook: --apply at most once a week, quiet
    python3 scripts/maestro_clean.py restore <session-id>
    python3 scripts/maestro_clean.py archives        # list archives
"""

import contextlib
import fcntl
import gzip
import io
import json
import os
import shutil
import sys
import tarfile
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
M = ROOT / ".maestro"
SESSIONS = M / "sessions"
INDEX = SESSIONS / "index.json"
PLANS = M / "plans"
AGENT_LOG = M / "agent_log.jsonl"
BRIDGE = M / "bridge"
ARCHIVE = M / "archive"
STAMP = ARCHIVE / ".last-auto-clean"
AUTO_EVERY = timedelta(days=7)

NOW = datetime.now(timezone.utc)


def _ts(s):
    try:
        t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except (ValueError, TypeError):
        return None


def _session_time(sid: str, entry: dict):
    for k in ("completed_at", "updated_at", "created_at", "started_at"):
        t = _ts(entry.get(k))
        if t:
            return t
    try:
        return datetime.strptime(sid[:15], "%Y%m%d-%H%M%S").replace(tzinfo=timezone.utc)
    except ValueError:
        d = SESSIONS / sid
        return datetime.fromtimestamp(d.stat().st_mtime, timezone.utc) if d.exists() else None


def _write_atomic(path: Path, text: str) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".")
    with os.fdopen(fd, "w") as fh:
        fh.write(text)
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def _load_index():
    if not INDEX.exists():
        return None, []
    raw = json.loads(INDEX.read_text())
    items = raw if isinstance(raw, list) else raw.get("sessions", [])
    return raw, items


@contextlib.contextmanager
def _flock(path: Path, blocking: bool = True):
    """Exclusive flock on `path` (opened "a"); yields False if non-blocking and held."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        except BlockingIOError:
            yield False
            return
        try:
            yield True
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def _sessions_lock():
    return _flock(SESSIONS / ".state.lock")


def _agent_log_lock():
    return _flock(M / ".agent_log.lock")


def _bridge_lock():
    return _flock(BRIDGE / ".lock")


def _save_index_unlocked(raw, items) -> None:
    """Caller must hold sessions/.state.lock."""
    if isinstance(raw, list):
        out = items
    else:
        raw["sessions"] = items
        out = raw
    _write_atomic(INDEX, json.dumps(out, indent=2) + "\n")


def _sid(e: dict):
    return e.get("session_id") or e.get("id")


def _append_gz(name: str, lines: list) -> Path:
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    p = ARCHIVE / name
    with gzip.open(p, "at") as fh:
        for line in lines:
            fh.write(line.rstrip("\n") + "\n")
    return p


def _tar(name: str, paths: list, arcbase: Path) -> Path:
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    p = ARCHIVE / name
    mode = "w:gz"
    if p.exists():  # tar.gz can't be appended to: rebuild with old + new members
        tmp = p.with_suffix(".tmp")
        with tarfile.open(p, "r:gz") as old, tarfile.open(tmp, "w:gz") as new:
            for m in old.getmembers():
                new.addfile(m, old.extractfile(m) if m.isfile() else None)
            for path in paths:
                new.add(path, arcname=str(path.relative_to(arcbase)))
        os.replace(tmp, p)
        return p
    with tarfile.open(p, mode) as tf:
        for path in paths:
            tf.add(path, arcname=str(path.relative_to(arcbase)))
    return p


# ---------- planners (return a list of actions; apply() executes them) ----------

def plan_sessions(days: int, include_active: bool):
    raw, items = _load_index()
    cutoff = NOW - timedelta(days=days)
    keep, archive, stale, dangling = [], [], [], []
    for e in items:
        sid = _sid(e)
        if not sid:
            keep.append(e)
            continue
        folder = SESSIONS / sid
        if not folder.exists():
            dangling.append(sid)
            continue
        t = _session_time(sid, e)
        old = t is not None and t < cutoff
        status = e.get("status", "?")
        if old and (status == "completed" or include_active):
            archive.append((sid, status, t))
        else:
            if old and status != "completed":
                stale.append((sid, status, t))
            keep.append(e)
    indexed = {_sid(e) for e in items}
    unindexed = [d.name for d in SESSIONS.iterdir() if d.is_dir() and d.name not in indexed] if SESSIONS.exists() else []
    return {"raw": raw, "items": items, "keep": keep, "archive": archive, "stale": stale,
            "dangling": dangling, "unindexed": unindexed}


def plan_plans(days: int, kept_sessions: list):
    if not PLANS.exists():
        return []
    cutoff = (NOW - timedelta(days=days)).timestamp()
    used = set()
    for e in kept_sessions:
        man = SESSIONS / (_sid(e) or "") / "manifest.json"
        if man.exists():
            try:
                m = json.loads(man.read_text())
                for v in m.values():
                    if isinstance(v, str) and ".maestro/plans/" in v:
                        used.add(Path(v).name)
            except json.JSONDecodeError:
                pass
    return [p for p in sorted(PLANS.glob("*.json")) if p.stat().st_mtime < cutoff and p.name not in used]


def plan_agent_log(log_days: int):
    """Split the log into (keep, old). Re-reads the file each call; hold .agent_log.lock when applying."""
    if not AGENT_LOG.exists():
        return [], []
    cutoff = NOW - timedelta(days=log_days)
    lines = AGENT_LOG.read_text().splitlines()
    recs = []
    for line in lines:
        try:
            recs.append((line, json.loads(line)))
        except json.JSONDecodeError:
            recs.append((line, {}))
    last = {}
    for _, r in recs:
        if r.get("agent_id") and r.get("event") in ("start", "end"):
            last[r["agent_id"]] = r["event"]
    running = {a for a, ev in last.items() if ev == "start"}
    keep, old = [], []
    for line, r in recs:
        t = _ts(r.get("ts"))
        if t and t < cutoff and r.get("agent_id") not in running:
            old.append(line)
        elif line.strip():
            keep.append(line)
    return keep, old


def plan_bridge(log_days: int):
    msgs_p = BRIDGE / "messages.jsonl"
    if not msgs_p.exists():
        return None
    cutoff = NOW - timedelta(days=log_days)
    state = json.loads((BRIDGE / "state.json").read_text()) if (BRIDGE / "state.json").exists() else {}
    convs = state.get("convs", {})
    running = state.get("running", {}) or {}
    busy_convs = {r.get("conv") for r in running.values() if isinstance(r, dict)}
    lines = msgs_p.read_text().splitlines()
    keep, old = [], []
    for line in lines:
        try:
            m = json.loads(line)
        except json.JSONDecodeError:
            continue
        c = convs.get(m.get("conv"), {})
        closed = c.get("status") in ("done", "error") and m.get("conv") not in busy_convs
        t = _ts(m.get("ts"))
        (old if (closed and t and t < cutoff and m.get("id") not in running) else keep).append(line)
    old_convs = {json.loads(l)["conv"] for l in old} - {json.loads(l)["conv"] for l in keep}
    return {"state": state, "keep": keep, "old": old, "old_convs": old_convs}


def plan_caches():
    hits = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules")]
        for d in list(dirnames):
            if d == "__pycache__":
                hits.append(Path(dirpath) / d)
                dirnames.remove(d)
        if ".DS_Store" in filenames:
            hits.append(Path(dirpath) / ".DS_Store")
    return hits


def _apply_bridge(b: dict, stamp: str) -> None:
    """Caller holds bridge/.lock and planned `b` under it."""
    _append_gz(f"bridge-messages-{stamp}.jsonl.gz", b["old"])
    _write_atomic(BRIDGE / "messages.jsonl", "\n".join(b["keep"]) + ("\n" if b["keep"] else ""))
    st = b["state"]
    kept_ids = {json.loads(l)["id"] for l in b["keep"]}
    st["delivered"] = [i for i in st.get("delivered", []) if i in kept_ids]
    for agent, ids in st.get("read", {}).items():
        st["read"][agent] = [i for i in ids if i in kept_ids]
    for c in b["old_convs"]:
        st.get("convs", {}).pop(c, None)
    _write_atomic(BRIDGE / "state.json", json.dumps(st, indent=2))
    md = []
    for l in b["keep"]:
        m = json.loads(l)
        md.append(f"\n### {m['ts']} · {m['from']} → {m['to']} · conv `{m['conv']}` · `{m['id']}`\n\n{m['body'][:4000]}\n")
    _write_atomic(BRIDGE / "log.md", "".join(md))


# ---------- run ----------

def run(apply: bool, days: int, log_days: int, include_active: bool, quiet: bool = False) -> bool:
    """Returns False if another cleanup run holds .clean.lock (apply only)."""
    if not apply:
        _run(apply, days, log_days, include_active, quiet)
        return True
    with _flock(M / ".clean.lock", blocking=False) as got:
        if not got:
            print("cleanup already running")
            return False
        _run(apply, days, log_days, include_active, quiet)
        return True


def _run(apply: bool, days: int, log_days: int, include_active: bool, quiet: bool) -> None:
    say = (lambda *a: None) if quiet else print
    tag = "" if apply else "[dry run] "
    stamp = NOW.strftime("%Y%m%d")

    s = plan_sessions(days, include_active)
    say(f"{tag}sessions: archive {len(s['archive'])} completed older than {days}d, "
        f"drop {len(s['dangling'])} dangling index entries")
    for sid, st, t in s["archive"]:
        say(f"    archive  {sid}  ({st}, {t.date() if t else '?'})")
    for sid in s["dangling"]:
        say(f"    drop     {sid}  (folder missing)")
    for sid, st, t in s["stale"]:
        say(f"    note     {sid} is still '{st}' since {t.date() if t else '?'} (kept; --include-active to archive)")
    for sid in s["unindexed"]:
        say(f"    note     {sid} has a folder but no index entry (kept)")

    plans = plan_plans(days, s["keep"])
    say(f"{tag}plans: archive {len(plans)} older than {days}d and unused")

    log_keep, log_old = plan_agent_log(log_days)
    say(f"{tag}agent log: archive {len(log_old)} of {len(log_keep) + len(log_old)} lines older than {log_days}d")

    b = plan_bridge(log_days)
    if b:
        say(f"{tag}bridge: archive {len(b['old'])} messages from {len(b['old_convs'])} closed conversations older than {log_days}d")

    caches = plan_caches()
    say(f"{tag}caches: remove {len(caches)} __pycache__/.DS_Store")

    if not apply:
        say("\nNothing changed. Re-run with --apply to do it.")
        return

    # Apply: every phase re-plans from a fresh read inside its lock; the dry-run
    # snapshots above are never published.
    with _sessions_lock():
        s = plan_sessions(days, include_active)
        if s["archive"]:
            _tar(f"sessions-{stamp}.tar.gz", [SESSIONS / sid for sid, _, _ in s["archive"]], SESSIONS)
            for sid, _, _ in s["archive"]:
                shutil.rmtree(SESSIONS / sid)
        if s["archive"] or s["dangling"]:
            gone = {sid for sid, _, _ in s["archive"]} | set(s["dangling"])
            _append_gz(f"index-removed-{stamp}.jsonl.gz",
                       [json.dumps(e) for e in s["items"] if _sid(e) in gone])
            _save_index_unlocked(s["raw"], s["keep"])
        plans = plan_plans(days, s["keep"])
        if plans:
            _tar(f"plans-{stamp}.tar.gz", plans, PLANS)
            for p in plans:
                p.unlink()
    with _agent_log_lock():
        log_keep, log_old = plan_agent_log(log_days)
        if log_old:
            _append_gz(f"agent_log-{stamp}.jsonl.gz", log_old)
            _write_atomic(AGENT_LOG, "\n".join(log_keep) + ("\n" if log_keep else ""))
    if BRIDGE.exists():
        with _bridge_lock():
            b = plan_bridge(log_days)
            if b and b["old"]:
                _apply_bridge(b, stamp)
    wl = BRIDGE / "watch.log"
    if wl.exists():
        lines = wl.read_text(errors="ignore").splitlines()
        if len(lines) > 500:
            _write_atomic(wl, "\n".join(lines[-500:]) + "\n")
    for c in caches:
        shutil.rmtree(c) if c.is_dir() else c.unlink()
    say(f"\nDone. Archives in {ARCHIVE.relative_to(ROOT)}/ (restore a session with: "
        f"python3 scripts/maestro_clean.py restore <session-id>)")


def cmd_auto() -> None:
    """SessionStart hook: apply at most once per AUTO_EVERY, silently."""
    try:
        if STAMP.exists() and NOW - _ts(STAMP.read_text().strip()) < AUTO_EVERY:
            return
    except TypeError:
        pass
    if run(apply=True, days=30, log_days=14, include_active=False, quiet=True):
        ARCHIVE.mkdir(parents=True, exist_ok=True)
        STAMP.write_text(NOW.isoformat())


def cmd_restore(sid: str) -> None:
    with _sessions_lock():
        _restore_locked(sid)


def _restore_locked(sid: str) -> None:
    for tgz in sorted(ARCHIVE.glob("sessions-*.tar.gz"), reverse=True):
        with tarfile.open(tgz, "r:gz") as tf:
            members = [m for m in tf.getmembers() if m.name == sid or m.name.startswith(sid + "/")]
            if not members:
                continue
            if (SESSIONS / sid).exists():
                sys.exit(f"{sid} already exists in .maestro/sessions/")
            tf.extractall(SESSIONS, members=members, filter="data")
        entry = None
        for gz in sorted(ARCHIVE.glob("index-removed-*.jsonl.gz"), reverse=True):
            with gzip.open(gz, "rt") as fh:
                for line in fh:
                    e = json.loads(line)
                    if _sid(e) == sid:
                        entry = e
            if entry:
                break
        raw, items = _load_index()  # fresh read under the lock
        if entry and not any(_sid(e) == sid for e in items):
            items.append(entry)
            _save_index_unlocked(raw if raw is not None else [], items)
        print(f"restored {sid} from {tgz.name}" + ("" if entry else " (no index entry found; folder only)"))
        return
    sys.exit(f"{sid} not found in any archive")


def cmd_archives() -> None:
    if not ARCHIVE.exists():
        print("no archives yet")
        return
    for p in sorted(ARCHIVE.iterdir()):
        if p.name.startswith("."):
            continue
        print(f"{p.stat().st_size/1024:8.1f} KB  {p.name}")


def main(argv: list) -> None:
    if argv[:1] in (["-h"], ["--help"]):
        print(__doc__)
        return
    if argv[:1] == ["restore"]:
        cmd_restore(argv[1]) if len(argv) > 1 else sys.exit("restore <session-id>")
        return
    if argv[:1] == ["archives"]:
        cmd_archives()
        return
    if "--auto" in argv:
        cmd_auto()
        return

    def num(flag, default):
        return int(argv[argv.index(flag) + 1]) if flag in argv else default

    run(apply="--apply" in argv, days=num("--days", 30), log_days=num("--log-days", 14),
        include_active="--include-active" in argv)


if __name__ == "__main__":
    main(sys.argv[1:])
