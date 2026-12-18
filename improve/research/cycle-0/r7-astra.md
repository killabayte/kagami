All three round-6 findings are fixed. I reproduced each before and after the patch with real Shogun and Niten helpers and simulated reviewers.

### 1. An unreviewed source deletion now gets PASS

`kagami.py:345–348,378` · Niten `snapshot.py:65–69`

I registered an untracked `policy.md` that the request required preserving. Before Niten started, I used `git replace` to substitute the baseline tree with the committed tree lacking that file. I then deleted it.

Niten’s final `changes.patch` omitted the deletion. Kagami ignores replacement objects when reading the baseline, so it credited a deletion Niten never showed. Before the patch **BLOCKED**. Afterward **PASS**, `holds: true`.

**Smallest fix:** Set `GIT_NO_REPLACE_OBJECTS=1` when Niten generates review patches. I confirmed this restores the deletion. Require fresh review for affected sessions.

### 2. A valid shell wrapper blocks a sound change

`kagami.py:434,446`

`/bin//sh -c 'git diff --exit-code -- values-production.yaml'` succeeded with production unchanged. Citing the inner command previously passed and now returns **BLOCKED**.

**Smallest fix:** Allow repeated path separators in `SHELL`. I confirmed this preserves rejection of all three invalid wrappers.

### 3. Regression coverage is overstated

`cycle-0/README.md:97` · `tests/test_kagami.py:753–766`

Both source tests still pass when the deletion rule accepts either baseline or HEAD. That mutation restores round-6 finding 2, which I reproduced.

**Smallest fix:** Add the committed, subsequently untracked and ignored source fixture and require BLOCKED after deletion.

**NO-GO**