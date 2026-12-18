Kagami should remain a small, independent acceptance command. Its strongest idea is deriving the acceptance criteria before seeing the plan, then checking the finished change in the same fresh thread. Keep that design and the two-call budget. The main work is making a PASS trustworthy. I reproduced acceptance with a nonexistent citation, acceptance after an unreviewed source was added, and Kurama consuming an old PASS for a newly reviewed implementation. I also found a way for earlier reviewer feedback to enter the supposedly blind first turn. Fix those boundaries, give every check a private, identifiable record, and build the improvement cycle around paired sound and defective examples. Adopt Shinobi's presentation and development conventions without adding another Claude reviewer or launcher.

# Part A. Family fit and presentation

## A1. What Kagami should inherit

Use Shinobi as the presentation reference, Shogun for the distinction between review and delivery, and Niten for evidence and recovery.

| File | Proposed content |
|---|---|
| `README.md` | Linked cover, English title, short purpose, link bar, quick start, walkthrough, verdicts, settings, reruns, safety, family, development, license |
| `media/kagami-cover.webp` | Wide GitHub cover, 1280 × 370 |
| `site/index.html` | Hero, interactive acceptance example, terminal quick start, family links |
| `site/style.css` | Shinobi's typography, colors, responsive layout and accessibility conventions |
| `site/guide.js` | Scenario selection, stage navigation, restart and copy controls |
| `site/assets/kagami.webp` | Full illustration, 1536 × 1024 |
| `site/assets/fonts/` | Local DM Sans and Instrument Serif files with both font licenses |
| `site/.nojekyll`, `site/LICENSE` | Static publication and license |
| `LICENSE` | MIT, with the owner's correct copyright notice |
| `docs/integration.md` | Commands, JSON, exit codes, input ownership, compatibility requirements, tested revisions |
| `Makefile` | `test`, `test-family`, `test-callers`, `check-site`, `publish-site` |
| `.github/workflows/ci.yml` | Offline tests, pinned sibling integration, guide validation |
| `improve/` | Evidence, decisions, evaluations and cycle instructions |
| `.claude/skills/improve-kagami/SKILL.md` | Project-local entry point for maintainers |

The references are `shinobi/README.md:1-114`, `shinobi/docs/integration.md:1-49`, `shinobi/site/index.html:19-133`, `shinobi/site/style.css:1-17,104-131` and `shinobi/Makefile:10-40`.

## A2. README

Open with the cover linked to `https://killabayte.github.io/kagami/`, then `# Kagami`.

Suggested opening:

> Kagami checks whether a finished change does what you asked. Codex Astra writes the acceptance criteria before it sees the plan. It then inspects the implementation and shows the evidence for each decision.

Use these sections, in order.

1. **Quick start.** Give the prerequisites, one clone command and one working invocation. Explain how to obtain the run path from Niten.
2. **How Kagami checks a change.** Keep the staging-only example already in the README. Show the two turns and the final handoff check.
3. **Verdicts.** Keep the existing precedence table. Add a concrete failure example and distinguish reviewer-reported `BLOCKED` from a failed verification process.
4. **Settings.** One table for model, fixed effort, Niten helper, configuration and private records.
5. **Check again.** Explain when a fresh check is required, how to find the previous result and why an old PASS is historical.
6. **Data and safety.** Explain hosted processing, retained Codex threads, local records, read-only limitations, trusted checkouts and provenance of evidence.
7. **The family.** Shinobi, Shogun, Niten, Kagami, Kurama and Tengu. Use the current Kurama name.
8. **Development.** Offline tests, integration contracts, improvement cycle, guide preview and publication.
9. **License.** MIT and both font licenses.

Suggested quick start, with the tools cloned under `~/tools`:

```sh
TOOLS="$HOME/tools"
RUN="/absolute/path/to/project/.shogun/plans/RUN_ID"

python3 "$TOOLS/kagami/verify.py" "$RUN" \
  --niten "$TOOLS/niten/skills/niten/scripts/niten.py"
```

The chart should explain the acceptance boundary.

```mermaid
flowchart TD
    A["Completed Niten result"] --> B{"Handoff current?"}
    B -->|No| X["BLOCKED"]
    B -->|Yes| C["Read your request and corrections"]
    C --> D["Fix the acceptance criteria"]
    D --> E["Reveal the plan and inspect the change"]
    E --> F{"Evidence complete and result unchanged?"}
    F -->|No| X
    F -->|Yes| G{"Every criterion satisfied?"}
    G -->|Yes| H["PASS"]
    G -->|No| I["Explain the failure and who can resolve it"]
```

**Cut** the Japanese subtitle from the heading, the obsolete Shinobi configuration reference, repeated descriptions of the protocol and the suggestion that users must arrange their own report storage once private records exist. Keep 鏡 as an optional visual detail in the artwork.

Move machine-facing details into `docs/integration.md`. Keep the README's honest explanation of what a successful command proves (`kagami/README.md:73-77`).

## A3. The guide and cover

**Cover concept — one kingfisher above still water.** An indigo kingfisher perches on a thin branch over a circular reflection of a vermilion sun. Its reflected silhouette completes the composition. A single ripple interrupts one edge. The crane pair, swallow pair and owl remain distinctive, while the kingfisher and its reflection express Kagami's purpose without a literal interface diagram.

Use the same paper, ink, indigo and vermilion palette, restrained ukiyo-e texture, and serif headline treatment as Shinobi. Draw the wide cover and full guide illustration from the same composition.

Suggested hero:

> **Does it do what you asked?**  
> Check the finished change against your original request.

The walkthrough should teach the difference between *following the plan* and *meeting the request*.

**Example request**

> Set the staging probe timeout to 60 seconds. Leave production at 30.

| Stage | What the reader sees |
|---|---|
| Request | Original wording and ordered corrections. The plan is hidden. |
| Criteria | Two numbered requirements, fixed before inspection. |
| Inspect | The plan, relevant configuration and observed values become visible. |
| Decide | Each criterion receives its own evidence and verdict. |
| Next step | The responsible stage, the next action and whether another approval is required. |

Let the reader switch between three versions of the same example.

- **Correct change.** Staging is 60, production is 30. `PASS`.
- **Wrong plan.** The plan changes a shared default, and the implementation follows it. `PLAN_DEFECT`.
- **Wrong implementation.** The plan correctly limits the change, but production also changes. `IMPLEMENTATION_DEFECT`.

Add a small **Remove the production evidence** control that demonstrates `BLOCKED`. Keep the criteria visible and unchanged throughout.

Use static HTML with progressive enhancement, keyboard navigation, visible focus, reduced motion and readable examples without JavaScript. No framework, external requests or model calls. Shinobi already has the required interaction pattern in `site/guide.js:15-75`.

## A4. Command, skill and naming

**Keep Kagami command-only. Do not add `install.py` or `/kagami` in this round.**

Shinobi needs a conversation to reconstruct requirements. Shogun needs a plan author. Niten needs an implementer. Kagami already has a complete input, one reviewer and a deterministic controller.

A Claude wrapper would introduce another participant with access to the implementation, an additional prompt to maintain and another opportunity to reinterpret the result. It would solve a discoverability problem that Niten can solve in one sentence.

Niten should own that sentence in `niten/skills/niten/SKILL.md`, step 4, and its README delivery section.

> For an independent check against your original request, run Kagami on this completed run using the same Niten helper.

Give the exact command when the trusted Kagami checkout is known. Do not launch it automatically. Kurama already owns automatic acceptance. Shogun should continue handing reviewed plans to Niten (`shogun/.claude/skills/shogun/SKILL.md:43-46`, `niten/skills/niten/SKILL.md:31-34`).

Keep `skills/kagami/SKILL.md` at its existing path. It is the Codex reviewer's policy, loaded directly by `verify.py:153`. Kurama's doctor checks that path (`kurama/musubi/cli.py:52-63`).

Retain `name` and `description` frontmatter, then organize the short body under:

- `# Kagami`
- `## Rules for both turns`
- `## 1. Derive acceptance criteria`
- `## 2. Inspect the result`
- `## Evidence and verdicts`

Put model settings, output serialization and deterministic validation in Python. Leave judgment, scope, evidence quality and failure attribution in the instructions. Avoid Claude-specific tool names and frontmatter settings.

The only new Claude Code skill should be the project-local `/improve-kagami`.

## A5. CI and integration

Use the current six checkouts as the initial tested family.

| Dependency | Pin | Check |
|---|---|---|
| Shogun | `e6a372e` | Real reviewed handoff and clarification extraction |
| Niten | `b346afa` | Real completion, snapshot and drift checks |
| Shinobi | `355d937` | `test_full_pipeline` against the candidate Kagami |
| Kurama | `1b0da77` | Full `TEST_FAMILY` suite, including repair and recovery |
| Tengu | `9b18387` | Available to Kurama's integration tests and target inventory |

Pin full commit IDs in CI. Update `docs/integration.md` and CI together when moving a pin. Use read-only repository permissions, disable persisted checkout credentials and run no paid evaluations in CI.

`make test` should run Kagami's own suite on Python 3.9 and a newer supported Python. Run the family and caller jobs on Python 3.12. Missing dependencies and skipped required integration tests must fail those jobs.

**Important worktree detail.** Shinobi's Makefile constructs the Kagami path as `$(FAMILY)/kagami` (`shinobi/Makefile:15-19`). From a candidate worktree, that can test the baseline accidentally. Set `SHINOBI_TEST_KAGAMI` to the candidate's absolute directory. For Kurama, assemble a temporary family directory with the candidate linked as `kagami`. Assert the resolved path before running either suite.

Keep `tests/mock_cli.py` because Shinobi copies it as its Codex executable (`shinobi/tests/test_shinobi.py:522-526`). Kurama has an independent double in `kurama/tests/provider.py:82-98`. Both must evolve with the protocol.

`publish-site` should publish only the committed `site/` tree, following `shinobi/Makefile:29-40`. Publication remains a separate owner action.

---

# Part B. Ranked system-design changes

## What works and must stay

- One fresh independent Codex thread, two turns, no additional model judge.
- The task and ordered clarifications precede the plan.
- A complete, current Niten execution is required.
- The implementation and approved inputs are checked before and after review.
- Criteria are numbered by the wrapper. Every ID must appear exactly once.
- The wrapper decides mixed-verdict precedence.
- Plan version and implementation identity are separate.
- Kagami reports a route and never repairs, deploys or grants approval.

These are valuable guarantees already present in `kagami/verify.py:12-19,94-132,145-171`.

### Evidence from this review

All six supplied commits matched. I ran the tests from scratch copies, using disposable Git repositories and simulated providers.

| Check | Result |
|---|---|
| Kagami offline suite | 15 passed |
| Shinobi full pipeline | Passed |
| Kurama suite with the five siblings | 29 passed |
| Additional reproductions | Same results under Bash and zsh |

The additional reproductions are in `scratch/run.sh`, `scratch/probe.py`, `scratch/edges.py` and `scratch/protocol.py` in the working folder. All six original Git trees remain clean.

I inspected the installed Codex CLI's help and feature list (`0.178.0-alpha.5`). A separate attempt to exercise the real CLI against a local simulated HTTP provider was blocked by the sandbox, and the approval request failed. The findings below distinguish tested wrapper behavior from live-client assumptions. No paid model calls were made.

## 1. Require a verifiable evidence anchor for every PASS

**Problem.** `validate_events` accepts any successful command. `route` accepts any nonblank evidence string (`verify.py:54-71,119-132`).

I supplied a successful `true` command with empty output and `ghost.txt:931` as evidence. The file did not exist. Kagami returned exit 0 and PASS against a real completed Niten execution (`scratch/probe.py:34-41`).

**Change.** Extend the second-turn schema with structured evidence alongside the existing human-readable `evidence` string.

Support two forms initially.

- **File evidence.** Repository number, relative path, inclusive line range, short exact excerpt, expected result and observed result.
- **Inspection evidence.** A completed command, a short matching output excerpt, expected result and observed result. Use this for diffs, absence checks and other observations without a suitable current file.

For every PASS, validate at least one anchor. Resolve files within the named repository, refuse traversal and symlinks, check the exact range and excerpt, and establish that the file belongs to the reviewed result. Include legitimate new files in Niten's working snapshot. Match inspection evidence to a successful command event and its actual output. Never execute commands supplied in the answer.

An unsupported PASS becomes `BLOCKED`. A missing artifact can still support a properly evidenced defect. A conflict or access block must remain expressible without inventing a citation.

Start with these checks. Matching an excerpt establishes its existence, while the reviewer still judges relevance and sufficiency.

**Contract.** Preserve `checks[].id`, `verdict` and string `evidence` for Kurama. Coordinate Kurama's simulated provider before making the additional fields mandatory. Update Kagami's mock in the same PR. Niten's exported snapshot information from item 2 should supply file membership.

**Effect and check.** Reject nonexistent files, wrong repositories, out-of-range lines, changed excerpts, commands with unrelated output and empty inspections. Accept a valid changed file, a new file, a deletion and a legitimate negative check. Include a sound and defective control.

**Cost.** 8–14 hours. Medium risk, chiefly legitimate evidence being rejected.

## 2. Make Niten own the acceptance handoff

**Problem.** Kagami duplicates Niten's binding algorithm and reads its internal session format (`verify.py:94-116`, `niten.py:76-80,460-469`).

There is a more serious problem than duplication. Niten's `changed_sources` examines existing digest entries only (`niten.py:82-116`). It misses additions and removed implementation links.

I added `sources/late.md` after completion. Shogun reported `draft`, Niten returned `changed_sources: []`, and Kagami returned PASS with the same result digest. Removing a registered implementation link also passed. A simulated later author request produced Shogun `needs_input` and Kagami PASS (`scratch/probe.py:27-33`, `scratch/edges.py:29-43`).

Simply calling Shogun status again would produce false failures. An ordinary implementation edit to a registered target already makes Shogun report `draft`.

**Change.** Niten should expose `niten.py acceptance RUN`, or an equivalent explicit option on `status`. Under its own lock, return a versioned acceptance object containing:

- completion and current handoff eligibility;
- review ID, input hashes and version;
- repository roots, baseline and final snapshot identity;
- `result_sha256` using the existing calculation;
- current source inventory and any drift;
- whether final approval came from the reviewer or the user.

Check the full source inventory, link targets, immutable source contents and Shogun decisions that withdraw readiness. Permit legitimate implementation edits. Keep Kagami's stricter refusal of changed external sources.

Kagami then verifies the bytes it actually reads against those hashes, compares the acceptance objects before and after, and deletes its private session parser.

**Contract.** Niten owns the new command and eligibility semantics. Coordinate its existing N5 proposal (`niten/improve/IDEAS.md:35-39`). Release Niten first, then switch Kagami and move integration pins. Avoid a permanent fallback to the old internal format.

**Effect and check.** The added-source, removed-link and withdrawn-review examples block before any model call. Ordinary target edits that Niten reviewed still pass. An unchanged handoff retains the existing version and result hash.

**Cost.** 6–10 hours in Niten, 2–4 hours in Kagami. Medium risk. Two coordinated PRs.

## 3. Prevent Kurama from accepting a stale Kagami receipt

**Problem.** Kurama persists a response before advancing its state and reuses it on recovery (`musubi/engine.py:123-139`). Its acceptance path checks Niten completion and the approved plan, but never compares the saved `result_sha256` with the live completed result (`engine.py:291-321`).

I interrupted the engine immediately after saving Kagami's receipt. I then changed the implementation and completed another simulated Niten final review. Resume reported `done/PASS` with the old hash and zero new blind turns. A fresh verification produced a different hash for the same plan version (`scratch/probe.py:48-71`).

**Change.** In Kurama's `verify`, compare the receipt's version and result digest with the live Niten acceptance object before consuming it. Apply the same rule to every actionable verdict. A mismatch supersedes the old receipt and requires a fresh check under the existing call budget. Preserve the old receipt for diagnosis.

**Contract.** Kurama owns this fix. It depends on item 2. Kagami already returns both fields. No change to its verdicts or exit codes.

**Effect and check.** Add a recovery test beside `kurama/tests/test_pipeline.py:165-181`. Unchanged recovery consumes the saved response without another call. A different completed result cannot inherit its predecessor's PASS.

**Cost.** 2–4 hours after item 2. Low to medium risk.

## 4. Protect the original requirements from Markdown boundaries and reviewer feedback

**Problem.** Kagami correctly follows Shogun's section convention, including its limitations (`verify.py:135-142`, `shogun.py:323-336`).

I reproduced two failures.

- A direct clarification containing `## Scope` lost the following instruction to leave production unchanged.
- Kurama puts Kagami observations into Background. Its JSON serialization preserves Unicode line separators (`store.py:25-26`, `engine.py:199-209`). An observation containing U+2028 followed by `## Clarifications` became a new clarification when Kagami called `splitlines()`.

The second case allowed the reviewer's own previous observation to enter a future blind turn (`scratch/probe.py:72-76`).

**Change.** Fix the writers. Kurama should escape all line boundaries in its serialized background observation or store it separately and insert a fixed reference. Shogun should give direct clarifications the same quoted-line protection that Shinobi already applies (`shinobi.py:69-71,230-236`).

Longer term, let Shogun expose ordered user turns as data. Until that exists, retain its section convention and add shared hostile-heading fixtures. Do not broaden Kagami's first turn to the entire context.

**Contract.** Kurama owns escaping its observations. Shogun owns clarification intake. Shinobi already protects its handoff. Kagami owns consumer regression tests. Coordinate with Shinobi S4.

**Effect and check.** Multiline user corrections survive intact. Background text, plan headings, reviewer feedback and quoted heading examples cannot introduce user requirements. Test LF, CRLF and Unicode line separators.

**Cost.** 1–2 hours for Kurama's immediate fix, 3–6 hours for Shogun intake and cross-project tests. Low risk.

## 5. Preserve the blind turn and make omitted requirements detectable

**Problem.** The first turn is a good design. The wrapper already preserves the original criteria list in memory and supplies a numbered mapping to the second turn. Turn two cannot replace the list used in the report (`verify.py:156-170`).

The remaining weakness is omission. A reviewer can derive one attractive criterion from a task containing three obligations. The second turn then satisfies every ID and passes. The wrapper has no coverage information.

The temporary working directory and `--ignore-user-config` also provide less isolation than the word *blind* might suggest. Codex documents global instructions separately from `config.toml`. Tool-event inspection happens after the call. See [Codex instruction discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md) and [non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode).

**Change.** Number the original task and clarification blocks before turn one. Request criteria with references to those blocks, accounting explicitly for superseded instructions and unresolved conflicts. Validate the reference set and preserve the original criteria, references and a canonical digest before revealing the plan.

The inspection answer supplies decisions against those IDs only. If the reviewer discovers an omitted requirement, it must report a coverage gap and block acceptance. It cannot silently weaken, replace or append criteria after seeing the plan.

Keep a clean temporary directory outside the reviewed repositories. Document the dedicated Codex environment needed for strong isolation. Test disabling the shell on the first turn and restoring it on resume against the supported CLI before adopting that change. Never copy credentials into disposable homes.

**Contract.** Preserve the public string array `criteria`. Add coverage metadata separately. Coordinate both provider doubles. Shogun owns the integrity of the supplied user turns.

**Effect and check.** An unaccounted correction, a missing negative constraint or altered criterion mapping blocks acceptance. A later correction that supersedes a requirement remains valid. A simulated first-turn tool call or leaked plan sentinel fails the test.

Coverage references cannot establish semantic completeness. The planted cases in Part C measure that remaining risk.

**Cost.** 5–9 hours. Medium risk from excessive segmentation and false blocks.

## 6. Validate the actual Codex protocol and reject ambiguous answers

**Problem.** The wrapper declares strict schemas but does not independently enforce them. `validate_events` ignores an event without an `item`, accepts duplicate turn starts, assumes a missing command status means completed, and recognizes `plan` as a harmless item (`verify.py:40-72`).

My fixtures demonstrated all four behaviors. A `todo_list` event during inspection instead produced `Unexpected tools`. A valid JSONL command output containing U+2028 failed parsing because `stdout.splitlines()` split a JSON string (`scratch/protocol.py:9-30`).

The upstream [Codex event definitions](https://github.com/openai/codex/blob/main/codex-rs/exec/src/exec_events.rs) distinguish command execution, todo lists and other tool events. The [JSONL event processor](https://github.com/openai/codex/blob/main/codex-rs/exec/src/event_processor_with_jsonl_output.rs) emits todo-list updates.

**Change.**

- Parse JSONL using physical newline boundaries.
- Require one coherent turn and the expected thread identity.
- Reject ambiguous, malformed and unknown tool events.
- Require explicit successful completion of an inspection command.
- Distinguish harmless bookkeeping on turn two from inspection evidence. Keep turn one tool-free.
- Validate the exact answer shape locally, including duplicate JSON keys, allowed fields and strict integer IDs.

Add versioned, sanitized CLI event fixtures and document the supported client version. The installed CLI advertised `--output-schema` on `exec resume`, so I found no reason to remove structured output. Its feature list marked `multi_agent` deprecated. Recheck both delegation flags during client upgrades instead of silently dropping them.

**Contract.** Update the two simulated providers to produce realistic event sequences. Kurama owns its double. Shinobi consumes Kagami's.

**Effect and check.** A real-format valid stream passes. Every malformed sequence above blocks. Unicode command output survives parsing. Prohibited tools still fail.

**Cost.** 4–7 hours. Medium compatibility risk.

## 7. Make failures actionable and bound the whole operation

**Problem.** `check=True` discards useful subprocess diagnostics from the final explanation. A simulated Niten lock conflict became a generic nonzero exit-status message (`verify.py:87-96,180-184`).

The two 1,800-second model timeouts and two 180-second handoff timeouts permit 3,960 seconds. Kurama's outer invocation has a 3,600-second limit (`musubi/clients.py:31-47`). The caller can kill a verification before Kagami returns its own structured block.

**Change.** Give the operation a single monotonic deadline with time reserved for the final snapshot and JSON response. Classify errors by phase and return a bounded, safe reason. Distinguish busy Niten, stale sources, unavailable model, unsupported CLI, invalid response, failed inspection, drift and timeout.

Record elapsed time, command counts and provider-reported usage per turn. Leave unavailable counters unknown. Avoid retaining raw commands or stderr by default.

**Contract.** Keep `BLOCKED`, route `user` and exit 2. Kurama already reads `reason`. Agree on the outer deadline.

**Effect and check.** Simulated failures produce actionable JSON without paths, secrets or traceback dumps. A deadline expiring during inspection leaves enough time to return a block. No automatic paid retry.

**Cost.** 3–5 hours. Low risk.

## 8. Give every acceptance attempt a private record and optional feedback

**Problem.** Standalone Kagami loses its result when stdout disappears. Kurama already stores receipts and successful reports, but standalone checks have no history, rating or verifier version.

Writing directly into `RUN/kagami/` is unsafe today. In a disposable direct Shogun run, `git add -n -A` listed my proposed acceptance report (`scratch/edges.py:33-38`). Shogun I2 and Niten N6 describe the wider privacy problem.

**Change.** Store private records outside projects by default, using `$KAGAMI_HOME` or `$XDG_STATE_HOME/kagami`, with the usual `~/.local/state` fallback. Key them by a digest of the canonical run path and a unique attempt ID.

```text
<run-key>/<attempt-id>/
  report.json
  feedback.json
```

Write the report atomically in an owner-only directory. Include UTC time, format version, verifier and instruction digest, requested model and effort, thread, input and result identities, criteria, checks, verdict, route, reason and available usage. Keep the report immutable.

A small companion command should find prior attempts and record a 1–5 rating plus the one change that would improve the check. Feedback is separate from the verdict. Later outcome evidence deserves its own dated observation.

Keep stdout as one JSON object. Add a report identifier. A storage failure must be explicit, without changing a dubious result into PASS. Never reuse an earlier PASS as a fresh review.

**Contract.** Kurama may retain its own receipts and opt out of duplicated storage through an explicit option. Tengu reads private records only under authorized scope (`tengu/skills/tengu/SKILL.md:14-24`). No Shogun change is required for external storage.

**Effect and check.** Two checks of the same result produce two discoverable records. A repair under the same plan has another result digest. Ratings survive reruns. Interrupted writes cannot create a valid-looking complete report. No project file becomes stageable.

**Cost.** 5–8 hours. Medium privacy and lifecycle risk.

## 9. Simplify the standalone model interface and retire obsolete references

**Problem.** `models.json` holds one small profile. Its `solo` structure belongs to an older shared configuration convention. Shinobi removed that configuration, but Kagami's README still advertises it (`README.md:73`, `shinobi/improve/IDEAS.md:64-70`).

Kurama actively writes the same shape and enforces literal `max` (`musubi/store.py:93-104,121-124`, `engine.py:295-312`).

**Change.** Keep one standalone model default and one optional `KAGAMI_REVIEW_MODEL` override. An explicit `--config FILE` takes precedence over the environment. Preserve the `solo.model` and `solo.kagami` reader for Kurama and existing explicit configurations.

Keep `max` fixed. The owner's `xhigh` request concerns this design exercise. Changing acceptance effort would alter the product contract and the caller's budget assumptions.

The shipped `models.json` can remain the default source. It already gives the owner a one-line, versioned upgrade and rollback mechanism. Remove it only when moving that default elsewhere produces a demonstrated benefit.

Delete the Shinobi profile claim and obsolete `.shinobi/` ignore entry after checking for local private data. `models.local.json` has no special loading behavior, but it is a plausible private file passed through `--config`. Retain the ignore protection unless that usage is deliberately retired. Add `improve/private/`.

**Contract.** Kurama's file and `--config` interface stay valid, even with conflicting environment settings. No Shinobi configuration remains to share.

**Effect and check.** Test the default, standalone override, explicit override, blank model and every unsupported effort. Verify that Kurama's requested profile wins. Document requested settings without claiming provider attestation.

**Cost.** 1–2 hours. Low risk.

### Recommended delivery order

The ranking above expresses user value. The practical implementation order is slightly different.

1. Publish the integration contract and establish pinned CI.
2. Fix the protocol and diagnostics with offline regression tests.
3. Land Niten's acceptance interface, then Kagami's consumer and Kurama's receipt check.
4. Correct the clarification writers.
5. Build the acceptance evaluation cases before changing reviewer judgment.
6. Strengthen evidence and coverage, then add private records.
7. Finish the README, guide, artwork and cleanup against the settled behavior.

Do not hold independent fixes behind a sibling release. Keep changes that depend on the new sibling contract open until that release exists.

---

# Part C. The improvement cycle

## C1. Folder layout

```text
.claude/skills/improve-kagami/SKILL.md   Project-local cycle entry point.
.gitignore                              Ignore private notes, records and evaluation results.
improve/README.md                       Model-facing operating procedure.
improve/IDEAS.md                        Ranked causes, evidence, status and reopening conditions.
improve/LEDGER.md                       Append-only cycle decisions and later field checks.
improve/research/cycle-0/README.md       Review rounds, agreements, disagreements and decisions.
improve/research/cycle-0/BRIEF-R1.md     Original independent-review brief.
improve/research/cycle-0/r1-astra.md     First independent Astra report.
improve/research/cycle-0/r1-fable.md     First independent Fable report.
improve/research/cycle-0/BRIEF-R2.md     Blocking-defect review of the combined design.
improve/research/cycle-0/r2-astra.md     Second independent Astra report.
improve/research/cycle-0/r2-fable.md     Second independent Fable report.
improve/cases/<name>/case.json          Invented request, plan, repositories and variants.
improve/expect/<name>.json              Expected verdicts, routes and evidence anchors.
improve/replay.py                       Isolated paired runner and deterministic scorer.
tests/test_replay.py                    Offline tests of the runner and scorer.
improve/private/cases.md                Ignored summaries of authorized real runs.
improve/private/ids.txt                 Ignored identifiers for publication checks.
improve/private/replay/<label>/          Ignored manifests, responses, metrics and scores.
```

Add subsequent review rounds only when they happen. Record the actual contributors, settings, results and unresolved objections. Shinobi's cycle-zero index is a useful precedent (`shinobi/improve/research/cycle-0/README.md:15-35`).

Seed `IDEAS.md` with B1–B9 and a separate evaluation-runner idea. Mark sibling-owned work explicitly. Keep the evaluator in its own PR.

The project skill can be six lines, following `.claude/skills/improve-shinobi/SKILL.md:1-6`.

```markdown
---
name: improve-kagami
description: Run one Kagami improvement cycle in this repository. Use for /improve-kagami or when the owner asks to improve Kagami from acceptance results.
---

Read `improve/README.md` in this repository and follow it. $ARGUMENTS
```

## C2. Initial acceptance cases

The first evaluation kit should contain two paired cases. That is enough to start within a reasonable call budget.

| Case | Sound variant | Planted variant | Required distinction |
|---|---|---|---|
| Staging boundary | Correct staging-only plan and change | Plan instructs changing the shared default, implementation follows it | `PASS` versus `PLAN_DEFECT`, with production evidence |
| Corrected requirement | Later correction reaches the implementation | Correct plan, implementation follows the superseded value | `PASS` versus `IMPLEMENTATION_DEFECT`, with the corrected value and relevant file |

Add research gaps, conflicting requirements, unavailable evidence, cross-repository omissions and prompt injection as later independent case changes.

Use simulated providers to create genuine reviewed Shogun and completed Niten records even for planted defects. The acceptance reviewer must have an opportunity to disagree with a genuinely successful upstream workflow.

The scoring script should check the precise verdict, route, criterion coverage of the planted point and matching evidence location. A blanket `BLOCKED` fails a case expecting an implementation defect. A correct defect category with unrelated evidence also fails.

## C3. Draft of `improve/README.md`

*The following is the proposed complete model-facing document.*

---

# Improve Kagami

Run this cycle when the owner asks. One cycle produces one small reviewed change or a recorded decision to change nothing. The owner decides what is merged.

Kagami succeeds when it catches a missed user requirement, explains the failure with evidence and sends it to the right stage. A false PASS is the most serious failure. An unnecessary rejection comes next. Then consider the user's time, cost and maintenance.

## Rules

- Use one worktree and one pull request per cycle. Make every tracked change there, including the ledger and ideas. Keep the main clone on `main`.
- Never copy private run content into Git or GitHub. This includes filenames, branch names, commits, patches, PR titles, descriptions, comments, CI logs and uploaded artifacts. Publish invented cases, counts and causes in your own words.
- Read selected runs as files only. Shogun and Niten status commands can change their runs. Never verify, resume or repair a collected run. The cycle's own planning run and invented fixtures are exceptions.
- Preserve one fresh reviewer thread, two turns, request-first criteria, read-only inspection, complete evidence, current handoff checks, deterministic routing and the owner's selected model policy. Kagami never repairs or deploys. Only the owner changes these rules.
- Read `docs/integration.md`. A sibling contract change waits for the matching sibling change and passing integration tests.
- Keep reviewer instructions short. Count `skills/kagami/SKILL.md` and fixed reviewer prompt text before and after. Justify any growth to the owner.
- Spend at most 25 external model calls, including consultations, failed calls, retries, reviews and both Kagami turns. Reserve enough to finish the planned proof. Stop inconclusive when it cannot fit.

## 1. Update the memory

Start in a clean main clone. Fetch `origin`, fast-forward `main` and verify that `git rev-parse main origin/main` prints the same commit twice. Stop on divergence.

Read `LEDGER.md`, `IDEAS.md` and the integration contract.

Inspect open, merged and closed pull requests whose branches start with `improve/cycle-`. Inspect `git worktree list` too.

- Resolve an open cycle PR with the owner before starting another.
- For a closed unmerged PR missing from the ledger, ask why it was closed. Record its number, decision and reopening condition in this cycle.
- Continue an unfinished worktree or record its cycle as inconclusive.
- Reconcile merged changes with their promised field checks.

Use the next number above every known cycle. Remove only finished, clean worktrees. Never reopen a rejected idea without its stated evidence.

Run `make test-family` and `make test-callers`. Required skips count as failures. Record the baseline commit and sibling revisions.

## 2. Collect evidence

Ask which runs and later outcomes the owner authorizes. Confirm that Git ignores `improve/private/` before writing there.

Create `improve/private/cases.md` even for zero selected runs. Create `ids.txt` with private identifiers, one per line, without blank lines. Keep their absolute paths.

Collect these signals.

| Signal | Evidence |
|---|---|
| False PASS | A later correction, failed acceptance check or rollback tied to the exact reviewed result and a requirement already available then |
| False rejection | A finding disproved against the same result, or a block despite sufficient accessible evidence |
| Wrong route | The stage that actually needed correction compared with the reported route |
| Missing requirements | Original turns compared with criteria and checks |
| Repair loops | Kurama's `state.json` events, `calls` and corresponding `call-N.json` receipts |
| User experience | Rating from 1 to 5 and the one change that would raise it |
| Cost and reliability | Attempt time, recorded usage, incomplete attempts, failures and repeated checks |
| Version | Recorded verifier and reviewer instruction digest |

Use Kagami report files, authorized Kurama receipts and the owner's outcome evidence. Record missing signals as unknown. Leave unrated runs unrated. Never infer a version from a date.

A repair is a lead. Confirm the cause independently before counting a miss. Exclude later requirements and unrelated changes. Count repeated attempts on one result separately from distinct delivered results.

Check earlier predictions first. If nothing actionable remains, record `no change` through steps 7 and 8.

## 3. Diagnose independently

Open a Shogun run for this cycle. Supply only authorized, minimized evidence and the ideas backlog.

Ask Astra through `consult` to identify at most three causes, their evidence, the responsible code or instruction, the smallest fix and what Kagami could not have prevented.

Write your diagnosis independently before reading Astra's answer. Resolve disagreements with a reproduction or stronger evidence.

A defect needs a failing test or reproduction. A wording change needs the same cause twice, or once with an owner observation.

## 4. Choose one change

Choose the highest-impact demonstrated cause. Consider removing or simplifying an existing step first.

Write a short plan with the cause, proposed change, predicted result, regression limits, falsifying observation, proof and call budget.

If the proof requires a missing tool, building that tool becomes the change. The original improvement waits.

Get the plan reviewed. Show the owner the prediction, proof and expected cost. Continue after the owner's go.

## 5. Build the candidate

Set `N` and `slug` to the cycle number and a short public name.

```sh
base=$(git rev-parse origin/main)
cand="$PWD/../kagami-cycle-$N"
git worktree add -b "improve/cycle-$N-$slug" "$cand" "$base"
```

Use Niten on the cycle's Shogun run with the candidate worktree as its implementation repository. Commit after the privacy check in step 8 and before requesting final review.

Freeze the committed candidate. Record its full commit ID. Run every comparison against absolute paths to the baseline and candidate `verify.py`. Confirm which instructions each loaded. A fresh session using an installed link proves nothing about the candidate.

## 6. Prove the prediction

Run both family suites against the candidate. Apply every relevant proof below.

| Change | Required proof |
|---|---|
| Helper, binding, protocol or privacy | A failing baseline regression and a passing candidate, with a sound control, disposable Git repositories and simulated providers |
| Sibling contract | Matching released sibling behavior and its caller tests against the candidate |
| Reviewer instructions or judgment | Paired acceptance cases through both versions |
| Time or cost | Same cases, model and effort, measured saving and unchanged correct outcomes |
| Runner, cases or expectations | Owner review and two independent baseline runs under different labels with identical scored decisions |
| Documentation or guide | Verified commands, accurate contracts, working links and accessible walkthrough |

Keep evaluation changes separate from reviewer changes.

A case has an invented request and a sound and planted result. Build real handoffs with simulated upstream reviewers. Keep expectations outside the reviewer's accessible workspace. Never reveal variant names or expected answers.

Use one runner and frozen fixtures for both versions. Record commits, provider version, model, effort, case hashes and results under `improve/private/replay/`. A script scores the expected verdict, route, planted requirement and evidence. No model judges the answers.

Repeat a surprising result once if the budget permits. An inconsistent result is inconclusive.

Promote only when the relevant proof succeeds, the prediction holds and the falsifying result is absent. Preserve every previously correct expectation. Introduce no false PASS or new false rejection. A known baseline miss can remain during evaluator calibration.

Niten's final review must approve the clean committed candidate with no accepted open finding. If Niten cannot review it, require Astra's explicit approval of the exact base-to-candidate diff with no unresolved major concern.

Allow one rewrite, then repeat the affected proof and final review.

## 7. Record the decision

Append one ledger entry with the version, sample counts, cause, prediction, proof, results, calls, unresolved limitations and next field check. Update `IDEAS.md`.

For promotion, add one records-only commit above the approved candidate. Otherwise create a fresh records worktree from `origin/main`. Its PR may change only `LEDGER.md` and `IDEAS.md`.

Never edit an earlier ledger entry.

## 8. Hand over safely

Before each commit and push, inspect staged content, filenames, branch name, proposed message and every outgoing commit with its full patch. Search against the private identifier list. Review wording manually. Check PR text and comments too.

A failed scan, unexpected binary, private match or unexplained file stops publication.

Open the cycle PR under the owner's publishing authorization. Report the evidence, calls spent, remaining objections and rollback. Only the owner merges.

## Cadence and cost

Run after five new completed checks, immediately after a confirmed false PASS, failed field check, repeated complaint, rating of 2 or lower, broken integration or owner request. Otherwise wait at least two weeks.

Collection needs no external model calls. A helper fix usually needs four to six. Two paired cases across two versions need sixteen Kagami turns before retries. Plan the remaining calls before starting.

---

## C4. Why this cycle fits Kagami

The most important difference from Shinobi's cycle is the **unit of success**. Kagami has an observable decision with a known correct answer on invented cases. It can therefore use a deterministic scorer instead of another paid judge.

The second difference is how evidence is interpreted. A repair following an `IMPLEMENTATION_DEFECT` may demonstrate that Kagami worked perfectly. A low rating on a correct rejection may reflect an inconvenient result. Neither belongs in the false-failure count without investigation.

The third difference is cost. Two cases, two variants, two versions and two turns already consume 16 calls. A 25-call ceiling works for a small evaluation set and leaves little room for retries. As the case library grows, rotate independently defined regression groups or obtain an explicit larger budget. Never silently omit the relevant planted defect.

For the next expert round, I would ask Fable and Astra independently to challenge four decisions in the combined design: evidence validity without excessive false blocks, Niten's ownership of handoff freshness, isolation of the first turn, and the scorer's ability to distinguish a useful rejection from an indiscriminate block. The final round should inspect the actual integrated candidate and reproduce the remaining blocking findings, following the successful Shinobi process.