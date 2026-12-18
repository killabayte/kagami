# Cycle 0: alignment with the family

Cycle 0 brought Kagami in line with Shogun, Niten and Shinobi and reviewed its system design before the first improvement cycle. Two models reviewed the same pristine clones independently, without seeing each other's report, at `xhigh` effort: Fable 5.2 in Claude Code and Astra 6.3 in Codex. Each reproduced its findings with the real Shogun and Niten helpers, disposable Git repositories and a simulated Codex. No model call was made inside a reproduction.

| File | Content |
| --- | --- |
| [BRIEF-R1.md](BRIEF-R1.md) | The round-1 brief: the family's state, the three parts (presentation, system design, improvement cycle) and seven questions |
| [r1-astra.md](r1-astra.md) | Astra 6.3, round 1 |
| [r1-fable.md](r1-fable.md) | Fable 5.2, round 1 |
| [live-check.md](live-check.md) | Two checks with the real Codex on an invented case |
| [BRIEF-R2.md](BRIEF-R2.md) | The round-2 brief: blocking defects only, in the merged result |
| [r2-astra.md](r2-astra.md), [r2-fable.md](r2-fable.md) | Round 2: NO-GO from both, six findings each |
| [BRIEF-R3.md](BRIEF-R3.md), [r3-astra.md](r3-astra.md) | Round 3: NO-GO from Astra, five findings. Fable's run was stopped before its report |
| [BRIEF-R4.md](BRIEF-R4.md), [r4-astra.md](r4-astra.md), [r4-fable.md](r4-fable.md) | Round 4: NO-GO from both; Astra four findings, Fable two blocking and two stale records |
| [BRIEF-R5.md](BRIEF-R5.md), [r5-astra.md](r5-astra.md), [r5-fable.md](r5-fable.md) | Round 5: NO-GO from Astra, five findings; NO-GO from Fable, one finding that Astra also found, GO with its fix |
| [BRIEF-R6.md](BRIEF-R6.md), [r6-astra.md](r6-astra.md), [r6-fable.md](r6-fable.md) | Round 6: both checked only the changes since round 5 started; NO-GO from both on the same defects, Fable GO with the fixes |
| [BRIEF-R7.md](BRIEF-R7.md), [r7-astra.md](r7-astra.md) | Round 7: Astra confirmed the round-6 fixes; NO-GO, three findings |
| [BRIEF-R8.md](BRIEF-R8.md), [r8-astra.md](r8-astra.md) | Round 8: Astra confirmed the round-7 fixes; NO-GO, one finding |
| [BRIEF-R9.md](BRIEF-R9.md), [r9-astra.md](r9-astra.md) | Round 9: Astra confirmed the round-8 fix; NO-GO, two findings, closed by a simpler matcher |
| [BRIEF-R10.md](BRIEF-R10.md), [r10-astra.md](r10-astra.md), [r10-fable.md](r10-fable.md) | Round 10: Astra NO-GO with one finding, Fable GO; then the simplification below |

## Where the reviews agreed

- The core is sound and stays: the script builds the blind first turn from the task and the clarifications, the event stream proves that turn used no tool, the binding proves that the reviewed bytes are the ones Niten built from, and a second snapshot catches a change during the check.
- A PASS needed no evidence anyone could check. Both reproduced a false PASS with a `true` command and invented citations (K1).
- The event check did not fit what Codex sends today (K4), and failures did not say what to do (K6).
- Kagami copies Niten's version formula and reads its private session file. Niten should report its result itself (K5).
- The cover: one kingfisher over still water that mirrors it and a coral sun.
- The improvement cycle needs invented cases with a planted defect, scored by a script, before any change to what the reviewer reads (K11).

## Where they differed, and the decision

| Question | Astra | Fable | Decision |
| --- | --- | --- | --- |
| How the user starts a check | A command only; a Claude wrapper adds a participant | A thin `/kagami` skill over the same command; Niten names it | The skill, which only relays: the script keeps the verdict (K8) |
| Where reports live | A state folder outside the project; reproduced that a report in a run without an ignore file was stageable | `RUN/kagami/` with its own `.gitignore`, as Niten does | The run folder with `*` in its own ignore file, tested with `git status` (K3) |
| `models.json` | Keep it as the default, add one variable | Remove it; variables as in the family | Removed; `--config` stays for Kurama (K9) |
| Effort | Keep `max` fixed | `max` by default, a lower one explicit and recorded | `KAGAMI_EFFORT`, default `max`; Kurama's profile still requires `max` |
| Evidence form | File lines with an excerpt, or a matched command and its output | File lines that the script reads and stores | Both: `lines` with a quote, and `commands` with a quote (K1) |
| Criteria coverage | Each criterion names the request blocks it covers | Pin and reuse the criteria | Pinned per check now; coverage and reuse wait for the cases (K12, K7) |
| A source added after Niten's start | Reproduced a PASS; Niten should own the inventory | Not raised | Kagami compares the source paths with Niten's pins now; Niten's own report later (K5) |
| A user decision accepted in Niten | Not raised | Reproduced that no prompt holds it | Turn 2 receives accepted decisions; turn 1 stays blind (K5) |

The words the models read grew from 193 (the old reviewer text with its frontmatter) to 313 for Astra's rules and 407 for the new operator skill, because the evidence rules and the skill are new.

The ideas K1 to K18 in [`../../IDEAS.md`](../../IDEAS.md) name their source. The [ledger](../../LEDGER.md) records the cycle.

## Round 2

Both reviewers said NO-GO, with six reproduced findings each; three were the same. All are fixed, each with a test:

- A PASS could rest on evidence outside the result: an ignored file, whose content then reached the report even with a wrong quote (Astra), a command that never ran, `true`, or `cat` of the plan (both). Line citations are now read from the tree Niten accepted, in Niten's object store; an unconfirmed citation shows no excerpt; a command must match a successful command by its arguments; and a PASS needs at least one confirmed line citation (Fable's rule).
- An unconfirmed PASS ranked above a real defect and sent a repairable result to the user (Fable). Now it decides only when the reviewer found no defect.
- `status` said a PASS held after the request changed (both), a later blocked attempt hid an accepted commit, and a commit that included the run folder read as a changed result (Fable). `status` now requires the same reviewed inputs and no changed source, takes the newest PASS, and compares the commit without the run folder.
- Planted links in `RUN/kagami/` could overwrite a project file or expose reports to Git (Astra). Files are written through exclusive temporary files; links are replaced or refused.
- A folder linked into `sources/` after Niten's start, and a pinned source redirected to another file, passed (both). Folder links are refused, and every pin must resolve to its target.
- The deadline did not stop a Codex started by a launcher, and an early exit lost Codex's message (Fable). Codex runs in its own process group, which a timeout or a stop signal ends; a broken pipe no longer hides the reason.
- CI hid failing family tests without `pipefail`, pinned a Kurama commit that fails against this Kagami, and the caller suites could reach a real Codex through `KAGAMI_CODEX` (both). `pipefail` is set, the `KAGAMI_*` variables are unset, and Kurama's suite waits for K16, which the owner schedules with the other Kurama changes.

## Round 3

Astra said NO-GO with five reproduced findings. Fable's run was stopped before it reported, so round 4 asks both again. All five are fixed, each with a test that fails without its fix:

- `git replace` in a reviewed repository forged a quote and copied unrelated content into the report. Evidence reads and commit comparisons set `GIT_NO_REPLACE_OBJECTS`.
- `status` kept a PASS after Niten approved another result or recorded a new user decision. The report stores a digest of the decisions, and `status` requires Niten's newest approved trees and decisions to be the ones the check saw.
- Dropping every `git -c` option and ignoring quotes matched commands that check different things. Only the options Codex adds are dropped, and quotes count when the shell would expand anything.
- An unreadable folder under `sources/` hid a late source. Kagami stops when it cannot read a source folder.
- A conflict reported only in `other` reached Kurama without a reason. Every verdict but PASS carries `reason` with the decisive evidence, which Kurama already shows.

## Round 4

Astra said NO-GO with four reproduced findings. Its first run stopped when Codex's safety filter flagged a reproduction that planted a private marker; the same thread then wrote the report from what it had reproduced. All four are fixed, each with a test that fails without its fix:

- A Shogun source inside a repository that Git ignores could change after a PASS without Niten or Kagami seeing it. Such a source now blocks the check before any model call, with a request to track the file or register a copy.
- Token comparison still matched `"$prefix" production.yaml` with `"$prefix"production.yaml`. A cited command must now have the same text as the command that ran, apart from the shell wrapper, the folder of an absolute program path and the git options Codex adds.
- A rejected citation kept the reviewer's quote, so text from an ignored `.env` reached the report and Kurama's repair prompt. Kagami clears the quote of every unconfirmed citation, and the reviewer is told never to quote secrets or ignored files.
- Whitespace collapsing confirmed `label: "a b"` against `label: "a  b"`. Quotes now match exactly, apart from line endings and blanks around the quote.

Fable, reviewing the state before those fixes, confirmed every round-2 and round-3 fix with the real helpers and found two more, both fixed with tests:

- One inspection command that Python's non-POSIX parser could not split ended a sound check with exit 2. Commands now compare as text, and a command that the shell parser rejects compares as its raw text.
- The guide's accepted example passed a criterion on a command alone, which the code refuses. The example now cites a line for each criterion, and the README says that a command only supports a cited line.

On Fable's advice the third live check repeated check 2 with the real Codex after the matcher changed: PASS, every citation confirmed (`live-check.md`).

## Round 5

Astra said NO-GO with five reproduced findings, each fixed with a test that fails without its fix:

- The program-path rule took `/usr/bin/true||/usr/bin/git diff ...` for `git diff ...`. Only a plain absolute path loses its folder now; anything with shell operators stays as written.
- Deleting an ignored source after the check passed, because a missing target was skipped. A missing source counts only if the last commit tracked it and the accepted result removed it.
- A confirmed `cat` of an ignored file kept its quote in the report. Command quotes are checked and then cleared, malformed ones included.
- Stripping blanks around a quote dropped decisive YAML indentation. Only line breaks at the ends of a quote are dropped now.
- A source inside a submodule was looked up in the parent repository when Niten listed the parent first. The innermost repository holds it.

Fable confirmed every round-4 fix with the real helpers (each removed fix fails a test) and found one blocking defect, the command quote that Astra also found. It is GO with that fix. Its two notes are fixed too: a reviewer's own `sh -c '...'`, which Codex wraps once more, is unwrapped on both sides, and the replacement-object rule in `git_tree` and the `latest` field of `status` have tests. `docs/integration.md` now says that `evidence` is free text that no script can filter.

## Round 6

Both reviewers checked only the changes made since round 5 started. Astra's run stopped once more at Codex's safety filter and the same thread wrote the report. NO-GO, three findings, each fixed with a test that fails without its fix:

- The repeated unwrap took `/usr/bin/true||/bin/sh -c '...'` for a shell wrapper. A wrapper is now `sh`, `bash` or `zsh`, bare or by a plain path, and nothing else.
- A missing source was accepted when an old commit tracked it, although Niten's starting tree never held it, and a source that Niten's start held and its final review showed deleted was refused when no commit had it. Both directions now use Niten's starting tree (`baseline`): a deleted source counts only if that tree held it and the accepted result does not.

Fable found the same two defects independently, confirmed every round-5 fix through the CLI (each removed fix fails a test, 11 of 11), and is GO with exactly these two fixes, which it tried on a copy. Its two extra forms, `#/sh -c` and `true</bin/sh -c`, are in the test.

## Round 7

Astra confirmed all three round-6 fixes with the real helpers and found three more:

- A `git replace` set up before Niten starts can hide a source deletion from Niten's patch while Kagami sees the deletion as reviewed. It needs a replacement object the user created in their own repository, and the fix belongs to Niten, which writes the patch: K19.
- A shell path with a repeated slash, `/bin//sh -c '...'`, was not taken for a wrapper, which blocked a sound change. Repeated slashes are allowed in shell and program paths now.
- No test failed when the deletion rule accepted the last commit as well as Niten's starting tree. A family test now uses a committed source that the user untracked before Niten started; it is refused before and after its deletion, and that mutation fails it.

## Round 8

Astra confirmed both round-7 fixes and found one more: a nested wrapper such as `/bin//sh -c "s=prod; git diff -- v-$s.yaml"` was unwrapped although the outer shell expands `$s` before the inner shell runs, so the inner text was not what ran. Codex's outer wrapper, which is its display of what it ran, still always comes off; any other wrapper comes off only when its script reaches the inner shell unchanged, in single quotes or without `$`, backquotes and backslashes. Both directions have a test that fails without the rule.

## Round 9

Astra confirmed the round-8 fix and found two more cases in nested wrappers: a displayed command cited exactly as displayed was refused because `$` stopped one side from unwrapping, and brace expansion outside the quotes gave the inner shell two arguments. Rounds 5 to 9 had each found a new way that interpreting shell syntax went wrong, so the matcher no longer interprets it. A cited command must equal, after removing a plain program folder and the git options Codex adds, either the command as Codex displayed it or the script inside the one wrapper Codex adds. A nested wrapper is the reviewer's own text and compares as written. Every earlier case keeps its result, and tests cover both new ones. The fifth live check ran after this change (`live-check.md`).

## Round 10

Astra confirmed both round-9 fixes and found one more: commands had their line endings normalized, twice on the executed side, so `p.yaml\r\r\n` matched a citation of `p.yaml\n` although Git checked a file name ending in carriage returns. Commands now keep their line endings; only spaces and tabs around a command are dropped. Output quotes keep the line-ending normalization. Tests cover a doubled and a single carriage return, and each normalization fails a test when put back.

Fable was GO in round 10: 19,380 pairs of a successful command and a citation gave no wrong PASS.

## Simplification after round 10

Ten rounds had grown the helper from 190 to 818 lines and the tests from 154 to 850, mostly for command citations and for setups that do not occur in normal use. The owner stopped the rounds and asked for the essentials only:

- Command citations are gone. A PASS rests on cited lines alone, which Kagami reads from the result Niten accepted. Commands are how Astra inspects; a `commands` field a caller still sends is dropped. This removes every round-5 to round-10 finding about shell syntax.
- The guards for sources that Git ignores, deletes or keeps in a submodule, for planted links in `RUN/kagami/` and for unreadable source folders are gone; K20 keeps the source case for Niten.
- The tests keep what matters: the event checks, line evidence, routing, the blind first turn, the report, `status`, the deadline, and four family tests with the real Shogun and Niten. 20 tests in 366 lines; the helper is 735 lines.
- Later cycles use at most two or three review rounds, for an honest but fallible reviewer, and a finding blocks only if it is plausible in normal use.
