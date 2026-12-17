#!/usr/bin/env python3
import json,sys
from pathlib import Path
args=sys.argv
prompt=sys.stdin.read()
thread="00000000-0000-0000-0000-000000000001"
assert "gpt-6.3-astra" in args and 'model_reasoning_effort="max"' in args
print(json.dumps(dict(type="thread.started",thread_id=thread)))
if "resume" in args:
    assert thread==args[-2] and "Stage 1" in prompt
    print(json.dumps(dict(type="item.completed",item={"type":"command_execution","exit_code":0})))
    result=dict(checks=[dict(id=1,verdict="PASS",evidence="fixture values.yaml:2")])
else:
    assert "Keep staging in scope" in prompt and "Stage 1" not in prompt
    result=dict(criteria=["Verify probes"])
Path(args[args.index("-o")+1]).write_text(json.dumps(result))
print(json.dumps(dict(type="turn.completed")))
