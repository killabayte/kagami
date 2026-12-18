# Kagami, round 10: the command matcher and the deletion rule (Fable 5.2)

Copies only, in `r10/fable/scratch/`; scripts in `scratch/repro/`. No model call. The six clones are unchanged. `kagami.py` is `skills/kagami/scripts/kagami.py`.

**Confirmed.** 53 tests pass with the real Shogun and Niten; Shinobi's 23 pass. Removing a change fails a test (`mutate10.py`): nested unwrap, the display form, the repeated slash, the deletion rule three ways. Both my round-6 fixes are in. `t_matrix.py` runs 40 commands that exit 0 on a fixture with production changed and pairs their displays with 323 citations: 19,380 pairs, **0 wrong PASS** (88 for the round-6 copy).

## Findings (none blocks)

### 1. The shell-name rule has no test now

`kagami.py:434,456`. With `SHELL.fullmatch` replaced by the old name check, 53 pass, and a displayed `/usr/bin/true||/bin/sh -c '…'` confirms the inner `git diff` again. The three fixtures are nested, which `ran()` never opens. `cycle-0/README.md:100` ("each fixed with a test that fails without its fix") is false for it.

Fix, tried (`t_cover.py`): add that display as a top-level entry after `tests/test_kagami.py:138`.

### 2. The same wrapper in other quotes is refused

`kagami.py:487`, `t_e2e.py`: `bash -lc 'git diff --exit-code -- values-production.yaml'` ran, exit 0. Cited with double quotes: BLOCKED, exit 1 (PASS in the round-6 copy). It fails closed and agrees with `docs/integration.md:22`.

Do not open the citation's wrapper too: tried, 53 pass, and it gives a wrong PASS (zsh ran `$f` unsplit, cited as `sh -c`). Safe and tried (`m9`: 53 pass, 0 wrong PASS): also accept an equal top-level wrapper: same shell, flag and script. Optional.

### 3. "Every earlier case keeps its result" is not exact

`cycle-0/README.md:121`. Citing the inner command of the reviewer's own nested wrapper passed in rounds 5 to 8 and is BLOCKED now, by design. Say so.

**GO**
