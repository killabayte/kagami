## Round 2 — six blocking defects

Reproduced with disposable Git repositories, real Shogun and Niten helpers, and simulated model clients. The family suite passed 37 tests, Shinobi passed 23 and Kurama passed 29 with its updated double. No paid calls were made. All six original clones remain untouched.

Below, `kagami.py` means `skills/kagami/scripts/kagami.py`.

### 1. Ignored files can establish a PASS and leak private data

**`kagami.py:305–327,344–349`**

`read_lines` checks filesystem containment but never establishes membership in Niten’s accepted working tree.

I added an ignored `local.yaml` after final approval and cited it. Verification returned PASS with the original `result_sha256`.

Worse, a citation of an ignored `.env` with an **incorrect quote** still copied its contents into `excerpt`. With a simulated `IMPLEMENTATION_DEFECT`, I confirmed that Kurama forwarded the disposable private marker into its next Claude repair prompt (`kurama/musubi/clients.py:188–199`).

**Smallest fix:** Resolve citations against regular-file blobs in Niten’s accepted `work` tree, using its private Git object store. This preserves legitimate new files. Never return an excerpt for an unconfirmed citation.

### 2. Record symlinks can overwrite project files and expose reports to Git

**`kagami.py:88–91,391–399`**

I created `RUN/kagami/.gitignore.tmp` as a symlink to the tracked `values-production.yaml`. Running `verify` replaced that file’s contents with `*\n` before the first snapshot. Niten changed from `complete` to `final_review`.

Separately, with no parent ignore rule, I made `RUN/kagami/.gitignore` a symlink to Niten’s identical ignore file. Kagami accepted it. Git listed and staged the criteria, progress log and both reports with ordinary `git add -A`.

**Smallest fix:** Use exclusively created, unpredictable temporary files in the destination directory and atomic replacement. Require a real `.gitignore` file and reject symlinked record paths before reading them.

### 3. Commands that never ran can establish a PASS

**`kagami.py:330–331,355–360`**

A nonempty quote bypasses command matching entirely. An empty quote permits substring matching after removing whitespace, quotes and backslashes.

I planted a production change and reproduced both cases through `verify.py`:

- Codex ran `cat values.yaml`. The reviewer cited `cat missing.yaml` with a quote from the actual output.
- Codex reported a successful wrapped `git diff --exit-code -- values-production.yaml.bak`. The reviewer cited the same command without `.bak`. The actual production diff exited 1.

Both returned **PASS, exit 0**. The second card explicitly claimed the production diff ran.

**Smallest fix:** Require command identity and the optional output quote to match the same successful event. Unwrap recognized shell wrappers and compare complete, unambiguous command arguments. Reject ambiguous matches and empty normalized commands.

### 4. `/kagami` can reuse a PASS for different requirements

**`kagami.py:531–551`; `skills/kagami/SKILL.md:17`**

After a PASS, I added a clarification reversing the staging requirement, obtained another Shogun review and completed a new Niten version against identical repository contents.

`status` returned `holds: true` for the previous report. It also returned true after committing the original result.

The working-tree branch compares only `result_sha256`. The commit branch bypasses the handoff entirely. The skill consequently tells Claude to stop without checking the revised request.

**Smallest fix:** Require the current Shogun binding to match the report’s `version` before either success branch. Keep the commit comparison independent of Niten’s reopened final-review status, while still checking the bound inputs and sources.

### 5. The source inventory still accepts unreviewed sources

**`kagami.py:278–286`**

I reproduced two bypasses:

- Added `sources/added` as a symlink to a directory containing a new source. Shogun returned `needs_input`, Niten returned `complete`, and Kagami returned PASS. `is_dir()` follows the link and filters it out.
- In an external run with two implementation repositories, redirected a pinned external source to a byte-identical copy, then changed the original. Kagami returned PASS because it checks resolved targets only for `implementation_file` pins.

**Smallest fix:** Traverse real directories without following directory symlinks, reject unreadable entries and directory links, and compare resolved targets against both `implementation_file` and `target` pins. Shogun already demonstrates the traversal approach in `shogun.py:242–267`.

### 6. The documented offline caller suite can invoke paid Codex

**`Makefile:21–29`; `kagami.py:187`; `kurama/tests/test_pipeline.py:21–29`**

Kurama places its simulated Codex first on `PATH`, but the newly supported `KAGAMI_CODEX` overrides that selection.

I ran `make test-callers FAMILY=..` with `KAGAMI_CODEX` pointing to a recording wrapper that delegated exclusively to Kurama’s mock. The suite passed while invoking that override **30 times**, comprising 15 initial turns and 15 resumes.

An exported absolute path to the authenticated CLI would bypass the mock and could incur real charges, contradicting `README.md:120`.

**Smallest fix:** Unset `KAGAMI_CODEX` in the `test-callers` recipe. Kurama’s own test environment should also remove it before launching the pipeline.

**NO-GO**