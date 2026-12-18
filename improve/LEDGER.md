# Ledger

One entry per cycle, including `no change`, `inconclusive` and discarded candidates. Append at the end. Never edit an earlier entry. Write counts and causes in your own words; never copy text, IDs or names from a real run.

```markdown
## Cycle N, YYYY-MM-DD: <the change in a few words> (merged | discarded | inconclusive | no change)
Evidence: kagami <commit>; <n> checks read: <n> PASS, <n> failed, <n> blocked; <n> wrong PASS; <n> wrong failures; <n> PASS lowered by the evidence check; <n> ratings, median <x>; ideas used: <IDs>.
Earlier cycles: cycle <n> (#<pull request>) merged | discarded (<the owner's reason>) | inconclusive; field check: <figure> was <x>, is now <y>.
Cause: <your words>, seen in <n> checks.
Change: <files, one sentence>. Words the models read: <before> -> <after>.
Prediction: <test, case or figure; direction; what must not get worse; what would disprove it>.
Proof: <test name; replay labels and results; sibling suites; Niten's final review>.
Result: <prediction true or false; decision>.
Turns: <Codex turns, failed ones included>.
Field check to do: after <n> checks on the new version, expect <figure> to be <y>.
```

## Cycle 0, 2026-12-17: alignment with the family, and a design review (merged)
Evidence: kagami 3b224d9; no real checks read; 15 offline tests and a 190-line helper before; after: 16 offline tests, 4 family tests with real Shogun and Niten, Shinobi's suite, a 735-line helper, and six live checks with the real Codex; Kurama's suite waits for its test double (K16).
Earlier cycles: none.
Cause: two independent reviews of the helper, the reviewer's rules, the tests and every sibling contract (Fable 5.2 and Astra 6.3, `xhigh`), then review rounds on the merged result for blocking defects only.
Change: README, guide, cover, license, CI, Makefile, installer, `/kagami` skill and `improve/` in the family's form; the helper moved to `skills/kagami/scripts/kagami.py` behind the same `verify.py`; K1 to K4, K6, K9 and K10 applied; `models.json` removed. Words the models read: 174 -> see `research/cycle-0/README.md`.
Prediction: none.
Proof: `make test`, `make test-family`, `make test-callers`; the review rounds are in `research/cycle-0/`.
Result: ideas K1 to K18 recorded in `IDEAS.md`.
Turns: 0 inside Kagami; the reviews ran outside it.
Field check to do: after five real checks, every check has a report and a rating, no PASS was lowered for a citation that existed, and no check was blocked by a Codex event that carries no tool.

## Kurama follow-up · 2026-12-18 (candidate)

K9 and K16 on a686267. Drop the profile file after Kurama switched to the environment. All 19 family tests and both callers passed. Kurama cac8011 also addresses K13 and its part of K14. Move the branch pin after merge. K7 awaits measurement. No live calls.
