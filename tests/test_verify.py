"""Offline acceptance checks. No account, external model or network required."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import verify as v

THREAD = "00000000-0000-0000-0000-000000000001"
START = {"type": "thread.started", "thread_id": THREAD}
END = {"type": "turn.completed"}


def command(code=0, status="completed", event="item.completed"):
    return {"type": event, "item": {"type": "command_execution", "exit_code": code, "status": status}}


def check(number=1, verdict="PASS", evidence="values.yaml:2"):
    return dict(id=number, verdict=verdict, evidence=evidence)


class TestEvents(unittest.TestCase):
    def test_completed_inspection(self):
        events = [START, command(None, "in_progress", "item.started"), command(), END]
        self.assertEqual(v.validate_events(events, THREAD), THREAD)

    def test_no_successful_inspection(self):
        for items in ([], [command(1)], [command(0, "failed")], [command(False)],
                      [command(0, "completed", "item.started")], [command(None)]):
            with self.subTest(items=items), self.assertRaisesRegex(ValueError, "inspection"):
                v.validate_events([START, *items, END], THREAD)

    def test_different_thread(self):
        with self.assertRaisesRegex(ValueError, "different"):
            v.validate_events([START, command(), END], THREAD[:-1] + "2")

    def test_invalid_stream(self):
        for events in ([], [START], [START, END, END], [START, START, END],
                       [START, {"type": "turn.failed"}, END], [START, END, command()]):
            with self.subTest(events=events), self.assertRaises(ValueError):
                v.validate_events(events, None)

    def test_unexpected_tools(self):
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            v.validate_events([START, command(), END], None)
        for kind in ("web_search", "mcp_tool_call", "file_change", "collab_tool_call"):
            item = {"type": "item.completed", "item": {"type": kind}}
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "Unexpected"):
                v.validate_events([START, command(), item, END], THREAD)


class TestRouting(unittest.TestCase):
    def test_routes(self):
        for verdict in v.ROUTES:
            self.assertEqual(v.route(["a"], [check(verdict=verdict)]), verdict)

    def test_mixed_result_precedence(self):
        checks = [check(1, "PLAN_DEFECT"), check(2, "RESEARCH_GAP"), check(3)]
        self.assertEqual(v.route(["a", "b", "c"], checks[::-1]), "RESEARCH_GAP")
        self.assertEqual(v.route(["a", "b"], [check(), check(2, "BLOCKED")]), "BLOCKED")

    def test_invalid_evidence(self):
        for rows in ([], [check(), check()], [check(True)], [check(2)], [check(0)],
                     [check(evidence=" ")], [check(verdict="OK")], [{}], None):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                v.route(["a"], rows)
        with self.assertRaises(ValueError):
            v.route(["a", "b"], [check(1), check(1)])
        with self.assertRaises(ValueError):
            v.route([], [])


class TestVerification(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.config = v.ROOT / "models.json"
        self.snap = dict(
            version="v1", repos=["/fixture"], final={"/fixture": {"work": "one"}},
            documents={"task.md": "Check rollout", "plan.md": "Private plan",
                       "context.md": "## Clarifications\nStaging\n## Other\nPrivate note"},
        )
        self.replies = [(THREAD, {"criteria": ["a"]}), (THREAD, {"checks": [check()]})]

    def run_checks(self, after=None):
        with patch("verify.snapshot", side_effect=[self.snap, after or self.snap]), \
                patch("verify.turn", side_effect=self.replies) as turn:
            result = v.verify(self.root, None, self.config)
            return result, turn.call_args_list

    def test_blind_then_inspect(self):
        result, calls = self.run_checks()
        self.assertEqual(result["verdict"], "PASS")
        self.assertEqual(len(result["result_sha256"]), 64)
        self.assertIn("Staging", calls[0].args[2])
        self.assertNotIn("Private", calls[0].args[2])
        self.assertNotIn("/fixture", calls[0].args[2])
        self.assertIn("Private plan", calls[1].args[2])
        self.assertEqual(calls[1].args[3], THREAD)

    def test_drift(self):
        with self.assertRaisesRegex(ValueError, "changed"):
            self.run_checks(dict(self.snap, final={"/fixture": {"work": "two"}}))

    def test_new_result_same_plan(self):
        first, _ = self.run_checks()
        self.snap["final"]["/fixture"]["work"] = "two"
        second, _ = self.run_checks()
        self.assertEqual(first["version"], second["version"])
        self.assertNotEqual(first["result_sha256"], second["result_sha256"])

    def test_missing_criteria(self):
        self.replies[0] = (THREAD, {"criteria": [" "]})
        with self.assertRaisesRegex(ValueError, "criteria"):
            self.run_checks()

    def test_niten_preconditions(self):
        for status, changes in (("final_review", []), ("complete", ["drift"]), ("complete", None)):
            data = json.dumps(dict(status=status, changed_sources=changes))
            with self.subTest(status=status, changes=changes), patch("verify.subprocess.run") as sub:
                sub.return_value.stdout = data
                with self.assertRaisesRegex(ValueError, "Niten incomplete"):
                    v.snapshot(self.root, "niten.py")

    def test_wrong_effort(self):
        config = self.root / "cfg.json"
        config.write_text(json.dumps({"solo": {"model": "test", "kagami": "high"}}))
        with patch("verify.subprocess.run") as sub, self.assertRaisesRegex(ValueError, "max"):
            v.verify(self.root, None, config)
        sub.assert_not_called()

    def test_cli_blocks_failed_inspection(self):
        def fake_exec(cmd, **kwargs):
            events = [START, END]
            result = {"criteria": ["a"]}
            if "resume" in cmd:
                events.insert(1, command(1, "failed"))
                result = {"checks": [check()]}
            Path(cmd[cmd.index("-o") + 1]).write_text(json.dumps(result))
            return subprocess.CompletedProcess(cmd, 0, stdout="\n".join(map(json.dumps, events)))

        out = io.StringIO()
        with patch("sys.argv", ["verify.py", str(self.root), "--niten", "niten.py"]), \
                patch("verify.snapshot", return_value=self.snap), \
                patch("verify.subprocess.run", side_effect=fake_exec), redirect_stdout(out):
            self.assertEqual(v.main(), 2)
        report = json.loads(out.getvalue())
        self.assertEqual(report["verdict"], "BLOCKED")
        self.assertIn("inspection", report["reason"])
