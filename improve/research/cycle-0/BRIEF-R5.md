# Kagami: expert brief, round 5 (final readiness)

## Context

Round 4 ended NO-GO from both reviewers (`r4-astra.md`, `r4-fable.md` in this folder). `README.md` in this folder, section "Round 4", lists how each finding was fixed, and `live-check.md` records a third check with the real Codex after the matcher changed. The fixed result is in the working tree of the `kagami` clone in your folder, uncommitted on top of 3b224d9 (`git status`, `git diff HEAD`, and the new files).

Scope, unchanged: every Kurama change waits for one later pass. The `kurama` clone is unchanged (1b0da77); Kagami's `make test-callers` and CI run Shinobi's suite only, and K16 in `improve/IDEAS.md` records the change Kurama's test double needs. Kurama's real engine must keep working with this Kagami without a change.

`make test`, `make test-family` (real Shogun and Niten) and `make test-callers` pass from the `kagami` clone with `FAMILY=..`.

## Your task

Work alone; do not read the other expert's round-5 output. Change nothing in the clones; copy what you need into a scratch folder inside your working folder. Make no paid model call. Use invented, harmless fixture text; for a question about data reaching a report, reason from `file:line` and a plain marker word such as `MARKER`.

Decide whether this change is ready to merge. Report only blocking defects: a wrong PASS, a blocked sound change, a broken contract with Shogun, Niten or Shinobi, a break in Kurama's real engine (not its test double), data from an ignored file reaching a report, or a false documented claim. First check that each round-4 finding is really fixed, then look for defects the fixes introduced. Reproduce each one or cite `file:line`. A defect that needs someone with write access to the user's own repositories or Git configuration is not blocking unless it gives a PASS for a result that does not meet the request.

## Output

At most five findings, most severe first: the defect, the reproduction or `file:line`, the smallest fix. Then one line: **GO** or **NO-GO**. Under 600 words.
