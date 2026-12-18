### 1. A Git command that never ran still establishes PASS

`kagami.py:443–446,478–479`

I changed production despite the staging-only requirement. The simulated reviewer supplied a confirmed production line citation.

Executed command, inside the outer `/bin/sh -c` wrapper:

```sh
/usr/bin/true||/bin/sh -c 'git diff --exit-code -- values-production.yaml'
```

Cited command:

```sh
git diff --exit-code -- values-production.yaml
```

The executed command exits 0 without running Git. The cited command independently exits 1. Kagami returned **PASS** and `holds: true`.

The new recursive unwrap accepts `/usr/bin/true||/bin/sh` because `Path(args[0]).name` is `sh`.

**Smallest fix:** At every unwrap, require a bare supported shell name or a plain absolute executable path matching `PROGRAM.fullmatch()`.

### 2. Deleting an ignored source still produces a wrong PASS

`kagami.py:344–346` · `niten.py:372–379`

I committed `policy.md`, removed it from the index with `git rm --cached`, ignored it and registered its replacement containing `MARKER`. The request required preserving that local file.

Niten’s starting and final working trees both omitted it. Its review patch contained no deletion. After deleting the file, Shogun reported `needs_input`, Niten reported `complete`, and Kagami returned **PASS** and `holds: true`.

The historical commit proves nothing about the registered file’s presence when implementation began.

**Smallest fix:** Require a regular file in `session["baseline"][repo]["work"]` and its absence from the accepted working tree.

### 3. A reviewed source deletion blocks a sound change

`kagami.py:344–346` · `snapshot.py:42–57,61–76`

I registered a newly created, nonignored `policy.md` and explicitly requested its removal after applying it. Niten captured it in its starting working tree, reviewed its deletion in `changes.patch` and reported `complete`.

Kagami returned **BLOCKED** because `HEAD` lacked the file. I reproduced this with both staged and untracked starting files.

**Smallest fix:** Use the same baseline-to-final working-tree comparison as finding 2. Add regression tests for both directions.

**NO-GO**