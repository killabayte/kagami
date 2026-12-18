# Live check, cycle 0

Kagami checks with the real Codex CLI (0.178.0-alpha.5), `gpt-6.3-astra` at `max`, on the invented case of `tests/test_kagami.py` (`FamilyTest`): a real reviewed Shogun run and a completed Niten result, with simulated Shogun and Niten reviewers. No project data was involved.

| Check | Fixture | Result | Time | Output tokens (turn 1, turn 2) |
| --- | --- | --- | --- | --- |
| 1 | One shared `values.yaml` changed; production has its own file | BLOCKED by the reviewer: nothing in the fixture showed how staging and production read the shared file | 77 s | 392, 2,913 |
| 2 | `values-staging.yaml` changed; `values-production.yaml` unchanged | PASS, every citation confirmed by Kagami | 34 s | 161, 1,134 |
| 3 | Check 2's case again, after round 4 made quote and command matching exact | PASS, every line and command citation confirmed | 37 s | 178, 1,094 |
| 4 | The same case after round 8 changed how nested shell wrappers unwrap | PASS, every line and command citation confirmed | 32 s | 248, 931 |
| 5 | The same case after round 9 replaced unwrapping with display-or-script matching | PASS, every line and command citation confirmed | 37 s | 238, 1,139 |
| 6 | The same case after the simplification: line citations only | PASS, both line citations confirmed, 4 read-only commands | 44 s | 190, 1,379 |

What the checks showed:

- The event stream holds `thread.started` and `turn.started` in both turns, `item.started` and `item.completed` for each `command_execution` (41 commands in check 1), `agent_message`, and `turn.completed` with token counts. No warning item appeared. `validate_events` accepted both streams.
- Codex reports commands with the full path of the binary and extra flags, for example `/Library/Developer/CommandLineTools/usr/bin/git --no-optional-locks -c core.fsmonitor=false diff ...`. Command citations still matched, because Kagami compares commands without spaces and quotes and accepts a quote found in the output.
- In check 1 Astra numbered the repositories from 0, so every line citation failed as "no such repository", and it wrote numbers into the criteria. The turn-2 prompt now sends `repos` numbered from 1, and the rules say so and ask for criteria without numbers. Check 2 ran after that fix.
- Multi-line quotes worked: Kagami compares quotes and cited lines with whitespace collapsed.

Check 3 ran after round 4, because the matcher changed after the first two checks (Fable's round-4 note). Astra again quoted multi-line text with exact line breaks and `git` output with its tab, and cited commands in the form Codex reported them, so exact matching confirmed every citation. Whitespace collapsing is no longer needed and is no longer done.

Check 6 ran after command citations were removed. Astra still inspected with read-only commands and cited one line range per criterion; the report has no `commands` field.
