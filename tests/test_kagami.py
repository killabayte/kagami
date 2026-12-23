"""The checks that matter, offline with simulated Codex. No account, model or network required.

Set KAGAMI_TEST_SHOGUN and KAGAMI_TEST_NITEN to trusted shogun.py and niten.py to also run a check on a
real reviewed Shogun run and a completed Niten result (FamilyTest).
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/kagami/scripts"))
import kagami as k  # noqa: E402

THREAD = "00000000-0000-0000-0000-000000000001"
START = {"type": "thread.started", "thread_id": THREAD}
END = {"type": "turn.completed", "usage": {"input_tokens": 3, "output_tokens": 2}}


def command(code=0, status="completed"):
    return {"type": "item.completed", "item": {"type": "command_execution", "command": "cat values.yaml",
                                               "aggregated_output": "probe: on", "exit_code": code, "status": status}}


def check(number=1, verdict="PASS", lines=None):
    if lines is None:
        lines = [dict(repo=1, path="values.yaml", start=2, end=2, quote="probe: on")]
    return dict(id=number, verdict=verdict, evidence="values.yaml:2", lines=lines)


def shogun_run(base):
    run = base / ".shogun/plans/r1"
    run.mkdir(parents=True)
    (run / "state.json").write_text("{}")
    return run


def accepted_tree(repo):
    """A Git repository and the tree Niten would accept: everything but ignored files and the Shogun run."""
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / ".git/info/exclude").write_text(".shogun/\n.env\n")
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    return subprocess.run(["git", "-C", str(repo), "write-tree"], capture_output=True, text=True,
                          check=True).stdout.strip()


class TestEvents(unittest.TestCase):
    def test_turn_two_needs_a_successful_read_only_command(self):
        session, _, commands, _ = k.validate_events([START, command(), END], THREAD)
        self.assertEqual((session, len(commands)), (THREAD, 1))
        for items in ([], [command(1)], [command(0, "failed")]):
            with self.subTest(items=items), self.assertRaisesRegex(ValueError, "inspection"):
                k.validate_events([START, *items, END], THREAD)

    def test_turn_one_uses_no_tool(self):
        with self.assertRaisesRegex(ValueError, "command_execution item in turn 1"):
            k.validate_events([START, command(), END], None)
        with self.assertRaisesRegex(ValueError, "file_change item in turn 2"):
            k.validate_events([START, command(), {"type": "item.completed", "item": {"type": "file_change"}}, END],
                              THREAD)

    def test_code_mode_wraps_a_command_in_a_tool_call(self):
        def call(tool, kind="item.completed"):
            return {"type": kind, "item": {"type": "tool_call", "tool": tool}}
        quiet = [call("exec", "item.started"), command(), call("exec"), call("send_message_to_user_async"),
                 call("sleep"), call("view_image")]
        self.assertEqual(len(k.validate_events([START, *quiet, END], THREAD)[2]), 1)
        for tool, thread in (("image_generation", THREAD), ("view_image", None)):
            reason = rf"tool_call item \({tool}\) in turn {2 if thread else 1}"
            with self.subTest(tool=tool), self.assertRaisesRegex(ValueError, reason):
                k.validate_events([START, call(tool), END], thread)


class TestEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name).resolve() / "app"
        self.repo.mkdir()
        (self.repo / "values.yaml").write_text("kind: Deployment\nprobe: on\n")
        self.run = shogun_run(self.repo)
        (self.repo / ".env").write_text("TOKEN=MARKER\n")
        self.result = dict(version="v1", repos=[str(self.repo)],
                           final={str(self.repo): {"work": accepted_tree(self.repo)}})
        (self.repo / "late.yaml").write_text("probe: on\n")  # Not part of the accepted tree.

    def grounded(self, row):
        k.ground(self.run, self.result, [row])
        return row

    def test_confirmed_line_citation(self):
        row = self.grounded(check())
        self.assertEqual((row["verdict"], row["lines"][0]["excerpt"]), ("PASS", "probe: on"))

    def test_unconfirmed_pass_is_blocked(self):
        for lines in ([], [dict(repo=1, path="late.yaml", start=1, end=1, quote="probe: on")],
                      [dict(repo=1, path=".env", start=1, end=1, quote="TOKEN=MARKER")],
                      [dict(repo=1, path="values.yaml", start=1, end=1, quote="probe: on")],
                      [dict(repo=1, path="values.yaml", start=2, end=2, quote="probe:  on")],
                      [dict(repo=1, path="../app/values.yaml", start=2, end=2, quote="probe: on")]):
            with self.subTest(lines=lines):
                row = self.grounded(check(lines=lines))
                self.assertEqual((row["verdict"], row["reviewer_verdict"]), ("BLOCKED", "PASS"))
                self.assertNotIn("MARKER", json.dumps(row))

    def test_commands_are_not_evidence(self):
        row = self.grounded(dict(check(lines=[]), commands=[dict(command="cat .env", quote="MARKER")]))
        self.assertEqual(row["verdict"], "BLOCKED")
        self.assertNotIn("MARKER", json.dumps(row))


class TestRouting(unittest.TestCase):
    def test_precedence(self):
        self.assertEqual(k.route(["a", "b"], [check(1, "PLAN_DEFECT"), check(2, "RESEARCH_GAP")]), "RESEARCH_GAP")
        lowered = dict(check(), verdict="BLOCKED", reviewer_verdict="PASS")
        self.assertEqual(k.route(["a", "b"], [lowered, check(2, "IMPLEMENTATION_DEFECT")]), "IMPLEMENTATION_DEFECT")
        self.assertEqual(k.route(["a", "b"], [lowered, check(2)]), "BLOCKED")
        other = [dict(verdict="IMPLEMENTATION_DEFECT", evidence="charts/prod.yaml:3 changed")]
        self.assertEqual(k.route(["a"], [check()], other), "IMPLEMENTATION_DEFECT")
        with self.assertRaises(ValueError):
            k.route(["a", "b"], [check()])


class TestFinalReview(unittest.TestCase):
    """Only the notes of the final review that produced Niten's accepted result reach turn 2."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.run = Path(tmp.name).resolve() / ".shogun/plans/r1"
        reviews = self.run / "niten/v1/reviews"
        self.notes = "Keyboard test at 360x740 on the working tree: passed."
        for name in ("1-a", "final-b"):
            (reviews / name).mkdir(parents=True)
        self.request = {"shogun": str(self.run), "repositories": ["/app"], "reviewing": "final",
                        "checks_and_observations": self.notes, "previous_reviews": [str(reviews / "1-a/response.json")]}
        (reviews / "final-b/request.json").write_text(json.dumps(self.request))
        snap = {"/app": {"head": "c1", "index": "t1", "work": "t2"}}
        self.session = {"repos": ["/app"], "final": snap, "history": [str(reviews / "1-a/response.json"),
                                                                     str(reviews / "final-b/response.json")],
                        "last": {"scope": "final", "decision": "approve", "snapshot": snap,
                                 "evidence": k.sha(self.notes)}}

    def bound(self, session=None, request=None):
        if request is not None:
            (self.run / "niten/v1/reviews/final-b/request.json").write_text(json.dumps(request))
        return k.final_review(self.run, "v1", session or self.session)

    def test_the_accepted_final_review(self):
        self.assertEqual(self.bound(), {"attempt": "final-b", "notes": self.notes})
        accepted = dict(self.session, last=dict(self.session["last"], decision="accepted"))  # the user accepted
        self.assertEqual(self.bound(accepted)["notes"], self.notes)

    def test_notes_that_cannot_be_tied_to_the_result(self):
        last, history = self.session["last"], self.session["history"]
        other = str(self.run / "niten/v0/reviews/final-b/response.json")
        for name, session in (("stage review", dict(self.session, last=dict(last, scope="1"))),
                              ("asked the user", dict(self.session, last=dict(last, decision="ask_user"))),
                              ("another snapshot", dict(self.session, last=dict(last, snapshot={}))),
                              ("older Niten", dict(self.session, last={k: v for k, v in last.items()
                                                                       if k != "evidence"})),
                              ("other notes", dict(self.session, last=dict(last, evidence=k.sha("other")))),
                              ("no history", dict(self.session, history=[])),
                              ("stage folder", dict(self.session, history=[history[1], history[0]])),
                              ("other version", dict(self.session, history=[history[0], other]))):
            with self.subTest(name):
                self.assertIsNone(self.bound(session))
        for field, value in (("reviewing", "1"), ("repositories", ["/other"]), ("previous_reviews", []),
                             ("shogun", "/elsewhere"), ("checks_and_observations", " ")):
            with self.subTest(field):
                self.assertIsNone(self.bound(request=dict(self.request, **{field: value})))
        (self.run / "niten/v1/reviews/final-b/request.json").unlink()
        self.assertIsNone(self.bound())


class TestInputs(unittest.TestCase):
    def test_turn_one_sees_only_clarifications(self):
        context = "## Background\nsecret\n## Clarifications (exact, in English)\n> Staging only\n## Open questions\n"
        self.assertEqual(list(k.clarifications(context)), ["## Clarifications (exact, in English)", "> Staging only"])

    def test_accepted_findings_come_with_their_text(self):
        digest = lambda *records: k.sha(json.dumps([k.decision(r) for r in records], sort_keys=True))[:16]
        old = dict(scope="1", note="Accept as is", feedback="F2", findings=["M1"])
        entry = dict(id="M1", severity="major", detail="Quoted fields are split.", review="/run/reviews/1-1/response.json")
        new = dict(old, details=[entry])
        self.assertEqual(k.decision(new), dict(scope="1", note="Accept as is", feedback="F2", findings=[
            dict(id="M1", severity="major", detail="Quoted fields are split.")]))
        # A record of an earlier Niten gives the three keys as before, and the digest that an earlier Kagami stored.
        self.assertEqual(k.decision(old), dict(scope="1", note="Accept as is", feedback="F2"))
        self.assertEqual(digest(old), "d5f0b6be134fbfa8")
        # So does a record with no usable entry. One usable entry among others is kept.
        for details in (None, [], "M1", [None, "M1", {}, dict(entry, id=""), dict(entry, id=7), dict(entry, detail=None)]):
            self.assertEqual(k.decision(dict(old, details=details)), k.decision(old), details)
        self.assertEqual(k.decision(dict(old, details=[{}, entry])), k.decision(new))
        # Other text under the same ID is another decision. Another place of the same run is not.
        self.assertNotEqual(digest(new), digest(old))
        self.assertNotEqual(digest(new), digest(dict(old, details=[dict(entry, detail="Empty fields are dropped.")])))
        self.assertEqual(digest(new), digest(dict(old, details=[dict(entry, review="/moved/response.json")])))

    def test_settings(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(k.settings(), ("gpt-6.3-astra", "max"))
            os.environ.update(KAGAMI_MODEL="gpt-pinned", KAGAMI_EFFORT="high")
            self.assertEqual(k.settings(), ("gpt-pinned", "high"))


class TestCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name).resolve() / "app"
        self.repo.mkdir()
        (self.repo / "values.yaml").write_text("kind: Deployment\nprobe: on\n")
        self.run = shogun_run(self.repo)
        self.tree = accepted_tree(self.repo)
        self.snap = dict(
            version="v1", repos=[str(self.repo)], final={str(self.repo): {"work": self.tree}},
            decisions=[dict(scope="final", note="Keep the old alert name.", feedback="Rename the alert", findings=[
                dict(id="M1", severity="major", detail="The alert name differs from the dashboard.")])],
            review=dict(attempt="final-x", notes="Probe check on the working tree: ready in 4 s."),
            documents={"task.md": "Check rollout", "plan.md": "Private plan",
                       "context.md": "## Clarifications\nStaging\n## Other\nPrivate note"})
        self.replies = [(THREAD, {"criteria": ["a"]}, [], [], {}),
                        (THREAD, {"checks": [check()], "other": []}, [], [{"command": "cat"}], {})]
        env = patch.dict(os.environ, {}, clear=False)
        env.start()
        self.addCleanup(env.stop)
        for name in ("KAGAMI_MODEL", "KAGAMI_EFFORT"):
            os.environ.pop(name, None)

    def run_check(self, after=None):
        with patch("kagami.snapshot", side_effect=[self.snap, after or self.snap]), \
                patch("kagami.turn", side_effect=self.replies) as turn:
            return k.verify(self.run, None), turn.call_args_list

    def test_blind_then_inspect(self):
        result, calls = self.run_check()
        self.assertEqual((result["verdict"], result["model"], result["effort"]), ("PASS", "gpt-6.3-astra", "max"))
        first, second = calls[0].args[3], calls[1].args[3]
        self.assertIn("Staging", first)
        for hidden in ("Private", str(self.repo), "old alert", "dashboard"):
            self.assertNotIn(hidden, first)
        self.assertIn("Private plan", second)
        self.assertIn("Keep the old alert name.", second)
        self.assertNotIn("ready in 4 s", first)
        info = json.loads(second.split("\n", 1)[1])
        self.assertEqual(info["final_review"], {"executor_notes": "Probe check on the working tree: ready in 4 s.",
                                                "accepted": {"1": {"head": None, "work_tree": self.tree}}})
        self.assertEqual(info["repos"], {"1": str(self.repo)})  # Shinobi's simulated reviewer reads this
        # The judge reads which finding the user accepted, and the digest of the report covers that text.
        self.assertEqual(info["user_decisions"], self.snap["decisions"])
        self.assertEqual(result["decisions"], k.sha(json.dumps(self.snap["decisions"], sort_keys=True))[:16])
        self.assertEqual(result["final_review"], {"attempt": "final-x", "notes": k.sha(self.snap["review"]["notes"])[:16]})
        self.assertNotIn("ready in 4 s", (self.run / "kagami/001/report.json").read_text())

    def test_report_stays_out_of_git(self):
        self.run_check()
        folder = self.run / "kagami"
        self.assertEqual((folder / ".gitignore").read_text(), "*\n")
        self.assertIn("Accepted: every criterion passed.", (folder / "001/report.md").read_text())
        listed = subprocess.run(["git", "-C", str(self.repo), "status", "--porcelain", "--untracked-files=all"],
                                capture_output=True, text=True, check=True).stdout
        self.assertNotIn("kagami", listed)

    def test_change_during_the_check_blocks(self):
        for after in (dict(self.snap, final={str(self.repo): {"work": "two"}}),
                      dict(self.snap, review=dict(self.snap["review"], attempt="final-y"))):  # Niten reviewed again
            with self.subTest(after=after), self.assertRaisesRegex(ValueError, "changed during the check"):
                self.run_check(after)

    def test_reason_names_the_decisive_finding(self):
        conflict = dict(verdict="REQUIREMENT_CONFLICT", evidence="Staging and production ask for opposite probes.")
        self.replies[1] = (THREAD, {"checks": [check()], "other": [conflict]}, [], [{"command": "cat"}], {})
        result, _ = self.run_check()
        self.assertEqual(result["route"], "user")
        self.assertIn("opposite probes", result["reason"])

    def test_status(self):
        self.run_check()
        done, reopened = {"status": "complete", "changed_sources": []}, {"status": "final_review", "changed_sources": []}
        moved = dict(self.snap, final={str(self.repo): {"work": "two"}})
        other = [dict(self.snap["decisions"][0], findings=[dict(id="M1", severity="major", detail="Another text.")])]
        for state, current, tree, holds in ((reopened, self.snap, self.tree, True),  # committed
                                            (done, self.snap, "other", True),  # not committed yet
                                            (done, moved, "other", False),  # Niten approved another result
                                            (done, dict(self.snap, decisions=other), self.tree, False),  # other text
                                            (done, dict(self.snap, version="v2"), self.tree, False)):  # new request
            with self.subTest(state=state, tree=tree), patch("kagami.niten_status", return_value=state), \
                    patch("kagami.bound", return_value=current), patch("kagami.git_tree", return_value=tree):
                self.assertEqual(k.status(self.run, None)["holds"], holds)


class TestCodexProcess(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.tool = self.base / "codex"
        env = patch.dict(os.environ, {"KAGAMI_CODEX": str(self.tool)})
        env.start()
        self.addCleanup(env.stop)

    def call(self, budget=600):
        return k.turn(self.base, "gpt-test", "max", "prompt", k.time.monotonic() + budget, lambda n, e: None)

    def test_failure_reason(self):
        self.tool.write_text("#!/usr/bin/env python3\nimport json, sys\nsys.stdin.read()\n"
                             "print(json.dumps({'type': 'error', 'message': 'model not available'}))\nsys.exit(1)\n")
        self.tool.chmod(0o700)
        with self.assertRaisesRegex(ValueError, "turn 1 failed: model not available"):
            self.call()

    def test_deadline_stops_what_a_launcher_started(self):
        self.tool.write_text(f"#!/bin/sh\n{sys.executable} -c 'import time; time.sleep(30)'\n")
        self.tool.chmod(0o700)
        started = k.time.monotonic()
        with patch("kagami.MIN_TURN", 0.1), self.assertRaisesRegex(ValueError, "ran out of time"):
            self.call(budget=1)
        self.assertLess(k.time.monotonic() - started, 10)


SHOGUN, NITEN = os.getenv("KAGAMI_TEST_SHOGUN"), os.getenv("KAGAMI_TEST_NITEN")
REVIEW = '''#!/usr/bin/env python3
import json, sys
from pathlib import Path
args = sys.argv
sys.stdin.read()
schema = json.loads(Path(args[args.index("--output-schema")+1]).read_text())
result = {"feedback": "Checked fixture", "findings": [], "resolved": []}
if "decision" in schema["properties"]:
    result["decision"] = "approve"
    chosen = Path(__file__).with_name("niten-reply.json")  # a test can choose what Niten's reviewer says
    result.update(json.loads(chosen.read_text()) if chosen.exists() else {})
Path(args[args.index("-o")+1]).write_text(json.dumps(result))
print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 15, "output_tokens": 8}}))
'''
# A Kagami reviewer whose answer the test chooses through files next to it.
REVIEWER = '''#!/usr/bin/env python3
import json, sys
from pathlib import Path
here = Path(__file__).parent
args = sys.argv
assert "apps" in args[:args.index("exec")] and "agents.enabled=false" in args  # no account app, no agent tool
prompt = sys.stdin.read()
turn = 2 if "resume" in args else 1
(here / f"prompt-{turn}.txt").write_text(prompt)
print(json.dumps({"type": "thread.started", "thread_id": "00000000-0000-0000-0000-000000000001"}))
if turn == 2:
    for kind in ("item.started", "item.completed"):  # Codex reports a wait like this, also in a resumed thread.
        print(json.dumps({"type": kind, "item": {"type": "tool_call", "tool": "sleep"}}))
    print(json.dumps({"type": "item.completed", "item": {"type": "command_execution", "command": "cat values.yaml",
                      "aggregated_output": "readinessProbe: true", "exit_code": 0, "status": "completed"}}))
    result = json.loads((here / "answer.json").read_text())
else:
    result = {"criteria": ["Staging has a readiness probe", "Production stays unchanged"]}
Path(args[args.index("-o")+1]).write_text(json.dumps(result))
print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 9, "output_tokens": 4}}))
'''


@unittest.skipUnless(SHOGUN and NITEN, "Set KAGAMI_TEST_SHOGUN and KAGAMI_TEST_NITEN to trusted sibling helpers")
class FamilyTest(unittest.TestCase):
    """A real reviewed Shogun run and a completed Niten result, with simulated reviewers."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("SHOGUN_", "NITEN_", "KAGAMI_"))}
        for name, body in (("codex", REVIEW), ("kagami-codex", REVIEWER)):
            (self.base / name).write_text(body)
            (self.base / name).chmod(0o700)
        self.env.update(CLAUDE_CONFIG_DIR=str(self.base / "config"), GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_CONFIG_NOSYSTEM="1", PATH=str(self.base) + os.pathsep + os.environ["PATH"],
                        NITEN_SHOGUN=SHOGUN, NITEN_CODEX=str(self.base / "codex"),
                        KAGAMI_CODEX=str(self.base / "kagami-codex"), KAGAMI_NITEN=NITEN,
                        SHOGUN_REVIEWER="gpt-6.3-astra", SHOGUN_REVIEWER_EFFORT="xhigh",
                        NITEN_REVIEW_MODEL="gpt-6.3-astra", NITEN_REVIEW_EFFORT="xhigh")
        self.app = self.base / "app"
        git = ("git", "-C", self.app, "-c", "user.name=t", "-c", "user.email=t@example.invalid")
        self.cmd("git", "init", "-q", self.app)
        (self.app / "values-staging.yaml").write_text("environment: staging\nreadinessProbe: false\n")
        (self.app / "values-production.yaml").write_text("environment: production\nreadinessProbe: false\n")
        self.cmd(*git, "add", "-A")
        self.cmd(*git, "commit", "-qm", "init")
        (self.app / ".git/info/exclude").write_text(".shogun/\n")
        out = self.cmd(sys.executable, SHOGUN, "init", "--source", self.app / "values-staging.yaml",
                       data="Add a readiness probe to staging. Keep production unchanged.")
        self.run_dir = Path(json.loads(out)["run"])
        context = self.run_dir / "context.md"
        context.write_text(context.read_text().replace(
            "## Clarifications (exact, in English)\n",
            "## Clarifications (exact, in English)\n> Keep staging in scope.\n", 1))
        (self.run_dir / "plan.md").write_text("## Stage 1: Enable the staging probe\n"
                                              "Set readinessProbe: true in values-staging.yaml only.\n")
        self.assertEqual(json.loads(self.cmd(sys.executable, SHOGUN, "review", self.run_dir))["status"], "reviewed")
        self.niten("start", "--repo", self.app, "--stage", "Enable the staging probe")
        (self.app / "values-staging.yaml").write_text("environment: staging\nreadinessProbe: true\n")
        self.niten("review", "--stage", "1")
        self.assertEqual(self.niten("review", "--stage", "final")["status"], "complete")
        self.commit = lambda: self.cmd(*git, "commit", "-qam", "Enable the staging probe")

    def cmd(self, *args, data="", ok=(0,)):
        proc = subprocess.run([str(a) for a in args], input=data, capture_output=True, text=True,
                              env=self.env, cwd=self.app if self.app.exists() else self.base)
        self.assertIn(proc.returncode, ok, proc.stderr + proc.stdout)
        return proc.stdout

    def niten(self, command, *args):
        return json.loads(self.cmd(sys.executable, NITEN, command, self.run_dir, *args, data="Fixture passed"))

    def kagami(self, *args, ok=(0, 1, 2)):
        return json.loads(self.cmd(sys.executable, ROOT / "verify.py", self.run_dir, *args, ok=ok))

    def answer(self, second_line="readinessProbe: false"):
        (self.base / "answer.json").write_text(json.dumps({"other": [], "checks": [
            dict(id=1, verdict="PASS", evidence="Staging enables the probe.",
                 lines=[dict(repo=1, path="values-staging.yaml", start=2, end=2, quote="readinessProbe: true")]),
            dict(id=2, verdict="PASS", evidence="Production keeps its value.",
                 lines=[dict(repo=1, path="values-production.yaml", start=2, end=2, quote=second_line)])]}))

    def test_accepted_result_and_commit(self):
        self.answer()
        result = self.kagami(ok=(0,))
        self.assertEqual((result["verdict"], result["route"]), ("PASS", "done"))
        first = (self.base / "prompt-1.txt").read_text()
        self.assertIn("Keep staging in scope.", first)
        self.assertNotIn("Stage 1", first)
        status = [sys.executable, ROOT / "skills/kagami/scripts/kagami.py", "status", self.run_dir]
        self.assertTrue(json.loads(self.cmd(*status))["holds"])
        self.commit()
        self.assertTrue(json.loads(self.cmd(*status))["holds"])

    def test_only_the_accepted_final_notes_reach_turn_two(self):
        self.answer()
        self.kagami(ok=(0,))
        self.assertNotIn("Fixture passed", (self.base / "prompt-1.txt").read_text())
        review = json.loads((self.base / "prompt-2.txt").read_text().split("\n", 1)[1])["final_review"]
        self.assertEqual(review["executor_notes"], "Fixture passed")
        # The change is not committed: the accepted working tree is not the last commit's tree.
        head = self.cmd("git", "-C", self.app, "rev-parse", "HEAD").strip()
        self.assertEqual(review["accepted"]["1"]["head"], head)
        self.assertNotEqual(review["accepted"]["1"]["work_tree"],
                            self.cmd("git", "-C", self.app, "rev-parse", "HEAD^{tree}").strip())
        # New notes for the same files: Niten reviews again, and only the new notes count.
        again = json.loads(self.cmd(sys.executable, NITEN, "review", self.run_dir, "--stage", "final",
                                    data="Probe observed on the working tree"))
        self.assertEqual(again["status"], "complete")
        self.kagami(ok=(0,))
        review = json.loads((self.base / "prompt-2.txt").read_text().split("\n", 1)[1])["final_review"]
        self.assertEqual(review["executor_notes"], "Probe observed on the working tree")

    def test_accepted_findings_reach_the_judge(self):
        """The handoff of an acceptance: what a real Niten records is what the judge reads and the digest covers."""
        finding = dict(id="M1", severity="major", scope="in_plan", detail="The probe has no timeout.")
        def review(notes, **reply):
            (self.base / "niten-reply.json").write_text(json.dumps(dict(decision="revise", **reply)))
            return json.loads(self.cmd(sys.executable, NITEN, "review", self.run_dir, "--stage", "final",
                                       data=notes))["status"]
        self.assertEqual(review("Probe observed once", findings=[finding]), "revise")
        self.assertEqual(review("Probe observed twice", feedback="Still no timeout."), "ask_user")
        self.assertEqual(self.niten("accept", "--stage", "final", "--note", "Ship without a timeout.")["status"],
                         "complete")
        self.answer()
        self.assertEqual(self.kagami(ok=(0,))["verdict"], "PASS")
        self.assertNotIn("timeout", (self.base / "prompt-1.txt").read_text())
        decisions = json.loads((self.base / "prompt-2.txt").read_text().split("\n", 1)[1])["user_decisions"]
        self.assertEqual(decisions, [dict(scope="final", note="Ship without a timeout.", feedback="Still no timeout.",
                                          findings=[dict(id="M1", severity="major", detail="The probe has no timeout.")])])
        status = [sys.executable, ROOT / "skills/kagami/scripts/kagami.py", "status", self.run_dir]
        self.assertTrue(json.loads(self.cmd(*status))["holds"])
        # Other accepted text under the same ID is another decision: the PASS no longer holds.
        session = next((self.run_dir / "niten").glob("*/session.json"))
        record = json.loads(session.read_text())
        record["accepted"][0]["details"][0]["detail"] = "The probe has no retries."
        session.write_text(json.dumps(record))
        self.assertFalse(json.loads(self.cmd(*status))["holds"])

    def test_invented_citation_is_not_a_pass(self):
        self.answer(second_line="readinessProbe: unchanged")
        result = self.kagami(ok=(1,))
        self.assertEqual((result["verdict"], result["checks"][1]["reviewer_verdict"]), ("BLOCKED", "PASS"))

    def test_unreviewed_source_blocks_before_any_model_call(self):
        (self.run_dir / "sources/late.md").write_text("The feature must stay off.\n")
        self.assertIn("sources/late.md", self.kagami(ok=(2,))["reason"])
        self.assertFalse((self.base / "prompt-1.txt").exists())


class TestPackaging(unittest.TestCase):
    def test_skill_profile(self):
        text = (ROOT / "skills/kagami/SKILL.md").read_text()
        self.assertIn("name: kagami", text.split("---")[1])
        self.assertIn("${CLAUDE_SKILL_DIR}/scripts/kagami.py", text)


if __name__ == "__main__":
    unittest.main()
