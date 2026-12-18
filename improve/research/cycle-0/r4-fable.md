# Kagami, round 4: final readiness (Fable 5.2)

I worked on copies in `r4/fable/scratch/`; the scripts are in `scratch/repro/`. No model call. The six clones are unchanged. On the copy: `make test` 47 pass (6 skipped), `make test-family` 47, `make test-callers` 23, and 47 on Python 3.14. Below, `kagami.py` is `skills/kagami/scripts/kagami.py`.

## Rounds 2 and 3: every finding is fixed

Each was run again with the real Shogun and Niten helpers (`t1` to `t4`, `t7`).

- **Evidence.** A command alone, a command that never ran, `cat` of the plan, an ignored file, a wrong quote, a `git replace` object, a dropped `-c` option and `'$X'` against `"$X"` each end BLOCKED, with no excerpt and no private marker in the report.
- **Routing.** A defect next to an unconfirmed PASS gives IMPLEMENTATION_DEFECT. A conflict in `other` carries `reason`.
- **`status`.** False after a new clarification, another Niten approval, a new decision or a changed file. True after the commit, also with the run folder committed, in a linked worktree and with two repositories.
- **Sources and records.** A late file, a folder link, an unreadable folder and a redirected pin block before any model call. Planted `.gitignore` and attempt links do no harm.
- **Process.** Kurama's own `invoke()` with a 3 s limit stops Kagami and a Codex child started by a launcher. The report gives the reason.
- **Kurama.** The unchanged engine passes 29 of 29 once `tests/provider.py` gets the K16 edit as written; 10 fail without it, as documented. The CI pins equal the clones.
- **Tests.** Removing each round-3 fix makes a test fail. Only `GIT_NO_REPLACE_OBJECTS` in `git_tree` has none.

## Findings

### 1. One inspection command with nested quotes blocks a sound change after both turns

`kagami.py:426-427` calls `shlex.split(text, posix=False)` outside the `try` at `:415-422`. That call raises "No closing quotation" on commands the first split accepts, for example `git log -S'foo "bar"' -- src/*`, `rg -n -e'probe "on"' $REPO` and `git log --format="%h '%s'" -1 -- '*.yaml'`. `ground` runs `words` on the commands Codex executed (`:462`), so nothing catches the error before `verify`.

`t6_crash.py`: a sound change, both criteria PASS with exact line citations and one confirmed command citation. Result: PASS. Add that `git log` to the commands that ran, cited by nobody: **BLOCKED, exit 2, reason "No closing quotation"**. The card shows both criteria as NOT CHECKED and the reviewer's verdicts are lost. Kurama would stop for the user with that reason. The round-3 quote fix introduced it. It never produces a wrong PASS.

Fix, four lines, tried on a copy (PASS, suite passes): catch `ValueError` at `:427` and compare the raw text as one argument. Add one such command to `TestEvidence`.

### 2. The guide's accepted example is a result the code refuses

`site/index.html:95-101` says "One verdict and one citation per criterion", cites criterion 2 only with `git diff --exit-code -- values-production.yaml`, then says "Every citation is confirmed" and shows the change accepted. `kagami.py:465` lowers a PASS that has no line citation, and `reviewer.md:9` says the same.

`t6_crash.py`, that exact answer with the command confirmed: **BLOCKED, exit 1, "no line citation"**. `README.md:49` and `:102` read the same way ("or matches a cited command"). I raised this in round 2, finding 1. The reviewer's rules were updated; the guide was not.

Fix: give criterion 2 a cited line of `values-production.yaml` and keep the diff as support, reword the heading at `:95`, and add "a PASS needs one cited line" to `README.md:49`.

### 3. Two stale claims in the improvement records

- `improve/README.md:66` says `make test-callers` runs "Kurama's suite and Shinobi's pipeline test". `Makefile:20-29` runs Shinobi's suite only. A cycle that changes the contract would record a proof that never ran.
- `improve/research/cycle-0/README.md:37` gives 282 words for the reviewer's rules. `reviewer.md` has 336. The rule "the text does not grow" starts from this number.

Fix: correct both lines.

## Not counted

- The command matcher was rewritten after the only runs with the real Codex; `live-check.md:13` describes the old one. I could not test it against a real event stream without a model call. Repeat live check 2 once.
- `status` prints `latest` on every PASS, because `kagami.py:685` compares two parsed copies by identity. `docs/integration.md:12` says it appears only for a later blocked check. Harmless.

**NO-GO** until findings 1 and 2 are fixed, about ten lines in all; with those and the two lines of finding 3 corrected it is GO, and I need no further round.
