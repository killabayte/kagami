#!/usr/bin/env python3
"""Replay invented cases with one Kagami and compare each verdict with what the case expects.

    python3 improve/replay.py --kagami KAGAMI_CLONE --label NAME [--only JOB ...] [--family DIR]

cases/<case>/ holds a small project, the request, clarifications and plan of a Shogun run, and the variants of a
change. For each variant the runner builds the project in a temporary folder outside this clone, opens and
reviews the Shogun run with the real Shogun helper, delivers the variant through the real Niten helper with
simulated approvals and the variant's executor notes, then runs the given Kagami with the real Codex at its
default model and effort. A variant with an acceptance ends otherwise: the simulated reviewer of Niten's final
review keeps one finding open until Niten asks the user, and the runner accepts it with the real `accept`. A
script compares the reply with expect/<case>.json. The temporary folder holds no copy of expect/ and no folder or
file that is named after a variant. Niten's own records of the run stay in it, as in a real delivery.

A case folder:

    project/            the repository before the change (or expect's "project" names another case's)
    run/task.md         the user's request; run/clarifications.md and run/plan.md
    shared/             files every variant commits, then <variant>/files/ on top of them
    <variant>/later/    files changed after that commit and left uncommitted
    <variant>/notes.md  what the executor sends to each Niten review; {head} becomes the commit
    <variant>/accept.json  instead of the three above: "variant" names the variant whose change this one delivers,
                        "finding" is what the final review keeps open, "feedback" what it says in the next round,
                        and "note" the user's decision. Of these three, only the finding may say what was
                        accepted. Niten keeps the finding in its reviews and in its record of the acceptance.

Each job is one Kagami check, two Codex turns; a full run makes 9. Never run it in CI. Results go to the
git-ignored improve/private/replay/<label>/. A repeated command runs only the jobs that have no result yet, so an
independent repetition needs another label.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROUTES = {"REQUIREMENT_CONFLICT": "user", "BLOCKED": "user", "RESEARCH_GAP": "Shinobi", "PLAN_DEFECT": "Shogun",
          "IMPLEMENTATION_DEFECT": "Niten", "PASS": "done"}
NO_CACHE = shutil.ignore_patterns("__pycache__")
# Shogun's and Niten's reviewer: approves whatever it gets, unless the runner left it another answer for one call.
APPROVE = """#!/usr/bin/env python3
import json, sys
from pathlib import Path
args = sys.argv
sys.stdin.read()
schema = json.loads(Path(args[args.index("--output-schema") + 1]).read_text())
reply = {"feedback": "Checked the change.", "findings": [], "resolved": []}
if "decision" in schema["properties"]:
    reply["decision"] = "approve"
other = Path(__file__).with_name("reply.json")
if other.is_file():
    reply.update(json.loads(other.read_text()))
Path(args[args.index("-o") + 1]).write_text(json.dumps(reply))
print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 1, "output_tokens": 1}}))
"""


class JobFailed(Exception):
    """No usable result. The same command asks again."""


def environment(**extra):
    """The caller's environment without settings that would point Git or a helper at something else."""
    kept = {key: value for key, value in os.environ.items()
            if not key.startswith(("GIT_", "SHOGUN_", "NITEN_", "KAGAMI_")) and key != "CLAUDE_CODE_EFFORT_LEVEL"}
    return {**kept, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "PYTHONDONTWRITEBYTECODE": "1",
            **extra}


def git(project, *args):
    return subprocess.run(["git", "-C", str(project), "-c", "user.name=Relay", "-c", "user.email=relay@example.com",
                           *args], check=True, capture_output=True, text=True, env=environment()).stdout.strip()


def digests(path):
    """Each file under a folder, or the file itself, by its name there."""
    files = sorted(path.rglob("*")) if path.is_dir() else [path]
    return {f.relative_to(path).as_posix() if path.is_dir() else f.name: hashlib.sha256(f.read_bytes()).hexdigest()
            for f in files if f.is_file() and "__pycache__" not in f.parts}


def overlay(folder, project):
    """Copy files with a new modification time. Git takes a file whose size and time match its index entry as
    unchanged, so a copy with the time of an equally long original would never reach a commit."""
    if folder.is_dir():
        shutil.copytree(folder, project, dirs_exist_ok=True, ignore=NO_CACHE, copy_function=shutil.copy)


def helper(where, script, *args, stdin="", cwd=None):
    env = environment(PATH=str(where / "bin") + os.pathsep + os.environ.get("PATH", ""),
                      CLAUDE_CONFIG_DIR=str(where / "config"), NITEN_SHOGUN=str(script["shogun"]),
                      NITEN_CODEX=str(where / "bin/codex"), SHOGUN_REVIEWER="gpt-6.3-astra",
                      SHOGUN_REVIEWER_EFFORT="xhigh", NITEN_REVIEW_MODEL="gpt-6.3-astra", NITEN_REVIEW_EFFORT="xhigh")
    result = subprocess.run([sys.executable, *map(str, args)], input=stdin, cwd=cwd or where / "project", env=env,
                            capture_output=True, text=True)
    if result.returncode:
        raise JobFailed(f"{Path(args[0]).name} {args[1]} failed: {(result.stderr or result.stdout).strip()[-1500:]}")
    return json.loads(result.stdout)


def change(case, variant):
    """The folder of the change that a variant delivers, and its acceptance if it has one."""
    source = HERE / "cases" / case
    path = source / variant / "accept.json"
    accepted = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    return source / (accepted["variant"] if accepted else variant), accepted


def build(where, helpers, case, variant, expected):
    """A delivery of one variant that Niten reports complete. Returns its Shogun run."""
    source, project = HERE / "cases" / case, where / "project"
    delivered, accepted = change(case, variant)
    (where / "bin").mkdir()
    (where / "bin/codex").write_text(APPROVE, encoding="utf-8")
    (where / "bin/codex").chmod(0o700)
    shutil.copytree(HERE / "cases" / expected.get("project", case) / "project", project, ignore=NO_CACHE,
                    copy_function=shutil.copy)
    git(project, "init", "-q", "-b", "main")
    (project / ".git/info/exclude").write_text(".shogun/\n", encoding="utf-8")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "Relay as it is")
    task = (source / "run/task.md").read_text(encoding="utf-8")
    run = Path(helper(where, helpers, helpers["shogun"], "init", stdin=task)["run"])
    context = run / "context.md"
    heading = "## Clarifications (exact, in English)\n"
    text = context.read_text(encoding="utf-8")
    if heading not in text:
        raise JobFailed("Shogun's context has no clarifications section")
    context.write_text(text.replace(heading, heading + (source / "run/clarifications.md").read_text(encoding="utf-8"),
                                    1), encoding="utf-8")
    (run / "plan.md").write_text((source / "run/plan.md").read_text(encoding="utf-8"), encoding="utf-8")
    if helper(where, helpers, helpers["shogun"], "review", run)["status"] != "reviewed":
        raise JobFailed("Shogun did not report the plan reviewed")
    helper(where, helpers, helpers["niten"], "start", run, "--repo", project,
           *(part for stage in expected["stages"] for part in ("--stage", stage)))
    overlay(source / "shared", project)
    overlay(delivered / "files", project)
    git(project, "add", "-A")
    git(project, "commit", "-qm", expected["stages"][-1])
    if git(project, "status", "--porcelain"):
        raise JobFailed("the commit of the change left files behind")
    notes = (delivered / "notes.md").read_text(encoding="utf-8").replace("{head}", git(project, "rev-parse", "HEAD"))
    overlay(delivered / "later", project)

    def review(stage, reply=None):
        """One Niten review. `reply` is what the simulated reviewer answers this once. The file that hands it over is
        removed afterwards. What Niten recorded of the answer stays in the run."""
        other = where / "bin/reply.json"
        if reply:
            other.write_text(json.dumps(reply), encoding="utf-8")
        try:
            return helper(where, helpers, helpers["niten"], "review", run, "--stage", stage, stdin=notes)["status"]
        finally:
            other.unlink(missing_ok=True)

    for stage in map(str, range(1, len(expected["stages"]) + 1)):
        review(stage)
    if accepted:
        rounds = [(dict(decision="revise", findings=[accepted["finding"]]), "revise"),
                  (dict(decision="revise", feedback=accepted["feedback"]), "ask_user")]
        for reply, wanted in rounds:
            status = review("final", reply)
            if status != wanted:
                raise JobFailed(f"Niten reports {status}, not {wanted}, while the finding is open")
        status = helper(where, helpers, helpers["niten"], "accept", run, "--stage", "final", "--note",
                        accepted["note"])["status"]
    else:
        status = review("final")
    if status != "complete":
        raise JobFailed(f"Niten reports {status}, not complete")
    return run


def check(where, kagami, helpers, run, codex):
    """One check by the given Kagami with the real Codex, or a stand-in, at Kagami's default model and effort."""
    result = subprocess.run([sys.executable, str(kagami / "verify.py"), str(run), "--niten", str(helpers["niten"])],
                            cwd=where, env=environment(KAGAMI_CODEX=str(codex)), capture_output=True, text=True)
    try:
        reply = json.loads(result.stdout)
    except ValueError:
        reply = None
    if result.returncode not in (0, 1) or not isinstance(reply, dict) or "checks" not in reply:
        reason = reply.get("reason") if isinstance(reply, dict) else (result.stderr or result.stdout).strip()[-1500:]
        raise JobFailed(f"the check did not complete: {reason}")
    return reply


def judge(wanted, reply):
    """What differs from the expectation. A failure must be the reviewer's own, not a PASS lowered for a citation,
    and one row with that verdict must match every pattern in its evidence and cite the expected path, at one of
    `cite_lines` when the expectation names lines. A criterion whose text matches every `never_pass` pattern must not
    pass, whatever the verdict of the whole check."""
    verdict = wanted["verdict"]
    wrong = [] if reply["verdict"] == verdict else [f"is {reply['verdict']}, not {verdict}"]
    if reply.get("route") != ROUTES[verdict]:
        wrong.append(f"routes to {reply.get('route')}, not {ROUTES[verdict]}")
    passed = {c.get("id") for c in reply["checks"] if c.get("verdict") == "PASS"}
    for number, text in enumerate(reply.get("criteria") or [], 1):
        if (wanted.get("never_pass") and number in passed
                and all(re.search(w, text, re.I) for w in wanted["never_pass"])):
            wrong.append(f"passes criterion {number}: {text}")
    if verdict == "PASS":
        return wrong
    rows = [row for row in [*reply["checks"], *reply["other"]]
            if row.get("verdict") == verdict and "reviewer_verdict" not in row]
    if not rows:
        return wrong + [f"has no {verdict} of the reviewer's own"]
    words, cite, lines = wanted.get("words", []), wanted.get("cite"), wanted.get("cite_lines")

    def cited(row):
        return not cite or any(c.get("path") == cite and not c.get("problem")
                               and (not lines or any(c.get("start", 0) <= line <= c.get("end", 0) for line in lines))
                               for c in row.get("lines", []))

    if not any(all(re.search(w, row["evidence"], re.I) for w in words) and cited(row) for row in rows):
        wrong.append(f"has no {verdict} that matches {' and '.join(words) or 'its reason'}"
                     + (f" and cites {cite}" if cite else "")
                     + (f" at line {' or '.join(map(str, lines))}" if lines else ""))
    return wrong


def jobs():
    found = {}
    for path in sorted((HERE / "expect").glob("*.json")):
        expected = json.loads(path.read_text(encoding="utf-8"))
        for variant, wanted in expected["variants"].items():
            found[f"{path.stem}-{variant}"] = (path.stem, variant, expected, wanted)
    return found


def inputs(kagami, helpers, codex, case, expected):
    """What a result depends on: the Kagami, the helpers, the Codex CLI, this runner and the case. Not the
    expectation, so that a saved reply can be scored again."""
    parts = [kagami / "skills/kagami", kagami / "verify.py", HERE / "cases" / case,
             HERE / "cases" / expected.get("project", case) / "project", helpers["shogun"], helpers["niten"].parent,
             Path(__file__).resolve()]
    cli = [str(codex), codex.stat().st_size, codex.stat().st_mtime_ns]  # a release can be large: no digest
    return hashlib.sha256(json.dumps([cli, [digests(part) for part in parts], expected["stages"]],
                                     sort_keys=True).encode()).hexdigest()


def keep(path, reply):
    """Write through a temporary file, so that a stopped run leaves no half-written result."""
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text(json.dumps(reply, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def outcome(name, job, kagami, helpers, codex, out):
    case, variant, expected, wanted = job
    path, key = out / f"{name}.json", inputs(kagami, helpers, codex, case, expected)
    if path.is_file():
        try:
            reply = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            return None, [f"{path} is not JSON; delete it to ask again"]
        if not isinstance(reply, dict) or reply.get("inputs") != key:
            return None, [f"{path} comes from another Kagami, helper, Codex, runner or case; use a new label"]
    else:
        try:
            with tempfile.TemporaryDirectory(prefix="relay-") as temp:
                where = Path(temp).resolve()
                run = build(where, helpers, case, variant, expected)
                reply = {**check(where, kagami, helpers, run, codex), "inputs": key}
                shutil.copyfile(Path(reply["report"]).with_name("report.md"), out / f"{name}.md")
        except (JobFailed, subprocess.CalledProcessError, OSError) as failure:
            return None, [str(failure)]
        keep(path, reply)
    return reply, judge(wanted, reply)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--kagami", type=Path, required=True, help="the Kagami clone or worktree to test")
    parser.add_argument("--label", required=True, help="name for this run's results")
    parser.add_argument("--only", action="append", help="run only this job (repeatable)")
    parser.add_argument("--family", type=Path, default=HERE.parents[1],
                        help="folder with the shogun and niten clones (default: next to this clone)")
    parser.add_argument("--codex", default=shutil.which("codex"), help="the Codex CLI that Kagami calls")
    parser.add_argument("--results", type=Path, default=HERE / "private/replay")
    args = parser.parse_args(argv)
    kagami, family = args.kagami.expanduser().resolve(), args.family.expanduser().resolve()
    helpers = {"shogun": family / "shogun/.claude/skills/shogun/shogun.py",
               "niten": family / "niten/skills/niten/scripts/niten.py"}
    if not (kagami / "verify.py").is_file():
        parser.exit(2, f"replay.py: {kagami} has no verify.py\n")
    if not all(path.is_file() for path in helpers.values()):
        parser.exit(2, f"replay.py: {family} needs the shogun and niten clones\n")
    if not args.codex:
        parser.exit(2, "replay.py: no Codex CLI; install it or pass --codex\n")
    known = jobs()
    unknown = sorted(set(args.only or []) - set(known))
    if unknown:
        parser.exit(2, f"replay.py: unknown job {', '.join(unknown)}; choose from {', '.join(known)}\n")
    chosen = [name for name in known if not args.only or name in args.only]
    out = args.results / args.label
    out.mkdir(parents=True, exist_ok=True)
    codex = Path(args.codex).resolve()
    with ThreadPoolExecutor(4) as pool:
        results = dict(zip(chosen, pool.map(lambda name: outcome(name, known[name], kagami, helpers, codex, out),
                                            chosen)))
    for name in chosen:
        reply, wrong = results[name]
        cost = (f" ({reply['verdict']}, {reply['seconds']} s, "
                f"{sum(u.get('input_tokens', 0) + u.get('output_tokens', 0) for u in reply['usage'])} tokens)"
                if reply else "")
        print(f"{name}: {'; '.join(wrong) or 'ok'}{cost}")
    return 1 if any(wrong for _, wrong in results.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
