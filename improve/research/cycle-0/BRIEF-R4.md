# Kagami: expert brief, round 4 (final readiness)

## Context

Rounds 2 and 3 ended NO-GO (`r2-astra.md`, `r2-fable.md`, `r3-astra.md` in this folder; Fable's round-3 run was stopped before it reported). `README.md` in this folder, sections "Round 2" and "Round 3", lists how each finding was fixed. The fixed result is in the working tree of the `kagami` clone in your folder, uncommitted on top of 3b224d9 (`git status`, `git diff HEAD`, and the new files).

Scope, unchanged since round 3: the owner will make every Kurama change later, in one pass. The `kurama` clone is unchanged (1b0da77). Kagami's `make test-callers` and CI run Shinobi's suite only, and K16 in `improve/IDEAS.md` records the change Kurama's test double needs. Kurama's real engine must keep working with this Kagami without a change; its tests are not expected to pass until K16.

`make test`, `make test-family` (real Shogun and Niten) and `make test-callers` pass from the `kagami` clone with `FAMILY=..`.

## Your task

Work alone; do not read the other expert's round-4 output. Change nothing in the clones; copy what you need into a scratch folder inside your working folder. Make no paid model call.

Decide whether this change is ready to merge. Report only blocking defects: a wrong PASS, a blocked sound change, a broken contract with Shogun, Niten or Shinobi, a break in Kurama's real engine (not its test double), a private-data leak, or a false documented claim. First check that each round-2 and round-3 finding is really fixed, then look for defects the fixes introduced. Reproduce each one or cite `file:line`. A defect that needs an attacker with write access to the user's own repositories or Git configuration is not blocking unless it makes Kagami leak data or report a PASS for a result that does not meet the request.

## Output

At most five findings, most severe first: the defect, the reproduction or `file:line`, the smallest fix. Then one line: **GO** or **NO-GO**. Under 800 words.
