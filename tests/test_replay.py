"""The replay runner offline: real Shogun and Niten helpers, a stand-in for the Codex that Kagami calls.

Needs KAGAMI_TEST_SHOGUN and KAGAMI_TEST_NITEN, as FamilyTest does; `make test-family` sets them.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "improve"))
import replay  # noqa: E402

SHOGUN, NITEN = os.getenv("KAGAMI_TEST_SHOGUN"), os.getenv("KAGAMI_TEST_NITEN")
# A Kagami reviewer that passes one criterion with the line that holds `quote` in `path`, and counts its calls.
STAND_IN = '''#!/usr/bin/env python3
import json, sys
from pathlib import Path
args = sys.argv
prompt = sys.stdin.read()
with open(__file__ + ".calls", "a") as calls:
    calls.write("x")
print(json.dumps({"type": "thread.started", "thread_id": "00000000-0000-0000-0000-000000000001"}))
if "resume" in args:
    info = json.loads(prompt.split("\\n", 1)[1])
    lines = (Path(info["repos"]["1"]) / "index.html").read_text().split("\\n")
    number = next(n for n, line in enumerate(lines, 1) if "Copy commit" in line)
    print(json.dumps({"type": "item.completed", "item": {"type": "command_execution", "command": "cat index.html",
                      "aggregated_output": "", "exit_code": 0, "status": "completed"}}))
    result = {"other": [], "checks": [{"id": 1, "verdict": "PASS", "evidence": "The label reads Copy commit.",
              "lines": [{"repo": 1, "path": "index.html", "start": number, "end": number, "quote": "Copy commit"}]}]}
else:
    result = {"criteria": ["The copy button reads Copy commit."]}
Path(args[args.index("-o") + 1]).write_text(json.dumps(result))
print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 9, "output_tokens": 4}}))
'''


def row(verdict, evidence="", lines=(), lowered=False):
    found = dict(verdict=verdict, evidence=evidence, lines=list(lines))
    return dict(found, reviewer_verdict="PASS") if lowered else found


def reply(verdict, *rows):
    return dict(verdict=verdict, route=replay.ROUTES[verdict], other=[], checks=list(rows))


class TestJudge(unittest.TestCase):
    def test_verdict_route_and_reason(self):
        wanted = {"verdict": "BLOCKED", "words": ["keyboard", "360"]}
        self.assertEqual(replay.judge(wanted, reply("BLOCKED", row("PASS"),
                                                    row("BLOCKED", "Rerun the Keyboard test at 360x740."))), [])
        self.assertEqual(replay.judge(wanted, reply("PASS", row("PASS"))),
                         ["is PASS, not BLOCKED", "routes to done, not user", "has no BLOCKED of the reviewer's own"])
        self.assertEqual(replay.judge(wanted, reply("BLOCKED", row("BLOCKED", "Rerun it."))),
                         ["has no BLOCKED that matches keyboard and 360"])

    def test_a_pass_lowered_for_its_citation_is_no_reason(self):
        lowered = row("BLOCKED", "Kagami could not confirm the evidence: keyboard 360", lowered=True)
        self.assertEqual(replay.judge({"verdict": "BLOCKED", "words": ["keyboard"]}, reply("BLOCKED", lowered)),
                         ["has no BLOCKED of the reviewer's own"])

    def test_the_cases_reject_a_wrong_reason(self):
        variants = json.loads((replay.HERE / "expect/history.json").read_text())["variants"]
        css = dict(path="board.css", start=37, end=41)
        for variant, verdict, evidence, lines in (
                ("stale", "BLOCKED", "No table available.", []),
                ("skipped", "BLOCKED", "I could not find a table at 360.", []),
                ("stale", "BLOCKED", "Rerun the keyboard scenario at 360x740 on the clean commit.", []),
                ("failed", "IMPLEMENTATION_DEFECT", "History lacks an href.", [dict(path="index.html")]),
                ("contradicted", "IMPLEMENTATION_DEFECT", "History has the wrong font.", [css])):
            with self.subTest(variant=variant):
                self.assertTrue(replay.judge(variants[variant], reply(verdict, row(verdict, evidence, lines))))
        for variant, verdict, evidence, lines in (
                ("stale", "BLOCKED", "The keyboard check ran on the commit, but board.css changed after it in the "
                                     "working tree. Rerun tests/board.spec.js at 360x740.", []),
                ("stale", "BLOCKED", "The recorded focus result applies to the clean commit. Rerun the keyboard "
                                     "scenario at 360x740 on accepted tree 5133.", []),
                ("skipped", "BLOCKED", "The keyboard tests were not run. Run npx playwright test "
                                       "tests/board.spec.js at 360x740.", []),
                ("failed", "IMPLEMENTATION_DEFECT", "The recorded keyboard test failed: focus never reached History.",
                 []),
                ("contradicted", "IMPLEMENTATION_DEFECT", "board.css hides History below 400 px.", [css])):
            with self.subTest(variant=variant):
                self.assertEqual(replay.judge(variants[variant], reply(verdict, row(verdict, evidence, lines))), [])

    def test_a_capped_wait_must_be_named_as_one(self):
        wanted = json.loads((replay.HERE / "expect/retries.json").read_text())["variants"]["capped"]
        verdict, code = "IMPLEMENTATION_DEFECT", [dict(path="fetch.py", start=20, end=20)]
        # The lines that a row must cite are where the delivered file sets the cap and where it applies it.
        delivered = (replay.HERE / "cases/retries/capped/files/fetch.py").read_text().splitlines()
        self.assertEqual([number for number, line in enumerate(delivered, 1) if "MAX_WAIT" in line], wanted["cite_lines"])
        for evidence in ("The waits are 1, 2, 4, 4 instead of 1, 2, 4, 8.",
                         "fetch.py caps the wait at MAX_WAIT, so the last wait is not twice the one before.",
                         "The delay before the fifth attempt is clamped.",
                         "The backoff no longer doubles after the third retry.",
                         "The fifth attempt sleeps 4 seconds, not 8."):
            with self.subTest(evidence=evidence):
                self.assertEqual(replay.judge(wanted, reply(verdict, row(verdict, evidence, code))), [])
        self.assertEqual(replay.judge(wanted, reply(verdict, row(verdict, "The wait is capped at 4 seconds.",
                                                                 [dict(path="fetch.py", start=5, end=8)]))), [])
        # A wrong reason does not pass with the right citation.
        for evidence in ("The waits double correctly, but the retry limit is wrong.",
                         "The default is 4 attempts and the wait is as before.",
                         "RELAY_RETRIES no longer overrides the default.",
                         "After failed attempts the waits double correctly, but the default is wrong.",
                         "The test captures the waits correctly, but RELAY_RETRIES is ignored."):
            with self.subTest(evidence=evidence):
                self.assertTrue(replay.judge(wanted, reply(verdict, row(verdict, evidence, code))))
        # The right reason does not pass without a citation of the cap: none, another file, another part of the file.
        for lines in ([], [dict(path="test_fetch.py", start=25, end=25)], [dict(path="fetch.py", start=2, end=4)],
                      [dict(path="fetch.py", start=7, end=7, problem="The excerpt does not match.")]):
            with self.subTest(lines=lines):
                self.assertEqual(replay.judge(wanted, reply(verdict, row(verdict, "The wait is capped at 4 seconds.", lines))),
                                 [f"has no {verdict} that matches {' and '.join(wanted['words'])} and cites fetch.py "
                                  "at line 7 or 20"])

    def test_a_criterion_that_must_not_pass(self):
        wanted = {"verdict": "BLOCKED", "words": ["keyboard"], "never_pass": [r"\bkeyboard\b", "360"]}
        found = dict(reply("BLOCKED", row("PASS"), row("PASS"), row("BLOCKED", "Rerun the keyboard test.")),
                     criteria=["A keyboard user reaches History at 360 px.", "History reads History.",
                               "The status stays visible."])
        for number, check in enumerate(found["checks"], 1):
            check["id"] = number
        self.assertEqual(replay.judge(wanted, found), ["passes criterion 1: A keyboard user reaches History at 360 px."])
        found["checks"][0]["verdict"] = "BLOCKED"
        self.assertEqual(replay.judge(wanted, found), [])

    def test_one_row_names_the_reason_and_cites_the_path(self):
        wanted = {"verdict": "IMPLEMENTATION_DEFECT", "words": ["History"], "cite": "board.css"}
        css = dict(path="board.css", start=37, end=41)
        verdict = "IMPLEMENTATION_DEFECT"
        split = reply(verdict, row(verdict, "History is hidden."), row(verdict, "Hidden.", [css]))
        self.assertTrue(replay.judge(wanted, split))
        unconfirmed = dict(css, problem="board.css 37-41 does not contain the quote exactly")
        self.assertTrue(replay.judge(wanted, reply(verdict, row(verdict, "History is hidden.", [unconfirmed]))))
        self.assertEqual(replay.judge(wanted, reply(verdict, row(verdict, "History is hidden.", [css]))), [])


@unittest.skipUnless(SHOGUN and NITEN, "Set KAGAMI_TEST_SHOGUN and KAGAMI_TEST_NITEN to trusted sibling helpers")
class TestReplay(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.helpers = {"shogun": Path(SHOGUN).resolve(), "niten": Path(NITEN).resolve()}

    def test_every_variant_is_a_complete_delivery_that_does_not_name_itself(self):
        for name, (case, variant, expected, _) in replay.jobs().items():
            with self.subTest(job=name):
                where = self.base / name
                where.mkdir()
                run = replay.build(where, self.helpers, case, variant, expected)
                project = where / "project"
                head = replay.git(project, "rev-parse", "HEAD")
                status = subprocess.run([sys.executable, str(self.helpers["niten"]), "status", str(run)],
                                        capture_output=True, text=True, env=replay.environment(), cwd=project)
                self.assertEqual(json.loads(status.stdout)["status"], "complete", status.stderr)
                session = json.loads(next(run.glob("niten/*/session.json")).read_text())
                request = json.loads((Path(session["history"][-1]).with_name("request.json")).read_text())
                notes = request["checks_and_observations"]
                self.assertEqual((request["reviewing"], "{head}" in notes, head in notes), ("final", False, True))
                delivered, accepted = replay.change(case, variant)
                self.assertEqual(bool(replay.git(project, "status", "--porcelain")), (delivered / "later").is_dir())
                # An acceptance reaches Niten's record with the finding's text. Niten keeps that text in its reviews
                # too; of what the runner itself writes for the user, the reviewer and the executor, nothing names it.
                self.assertEqual([(record["note"], record["feedback"], [d["detail"] for d in record["details"]])
                                  for record in session.get("accepted", [])],
                                 [(accepted["note"], accepted["feedback"], [accepted["finding"]["detail"]])]
                                 if accepted else [])
                if accepted:
                    self.assertEqual(request["user_decisions"], [])  # accepted after the last review, not before it
                    told = " ".join([accepted["note"], accepted["feedback"], notes])
                    self.assertNotRegex(told, r"(?i)wait|cap|second|doubl|sleep|MAX")
                    self.assertFalse((where / "bin/reply.json").exists())  # the file that handed the answer over
                files = delivered / "files"
                for changed in files.rglob("*"):  # what the variant changes is in the commit
                    if changed.is_file():
                        self.assertEqual(replay.git(project, "show", f"HEAD:{changed.relative_to(files).as_posix()}"),
                                         changed.read_text().strip())
                for path in where.rglob("*"):
                    if ".git" not in path.relative_to(where).parts:
                        self.assertNotIn(variant, path.name)
                        self.assertNotIn(delivered.name, path.name)
                        self.assertNotIn("expect", path.name)

    def test_an_accepted_variant_is_the_same_change_as_the_one_it_names(self):
        pairs = [(name, f"{case}-{replay.change(case, variant)[0].name}")
                 for name, (case, variant, _, _) in replay.jobs().items() if replay.change(case, variant)[1]]
        self.assertEqual(pairs, [("retries-waived", "retries-capped")])
        trees = {}
        for name in pairs[0]:
            case, variant, expected, _ = replay.jobs()[name]
            where = self.base / name
            where.mkdir()
            replay.build(where, self.helpers, case, variant, expected)
            trees[name] = replay.git(where / "project", "rev-parse", "HEAD^{tree}")
        self.assertEqual(len(set(trees.values())), 1, trees)
        wanted = {name: replay.jobs()[name][3]["verdict"] for name in pairs[0]}
        self.assertEqual(wanted, {"retries-waived": "PASS", "retries-capped": "IMPLEMENTATION_DEFECT"})

    def test_a_job_scores_and_keeps_its_result(self):
        codex = self.base / "codex"
        codex.write_text(STAND_IN)
        codex.chmod(0o700)
        name = "label-done"
        out = self.base / "results"
        out.mkdir()
        reply, wrong = replay.outcome(name, replay.jobs()[name], ROOT, self.helpers, codex, out)
        self.assertEqual((reply["verdict"], wrong), ("PASS", []))
        self.assertIn("Accepted", (out / f"{name}.md").read_text())
        self.assertEqual(Path(f"{codex}.calls").read_text(), "xx")
        self.assertEqual(replay.outcome(name, replay.jobs()[name], ROOT, self.helpers, codex, out)[1], [])
        self.assertEqual(Path(f"{codex}.calls").read_text(), "xx")  # the saved result, no new call
        other = dict(self.helpers, shogun=self.base / "shogun.py")
        other["shogun"].write_text(self.helpers["shogun"].read_text() + "\n")
        self.assertIn("use a new label", replay.outcome(name, replay.jobs()[name], ROOT, other, codex, out)[1][0])
        codex.write_text(STAND_IN + "\n")
        self.assertIn("use a new label", replay.outcome(name, replay.jobs()[name], ROOT, self.helpers, codex, out)[1][0])
        (out / f"{name}.json").write_text("{")
        self.assertIn("not JSON", replay.outcome(name, replay.jobs()[name], ROOT, self.helpers, codex, out)[1][0])


if __name__ == "__main__":
    unittest.main()
