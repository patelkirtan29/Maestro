"""Tests for maestro_clean concurrency safety. Everything runs in temp dirs."""
import contextlib
import fcntl
import io
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maestro_clean as mc  # noqa: E402

OLD = (datetime.now(timezone.utc) - timedelta(days=100)).isoformat()
NEW = datetime.now(timezone.utc).isoformat()
GLOBALS = ("ROOT", "M", "SESSIONS", "INDEX", "PLANS", "AGENT_LOG", "BRIDGE", "ARCHIVE", "STAMP")


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        root = Path(self._tmp.name).resolve()
        saved = {k: getattr(mc, k) for k in GLOBALS}
        self.addCleanup(lambda: [setattr(mc, k, v) for k, v in saved.items()])
        m = root / ".maestro"
        for k, v in dict(ROOT=root, M=m, SESSIONS=m / "sessions", INDEX=m / "sessions" / "index.json",
                         PLANS=m / "plans", AGENT_LOG=m / "agent_log.jsonl", BRIDGE=m / "bridge",
                         ARCHIVE=m / "archive", STAMP=m / "archive" / ".last-auto-clean").items():
            setattr(mc, k, v)
        mc.SESSIONS.mkdir(parents=True)
        mc.BRIDGE.mkdir(parents=True)

    def index(self, entries):
        mc.INDEX.write_text(json.dumps({"sessions": entries}))

    def entries(self):
        return json.loads(mc.INDEX.read_text())["sessions"]

    def mksession(self, sid, status="completed", ts=OLD):
        (mc.SESSIONS / sid).mkdir()
        (mc.SESSIONS / sid / "f.txt").write_text("x")
        return {"session_id": sid, "status": status, "completed_at": ts, "updated_at": ts}

    def hook_after_first(self, name, fn):
        """Wrap mc.<name> so `fn` runs once right after its first (dry-run) call."""
        orig = getattr(mc, name)
        calls = []

        def wrapper(*a, **k):
            r = orig(*a, **k)
            if not calls:
                calls.append(1)
                fn()
            return r
        self.patch = setattr(mc, name, wrapper)
        self.addCleanup(setattr, mc, name, orig)

    def apply(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return mc.run(apply=True, days=30, log_days=14, include_active=False)


class SessionTests(Base):
    def test_session_registered_after_planning_survives(self):
        self.index([self.mksession("old1")])
        def register():
            self.index(self.entries() + [self.mksession("fresh", "active", NEW)])
        self.hook_after_first("plan_sessions", register)
        self.apply()
        ids = {e["session_id"] for e in self.entries()}
        self.assertEqual(ids, {"fresh"})
        self.assertTrue((mc.SESSIONS / "fresh").exists())
        self.assertFalse((mc.SESSIONS / "old1").exists())

    def test_session_reactivated_after_planning_not_archived(self):
        self.index([self.mksession("s1")])
        def reactivate():
            self.index([{"session_id": "s1", "status": "active", "updated_at": NEW}])
        self.hook_after_first("plan_sessions", reactivate)
        self.apply()
        self.assertTrue((mc.SESSIONS / "s1" / "f.txt").exists())
        self.assertEqual([e["session_id"] for e in self.entries()], ["s1"])

    def test_restore_round_trip(self):
        self.index([self.mksession("s1"), self.mksession("keep", "active", NEW)])
        self.apply()
        self.assertFalse((mc.SESSIONS / "s1").exists())
        self.assertEqual([e["session_id"] for e in self.entries()], ["keep"])
        with contextlib.redirect_stdout(io.StringIO()):
            mc.cmd_restore("s1")
        self.assertEqual((mc.SESSIONS / "s1" / "f.txt").read_text(), "x")
        self.assertEqual({e["session_id"] for e in self.entries()}, {"s1", "keep"})


class LogTests(Base):
    def test_agent_log_append_after_planning_survives(self):
        old = json.dumps({"ts": OLD, "event": "start", "agent_id": "a1"})
        old_end = json.dumps({"ts": OLD, "event": "end", "agent_id": "a1"})
        mc.AGENT_LOG.write_text(old + "\n" + old_end + "\n")
        new = json.dumps({"ts": NEW, "event": "start", "agent_id": "a2"})
        def append():
            with open(mc.AGENT_LOG, "a") as fh:
                fh.write(new + "\n")
        self.hook_after_first("plan_agent_log", append)
        self.apply()
        self.assertEqual(mc.AGENT_LOG.read_text().splitlines(), [new])

    def test_bridge_message_and_claim_after_planning_survive(self):
        def msg(i, conv, ts):
            return json.dumps({"id": i, "conv": conv, "ts": ts, "from": "a", "to": "b", "body": "hi"})
        (mc.BRIDGE / "messages.jsonl").write_text(msg("m1", "c1", OLD) + "\n" + msg("m2", "c2", OLD) + "\n")
        state = {"convs": {"c1": {"status": "done"}, "c2": {"status": "done"}},
                 "delivered": ["m1", "m2"], "read": {"b": ["m1"]}, "running": {}}
        (mc.BRIDGE / "state.json").write_text(json.dumps(state))
        def concurrent():
            # watcher claims m2 and a new message arrives after planning
            with open(mc.BRIDGE / "messages.jsonl", "a") as fh:
                fh.write(msg("m3", "c3", NEW) + "\n")
            st = json.loads((mc.BRIDGE / "state.json").read_text())
            st["running"] = {"m2": {"conv": "c2", "agent": "b"}}
            (mc.BRIDGE / "state.json").write_text(json.dumps(st))
        self.hook_after_first("plan_bridge", concurrent)
        self.apply()
        ids = [json.loads(l)["id"] for l in (mc.BRIDGE / "messages.jsonl").read_text().splitlines()]
        self.assertEqual(ids, ["m2", "m3"])
        st = json.loads((mc.BRIDGE / "state.json").read_text())
        self.assertIn("m2", st["running"])
        self.assertIn("c2", st["convs"])
        self.assertNotIn("c1", st["convs"])
        self.assertEqual(st["delivered"], ["m2"])


class LockTests(Base):
    def test_second_concurrent_run_exits_immediately(self):
        with open(mc.M / ".clean.lock", "a") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                ok = mc.run(apply=True, days=30, log_days=14, include_active=False)
            self.assertFalse(ok)
            self.assertIn("cleanup already running", out.getvalue())
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                mc.main(["--auto"])
            self.assertIn("cleanup already running", out.getvalue())
            self.assertFalse(mc.STAMP.exists())


if __name__ == "__main__":
    unittest.main()
