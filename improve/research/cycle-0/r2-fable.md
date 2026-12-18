# Kagami, round 2: blocking defects (Fable 5.2)

NO-GO. Six findings, all reproduced; the first two let a wrong PASS through. I worked on copies in `r2/fable/scratch/`; the scripts are in `scratch/repro/`. On the copy the three suites pass (37, 23, 29). No model call. Line numbers without a file are `skills/kagami/scripts/kagami.py`.

## 1. A command citation confirms almost anything; the round-1 false PASS still passes

`:357` compares the command only when the quote is empty, `bare()` (`:331`) makes that a substring test, and command output is never limited to the result as `lines` are (`:316`).

`r1_evidence.py`, real Shogun and Niten, planted defect (production also changed). Each run: PASS, exit 0.

- A. Turn 2 runs only `true`; both checks cite `{"command": "true", "quote": ""}`.
- B. Only `cat values.yaml` ran; check 2 cites `git diff --exit-code -- values-production.yaml` with the quote `readinessProbe`. The cited command never ran.
- C. `cat RUN/plan.md` with a quote from the plan. The same text as a `lines` citation is refused.
- D. The cited command is `a`.

Fix, three lines, tried on a copy: drop `quote or` at `:357`; count only confirmed `lines` citations (`:346`, `:354`), so a PASS needs one confirmed line citation and a command only supports it. A to D become BLOCKED, Shinobi's 23 and Kurama's 29 tests pass, and only `test_confirmed_pass` changes. Say it in `reviewer.md:9` and in the guide's second example.

## 2. `status` says a PASS holds for a request the check never saw

`:541-551` compares trees and Niten's final snapshot. The report stores `version` and `request`; nothing compares them.

`r6_request.py`: PASS; add the clarification "Also add a liveness probe to staging"; Shogun reviews again; Niten completes the new version without a file change. `status` prints `holds: true`, "The working tree is still the accepted result." `SKILL.md:17` then tells Claude to show it and stop.

Two more in the same command (`r4_status.py`):

- After a PASS and the commit, one more `verify` is blocked before any model call and becomes the latest report (`:519-523`). `status` then prints `holds: false` for the accepted commit.
- A commit made with `git add -A` includes the run folder. Shogun does not ignore it, and Niten's tree leaves it out (`snapshot.py:41`), so `status` says "The result changed after the check."

Fix: require the current `request` (both paths) and `version` (snapshot path) to equal the report's; take the newest PASS, not the newest report; compare `HEAD` without the run folder, or name that folder in the README, the skill and the note.

## 3. An unconfirmed PASS outranks a real defect, and the reviewer does not know the rules that lower it

`ground` turns the PASS into BLOCKED (`:361-363`); `route` ranks BLOCKED above PLAN_DEFECT and IMPLEMENTATION_DEFECT (`:386`).

`r8_route.py`: check 2 is IMPLEMENTATION_DEFECT with an exact citation; check 1 is a PASS with two citations, one off by a line. Result: BLOCKED, route `user`, "Restore the missing evidence or access, then check again." Kurama stops for the user (`engine.py:322`) instead of repairing. A new check costs two turns and cannot change the defect.

`reviewer.md:9` says "a PASS without one it can confirm"; the code needs every citation confirmed. Nothing says that repositories are numbered from 1 (`:492` sends a JSON list) or that a path must be relative: `repo: 0` and an absolute path inside the repository are refused (`:308-310`, `r2_strict.py`). I could not measure how often Astra does this without a model call.

Fix: a row with `reviewer_verdict` decides the verdict only when no reviewer defect exists. One sentence in `reviewer.md`: numbered from 1, relative paths, every citation exact. Accept an absolute path inside the cited repository.

## 4. The deadline does not hold when Codex runs behind a launcher

`:206` kills the direct child only. The loop at `:212` waits until every holder of the pipe exits.

`r3_process.py`: a two-line `sh` launcher that starts the binary as a child, budget 2 s. `turn` returns after 20.3 s. The npm package starts the native binary the same way (from its source as I know it; not run here). A launcher that uses `exec`, as on this machine, is not affected. With such a launcher Kagami outlives its 3,300 s, and Kurama's 3,600 s limit ends it without a report.

Also `:210`: when Codex exits before it reads a prompt larger than the pipe buffer (200 KB in the test), the reason is "[Errno 32] Broken pipe" and Codex's own message is lost.

Fix: `start_new_session=True`; `os.killpg` in the timer and in `finally`; a SIGTERM handler that raises, so Kurama's group kill still reaches Codex. Catch `BrokenPipeError` and go on to the return-code branch. Add the launcher to `test_deadline`.

## 5. Three claims about CI and the suites are false

- `ci.yml:59` and `docs/integration.md:65` pin Kurama 1b0da77. That commit fails 10 of its 29 tests against this Kagami ("Codex ran no successful inspection command"). K16 must merge in Kurama first. Its double also passes against Kagami 3b224d9 (checked), so that order works. Then move both pins.
- `ci.yml:72`: `make test-family 2>&1 | tee family.log` runs under the default `bash -e`, without `pipefail`. With five failing family tests the step returned 0. Add `set -o pipefail`.
- `README.md:120` says no suite needs model credits. With `KAGAMI_CODEX` exported, a documented setting, `make test-callers` started that launcher 12 times from Kurama's suite with `--model gpt-6.3-astra` and `max` effort. Kurama's tests inherit the environment, and `musubi/clients.py:110` drops `NITEN_CODEX` only. Unset the `KAGAMI_*` variables in `Makefile:22` and record an idea for Kurama.

## 6. A folder of sources linked in after Niten's start still passes

`:280` skips every entry for which `is_dir()` is true, and `rglob` does not enter a linked folder.

`r7_sources.py`: `RUN/sources/extra` links to a folder that holds `rule.md`. Result: PASS, exit 0. Shogun's own `status` refuses that entry, so no review covered it. A late file, a nested file, a dangling link and a repointed link are all blocked as intended.

Fix: `if p.is_symlink() or not p.is_dir()`.

## Verdict

**NO-GO** until 1, 2, 3 and 5 are fixed. 4 and 6 are a few lines each and should go in the same change.

Checked without a finding: Shinobi's contract and its copied mock, `--config`, exit codes and stdout; CRLF files, tabs, Unicode whitespace and U+2028 in cited lines; multi-repository runs with the run outside both; `RUN/kagami/` stays out of Git and leaves Niten's and Shogun's status unchanged; `feedback` and `progress`; a 20 MB event and 5 MB of stderr; Python 3.9.
