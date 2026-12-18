### 1. Git replacement objects can forge evidence and expose unrelated content

`kagami.py:344–367`

I changed production to `readinessProbe: true` and completed Niten’s final review. Citing `readinessProbe: false` correctly returned BLOCKED.

I then used `git replace` to substitute that blob with an unrelated blob containing `false` and a private marker. Kagami returned **PASS, exit 0**, with the original `result_sha256`, and copied the marker into the report.

**Smallest fix:** Set `GIT_NO_REPLACE_OBJECTS=1` for evidence reads and commit-tree comparisons. I verified that this restores BLOCKED and an empty excerpt.

### 2. `/kagami` can reuse a PASS for a superseded Niten result

`kagami.py:326–328,608–611,676–683` and `SKILL.md:17`

I reproduced two cases with real Niten.

- After PASS and commit, I disabled the staging probe and completed another final review. `status` returned `holds: true` because HEAD still matched the old report. Fresh verification returned BLOCKED.
- After PASS, I reopened final review, reached `ask_user` and recorded a decision requiring the staging probe to be disabled. With unchanged files, `status` returned `holds: true` both before and after commit. The previous reviewer never saw that decision.

The skill consequently stops without checking the current result.

**Smallest fix:** Persist a digest of accepted Niten decisions. Require matching decisions and matching current Niten final working trees before either success branch. Preserve commit confirmation when committing merely reopens final review.

### 3. Command normalization still confirms commands that would fail

`kagami.py:403–421,444–449`

With a confirmed production line citation, I reproduced two false PASSes using real Git commands and simulated Codex events.

- After changing the production file’s executable bit, `git -c core.fileMode=false -C REPO diff --exit-code -- values-production.yaml` exited 0. The cited command omitted the configuration override and actually exited 1.
- After changing production content, the executed diff used `'$PROD_FILE'` literally. The citation used `"$PROD_FILE"` with variable expansion. Their actual exit codes were 0 and 1 respectively.

Both pairs normalize identically. Both checks returned **PASS, exit 0**.

**Smallest fix:** Remove only explicitly recognized harmless Git options. Preserve shell expansion semantics or require exact command text whenever shell syntax makes argument comparison ambiguous.

### 4. Unreadable source directories bypass the inventory check

`kagami.py:290–299`

After Niten completed, I added `sources/extra/late.md` containing a contradictory requirement and removed directory access with `chmod 000`.

Shogun returned `needs_input`, Niten returned `complete`, and Kagami returned **PASS** with `holds: true`. Restoring directory access immediately made Kagami block the same source.

`os.walk` silently skips traversal errors by default.

**Smallest fix:** Raise traversal errors through `onerror` or adopt Shogun’s explicit traversal from `shogun.py:242–267`.

### 5. Kurama loses the conflict that requires human intervention

`kagami.py:595–611` and `kurama/musubi/engine.py:322–323`

I ran the unchanged Kurama engine with a disposable simulated provider returning one confirmed PASS and a `REQUIREMENT_CONFLICT` exclusively in `other`.

Kurama correctly entered `needs_input`, but both `implement` and `status` presented only the passing check as the reason. The actual conflict remained buried in the saved findings. The operator receives no explanation of what needs clarification.

**Smallest fix:** Have Kagami populate `reason` for human-routed verdicts using the decisive evidence from both `checks` and `other`. Kurama already consumes that field. No Kurama change is needed.

**NO-GO**