"""Verify one completed Niten result in two turns of a fresh Codex thread."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parent
# Highest precedence first. Fix the earliest broken input before downstream work.
ROUTES = {
    "REQUIREMENT_CONFLICT": "user",
    "BLOCKED": "user",
    "RESEARCH_GAP": "Shinobi",
    "PLAN_DEFECT": "Shogun",
    "IMPLEMENTATION_DEFECT": "Niten",
    "PASS": "done",
}


def obj(**fields):
    return dict(type="object", properties=fields, required=list(fields), additionalProperties=False)


def array(item):
    return dict(type="array", items=item)


STRING = dict(type="string")
FIRST = obj(criteria=array(STRING))
SECOND = obj(checks=array(obj(
    id=dict(type="integer"),
    verdict=dict(type="string", enum=list(ROUTES)),
    evidence=STRING,
)))


def validate_events(events, thread):
    """Enforce the session boundary and require a completed inspection on turn two."""
    if any(not isinstance(e, dict) or not isinstance(e.get("type"), str) for e in events):
        raise ValueError("Malformed Codex event")
    started = [e["thread_id"] for e in events if e["type"] == "thread.started"]
    completed = [e for e in events if e["type"] == "turn.completed"]
    if (len(started) != 1 or not isinstance(started[0], str) or len(completed) != 1
            or events[0]["type"] != "thread.started" or events[-1]["type"] != "turn.completed"
            or any(e["type"] in {"turn.failed", "error"} for e in events)):
        raise ValueError("Incomplete Codex session")
    session = str(uuid.UUID(started[0]))
    if thread and session != thread:
        raise ValueError("Codex resumed a different thread")

    allowed = {"agent_message", "reasoning", "plan"}
    inspected = False
    for event in events:
        if "item" not in event:
            continue
        item = event["item"]
        if not isinstance(item, dict):
            raise ValueError("Malformed Codex item")
        kind = item.get("type")
        if kind in allowed:
            continue
        if not thread or kind != "command_execution":
            raise ValueError("Unexpected tools")
        if (event["type"] == "item.completed" and type(item.get("exit_code")) is int
                and item["exit_code"] == 0 and item.get("status", "completed") == "completed"):
            inspected = True
    if thread and not inspected:
        raise ValueError("No successful independent inspection")
    return session


def turn(folder, model, prompt, thread=None):
    spec, out = folder / "schema.json", folder / "answer.json"
    spec.write_text(json.dumps(SECOND if thread else FIRST), encoding="utf-8")
    out.unlink(missing_ok=True)
    cmd = ["codex", "--disable", "multi_agent", "--disable", "multi_agent_v2",
           "exec", "--sandbox", "read-only", "--ignore-user-config"]
    if thread:
        cmd.append("resume")
    cmd += ["--skip-git-repo-check", "--json", "--model", model, "-c", 'web_search="disabled"',
            "-c", 'model_reasoning_effort="max"', "--output-schema", str(spec), "-o", str(out)]
    if thread:
        cmd.append(thread)
    proc = subprocess.run(cmd + ["-"], input=prompt, cwd=folder, encoding="utf-8",
                          capture_output=True, check=True, timeout=1800)
    events = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    session = validate_events(events, thread)
    return session, json.loads(out.read_text(encoding="utf-8"))


def snapshot(run, helper):
    proc = subprocess.run([sys.executable, helper, "status", run], capture_output=True,
                          encoding="utf-8", check=True, timeout=180)
    state = json.loads(proc.stdout)
    if state["status"] != "complete" or state["changed_sources"] != []:
        raise ValueError("Niten incomplete or sources changed")

    # Match Niten's binding byte for byte. Use the same bytes for the prompts.
    review = json.loads((run / "state.json").read_text(encoding="utf-8"))["review"]["id"]
    binding = {"review": review}
    documents = {}
    for name in ("task.md", "context.md", "settings.json", "plan.md"):
        raw = (run / name).read_bytes()
        binding[name] = hashlib.sha256(raw).hexdigest()
        documents[name] = raw.decode("utf-8")
    version = hashlib.sha256(json.dumps(binding, sort_keys=True).encode()).hexdigest()[:20]
    path = run / "niten" / version / "session.json"
    session = json.loads(path.read_text(encoding="utf-8"))
    repos, final = session["repos"], session["final"]
    if (not review or session["binding"] != binding or not isinstance(repos, list)
            or not repos or not isinstance(final, dict) or set(final) != set(repos)):
        raise ValueError("Unbound result")
    return dict(version=version, repos=repos, final=final, documents=documents)


def route(criteria, checks):
    if not criteria or not isinstance(checks, list) or len(checks) != len(criteria):
        raise ValueError("Incomplete acceptance evidence")
    pending = set(range(1, len(criteria) + 1))
    verdicts = set()
    for check in checks:
        if (not isinstance(check, dict) or type(check.get("id")) is not int
                or check["id"] not in pending or not isinstance(check.get("verdict"), str)
                or check["verdict"] not in ROUTES or not isinstance(check.get("evidence"), str)
                or not check["evidence"].strip()):
            raise ValueError("Incomplete acceptance evidence")
        pending.remove(check["id"])
        verdicts.add(check["verdict"])
    return next(v for v in ROUTES if v in verdicts)


def clarifications(context):
    """Use the same level-two section convention as Shogun."""
    keep = False
    for line in context.splitlines():
        if line.startswith("## "):
            keep = line.startswith("## Clarifications")
        if keep:
            yield line


def verify(run, helper, config):
    cfg = json.loads(config.read_text(encoding="utf-8"))["solo"]
    model = cfg["model"]
    if not isinstance(model, str) or not model.strip() or cfg["kagami"] != "max":
        raise ValueError("Kagami requires an explicit model and max effort")
    before = snapshot(run, helper)
    docs = before["documents"]
    task = dict(task=docs["task.md"], clarifications=list(clarifications(docs["context.md"])))
    rules = (ROOT / "skills/kagami/SKILL.md").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        thread, data = turn(folder, model, rules + "\nFirst turn only.\n" + json.dumps(task))
        criteria = data["criteria"]
        if (not isinstance(criteria, list) or not criteria
                or not all(isinstance(c, str) and c.strip() for c in criteria)):
            raise ValueError("Missing criteria")
        info = dict(run=str(run), repos=before["repos"], plan=docs["plan.md"],
                    criteria=dict(enumerate(criteria, 1)))
        _, data = turn(folder, model, "Second turn. Inspect files now.\n" + json.dumps(info), thread)
    if snapshot(run, helper) != before:
        raise ValueError("Handoff changed during verification")
    verdict = route(criteria, data["checks"])
    # The plan version can stay the same while an implementation is repaired.
    result_hash = hashlib.sha256(json.dumps(before["final"], sort_keys=True).encode()).hexdigest()
    return dict(model=model, effort="max", version=before["version"], result_sha256=result_hash,
                thread=thread, criteria=criteria, checks=data["checks"],
                verdict=verdict, route=ROUTES[verdict])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Shogun run directory")
    parser.add_argument("--niten", type=Path, required=True, help="Trusted Niten helper")
    parser.add_argument("--config", type=Path, default=ROOT / "models.json")
    args = parser.parse_args()
    try:
        result = verify(args.run.resolve(), args.niten.resolve(), args.config)
    except (OSError, KeyError, ValueError, TypeError, subprocess.SubprocessError) as exc:
        print(json.dumps(dict(verdict="BLOCKED", route="user", reason=str(exc))))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
