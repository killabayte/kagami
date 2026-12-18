#!/usr/bin/env python3
"""Simulated Codex for a Kagami check. Shinobi's integration test copies this file as its codex command."""
import json,sys
from pathlib import Path
args=sys.argv
prompt=sys.stdin.read()
thread="00000000-0000-0000-0000-000000000001"
assert "gpt-6.3-astra" in args and 'model_reasoning_effort="max"' in args
print(json.dumps(dict(type="thread.started",thread_id=thread)))
print(json.dumps(dict(type="turn.started")))
if "resume" in args:
    assert thread==args[-2] and "Stage 1" in prompt
    print(json.dumps(dict(type="item.completed",item=dict(id="item_1",type="command_execution",command="cat values.yaml",
                                                         aggregated_output="",exit_code=0,status="completed"))))
    cite=dict(repo=1,path="values.yaml",start=1,end=1,quote="")
    line=(Path(json.loads(prompt.split("\n",1)[1])["repos"]["1"])/"values.yaml").read_text().split("\n")[0]
    cite["quote"]=line.strip()
    result=dict(checks=[dict(id=1,verdict="PASS",evidence="fixture values.yaml:1",lines=[cite])],other=[])
else:
    assert "Keep staging in scope" in prompt and "Stage 1" not in prompt
    result=dict(criteria=["Verify probes"])
Path(args[args.index("-o")+1]).write_text(json.dumps(result))
print(json.dumps(dict(type="turn.completed",usage=dict(input_tokens=10,output_tokens=5))))
