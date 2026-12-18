# Kagami: expert brief, round 7 (Astra's confirmation)

## Context

Round 6 (`r6-astra.md`, `r6-fable.md` in this folder) found the same two defects from both reviewers, plus a third from Astra. `README.md` in this folder, section "Round 6", lists the fixes. Fable is GO with them. Everything since the start of round 6 is in `round6-changes.patch` in your working folder; the full result is in the working tree of the `kagami` clone, uncommitted on top of 3b224d9.

`make test`, `make test-family` (real Shogun and Niten) and `make test-callers` pass from the `kagami` clone with `FAMILY=..`.

## Your task

Work alone. Change nothing in the clones; use a scratch folder inside your working folder. Make no paid model call. Use harmless invented fixtures and the plain word `MARKER` for any text that must not reach a report.

Check only the changes in `round6-changes.patch`: is each of your three round-6 findings fixed, and did these changes introduce a defect that gives a wrong PASS, blocks a sound change, breaks the contract with Shogun, Niten or Shinobi, or makes a documented claim false? Do not repeat earlier rounds. Reproduce each finding or cite `file:line`.

## Output

At most three findings: the defect, the reproduction or `file:line`, the smallest fix. Then one line: **GO** or **NO-GO**. Under 300 words.
