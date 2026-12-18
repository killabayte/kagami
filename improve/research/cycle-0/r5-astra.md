### 1. A command that never ran can still establish PASS

`skills/kagami/scripts/kagami.py:428,432–444,468–470`

I changed production despite the staging-only requirement. The simulated reviewer supplied a confirmed production line citation and cited `git diff --exit-code -- values-production.yaml`, which exits 1.

The command actually executed was:

```sh
/usr/bin/true||/usr/bin/git diff --exit-code -- values-production.yaml
```

It exits 0 without running Git. `PROGRAM` consumes everything through the last slash, making both commands identical. Kagami returned **PASS, exit 0**, and `status` returned `holds: true`.

**Smallest fix:** Strip only a simple absolute executable path. Preserve the raw command whenever the matched prefix contains shell operators.

### 2. Deleting an ignored Shogun source bypasses the new check

`kagami.py:326–342` · `niten.py:90–95,107–116`

I registered an ignored `local-policy.md` that the request explicitly required preserving. While present, it correctly blocked verification. After deleting it, Shogun reported `needs_input`, Niten reported `complete` with no changed sources, and Kagami returned **PASS** and `holds: true`.

The dangling source link still resolves to its pinned pathname. Line 337 skips the missing target entirely.

**Smallest fix:** Require proof of a tracked deletion in Niten’s baseline and final trees before exempting a missing implementation source.

### 3. Ignored file contents can still reach reports and Kurama

`kagami.py:463–471,571–574,634–639` · `kurama/musubi/clients.py:188–199`

A successful `cat local.yaml` whose output contains `MARKER` confirms that command quote even when Git ignores `local.yaml`. The quote survives in `report.json` and the complete verifier response passed into Kurama’s repair prompt. An empty command also bypasses quote clearing at lines 464–466.

This contradicts `docs/integration.md:22`.

**Smallest fix:** Discard raw command-output quotes after validation, including malformed citations. Retain confirmation status and rejection reasons.

### 4. Indentation-sensitive evidence produces a wrong PASS

`kagami.py:415–416,468–469`

I required `readinessProbe` under `staging`, then placed it at the YAML root. The reviewer quoted `"  readinessProbe: true"` for both the file and command output. Neither contained the indented text.

Kagami returned **PASS** because `.strip()` removed the decisive indentation.

**Smallest fix:** Preserve quote whitespace during comparison. Use stripping only to reject blank line citations.

### 5. Repository order blocks a valid submodule change

`kagami.py:339–342` · `niten/README.md:40`

With a registered source inside a submodule and both repositories approved by Niten, parent-first registration returned **BLOCKED, exit 2**. Reversing registration returned PASS.

Kagami selects the first enclosing repository, whose tree contains only the submodule Git link.

**Smallest fix:** Select the deepest enclosing repository.

**NO-GO**