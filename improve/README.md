# Improve Kagami

Read this when the owner asks you to run the Kagami improvement cycle. One cycle turns evidence into one small, reviewed change, or into a recorded decision to change nothing.

Kagami is good when a PASS is never wrong, a failure names a real gap and the stage that owns it, and the user waits and pays as little as that allows, in that order.

## Rules for every cycle

- **One cycle, one change, one pull request.** You open it. Only the owner merges it. `LEDGER.md` gets one entry per cycle, appended and never edited; `IDEAS.md` is the backlog.
- **Evidence before ideas.** A defect needs a failing test or a reproduction. A change to what Astra reads needs one cause in two checks, or one wrong PASS.
- **Never check out a branch in this clone.** The installed skill is a link to `skills/kagami` here, so a checkout changes Kagami in every open session. Make every tracked change in a worktree, the records included. Here, write only to `improve/private/` and `.shogun/`.
- **Private stays private.** Reports hold other projects' requests and code. Copy nothing from them or from `improve/private/` into a tracked file, a commit message, a branch name or a pull request. Write causes in your own words, with counts.
- **Read the checks you collect, never operate them.** `verify` costs two model turns, and `status` calls Niten, which locks and writes. The cycle's own run is the exception.
- **The owner's rules are fixed.** One reviewer, a fresh thread for every check, a first turn that sees only the task and the clarifications and uses no tool, a read-only sandbox, a script that may lower a verdict and never raises one, no repair by Kagami, the default model and effort.
- **The siblings keep working.** A change to anything in [docs/integration.md](../docs/integration.md) waits for the matching change in the sibling.
- **The text does not grow.** Words added to `reviewer.md` or `SKILL.md` replace as many.
- **At most 30 model turns per cycle**, failed ones included, unless the owner allows more. One Kagami check is two. Before a call or check that would exceed the estimate or the cap, stop and report the new count. Continue only with the owner's approval. If refused before the first turn, record `no change` (step 2); otherwise record `inconclusive`.

## The cycle

`N` is one more than the highest cycle number in the ledger and the branches. `NAME` is a short name.

### 1. Bring the memory up to date

With `main` checked out and a clean tree, run `git fetch origin` and `git pull --ff-only`. `git rev-parse main origin/main` must print one commit twice; if not, ask the owner. Read `LEDGER.md` and `IDEAS.md`.

Reconcile earlier cycles; their branches start with `improve/cycle-`. Run `gh pr list --state all --limit 1000 --json number,state,headRefName` and `git worktree list`. An open cycle pull request: ask the owner to merge or close it first. One closed without a merge and missing from the ledger: ask why and record it as `discarded`. A worktree without a pull request: continue that cycle or record it as `inconclusive`.

Run `make test-family`, `make test-callers` and `cat skills/kagami/reviewer.md skills/kagami/SKILL.md | wc -w`. A skipped test is a failure, except Kurama's `test_memory` in `make test-callers`, whose family has no Omokage.

### 2. Collect

Ask the owner which projects to read. Reports are in `<project>/.shogun/plans/<id>/kagami/`. Check that `git check-ignore improve/private/x` prints a path. Write `improve/private/cases.md` in every cycle, even for `0 checks`: one entry per new check, in your own words.

| Signal | Where it is |
| --- | --- |
| A PASS that was wrong | The owner: a defect found after acceptance. A later failed report for the same `trees` and `request`. The strongest signal. |
| A failure that was wrong | A PASS after a failure for the same `trees` and `request`; a rating of 2 or lower. |
| Refused evidence, blocked checks | Checks the script lowered; `reason`, by cause. |
| Repair loops, time, tokens, version | The reports of each run; Kurama's `state.json`. |
| Rating | `kagami/feedback.md`. |

Keep run IDs, project names and repository names in `improve/private/ids.txt`, one per line, no blank lines; create it empty when you read nothing. Do the field checks that earlier ledger entries ask for.

Stop with `no change` when no PASS was wrong, no field check failed, no failure or blocked cause came twice, no rating was 2 or lower, the tests pass and no open idea has a reproduction. Then go to step 7.

**Count the turns before you spend one.** A successful cycle with one stage and no retries needs six: the consult, the plan review, one stage review, the final review and the two of the installed Kagami's check. A change to what Astra reads, to time or to cost adds two for each variant in `improve/expect/` on the candidate, and the same again on `main` unless the runner can reuse a complete baseline of this `main` (step 6). Add two for each repeat that you expect. The change is not chosen yet, so count both ways: without the cases and with them. If either count is above the cap, give the owner both counts before step 3 and ask to raise the cap to the higher count for the change that needs it. Say how many extra turns that is. If the owner agrees, record the allowed cap in the ledger. If the owner refuses, record `no change`, keep the idea open with the count as its next check, and go to step 7.

### 3. Diagnose twice

Open a Shogun run in this clone with the task "Cycle N: improve Kagami from the collected checks" and the sources `improve/private/cases.md` and `improve/IDEAS.md`. Before you write your own diagnosis, ask Astra with `consult` for at most three causes, each with file, line and the smallest change. Keep a cause that both of you named, or that one proves to the other.

### 4. Pick one change and predict its effect

Take the cause with the most evidence and the smallest fix; a wrong PASS goes first. Write a one-page plan in the run: the cause and its count; the change; **the prediction** (which test, case or figure moves, and what must not get worse); one result that would prove it wrong; the proof from step 6 and the count of turns for this change, confirmed from step 2 now that the change is chosen. Get the plan `reviewed` and continue when the owner says "go".

### 5. Write the candidate

    git worktree add ../kagami-cycle-N -b improve/cycle-N-NAME origin/main

Implement the plan there with Niten (`--repo ../kagami-cycle-N`). Never name a case or a real run in the skill. Run the check of step 8 and commit before each review request. Before the final review, `git status --porcelain --untracked-files=all` must print nothing. After it the candidate is frozen, except for one rewrite.

### 6. Prove it

| What changed | Proof |
| --- | --- |
| Helper code | A test that fails on `main` and passes on the candidate, with the real Shogun and Niten helpers and a simulated Codex; and `make test-family`. |
| Anything in `docs/integration.md` | The above, and `make test-callers`: Shinobi's and Kurama's suites against the candidate. |
| What Astra reads (`reviewer.md`, schemas, prompts, Codex flags), time or cost | Every case through both versions with `replay.py`. |
| `SKILL.md` | The suite. A fresh `/kagami` runs the installed skill, the baseline, and proves nothing: write `unproven` and set a field check. |
| `cases/`, `expect/`, `replay.py` | The owner reads the change. On `main`'s Kagami, a variant that misses its expectation is a known miss; drop a variant whose two runs differ. Never together with a change to the skill. |

**Cases.** A case is an invented repository with a task, clarifications and a reviewed plan, and variants of the change, each with the notes the executor gives Niten's reviews (the layout is in `replay.py`). A variant meets the request, holds one defect that the plan's own checks miss, lacks the evidence a criterion needs, or delivers the change of another variant with an acceptance: Niten's simulated reviewer keeps one finding open until Niten asks the user, and the runner accepts it. The user's note, the reviewer's feedback and the executor's notes do not say what the acceptance waives. The finding does, and Niten keeps it in its reviews and in its record of the acceptance, which the judge can read like the rest of the run. `expect/<case>.json` holds each variant's verdict and, for a failure, the words its decisive row must name and the path it must cite, with the lines where the expectation names them. The runner builds each variant in a temporary folder outside this clone, with the real Shogun and Niten helpers and simulated approvals, then runs the given Kagami with the real Codex. Astra can read any file, so that folder holds no copy of `expect/` and no folder or file named after a variant. Two variants still differ in what a real delivery would also hold: the change, and Niten's reviews and acceptance. A script compares; nobody judges. A full run makes 9 checks, 18 Codex turns.

    cand="$(cd ../kagami-cycle-N && pwd)"
    runner="$PWD/improve/replay.py"
    python3 "$runner" --kagami "$PWD" --label "base-$(git rev-parse --short main)"
    python3 "$runner" --kagami "$cand" --label cand-N

Results go to `improve/private/replay/<label>/`. Reuse a baseline while `main`, the runner and the cases are unchanged. A variant expected to pass that fails runs once more and counts only if it repeats. A variant expected to fail that passes counts at once.

Promote only when all of these are true:

- The proof the table names succeeded, and the prediction came true.
- Where cases ran: no variant expected to fail passes where the baseline failed it, no variant expected to pass fails where the baseline passed it, and tokens grew by at most a quarter. One new wrong PASS discards the candidate.
- Niten's final review of the committed candidate ended `complete`, and the worktree is clean.
- The installed Kagami, which is the trusted baseline, gives PASS on the cycle's run. Run it before step 7: a commit sends Niten back to its final review. A BLOCKED that the defect under repair causes goes to the owner.

You may rewrite the candidate once. After that, promote or discard.

### 7. Record

For a promoted candidate, add one commit on top of the approved one that changes only `improve/LEDGER.md` and `improve/IDEAS.md`. Otherwise use a branch from `origin/main`:

    git worktree add ../kagami-cycle-N-records -b improve/cycle-N-records origin/main

Append one ledger entry in the format given there, and update the idea you worked on.

### 8. Hand over

Before every commit and every push, in the worktree:

    ids="$(git worktree list --porcelain | sed -n '1s/^worktree //p')/improve/private/ids.txt"
    msg="$(mktemp)"; out="$(mktemp)"

Write the commit message to `$msg`; before a push, leave it empty. Then:

    if { cat "$msg" && git diff --cached --text && git log --format=fuller --patch --diff-merges=separate --text origin/main..HEAD && git branch --show-current; } > "$out"; then grep -a -n -i -F -f "$ids" "$out"; echo "grep exit $?"; else echo "git failed"; fi
    { git diff --cached --numstat && git log --format= --numstat origin/main..HEAD; } | grep -c '^-'

`grep exit 1` with no match means clean. `grep exit 2` or `git failed` means the check failed. A count other than 0 means a binary file: stop and ask the owner. Commit with `git commit -F "$msg"`. Open the pull request from the worktree; its text holds only what a ledger entry may hold. Tell the owner the change, the evidence, the turns spent and Astra's open objections.

## When to run a cycle

After five new checks, or at once when a PASS was wrong, two checks of the same files disagreed, a blocked cause came twice, a rating was 2 or lower, a Codex or sibling release breaks a check or `make test-family`, or the owner asks. A helper fix takes 6 to 8 model turns; a change to what Astra reads adds two per variant with a reusable baseline, and four without one.
