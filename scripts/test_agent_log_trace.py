import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent_log  # noqa: E402


class TraceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        for name, val in [("ROOT", self.tmp), ("LOG_PATH", self.tmp / "log.jsonl"),
                          ("RESULTS_DIR", self.tmp / "results"),
                          ("CONFIG_PATH", self.tmp / "config.json"),
                          ("RESERVATIONS", self.tmp / "gate_reservations.json"),
                          ("GATE_LOCK", self.tmp / ".gate.lock"),
                          ("CLAUDE_PROJECTS", self.tmp / "no-projects")]:
            p = patch.object(agent_log, name, val)
            p.start()
            self.addCleanup(p.stop)

    def run_hook(self, fn, payload):
        with patch.object(sys, "stdin", io.StringIO(json.dumps(payload))):
            fn([])
        return [json.loads(l) for l in agent_log.LOG_PATH.read_text().splitlines()]

    def test_describe_saves_prompt(self):
        recs = self.run_hook(agent_log.cmd_hook_describe, {
            "tool_response": {"agentId": "a1"},
            "tool_input": {"prompt": "do\nthe thing", "description": "d",
                           "subagent_type": "claude", "model": "opus"}})
        self.assertRegex(recs[0]["prompt_path"], r"^results/agent-a1\.[^/]+\.prompt\.md$")
        text = (self.tmp / recs[0]["prompt_path"]).read_text()
        self.assertIn("do\nthe thing", text)
        self.assertIn("subagent_type: claude", text)
        self.assertEqual(recs[0]["task"], "do the thing")

    def test_prompt_truncated(self):
        recs = self.run_hook(agent_log.cmd_hook_describe, {
            "tool_response": {"agentId": "a2"},
            "tool_input": {"prompt": "x" * (300 * 1024)}})
        data = (self.tmp / recs[0]["prompt_path"]).read_bytes()
        self.assertLessEqual(len(data), agent_log.MAX_SAVED_BYTES)
        self.assertIn(b"[truncated", data)

    def test_multibyte_truncation_is_valid_utf8_within_cap(self):
        path = agent_log._save_text("utf8.md", "€" * 100000)
        data = (self.tmp / path).read_bytes()
        self.assertLessEqual(len(data), agent_log.MAX_SAVED_BYTES)
        data.decode("utf-8")  # raises if a character was split

    def test_resumed_agent_keeps_both_prompts(self):
        for i, prompt in enumerate(["first prompt", "resumed prompt"]):
            recs = self.run_hook(agent_log.cmd_hook_describe, {
                "tool_use_id": f"toolu_{i}", "tool_response": {"agentId": "same"},
                "tool_input": {"prompt": prompt}})
        p1, p2 = recs[0]["prompt_path"], recs[1]["prompt_path"]
        self.assertNotEqual(p1, p2)
        self.assertIn("first prompt", (self.tmp / p1).read_text())
        self.assertIn("resumed prompt", (self.tmp / p2).read_text())

    def test_stop_records_result_and_transcript(self):
        recs = self.run_hook(agent_log.cmd_hook_stop, {
            "agent_id": "a3", "agent_transcript_path": "/x/t.jsonl",
            "last_assistant_message": "final answer"})
        self.assertEqual(recs[0]["transcript_path"], "/x/t.jsonl")
        self.assertEqual((self.tmp / recs[0]["result_path"]).read_text(), "final answer")

    def test_stop_without_fields(self):
        recs = self.run_hook(agent_log.cmd_hook_stop, {"agent_id": "a4"})
        self.assertNotIn("result_path", recs[0])
        self.assertNotIn("transcript_path", recs[0])

    def test_save_failure_does_not_raise(self):
        (self.tmp / "results").write_text("a file, not a dir")
        recs = self.run_hook(agent_log.cmd_hook_describe, {
            "tool_response": {"agentId": "a5"}, "tool_input": {"prompt": "p"}})
        self.assertNotIn("prompt_path", recs[0])

    def test_gate_still_denies(self):
        agent_log._append({"event": "start", "provider": "claude", "agent_id": "r1"})
        with patch.object(agent_log, "_max_parallel_workers", return_value=1), \
                patch.object(sys, "stdin", io.StringIO("{}")), \
                patch.object(sys, "stdout", io.StringIO()) as out:
            agent_log.cmd_gate([])
        self.assertIn("deny", out.getvalue())


    def gate(self, payload=None):
        with patch.object(sys, "stdin", io.StringIO(json.dumps(payload or {}))), \
                patch.object(sys, "stdout", io.StringIO()) as out:
            agent_log.cmd_gate([])
        return out.getvalue()

    def test_parallel_calls_cannot_exceed_cap(self):
        agent_log.CONFIG_PATH.write_text(json.dumps({"session": {"max_parallel_workers": 5}}))
        results = [self.gate({"tool_use_id": f"t{i}", "session_id": "s"}) for i in range(6)]
        self.assertEqual(sum(1 for r in results if "deny" not in r), 5)
        self.assertIn("deny", results[5])

    def test_start_confirms_reservation(self):
        agent_log.CONFIG_PATH.write_text(json.dumps({"session": {"max_parallel_workers": 1}}))
        self.assertNotIn("deny", self.gate({"tool_use_id": "t1", "session_id": "s"}))
        self.run_hook(agent_log.cmd_hook_start, {"agent_id": "a1", "session_id": "s"})
        self.assertEqual(agent_log._load_reservations(), {})
        self.assertIn("deny", self.gate({"tool_use_id": "t2", "session_id": "s"}))  # a1 is running

    def test_expired_reservation_frees_slot(self):
        agent_log.CONFIG_PATH.write_text(json.dumps({"session": {"max_parallel_workers": 1}}))
        agent_log._save_reservations({"old": {"ts": 0, "session_id": "s"}})
        self.assertNotIn("deny", self.gate({"tool_use_id": "t1", "session_id": "s"}))

    def test_bad_config_denies_with_reason(self):
        agent_log.CONFIG_PATH.write_text("{not json")
        out = self.gate()
        self.assertIn("deny", out)
        self.assertIn("gate error", out)

    def test_expired_start_not_counted_and_reaped(self):
        agent_log.CONFIG_PATH.write_text(json.dumps({"session": {"max_parallel_workers": 1,
                                                                 "agent_ttl_minutes": 1}}))
        agent_log.LOG_PATH.write_text(json.dumps({"event": "start", "provider": "claude",
                                                  "agent_id": "ghost", "ts": "2020-01-01T00:00:00+00:00"}) + "\n")
        self.assertNotIn("deny", self.gate({"tool_use_id": "t1", "session_id": "s"}))
        with patch.object(sys, "stdout", io.StringIO()):
            agent_log.cmd_reap([])
        self.assertEqual(agent_log._agents()["ghost"]["status"], "reaped")


    def test_corrupt_reservations_deny_not_free_capacity(self):
        agent_log.CONFIG_PATH.write_text(json.dumps({"session": {"max_parallel_workers": 1}}))
        self.assertNotIn("deny", self.gate({"tool_use_id": "t1", "session_id": "s"}))
        agent_log.RESERVATIONS.write_text("{broken")
        out = self.gate({"tool_use_id": "t2", "session_id": "s"})
        self.assertIn("deny", out)
        self.assertIn("gate_reservations.json", out)

    def test_watcher_health_is_false_without_pidfile(self):
        with patch.object(agent_log, "BRIDGE_PID", self.tmp / "missing.pid"):
            self.assertFalse(agent_log.bridge_running())
            self.assertIn("not running", agent_log._bridge_status())


if __name__ == "__main__":
    unittest.main()
