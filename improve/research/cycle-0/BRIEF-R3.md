# Kagami: expert brief, round 3 (final readiness)

## Context

Round 2 (`BRIEF-R2.md`, `r2-astra.md`, `r2-fable.md` in this folder) ended NO-GO from both reviewers. `README.md` in this folder, section "Round 2", lists how each finding was fixed. The fixed result is in the working tree of the `kagami` clone in your folder, uncommitted on top of 3b224d9 (`git status`, `git diff HEAD`, and the new files).

One decision changed scope since round 2: the owner will make every Kurama change later, in one pass. The `kurama` clone is therefore unchanged (1b0da77). Kagami's `make test-callers` and CI run Shinobi's suite only, and K16 in `improve/IDEAS.md` records the change Kurama's test double needs. Kurama's real engine must keep working with this Kagami without a change; its tests are not expected to pass until K16.

`make test`, `make test-family` (real Shogun and Niten) and `make test-callers` pass from the `kagami` clone with `FAMILY=..`.

## Your task

Work alone; do not read the other expert's round-3 output. Change nothing in the clones; copy what you need into a scratch folder inside your working folder. Make no paid model call.

Decide whether this change is ready to merge. Report only blocking defects: a wrong PASS, a blocked sound change, a broken contract with Shogun, Niten or Shinobi, a break in Kurama's real engine (not its test double), a private-data leak, or a false documented claim. First check that each round-2 finding is really fixed, including your own, then look for defects the fixes introduced. Reproduce each one or cite `file:line`.

## Output

At most five findings, most severe first: the defect, the reproduction or `file:line`, the smallest fix. Then one line: **GO** or **NO-GO**. Under 800 words.
