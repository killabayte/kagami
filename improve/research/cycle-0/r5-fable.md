# Kagami, round 5: final readiness (Fable 5.2)

I worked on copies in `r5/fable/scratch/`; the scripts are in `scratch/repro/`. No model call. The six clones are unchanged. On the copy: `make test` 49 pass (7 skipped), `make test-family` 49 (also on Python 3.14), `make test-callers` 23. Below, `kagami.py` is `skills/kagami/scripts/kagami.py`.

## Round 4: every finding is fixed

Each was run again through the CLI with the real Shogun and Niten helpers (`t9`, `t10`, `t6`).

- **Astra 1.** A source that Git ignores blocks before turn 1. Tracked, untracked and deleted sources still pass. An ignored source that returns after a PASS turns `status` false.
- **Astra 2.** `"$prefix"production.yaml` against `"$prefix" production.yaml`: BLOCKED. The same text: PASS.
- **Astra 3.** A rejected line citation of an ignored file: the marker is in no reply, `report.json` or `report.md`.
- **Astra 4.** `"a b"` against `"a  b"`: BLOCKED. Exact: PASS.
- **Fable 1 to 3.** A nested-quote command no longer ends the check. The guide's example cites a line per criterion. Both records are corrected (348 and 407 words, measured).
- **Rounds 2 and 3.** `t1` to `t8` give the same results as in round 4.
- **Tests.** Removing each round-4 fix makes a test fail, eight of eight.
- **Kurama.** Unchanged 1b0da77: 10 of 29 fail, as documented. With the K16 edit to `tests/provider.py` only: 29 of 29. The CI pins equal the clones.

## Finding

### 1. A command citation still carries text from an ignored file into the report and Kurama's repair prompt, and the contract says it cannot

`docs/integration.md:22` ends: "so text from an ignored file never reaches the report or a caller". `kagami.py:469-470` clears a command citation's quote only when the citation is not confirmed. A confirmed one keeps whatever the command printed. `kagami.py:464-466` leaves the loop for a citation with an empty command before any clearing, so that quote stays too; `cycle-0/README.md:70` says "every unconfirmed citation".

`t11_marker.py`: an ignored `notes.local` holds `readinessProbe: MARKER`. The reviewer ran `grep -rn readinessProbe .`, whose output lists that file, and cited the command with that output line as the quote. Every line citation is exact.

- PASS, exit 0: `MARKER` is in the reply and in `report.json`.
- IMPLEMENTATION_DEFECT: the same.
- Empty command with the quote: the same.
- Control, a command that never ran: nowhere.

Through Kurama's unchanged engine (`musubi/` untouched, test double only): `MARKER` is in the second Claude work prompt, by `engine.py:313` and `clients.py:199`.

This needs no dishonest reviewer. `grep -r` prints ignored files, and the reviewer cannot see which lines Git ignores. It is round 4's Astra finding 3 on the neighbouring field.

Fix, four lines, tried on a copy (suite 49 pass, `MARKER` nowhere in all four cases): in `ground`, blank `quote` on the malformed branch and after every command citation is checked. The card never shows that quote. `evidence` is free text that no script can filter, so end `integration.md:22` with what holds: Kagami stores no command output and no quote it could not confirm; `evidence` is the reviewer's own words.

## Not counted

- A reviewer that runs `sh -c '…'` itself and copies it exactly is BLOCKED on a sound change (`t13`): `kagami.py:437-439` unwraps the cited command once more than the executed one. Round 4 had it too, and three live checks did not meet it. Loop the unwrap.
- `GIT_NO_REPLACE_OBJECTS` in `git_tree` and the `latest` fix have no test.

**NO-GO** as it stands, for finding 1 alone; with that fix it is GO, and I need no further round.
