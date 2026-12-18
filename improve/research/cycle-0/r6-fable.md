# Kagami, round 6: the round-5 fixes (Fable 5.2)

I worked on copies in `r6/fable/scratch/`; the scripts are in `scratch/repro/`. No model call. The six clones are unchanged. Below, `kagami.py` is `skills/kagami/scripts/kagami.py`.

Every round-5 finding gives the fixed result through the CLI with the real Shogun and Niten helpers (`t1_loop.py`, `t2_sources.py`, `t3_quotes.py`): Astra 1 to 5, my finding, and the nested `sh -c` note. Removing each fix fails a test, 11 of 11 (`mutate6.py`). Suite: 51 pass. No caller reads a command `quote`.

## Findings

### 1. The looped shell unwrap reopens Astra's r5-1 (new in round 5)

`kagami.py:444` takes any word that ends in `/sh` for a shell wrapper, on every pass of the new loop. `t1_loop.py`: production changed against the request; the reviewer cites `git diff --exit-code -- values-production.yaml`; what ran is

```sh
/bin/zsh -lc "true||/bin/sh -c 'git diff --exit-code -- values-production.yaml'"
```

It exits 0 and never runs Git. Kagami: **PASS, exit 0**, `holds: true`. `#/sh -c '…'` and `true</bin/sh -c '…'` do the same. The code at the start of round 5: BLOCKED. Astra's own form is BLOCKED now. `README.md:102` ("as written") and `cycle-0/README.md:86` ("anything with shell operators stays as written") are false for it.

Fix, one line, tried (51 pass, all three forms BLOCKED, an honest nested `sh -c` still confirmed): match the shell word as the program path is matched, `re.fullmatch(r"(?:(?:/[\w.+-]+)*/)?(?:bash|zsh|sh)", args[0])`, and add the case to `test_unconfirmed_pass_is_blocked`.

### 2. The deleted-source rule asks the last commit, not Niten's baseline

`kagami.py:344-346`, `t2_sources.py`:

- **d.** The last commit tracks `local-policy.md`; before Niten started, the user untracked and ignored it without a commit. Present: BLOCKED. Deleted: **PASS, exit 0**, `holds: true`. Niten's baseline and final trees never held it, so no review saw it go. This is Astra's r5-2 under one precondition, and `docs/integration.md:54` ("vanish unseen, and Kagami refuses it") is false for it.
- **c.** An untracked, not ignored source that the reviewed change deletes: BLOCKED, exit 2 (PASS before round 5), although Niten's baseline held it and its final review saw the deletion.

Fix, one line, tried (ignored BLOCKED, tracked PASS, c PASS, d BLOCKED, 51 pass): read the second tree from `session["baseline"]` (`work`) instead of `final` (`head`). Narrow; I do not block on it alone.

**NO-GO** as it stands, for finding 1 alone. With its one-line fix and test it is **GO**; finding 2 fits the same commit.
