## Round 4 — four blocking defects

Reproduced with real Shogun and Niten helpers, disposable Git repositories and simulated model clients. Kagami’s 47 family tests and Shinobi’s 23 tests passed. No paid calls were made.

Below, `kagami.py` means `skills/kagami/scripts/kagami.py`.

### 1. A changed Shogun source can leave a stale PASS valid

**`kagami.py:320–334,696–709` · `niten.py:90–95,107–116`**

I registered a Git-ignored `local-policy.md` inside the implementation repository as a Shogun source. The task required following that policy. It initially required the staging probe, and Kagami returned PASS.

I changed the policy to require staging to remain disabled.

- Shogun returned `draft`.
- Niten returned `complete`, with `changed_sources: []`.
- Kagami returned `holds: true`. Fresh verification also returned **PASS**, with the original `result_sha256`.

Niten classifies the source as an `implementation_file` and pins only its path. Git excludes its contents from the accepted tree. Neither mechanism detects the change.

**Smallest fix:** Require every `implementation_file` source to belong to an accepted working tree, or verify its contents against Shogun’s reviewed source digest. Apply the same rule to `verify` and `status`.

### 2. Different shell commands still establish the same evidence

**`kagami.py:411–437,460–464`**

I changed `values-production.yaml` despite the staging-only requirement and set `prefix=values-`.

The executed command exited 0:

```sh
git diff --exit-code -- "$prefix" production.yaml
```

The cited command exited 1:

```sh
git diff --exit-code -- "$prefix"production.yaml
```

The first checks two nonexistent paths. The second checks the changed production file. `shlex.split(..., posix=False)` produces identical tokens for both.

With a confirmed production line citation, Kagami returned **PASS**, exit 0.

**Smallest fix:** When shell expansion or adjacent quoted fragments are present, preserve the exact unwrapped command text, including argument boundaries. Avoid the non-POSIX token comparison.

### 3. Rejected citations still disclose ignored file contents to Kurama

**`kagami.py:446–455,627–632` · `kurama/musubi/clients.py:188–199`**

I reproduced this through Kurama’s unchanged engine with a simulated reviewer reporting `IMPLEMENTATION_DEFECT` and citing an ignored `.env`.

Kagami correctly rejected the citation and returned an empty `excerpt`. However, it retained the reviewer-supplied `quote` containing the disposable private marker.

I confirmed that the marker appeared in both `report.json` and the next Claude repair prompt. The rejected citation therefore still supplies private text to another provider.

**Smallest fix:** Clear the submitted `quote` on every unconfirmed citation before saving or returning the report. Retain the location and rejection reason.

### 4. Whitespace normalization confirms nonexistent literal values

**`kagami.py:80–81,399–403,461–464`**

The request required preserving the literal YAML label `"a b"` with one space. I changed it to `"a  b"` with two spaces.

The simulated reviewer cited `label: "a b"` in both the file and command output. Neither contained that literal. Kagami nevertheless returned **PASS**, and its own excerpt showed the two-space value.

`flat()` collapses whitespace inside quoted values, changing their meaning.

**Smallest fix:** Match exact quote substrings against the cited lines and command output, allowing only line-ending normalization. Reserve whitespace collapsing for display.

**NO-GO**