#!/usr/bin/env python3
"""Check one completed Niten result against the user's original request in two turns of a fresh Codex thread."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
import uuid

SKILL = Path(__file__).resolve().parents[1]
RULES = SKILL / "reviewer.md"
MODEL = "gpt-6.3-astra"
EFFORTS = ("high", "xhigh", "max", "ultra")
DEADLINE = 3300  # Kurama gives the whole call 3600 seconds.
MIN_TURN = 60  # Do not start a Codex turn with less time than this.
# Highest precedence first. Fix the earliest broken input before downstream work.
ROUTES = {
    "REQUIREMENT_CONFLICT": "user",
    "BLOCKED": "user",
    "RESEARCH_GAP": "Shinobi",
    "PLAN_DEFECT": "Shogun",
    "IMPLEMENTATION_DEFECT": "Niten",
    "PASS": "done",
}
RESULT = {
    "REQUIREMENT_CONFLICT": "Not accepted: two requirements conflict.",
    "BLOCKED": "Not accepted: the check could not decide.",
    "RESEARCH_GAP": "Not accepted: a fact the plan needed is missing.",
    "PLAN_DEFECT": "Not accepted: the plan misses the request.",
    "IMPLEMENTATION_DEFECT": "Not accepted: the change misses the plan or the request.",
    "PASS": "Accepted: every criterion passed.",
}
NEXT = {
    "REQUIREMENT_CONFLICT": "Ask the user which requirement wins, add the answer to the Shogun run, then plan again.",
    "BLOCKED": "Restore the missing evidence or access, then check again.",
    "RESEARCH_GAP": "Research the missing fact with /shinobi, then revise the plan with /shogun.",
    "PLAN_DEFECT": "Revise the plan with /shogun on the same run and get a fresh review.",
    "IMPLEMENTATION_DEFECT": "Repair the failed points with /niten on the same run, then check again.",
    "PASS": "Commit and deliver this result. `status` later confirms that the commit is the accepted result.",
}
QUIET = {"agent_message", "reasoning", "todo_list", "error"}  # Codex items with no tool behind them
# Since Codex 0.178 a call of a tool that has no item type of its own arrives as tool_call with the tool's name.
# Quiet in turn 2: the wrapper that a Code Mode model puts around each command (the command still arrives as
# command_execution), a note to the user, a wait and a look at an image file.
CALLS = {"exec", "send_message_to_user_async", "sleep", "view_image"}


def obj(**fields):
    return dict(type="object", properties=fields, required=list(fields), additionalProperties=False)


def array(item):
    return dict(type="array", items=item)


STRING, INTEGER = dict(type="string"), dict(type="integer")
FIRST = obj(criteria=array(STRING))
SECOND = obj(
    checks=array(obj(
        id=INTEGER, verdict=dict(type="string", enum=list(ROUTES)), evidence=STRING,
        lines=array(obj(repo=INTEGER, path=STRING, start=INTEGER, end=INTEGER, quote=STRING)),
    )),
    other=array(obj(verdict=dict(type="string", enum=list(ROUTES)[:-1]), evidence=STRING)),
)


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def flat(text):
    return " ".join(str(text).split())


def message(value):
    if isinstance(value, dict):
        value = value.get("message") or value.get("error") or json.dumps(value)
    return flat(value)[:500]


def save(path, text):
    """Write atomically through a temporary file in the same folder."""
    handle, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            out.write(text)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


# Settings ---------------------------------------------------------------------------------------

def settings():
    model = os.environ.get("KAGAMI_MODEL") or MODEL
    effort = os.environ.get("KAGAMI_EFFORT") or "max"
    if not isinstance(model, str) or not model.strip():
        raise ValueError("Set a reviewer model in KAGAMI_MODEL")
    if effort not in EFFORTS:
        raise ValueError(f"KAGAMI_EFFORT must be one of {', '.join(EFFORTS)}")
    return model, effort


def niten_helper(path):
    if path:
        return Path(path).expanduser().resolve()
    if os.environ.get("KAGAMI_NITEN"):
        return Path(os.environ["KAGAMI_NITEN"]).expanduser().resolve()
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")).expanduser()
    return (config / "skills/niten/scripts/niten.py").resolve()


def shogun_run(path):
    run = Path(path).expanduser().resolve()
    if run.name == "plan.md":
        run = run.parent
    if run.parent.name != "plans" or run.parent.parent.name != ".shogun" or not (run / "state.json").is_file():
        raise ValueError(f"{path} is not a Shogun run. Pass its .shogun/plans/<id> folder or its plan.md.")
    return run


# Codex ------------------------------------------------------------------------------------------

def validate_events(events, thread):
    """One coherent turn, no tool in turn 1, read-only commands and a successful one in turn 2."""
    if any(not isinstance(e, dict) or not isinstance(e.get("type"), str) for e in events):
        raise ValueError("Codex sent a malformed event")
    failed = [e for e in events if e["type"] == "turn.failed"]
    if failed:
        raise ValueError("Codex turn failed: " + message(failed[0].get("error")))
    started = [e.get("thread_id") for e in events if e["type"] == "thread.started"]
    done = [e for e in events if e["type"] == "turn.completed"]
    if (len(started) != 1 or events[0]["type"] != "thread.started" or len(done) != 1
            or events[-1]["type"] != "turn.completed"
            or sum(e["type"] == "turn.started" for e in events) > 1):
        raise ValueError("Codex did not finish exactly one turn")
    try:
        session = str(uuid.UUID(started[0]))
    except (TypeError, ValueError, AttributeError):
        raise ValueError("Codex sent an invalid thread id") from None
    if thread and session != thread:
        raise ValueError("Codex resumed a different thread")
    warnings, commands = [], []
    for event in events:
        if event["type"] == "error":
            warnings.append(message(event))
        if "item" not in event:
            continue
        item = event["item"]
        if not isinstance(item, dict):
            raise ValueError("Codex sent a malformed item")
        kind = item.get("type")
        if kind == "error":
            if "reroute" in message(item).lower():
                raise ValueError("Codex answered with another model: " + message(item))
            if event["type"] == "item.completed":
                warnings.append(message(item))
            continue
        if kind in QUIET or (thread and kind == "tool_call" and flat(item.get("tool")) in CALLS):
            continue
        if not thread or kind != "command_execution":
            tool = f" ({flat(item['tool'])[:60]})" if item.get("tool") else ""
            raise ValueError(f"Codex used a {kind} item{tool} in turn {2 if thread else 1}. "
                             "Only read-only commands are allowed, and only in turn 2.")
        if (event["type"] == "item.completed" and type(item.get("exit_code")) is int
                and item["exit_code"] == 0 and item.get("status") == "completed"):
            commands.append(dict(command=str(item.get("command", "")),
                                 output=str(item.get("aggregated_output", ""))))
    if thread and not commands:
        raise ValueError("Codex ran no successful inspection command")
    usage = done[0].get("usage")
    return session, warnings, commands, usage if isinstance(usage, dict) else {}


def stop(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def turn(folder, model, effort, prompt, deadline, progress, thread=None):
    spec, out = folder / "schema.json", folder / "answer.json"
    spec.write_text(json.dumps(SECOND if thread else FIRST), encoding="utf-8")
    out.unlink(missing_ok=True)
    # No app of the user's Codex account: a call that only reads would run with no approval, outside the sandbox.
    # No agent tool: `agents.enabled`, because a model can bring those tools although both feature flags are off.
    cmd = [os.environ.get("KAGAMI_CODEX") or "codex", "--disable", "multi_agent", "--disable", "multi_agent_v2",
           "--disable", "apps", "exec", "--sandbox", "read-only", "--ignore-user-config"]
    if thread:
        cmd.append("resume")
    cmd += ["--skip-git-repo-check", "--json", "--model", model, "-c", 'web_search="disabled"',
            "-c", "agents.enabled=false",
            "-c", f'model_reasoning_effort="{effort}"', "--output-schema", str(spec), "-o", str(out)]
    if thread:
        cmd.append(thread)
    left = deadline - time.monotonic()
    if left < MIN_TURN:
        raise ValueError("The check ran out of time before the next Codex turn")
    number = 2 if thread else 1
    with (folder / "stderr.txt").open("w+", encoding="utf-8") as err:
        try:
            # A session of its own, so a timeout also stops what a launcher started (the npm package does).
            proc = subprocess.Popen(cmd + ["-"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err,
                                    cwd=folder, encoding="utf-8", start_new_session=True)
        except FileNotFoundError:
            raise ValueError("Codex CLI not found. Install it or set KAGAMI_CODEX.") from None
        expired = threading.Event()
        timer = threading.Timer(left, lambda: (expired.set(), stop(proc)))
        timer.start()
        events, bad = [], False
        try:
            try:
                proc.stdin.write(prompt)
                proc.stdin.close()
            except BrokenPipeError:
                pass  # Codex exited early; its own message follows on stdout or stderr.
            for line in proc.stdout:  # Split on physical newlines only; JSON strings may hold U+2028.
                if not line.strip():
                    continue
                try:
                    event = json.loads(line)
                except ValueError:
                    bad = True
                    continue
                events.append(event)
                progress(number, event)
            proc.wait()
        finally:
            timer.cancel()
            stop(proc)
            proc.wait()
        if expired.is_set():
            raise ValueError(f"Codex turn {number} ran out of time. The whole check may take {DEADLINE // 60} min.")
        if proc.returncode:
            reasons = [message(e.get("error") or e) for e in events if isinstance(e, dict)
                       and e.get("type") in ("turn.failed", "error")]
            err.seek(0)
            tail = flat(err.read()[-500:])
            raise ValueError(f"Codex turn {number} failed: " + (reasons[-1] if reasons else tail or
                             f"exit status {proc.returncode}"))
    if bad:
        raise ValueError("Codex sent a line that is not JSON")
    session, warnings, commands, usage = validate_events(events, thread)
    return session, json.loads(out.read_text(encoding="utf-8")), warnings, commands, usage


# Niten handoff ----------------------------------------------------------------------------------

def niten_status(run, helper, deadline):
    try:
        proc = subprocess.run([sys.executable, str(helper), "status", str(run)], capture_output=True,
                              encoding="utf-8", timeout=max(1, min(180, deadline - time.monotonic())))
    except FileNotFoundError:
        raise ValueError(f"Niten helper not found at {helper}. Install Niten or set KAGAMI_NITEN.") from None
    except subprocess.TimeoutExpired:
        raise ValueError("Niten status did not answer in time. Check for a running Niten command.") from None
    if proc.returncode:
        raise ValueError("Niten status failed: " + (flat(proc.stderr)[-500:] or f"exit status {proc.returncode}"))
    return json.loads(proc.stdout)


def snapshot(run, helper, deadline):
    state = niten_status(run, helper, deadline)
    if state["status"] != "complete":
        raise ValueError(f"Niten reports {state['status']}, not complete. Finish the work in Niten, or check "
                         "before you commit: a commit after the final review reopens it in Niten.")
    if state["changed_sources"] != []:
        names = ", ".join(str(c.get("source")) for c in state["changed_sources"] if isinstance(c, dict))
        raise ValueError(f"Shogun sources changed after Niten started: {names or 'unknown'}. "
                         "Review the plan again in Shogun.")
    return bound(run)


def source_files(run):
    """Every file entry under sources/, as Niten pins them."""
    found = []
    for top, _, files in os.walk(run / "sources"):
        found += [str((Path(top) / name).relative_to(run)) for name in files]
    return sorted(found)


def bound(run):
    """The reviewed Shogun inputs and Niten's session for them, checked without calling Niten."""
    # Match Niten's binding byte for byte (niten.py binding()). Use the same bytes for the prompts.
    review = json.loads((run / "state.json").read_text(encoding="utf-8"))["review"]["id"]
    binding = {"review": review}
    documents = {}
    for name in ("task.md", "context.md", "settings.json", "plan.md"):
        raw = (run / name).read_bytes()
        binding[name] = sha(raw)
        documents[name] = raw.decode("utf-8")
    version = sha(json.dumps(binding, sort_keys=True))[:20]
    session = json.loads((run / "niten" / version / "session.json").read_text(encoding="utf-8"))
    repos, final, pins = session["repos"], session["final"], session["sources"]
    if (not review or session["binding"] != binding or not isinstance(repos, list)
            or not repos or not isinstance(final, dict) or set(final) != set(repos)):
        raise ValueError("The Niten result is not bound to this reviewed plan. Run Niten's final review again.")
    # Niten pins only the sources it saw at start. A source added, removed or relinked later was never reviewed.
    present = source_files(run)
    moved = [key for key, pin in pins.items() if not isinstance(pin, dict)
             or str((run / key).resolve()) != pin.get("implementation_file", pin.get("target"))]
    if sorted(pins) != present or moved:
        extra = sorted(set(present) ^ set(pins)) + moved
        raise ValueError("Shogun sources were added, removed or relinked after Niten started: "
                         + ", ".join(extra) + ". Review the plan again in Shogun.")
    decisions = [decision(d) for d in session.get("accepted", []) if isinstance(d, dict)]
    return dict(version=version, repos=repos, final=final, documents=documents, decisions=decisions,
                review=final_review(run, version, session))


def decision(record):
    """One acceptance of the user in Niten, for the judge and for the digest that guards a PASS.

    The accepted findings come with their text when Niten recorded it. A record without a usable entry gives the
    three keys of an earlier release, so its digest stays. The path of the review stays out: a moved run is the
    same decision."""
    out = dict(scope=record.get("scope"), note=record.get("note"), feedback=record.get("feedback"))
    details = record.get("details")
    findings = [dict(id=d["id"], severity=d.get("severity"), detail=d["detail"])
                for d in (details if isinstance(details, list) else [])
                if isinstance(d, dict) and isinstance(d.get("id"), str) and d["id"] and isinstance(d.get("detail"), str)]
    return dict(out, findings=findings) if findings else out


def final_review(run, version, session):
    """The executor's notes that Niten's accepted final review received, and that attempt's folder.

    None when they cannot be tied to the accepted result: Kagami never looks for them in another attempt."""
    last, history, final = session.get("last"), session.get("history"), session.get("final")
    if (not isinstance(last, dict) or last.get("scope") != "final" or last.get("decision") not in ("approve", "accepted")
            or last.get("snapshot") != final or not isinstance(history, list) or not history):
        return None
    response = Path(str(history[-1]))
    folder = run / "niten" / version / "reviews"
    if (response.name != "response.json" or not response.parent.name.startswith("final-")
            or response.parent.parent.resolve() != folder.resolve()):
        return None
    try:
        request = json.loads((response.parent / "request.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    notes = request.get("checks_and_observations") if isinstance(request, dict) else None
    if (not isinstance(notes, str) or not notes.strip() or sha(notes) != last.get("evidence")
            or request.get("reviewing") != "final" or request.get("shogun") != str(run)
            or request.get("repositories") != session.get("repos") or request.get("previous_reviews") != history[:-1]):
        return None
    return dict(attempt=response.parent.name, notes=notes)


def clarifications(context):
    """Shogun's level-two sections. Split on newlines only, so U+2028 inside a line opens no section."""
    keep = False
    for line in context.split("\n"):
        line = line.rstrip("\r")
        if line.startswith("## "):
            keep = line.startswith("## Clarifications")
        if keep:
            yield line


# Evidence ---------------------------------------------------------------------------------------

def accepted_file(run, result, number, path):
    """A regular file of the working tree that Niten's final review accepted, read from Niten's object store.

    Ignored files, links and the Shogun runs are not part of that tree, so they can never support a verdict."""
    root = Path(result["repos"][number - 1])
    env = dict(os.environ, GIT_LITERAL_PATHSPECS="1", GIT_NO_REPLACE_OBJECTS="1")
    store = run / "niten" / result["version"] / f"objects-{number - 1}"
    if store.is_dir():
        objects = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-path", "objects"],
                                 capture_output=True, text=True, check=True).stdout.strip()
        env.update(GIT_OBJECT_DIRECTORY=str(store),
                   GIT_ALTERNATE_OBJECT_DIRECTORIES=json.dumps(str((root / objects).resolve()), ensure_ascii=False))
    tree = (result["final"].get(result["repos"][number - 1]) or {}).get("work")
    listed = subprocess.run(["git", "-C", str(root), "ls-tree", "-z", str(tree), "--", path],
                            capture_output=True, env=env)
    rows = [r for r in listed.stdout.split(b"\0") if r]
    if listed.returncode or len(rows) != 1:
        return None
    meta, name = rows[0].split(b"\t", 1)
    mode, kind, blob = meta.split(b" ")
    if kind != b"blob" or mode == b"120000" or name != path.encode():
        return None
    data = subprocess.run(["git", "-C", str(root), "cat-file", "blob", blob.decode()], capture_output=True, env=env)
    return data.stdout.decode("utf-8", errors="replace") if data.returncode == 0 else None


def read_lines(run, result, cite):
    """The cited lines when they hold the quote, or the reason they cannot be confirmed. No excerpt otherwise."""
    repo, path, start, end = (cite.get(k) for k in ("repo", "path", "start", "end"))
    if type(repo) is not int or not 1 <= repo <= len(result["repos"]):
        return None, "no such repository"
    root = Path(result["repos"][repo - 1])
    if isinstance(path, str) and path.startswith("/"):
        for base in (root, root.resolve()):
            if Path(path).is_relative_to(base):
                path = Path(path).relative_to(base).as_posix()
                break
    parts = path.split("/") if isinstance(path, str) else []
    if not parts or any(p in ("", ".", "..", ".git") for p in parts):
        return None, "invalid path"
    if type(start) is not int or type(end) is not int or not 1 <= start <= end or end - start > 400:
        return None, f"{path}: invalid line range"
    cite["path"] = path
    text = accepted_file(run, result, repo, path)
    if text is None:
        return None, f"{path} is not a file of the accepted result in repository {repo}"
    lines = text.split("\n")
    if end > len(lines):
        return None, f"{path} has {len(lines)} lines, not {end}"
    cited = "\n".join(lines[start - 1:end])
    quote = exact(cite.get("quote", "")).strip("\n")
    if not quote.strip() or quote not in exact(cited):
        return None, f"{path} {start}-{end} does not contain the quote exactly"
    return cited, None


def exact(text):
    """Text compared as written: only line endings are normalized, so "a b" never matches "a  b"."""
    return str(text).replace("\r\n", "\n")


def ground(run, result, checks):
    """Read every line citation. A PASS needs at least one, and all of them confirmed. Only lowers verdicts.

    Commands are how the reviewer looks around, not evidence: a cited command or its output proves nothing
    a script can check without interpreting shell syntax, so anything a caller sends as one is dropped."""
    for check in checks:
        if not isinstance(check, dict):
            continue
        check.pop("commands", None)
        problems, cited = [], 0
        for cite in check.get("lines") or []:
            if not isinstance(cite, dict):
                problems.append("malformed citation")
                continue
            excerpt, problem = read_lines(run, result, cite)
            cite["excerpt"] = (excerpt or "")[:600]
            cited += 1
            if problem:
                cite.update(problem=problem, quote="")  # The reviewer's quote may come from an ignored file.
                problems.append(problem)
        if check.get("verdict") == "PASS" and (problems or not cited):
            check["reviewer_verdict"] = "PASS"
            check["verdict"] = "BLOCKED"
            check["evidence"] = ("Kagami could not confirm the evidence: " + ("; ".join(problems) or "no line citation")
                                 + ". Reviewer wrote: " + str(check.get("evidence", "")))


def route(criteria, checks, other=()):
    if (not criteria or not isinstance(checks, list) or len(checks) != len(criteria)
            or not isinstance(other, (list, tuple))):
        raise ValueError("Incomplete acceptance evidence")
    pending = set(range(1, len(criteria) + 1))
    verdicts, lowered = set(), False
    for check in checks:
        if (not isinstance(check, dict) or type(check.get("id")) is not int
                or check["id"] not in pending or check.get("verdict") not in ROUTES
                or not isinstance(check.get("evidence"), str) or not check["evidence"].strip()):
            raise ValueError("Incomplete acceptance evidence")
        pending.remove(check["id"])
        lowered = lowered or "reviewer_verdict" in check
        if "reviewer_verdict" not in check:
            verdicts.add(check["verdict"])
    for row in other:
        if (not isinstance(row, dict) or row.get("verdict") not in ROUTES or row["verdict"] == "PASS"
                or not isinstance(row.get("evidence"), str) or not row["evidence"].strip()):
            raise ValueError("Incomplete acceptance evidence")
        verdicts.add(row["verdict"])
    if lowered and verdicts <= {"PASS"}:
        verdicts.add("BLOCKED")  # Unconfirmed evidence decides only when the reviewer found no defect.
    return next(v for v in ROUTES if v in verdicts)


# Records ----------------------------------------------------------------------------------------

def records(run):
    folder = run / "kagami"
    folder.mkdir(exist_ok=True)
    ignore = folder / ".gitignore"
    if not ignore.is_file() or ignore.read_text(encoding="utf-8") != "*\n":
        save(ignore, "*\n")  # Reports quote code. Git never sees them, as with Niten's folder.
    return folder


def attempts(run):
    folder = run / "kagami"
    return sorted((p for p in folder.iterdir() if p.name.isdigit() and p.is_dir()),
                  key=lambda p: int(p.name)) \
        if folder.is_dir() else []


def new_attempt(run):
    folder = records(run)
    number = int(attempts(run)[-1].name) + 1 if attempts(run) else 1
    while True:
        path = folder / f"{number:03d}"
        try:
            path.mkdir()
            return path
        except FileExistsError:
            number += 1


def card(report):
    verdict = report["verdict"]
    lines = [f"# Kagami check {report['attempt']}", "", RESULT[verdict], ""]
    lines.append(f"Run: {report['run']}")
    if report.get("model"):
        took = f"{report['seconds'] // 60} min" if report["seconds"] >= 60 else f"{report['seconds']} s"
        lines.append(f"Reviewer: {report['model']} at {report['effort']} effort, {took}")
    if report.get("reason"):
        lines += ["", "Reason: " + report["reason"]]
    criteria = report.get("criteria") or []
    by_id = {c.get("id"): c for c in report.get("checks") or [] if isinstance(c, dict)}
    if criteria:
        lines += ["", "## Criteria", ""]
    for number, text in enumerate(criteria, 1):
        check = by_id.get(number, {})
        lines.append(f"{number}. {check.get('verdict', 'NOT CHECKED')}: {text}")
        if check.get("evidence"):
            lines.append(f"   {flat(check['evidence'])}")
        for cite in check.get("lines") or []:
            if isinstance(cite, dict):
                where = f"{cite.get('path')} {cite.get('start')}-{cite.get('end')} (repository {cite.get('repo')})"
                lines.append(f"   Cited {where}: {cite.get('problem') or flat(cite.get('excerpt', ''))[:160]}")
    if report.get("other"):
        lines += ["", "## Outside the criteria", ""]
        lines += [f"- {row['verdict']}: {flat(row['evidence'])}" for row in report["other"]]
    lines += ["", "## Next step", "", NEXT[verdict]]
    return "\n".join(lines) + "\n"


def finish(attempt, report):
    report = dict(report, finished=now(), report=str(attempt / "report.json"))
    save(attempt / "report.json", json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    save(attempt / "report.md", card(report))
    return report


# Commands ---------------------------------------------------------------------------------------

def verify(run, helper):
    model, effort = settings()
    rules = RULES.read_text(encoding="utf-8")
    deadline = time.monotonic() + DEADLINE
    attempt = new_attempt(run)
    clock = time.monotonic()
    report = dict(format=1, attempt=attempt.name, run=str(run), started=now(), model=model, effort=effort,
                  kagami=sha(rules.encode() + Path(__file__).read_bytes())[:16])
    log = (attempt / "progress.jsonl").open("a", encoding="utf-8")

    def note(number, event):
        item = event.get("item") if isinstance(event.get("item"), dict) else {}
        log.write(json.dumps(dict(t=round(time.monotonic() - clock, 1), turn=number, event=event.get("type"),
                                  item=item.get("type"))) + "\n")
        log.flush()

    try:
        before = snapshot(run, helper, deadline)
        docs = before["documents"]
        task = dict(task=docs["task.md"], clarifications=list(clarifications(docs["context.md"])))
        report.update(version=before["version"], request=sha(json.dumps(task, sort_keys=True))[:16])
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            thread, data, warn1, _, use1 = turn(folder, model, effort,
                                                rules + "\nFirst turn only.\n" + json.dumps(task), deadline, note)
            criteria = data["criteria"]
            if (not isinstance(criteria, list) or not criteria
                    or not all(isinstance(c, str) and c.strip() for c in criteria)):
                raise ValueError("Codex returned no usable criteria")
            report.update(thread=thread, criteria=criteria)
            save(attempt / "criteria.json", json.dumps(criteria, ensure_ascii=False, indent=2) + "\n")
            accepted = {number: dict(head=before["final"][repo].get("head"), work_tree=before["final"][repo].get("work"))
                        for number, repo in enumerate(before["repos"], 1)}
            # The executor's notes are evidence to check, never a user turn.
            review = before.get("review")
            notes = review and review["notes"]
            info = dict(run=str(run), repos=dict(enumerate(before["repos"], 1)), plan=docs["plan.md"],
                        user_decisions=before["decisions"], criteria=dict(enumerate(criteria, 1)),
                        final_review=dict(accepted=accepted, executor_notes=notes))
            _, data, warn2, inspected, use2 = turn(folder, model, effort, "Second turn. Inspect files now.\n"
                                                  + json.dumps(info), deadline, note, thread)
        report.update(warnings=warn1 + warn2, usage=[use1, use2], inspected=len(inspected))
        if snapshot(run, helper, deadline) != before:
            raise ValueError("The handoff changed during the check. Check again when the work is settled.")
        checks, other = data["checks"], data.get("other", [])
        if isinstance(checks, list):
            ground(run, before, checks)
        verdict = route(criteria, checks, other)
    except Exception as exc:
        log.close()
        reason = str(exc) if isinstance(exc, (ValueError, OSError)) else f"{type(exc).__name__}: {exc}"
        report.update(seconds=int(time.monotonic() - clock), verdict="BLOCKED", route="user", reason=reason)
        finish(attempt, report)
        exc.report = str(attempt / "report.json")
        raise
    log.close()
    # The plan version can stay the same while an implementation is repaired.
    if verdict != "PASS":
        decisive = [r for r in [*checks, *other] if isinstance(r, dict) and r.get("verdict") == verdict]
        report["reason"] = (verdict + ": " + " | ".join(flat(r.get("evidence", "")) for r in decisive))[:2000]
    report.update(seconds=int(time.monotonic() - clock), checks=checks, other=other, verdict=verdict,
                  route=ROUTES[verdict], next=NEXT[verdict], decisions=sha(json.dumps(before["decisions"],
                                                                                    sort_keys=True))[:16],
                  result_sha256=sha(json.dumps(before["final"], sort_keys=True)),
                  trees={repo: snap.get("work") for repo, snap in before["final"].items()},
                  final_review=review and dict(attempt=review["attempt"], notes=sha(review["notes"])[:16]))
    return finish(attempt, report)


def reports(run):
    for attempt in reversed(attempts(run)):
        if (attempt / "report.json").is_file():
            yield json.loads((attempt / "report.json").read_text(encoding="utf-8"))


def latest(run):
    return next(reports(run), None)


def accepted(run):
    """The newest PASS, unless a later check that reached a verdict did not pass."""
    for report in reports(run):
        if report["verdict"] == "PASS":
            return report
        if report.get("checks"):
            return None
    return None


def git_tree(repo):
    """The last commit's tree without the folders of Shogun runs, which Niten's snapshot also leaves out."""
    root = Path(repo)
    try:
        def git(*args, env=None):
            return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True,
                                  env=env or dict(os.environ, GIT_NO_REPLACE_OBJECTS="1")).stdout.strip()
        objects = (root / git("rev-parse", "--git-path", "objects")).resolve()
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "objects").mkdir()
            env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1", GIT_INDEX_FILE=str(Path(tmp) / "index"),
                       GIT_OBJECT_DIRECTORY=str(Path(tmp) / "objects"),
                       GIT_ALTERNATE_OBJECT_DIRECTORIES=json.dumps(str(objects), ensure_ascii=False))
            git("read-tree", "HEAD", env=env)
            git("rm", "-r", "-q", "--cached", "--ignore-unmatch", "--", ":(glob)**/.shogun/plans/**", env=env)
            return git("write-tree", env=env)
    except (OSError, subprocess.CalledProcessError):
        return None


def status(run, helper):
    """The latest report, and whether its PASS still holds for the working tree or the last commit."""
    newest = latest(run)
    if not newest:
        return dict(run=str(run), report=None, holds=False, note="No Kagami check has finished for this run.")
    report = accepted(run) or newest
    out = dict(run=str(run), report=report["report"], attempt=report["attempt"], verdict=report["verdict"],
               route=report["route"], finished=report.get("finished"), holds=False)
    if report["attempt"] != newest["attempt"]:
        out["latest"] = dict(attempt=newest["attempt"], verdict=newest["verdict"], reason=newest.get("reason"))
    if report["verdict"] != "PASS":
        out["note"] = NEXT[report["verdict"]]
        return out
    try:
        state = niten_status(run, helper, time.monotonic() + 200)
        current = bound(run)
    except (OSError, KeyError, ValueError, TypeError, subprocess.SubprocessError) as exc:
        out.update(note="The handoff cannot be confirmed. Check again before you deliver.", detail=str(exc))
        return out
    if current["version"] != report.get("version") or state.get("changed_sources"):
        out["note"] = "The request, the plan or a source changed after the check. Check again."
        return out
    # Niten's newest approved result and the user's decisions must still be the ones the check saw.
    trees = report.get("trees") or {}
    finals = {repo: snap.get("work") for repo, snap in current["final"].items()}
    if (not trees or finals != trees
            or sha(json.dumps(current["decisions"], sort_keys=True))[:16] != report.get("decisions")):
        out["note"] = "Niten approved another result or recorded a new decision after the check. Check again."
        return out
    if all(git_tree(repo) == tree for repo, tree in trees.items()):
        out.update(holds=True, note="The last commit in every repository is the accepted result.")
    elif state.get("status") == "complete":
        out.update(holds=True, note="The working tree is still the accepted result.")
    else:
        out["note"] = "The result changed after the check. Check again before you deliver."
    return out


def progress(run):
    found = [a for a in attempts(run) if (a / "progress.jsonl").is_file()]
    if not found:
        return dict(run=str(run), running=False, note="No Kagami check has started for this run.")
    attempt = found[-1]
    rows = [json.loads(line) for line in (attempt / "progress.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()]
    done = (attempt / "report.json").is_file()
    quiet = time.time() - (attempt / "progress.jsonl").stat().st_mtime
    elapsed = (json.loads((attempt / "report.json").read_text(encoding="utf-8")).get("seconds", 0) if done
               else (rows[-1]["t"] if rows else 0) + quiet)
    return dict(run=str(run), attempt=attempt.name, running=not done,
                turn=rows[-1]["turn"] if rows else 0,
                commands=sum(r.get("item") == "command_execution" and r.get("event") == "item.completed"
                             for r in rows),
                minutes=round(elapsed / 60, 1), quiet_seconds=int(quiet))


def feedback(run, raw):
    data = json.loads(raw)
    rating = data.get("rating") if isinstance(data, dict) else None
    if type(rating) is not int or not 1 <= rating <= 5:
        raise ValueError('Send {"rating": 1-5, "change": "..."} on stdin')
    change = " ".join("".join(ch for ch in str(data.get("change") or "") if ch.isprintable()).split())[:500]
    report = latest(run)
    folder = records(run)
    path = folder / "feedback.md"
    old = path.read_text(encoding="utf-8") if path.exists() else "# Kagami feedback\n"
    entry = f"\n## {now()}\n\nCheck: {report['attempt'] if report else 'none'}\nRating: {rating}/5\n"
    save(path, old + entry + (f"Change that would raise it: {change}\n" if change else ""))
    return dict(feedback=str(path), rating=rating, attempt=report["attempt"] if report else None)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("verify", help="run one check (two Codex turns)")
    check.add_argument("run", help="Shogun run folder or its plan.md")
    check.add_argument("--niten", help="trusted niten.py (default $KAGAMI_NITEN, else the installed skill)")
    look = sub.add_parser("status", help="latest report and whether its PASS still holds")
    look.add_argument("run")
    look.add_argument("--niten")
    for name, text in (("progress", "activity of the running check"), ("feedback", "store a 1-5 rating from stdin")):
        sub.add_parser(name, help=text).add_argument("run")
    args = parser.parse_args(argv)
    if args.command == "verify":
        def stopped(signum, frame):
            raise ValueError("The check was stopped from outside before it finished")
        signal.signal(signal.SIGTERM, stopped)
        try:
            result = verify(shogun_run(args.run), niten_helper(args.niten))
        except Exception as exc:  # Every failure is a BLOCKED report with exit code 2.
            reason = str(exc) if isinstance(exc, (ValueError, OSError)) else f"{type(exc).__name__}: {exc}"
            out = dict(verdict="BLOCKED", route="user", reason=reason)
            if getattr(exc, "report", None):
                out["report"] = exc.report
            print(json.dumps(out, ensure_ascii=False))
            return 2
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["verdict"] == "PASS" else 1
    try:
        run = shogun_run(args.run)
        if args.command == "status":
            result = status(run, niten_helper(args.niten))
        elif args.command == "progress":
            result = progress(run)
        else:
            result = feedback(run, sys.stdin.read())
    except (OSError, KeyError, ValueError, TypeError) as exc:
        print(json.dumps(dict(error=str(exc)), ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
