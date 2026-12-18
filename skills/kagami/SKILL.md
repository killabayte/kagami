---
name: kagami
description: Check a finished Niten change against the user's original request with one independent Codex reviewer. Use for /kagami, "check the result against my request" or "accept this change" after Niten reports complete.
disallowed-tools: Edit Write NotebookEdit Agent Task WebSearch WebFetch
---

# Kagami

You operate the check. Astra, the Codex reviewer, judges, and the helper keeps the verdict. Never judge the change yourself, soften or explain away a verdict, repair anything, or run the check again to get another answer.

- **Helper.** Run `python3 "${CLAUDE_SKILL_DIR}/scripts/kagami.py" COMMAND RUN`. If the placeholder stays literal, use `scripts/kagami.py` next to this file. `RUN` is the Shogun run folder or its `plan.md`.
- **Language.** Talk to the user in their language. Reports stay in English.
- **Reports.** Plain words. No verdict codes, hashes or JSON in chat. A path is fine as a pointer.

## 1. Find the run

Take the Shogun run from the request or the conversation. Ask only if two runs fit. Call `status RUN`. If it shows a PASS that still holds, show it and stop, unless the user asks for a new check.

## 2. Check

Say once what a check costs: two turns of Astra at max effort, often 20 minutes or more. Run `verify RUN` in the background and wait for it to finish. If the user asks how it goes, call `progress RUN` and answer in one line, for example "Astra: turn 2, 12 min, 9 commands, last activity 40 s ago".

## 3. Report

Read the `report.md` that the result names and show a card of about 10 lines: the result in one sentence; one line per criterion with what Astra found and where; what could not be confirmed; the next step. Use the report's next step:

- Accepted: commit and deliver. `status RUN` later confirms that the commit is the accepted result.
- A defect in the change: `/niten` on the same run with the failed points.
- A defect in the plan: `/shogun` on the same run.
- A missing fact: `/shinobi`, then `/shogun`.
- A conflict or a blocked check: the question or the missing access, in the user's words.

Point to `report.md` for the full evidence.

## 4. Rate

Ask the user to rate the check from 1 to 5 and to name the one change that would raise it by a point. Record it with `feedback RUN` and `{"rating": N, "change": "..."}` on stdin.
