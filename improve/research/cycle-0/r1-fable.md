# Kagami, round 1: independent review (Fable 5.2)

Kagami's core is sound and small. The script, not the model, builds the blind first turn from the task and the clarifications; the event stream proves that turn used no tool; the binding proves that the bytes Kagami sends are the bytes Niten built from; a second snapshot catches a change during the check. Shinobi's and Kurama's suites pass against it (23 and 29 tests). Around that core I reproduced six defects with the real Shogun, Niten and Kagami helpers, disposable Git repositories and a simulated Codex. A PASS needs no evidence that anyone can check: a change with a planted defect passed with one `true` command and two citations of files that do not exist. The event check does not fit what Codex emits today: a to-do update, a warning or a retried stream error each end a paid run as BLOCKED, and `plan` is not a Codex item type. A commit of the approved change, which is the user's natural next step, makes Kagami refuse. A decision the user took in Niten never reaches the reviewer. A finding that no criterion covers has no place, and an extra row blocks the run. Nothing is stored: no report, no criteria, no tokens, no rating. Kagami is also a command with hand-typed paths and JSON output, a `SKILL.md` that is not a skill, a `models.json` with one free value, and no license, CI, guide, improvement cycle or test of its own against a real Niten. I propose ten changes, the family's presentation with a kingfisher over still water as the cover, a thin `/kagami` skill over the same command, and an improvement cycle whose proof is a set of invented cases with a planted defect, scored by a script. I made no model call; what needs a live Codex run is marked.

## Part A: family fit and presentation

Kagami has the family's engineering habits: one standard-library helper, JSON replies, fail-closed errors, tests with simulated providers. It lacks the whole presentation, and three habits point the other way: a kanji title, a `SKILL.md` that holds the Codex reviewer's rules under skill frontmatter, and a settings file where the siblings use environment variables.

### What to take over

| File | What it holds | Model |
| --- | --- | --- |
| `README.md` | The sections below | `shinobi/README.md` |
| `media/kagami-cover.webp`, `site/assets/kagami.webp` | Cover for the README, print for the guide (1536 x 1024) | `shinobi/media/`, `shinobi/site/assets/` |
| `site/index.html`, `style.css`, `guide.js`, `.nojekyll`, `LICENSE`, `assets/fonts/` | Static guide: cover, walkthrough, install | `shinobi/site/` |
| `LICENSE` | MIT, the same holder line as the siblings | `shinobi/LICENSE` |
| `.github/workflows/ci.yml` | Python 3.9 and 3.12; pinned Shogun e6a372e, Niten b346afa, Shinobi 355d937, Kurama 1b0da77, Tengu 9b18387; the suite with `KAGAMI_TEST_SHOGUN` and `KAGAMI_TEST_NITEN`; Shinobi's `test_full_pipeline` and Kurama's suite against this checkout; `node --check site/guide.js`; a skipped family test fails | `shinobi/.github/workflows/ci.yml` |
| `Makefile` | `install`, `uninstall`, `test`, `test-family`, `test-callers`, `publish-site` | `shinobi/Makefile` |
| `install.py` | Links `skills/kagami` into `~/.claude/skills` or `$CLAUDE_CONFIG_DIR/skills`; `--uninstall`; refuses another installation; says whether `codex` is on `PATH`. It only links. | `shinobi/install.py` |
| `skills/kagami/SKILL.md` | What Claude does: operate the check and report it | `niten/skills/niten/SKILL.md` |
| `skills/kagami/reviewer.md` | What Astra reads: today's `SKILL.md` body, without frontmatter | `shogun/.claude/skills/shogun/plan-standard.md` |
| `skills/kagami/scripts/kagami.py` | The helper: `verify`, `status`, `progress`, `feedback` | `skills/niten/scripts/niten.py` |
| `verify.py` | A few lines that call `kagami.py verify` with today's arguments, for Kurama and Shinobi | `kurama/murakumo.py` |
| `docs/integration.md` | Commands, output fields, exit codes, files in the run, what each sibling uses, tested revisions | `shinobi/docs/integration.md` |
| `improve/`, `.claude/skills/improve-kagami/SKILL.md` | Part C | `shinobi/improve/` |
| `.gitignore` | Add `improve/private/`; drop `.shinobi/` and `models.local.json` | `shinobi/.gitignore` |

### README

Sections, in Shinobi's order:

1. Cover image linked to `https://killabayte.github.io/kagami/`, then `# Kagami`.
2. One paragraph: Kagami checks a finished Niten change against what you first asked for. One Codex reviewer writes the acceptance criteria before it sees the plan, then inspects the change and cites the lines behind each verdict.
3. Link bar: Interactive guide, Offline guide, Quick start, Settings, Integration.
4. `## Quick start`: prerequisites; `git clone`, `python3 install.py`; `/kagami` after Niten finishes; the terminal command for automation.
5. `## How a change is accepted`: the mermaid chart (keep today's, add the evidence check) and five numbered steps: handoff, criteria, inspection, evidence check, verdict.
6. `## Verdicts`: today's table, plus a column "Who continues".
7. `## What a check leaves behind`: the files in `RUN/kagami/` (B3).
8. `## Settings`: reviewer model, effort, Codex CLI, Niten helper, each with its variable (B9).
9. `## Check again`: `status`, a check after a repair, what "still holds" means after a commit.
10. `## Data and safety`: read-only sandbox, no web search, what reaches the provider, what the script checks and what it cannot (Astra reads the code, she does not run your tests).
11. `## The family`: the six-row table, with Kurama. (Shinobi's table still says Murakumo: `shinobi/README.md:102`.)
12. `## Development`: `make test`, `make test-family`, `make test-callers`, the improvement cycle, the guide.
13. License line with the two font licenses.

Voice: the siblings' plain, short sentences. Cut: the kanji in the title (`README.md:1`); "No separate skill installation is required" (`:25`); "Keep any saved report outside the project" (`:69`); the paragraph on `models.json`, the `solo` profile and "Shinobi's" file (`:73`); the exit-code paragraph moves to `docs/integration.md`, with one sentence left.

### The guide's walkthrough

Shinobi's desk layout: a rail with the original request and "People & tools" (Astra: reviewer; Niten: built the change; Kagami: checks the evidence; You: request and rating), and two examples of five stages each.

- **The plan missed a boundary.** Request: "Add a readiness probe to staging. Keep production unchanged." *Handoff*: Niten reports complete and the four run files are the ones it built from. *Criteria*: Astra sees only the request, no plan and no repository, and writes "1. Staging has a readiness probe. 2. Production files are unchanged." *Inspection*: the same thread gets the plan and the repositories and finds that stage 2 edits a file production renders from. *Evidence*: Kagami reads the cited line itself and shows it: `values-production.yaml, line 2: readinessProbe: true`. *Verdict*: a plan defect; the card names the Shogun command.
- **Accepted.** The same request, a sound change. The last stage shows the card, the report path, the rating question, and that `status` later confirms the commit is the accepted result.

The install section mirrors Shinobi's, with the terminal block and a `/kagami` prompt.

### Cover art

A kingfisher on a reed above still water. The water mirrors the bird and a coral sun, so the round disc in the water is the mirror. Reasons: one bird for one reviewer; the reflection gives the second image, as the two turns do; a kingfisher's own colours are the family's indigo and vermilion; it is a classic ukiyo-e subject (Hiroshige, Hokusai); its outline cannot be confused with cranes, swallows or an owl. An egret would be too close to Shogun's cranes. Alt text: "A kingfisher sits on a reed above still indigo water. The water mirrors the bird and a coral sun." Favicon: an indigo square with a coral disc cut by a horizon line.

### `SKILL.md` conventions

In the family, `SKILL.md` is what Claude reads, and the text for Codex lives elsewhere (`REVIEW_INSTRUCTIONS` and `plan-standard.md` in Shogun, `PROMPT` in Niten). Kagami's file is the reverse: skill frontmatter over the reviewer's rules (`skills/kagami/SKILL.md:1-12`). Linked into `~/.claude/skills`, it would tell the session that built the change to act as its own acceptance reviewer. Split it: `reviewer.md` for Astra, and this skeleton for Claude (about 320 words; `disallowed-tools` is a supported frontmatter field, https://code.claude.com/docs/en/skills):

```markdown
---
name: kagami
description: Check a finished Niten change against the user's original request with one independent Codex reviewer. Use for /kagami, "check the result against my request" or "accept this change" after Niten reports complete.
disallowed-tools: Edit Write NotebookEdit Agent Task
---

# Kagami

You operate the check. Astra judges. Never judge the change yourself, soften a verdict, repair anything or run the check again to get another answer.

- **Helper.** Run `python3 "${CLAUDE_SKILL_DIR}/scripts/kagami.py" COMMAND RUN`. If the placeholder is literal, use `scripts/kagami.py` next to this file.
- **Language.** Talk to the user in their language. The report is in English.
- **Reports.** Plain words. No verdict codes, hashes or JSON in chat. A path is fine as a pointer.

1. **Find the run.** Take the Shogun run from the request or the conversation; ask only if two fit. Call `status RUN`. If it shows a report that still holds, show it and stop, unless the user asks for a new check.
2. **Check.** Say once what it costs: Astra at max effort, two turns, often 20 minutes or more. Run `verify RUN` in the background and wait. When asked, call `progress RUN` and say, for example, "Astra: 12 min, 9 actions, last activity 40 s ago".
3. **Report.** Show a card of about 10 lines: the result in one sentence; one line per criterion with what Astra found and where; what she could not check; the next step. Accepted: commit and deliver. A defect in the change: the `/niten` command with the run and the failed points. A defect in the plan: `/shogun` on the same run. A missing fact: `/shinobi`. A conflict or a blocked check: the question for the user. Point to `report.md`.
4. **Rate.** Ask the user to rate the check from 1 to 5 and to name the one change that would raise it a point. Record it with `feedback RUN` and `{"rating": N, "change": "..."}` on stdin.
```

### Naming

Title `Kagami`; command `/kagami`; helper `kagami.py`; variables `KAGAMI_MODEL`, `KAGAMI_EFFORT`, `KAGAMI_CODEX`, `KAGAMI_NITEN`, `KAGAMI_TEST_SHOGUN`, `KAGAMI_TEST_NITEN`; run folder `RUN/kagami/`; ideas `K1`, `K2`, ...; the reviewer is "Astra", as in the siblings. The verdict names, `criteria`, `checks`, `route` and `verify.py` stay: Kurama routes on them.

### What stays different, and why

- **Claude operates, Astra alone judges.** In the siblings Claude leads. Here the session that runs `/kagami` is usually the one that built the change, so the skill only relays and the script owns the verdict and the report.
- **No model pin in the skill.** Any Claude session can operate the check. The reviewer's model and effort are Kagami's own settings.
- **Stricter Codex flags than Shogun and Niten**: `--ignore-user-config`, web search off, no delegation, an empty working folder. They are the independence.
- **`max` effort by default**, where the siblings' reviewers use `xhigh`.
- **A fresh thread per check.** There is no "resume a run"; there is "check again".
- **It writes into Shogun's run folder**, as Niten does, not into a state home of its own.
- **A root `verify.py`, three exit codes and `tests/mock_cli.py` stay**, because Kurama and Shinobi call them.

## Part B: system design

### What works and must stay

- The script builds turn 1 from `task.md` and the `## Clarifications` sections only (`verify.py:152`, `:156`), in an empty temporary folder, and any tool item in that turn fails the run (`:65-66`). The README undersells this as "a prompt boundary" (`README.md:75`).
- The binding: review ID and four file hashes must equal Niten's (`verify.py:101-115`), and the snapshot is taken again after turn 2 (`:164`). Reproduced: an edit after the final approval gives BLOCKED.
- The same thread, by ID, checked (`:50-52`); exactly one check per criterion; the earliest stage wins; PASS only when every check passes (`:119-132`).
- Every error ends as BLOCKED with exit code 2; one JSON object on stdout.
- User text travels as JSON data, never as instructions. The reviewer's text is 174 words.
- 190 lines, standard library, 15 tests in 0.01 s, green on Python 3.9.6.

### 1. The script reads every citation

- **Problem.** Evidence is any non-empty string (`verify.py:36`, `:127-128`). The only tie to the repository is "one command exited 0" (`:67-71`), and the README says itself that this cannot establish that the evidence is relevant (`README.md:75`). Reproduced (`harness.py B`): the request says "Keep production unchanged", the change also edits `values-production.yaml`, the simulated reviewer runs `true`, answers PASS twice and cites `charts/missing.yaml:999` and `no-such-file.yaml:1`. Kagami prints PASS with exit code 0.
- **Change.** Each check carries `cites: [{repo, path, start, end}]`, Shinobi's citation shape, repositories numbered from 1. After turn 2 the script reads the cited lines from the repositories of the snapshot and stores them as `excerpt`. A PASS with no citation, or with one whose file or lines do not exist, becomes BLOCKED for that criterion; the reviewer's words are kept. The script only lowers a verdict. A non-PASS verdict keeps its verdict and shows a missing excerpt. `evidence` stays a string. One sentence in `reviewer.md` replaces "cite concrete file and line or a reproducible check": for something that must be absent or unchanged, cite the lines that show the present state. Also record, without blocking, whether each cited file's name appears in a command or its output in turn 2 (Codex items carry `command` and `aggregated_output`); a cycle decides later whether to block on it.
- **Contract.** Kurama's engine needs nothing: it reads `evidence` as a string and ignores other keys (`kurama/musubi/engine.py:310`). Its test double answers without `cites` (`kurama/tests/provider.py:96`): 8 of its 29 tests fail against my prototype. With one changed line in the double, all 29 pass against the prototype and against Kagami 3b224d9. So: Kurama's double first, then Kagami, then the pins in Shinobi's CI. Shinobi copies `tests/mock_cli.py` from the Kagami checkout; its pipeline test passes against the prototype.
- **Effect and check.** Prototype (`scratch/proto-kagami.diff`, 54 lines added for changes 1, 2 and 4): the planted case ends BLOCKED with exit code 1; a sound change passes and the report shows `values.yaml 2: readinessProbe: true` next to the claim. Tests: a PASS without a citation, with a missing file, with a line past the end, with a path that leaves the repository.
- **Cost.** 3 hours. Low risk. A wrong line number now costs a second check; the cases in Part C measure how often.

### 2. A place for what no criterion covers

- **Problem.** Turn 2 must return exactly one row per criterion (`verify.py:120`). The rules send a cross-cutting regression "against its affected criterion" (`SKILL.md:12`). A regression that no criterion covers is dropped, or added as an extra row. Reproduced (`E4`): the extra row ends the run as BLOCKED with exit code 2, "Incomplete acceptance evidence", after both turns were paid.
- **Change.** The second schema gets `other: [{verdict, evidence}]` for findings outside the criteria, non-PASS only. Routing takes `checks` and `other` together. One sentence in `reviewer.md`.
- **Contract.** None. Kurama accepts a non-PASS verdict over all-PASS checks (`engine.py:308-311` rejects only the opposite) and gives the whole report to the repair (`clients.py:199`). A missing `other` counts as empty, so both doubles keep working.
- **Effect and check.** Prototype: the same finding gives IMPLEMENTATION_DEFECT, route Niten, exit code 1.
- **Cost.** 1 hour. Low risk.

### 3. Keep the report, and say whether a PASS still holds

- **Problem.** Kagami prints JSON and stores nothing (`verify.py:185`; reproduced: no new file in the run). A rerun cannot know that a current PASS exists and pays again. Kurama keeps its own copy, and a Markdown result only for PASS (`engine.py:315-320`). Tengu and a cycle have nothing to read. No rating exists. The PASS is bound to a digest over HEAD, index and working tree (`verify.py:168`), so the user's commit changes it, and nobody can tell whether the delivered commit is the accepted result.
- **Change.** `RUN/kagami/` with its own `.gitignore` holding `*`, as Niten does (`niten.py:488`). Per check a folder `NNN/` with `report.json` (the printed JSON plus `trees`, the working-tree hash of each repository from Niten's `final`; `request`, a digest of the task and clarifications; `kagami`, a digest of the reviewer's text and the helper; times; tokens from each `turn.completed`), `report.md` (the card) and `progress.jsonl` (event types and times only, as in Niten). `feedback.md` beside them. New commands without a model call: `status RUN` returns the latest report and whether it still holds (Niten reports the same result, or `git rev-parse HEAD^{tree}` equals the stored tree); `feedback RUN` stores the rating. Verified (`tree_check.py`): with `.shogun/` ignored, the accepted tree equals the tree of the full commit; a partial commit differs.
- **Contract.** None. Shogun's fingerprint covers the four files and `sources/` (`shogun.py:302-320`) and Niten's snapshot leaves the run folder out (`snapshot.py:41`), so a report there changes neither status. Stdout stays one JSON object, with fields only added; Kurama parses it (`clients.py:51`).
- **Effect and check.** After a check, `RUN/kagami/001/report.json` exists and `git status` in the project shows nothing new. `status` says the PASS holds after a full commit and not after a partial one.
- **Cost.** 4 to 5 hours. Low risk. The report quotes code; it sits in an ignored folder next to Niten's patches.

### 4. Read the Codex event stream as it is today

- **Problem.** `validate_events` allows the items `agent_message`, `reasoning` and `plan` (`verify.py:54`) and fails on any `error` event (`:48`). Codex has no item type `plan`. A plan update is `todo_list`; a config warning, a deprecation notice and a model reroute arrive as an item of type `error`; a top-level `error` event does not end the turn ([exec_events.rs](https://github.com/openai/codex/blob/main/codex-rs/exec/src/exec_events.rs), [event_processor_with_jsonl_output.rs](https://github.com/openai/codex/blob/main/codex-rs/exec/src/event_processor_with_jsonl_output.rs): `collect_warning`, and `ServerNotification::Error` keeps the status `Running`). The installed Codex 0.178.0-alpha.5 binary holds the same type names, and the text "`[features].multi_agent` is deprecated", which is the flag Kagami passes (`verify.py:79`). Reproduced with simulated events (`D1` to `D3`): a to-do update in turn 2, a warning in turn 1, and a retried stream error each give BLOCKED with exit code 2. I made no live call: whether `--disable multi_agent` triggers that notice needs one. Nothing in the repository shows that Kagami has run against a real Codex; the doubles emit three event types.
- **Change.** Quiet items are `agent_message`, `reasoning`, `todo_list` and `error`; turn 2 adds `command_execution`; any other type blocks, and the reason names it. A turn fails on `turn.failed`, a non-zero exit or a missing `turn.completed`; an `error` event goes into the report as a warning. An `error` item that reports a rerouted model blocks, because the report's `model` must be the model that answered. Before the merge, one live check on an invented case, kept as the first record in `improve/` (2 turns).
- **Contract.** None.
- **Effect and check.** Prototype: the three cases pass; a reroute, a `file_change` in turn 2 and a command in turn 1 give BLOCKED with the item named.
- **Cost.** 1 to 2 hours and one live check. Low risk: it loosens only items that carry no tool.

### 5. Niten reports its own result, with the user's decisions

- **Problem.** (a) Kagami copies Niten's version formula and reads its private `session.json` (`verify.py:101-115` against `niten.py:76-79`, `:468`). "Match Niten's binding byte for byte" is a comment, not a contract, and all 15 tests mock `snapshot` or the Niten call, so only Shinobi's and Kurama's suites would see a change in Niten. (b) When Niten asks the user after two rounds and the user accepts, the decision is in `session.json` `accepted` (`niten.py:449`) and nowhere in Shogun's files. Reproduced (`F`): neither prompt holds the user's note, so Kagami can report as a defect what the user accepted, and a repair starts on a settled point. (c) After `complete`, Niten follows the user's delivery instructions for commits (`niten/SKILL.md:33`). The commit turns `complete` into `final_review` (Niten's N3). Reproduced (`C`): Kagami answers BLOCKED, "Niten incomplete or sources changed".
- **Change.** In Niten: `status` adds `version`, `binding`, `repos`, `final` and `accepted` (scope and note) to its reply (`niten.py:138-149`); N3 as already planned there. In Kagami: use the reply; keep hashing the four files it reads and compare them with `binding`; drop the formula and the `session.json` read; give the accepted notes to turn 2 only, as later user decisions that win over an earlier requirement. Turn 1 stays blind, because the notes describe the implementation. Until the installed Niten has the fields, keep today's read as the fallback.
- **Contract.** Niten owns the fields (a new idea in its `improve/IDEAS.md`, next to N3). Kurama reads named keys only (`engine.py:244-249`).
- **Effect and check.** A Kagami test with the real Niten: after an accepted concern, the turn-2 prompt holds the note and the turn-1 prompt does not. After N3, a check after a commit of the approved files runs.
- **Cost.** Niten 1 to 2 hours for the fields, N3 as estimated there; Kagami 2 hours. It waits for the sibling.

### 6. A blocked check says what to do

- **Problem.** Reproduced reasons: for a plan Niten never started, a Python list of the whole command line and "returned non-zero exit status 2", while Niten's own sentence on stderr is thrown away (`verify.py:95`); with no Codex on `PATH`, "[Errno 2] No such file or directory: 'codex'"; for a commit or an edit after approval, "Niten incomplete or sources changed", which names neither. A Codex failure prints the command line too, where Shogun and Niten show the reason Codex gave (`niten.py:408-409`).
- **Change.** Put the helper's stderr line, Niten's status and its changed sources into `reason`; for Codex, the `turn.failed` or `error` message, else the end of stderr; end with the fix in one clause. Add `KAGAMI_CODEX`, as `NITEN_CODEX`. Verdict and exit code stay.
- **Contract.** None. Kurama shows `reason` to the user (`engine.py:323`).
- **Effect and check.** Four tests assert the reason text.
- **Cost.** 2 hours. Low risk.

### 7. Pin the criteria, and reuse them for the same request

- **Problem.** The criteria live in memory between the turns (`verify.py:157-163`). If turn 2 fails, they are lost. Every later check derives a new list at `max` effort, so a repair is judged against other criteria than the ones it failed, and the loop need not converge; Kurama allows three repair rounds with two Kagami turns each (`engine.py:299-300`). Turn 2 gets its rules only from turn 1's context (`verify.py:163`). Nothing shows progress during a wait of up to 2 x 30 minutes (`:88`), and Codex's token counts are dropped. This item is an inference from the code; I ran no model.
- **Change.** Before turn 2, write `RUN/kagami/criteria-<digest>.json`, where the digest covers the task, the clarifications, the reviewer's text and the model. A later check with the same digest starts one fresh thread with one turn: the pinned criteria as data, and the turn-2 rules in the prompt. `--fresh` derives again; a new clarification changes the digest. Stream the events to `progress.jsonl` and add `progress RUN`.
- **Contract.** Pinning and progress: none. Reuse changes the calls of a repeated check, and Kurama's double asserts a blind call before every resume (`tests/provider.py:85-91`) and reserves two units (`engine.py:300`). Reuse waits for Kurama; ship the rest first.
- **Effect and check.** Two checks for one request show the same criteria; the second makes one call. The cases in Part C measure whether verdicts stay the same.
- **Cost.** 4 hours. Medium risk: a weak list stays until the request changes or the user asks for a fresh one.

### 8. `/kagami`: a thin skill over the same command, and Niten names it

- **Problem.** A user starts Kagami with two absolute paths typed by hand (`README.md:20-22`), waits without any sign of life, and reads raw JSON. Niten's last card names "the next action" (`niten/SKILL.md:34`) and does not know Kagami, so nothing tells the user that the check exists, or that it must run before the commit.
- **Change.** The split and the skeleton in Part A; `install.py`; the helper at `skills/kagami/scripts/kagami.py` with the root `verify.py` kept; `--niten` defaults to `$KAGAMI_NITEN`, else the installed `skills/niten/scripts/niten.py`. In Niten's own cycle, the final card's next action becomes: "Check the result against your request before you commit: `/kagami <run>`".
- **Contract.** Kurama: `kagami/verify.py`, `--niten`, `--config`, and the file `kagami/skills/kagami/SKILL.md` must exist (`kurama/musubi/cli.py:60`); all stay. Shinobi: `verify.py` and `tests/mock_cli.py` stay. Niten: the sentence.
- **Effect and check.** In a fresh session, `/kagami` after a Niten run gives the card. An install test as Shinobi's; a test that the root command and the helper print the same result.
- **Cost.** 5 hours. Low risk: the skill gates nothing, the script owns the verdict.

### 9. Settings as in the family; retire `models.json`

- **Problem.** `models.json` is `{"solo": {"model": ..., "kagami": "max"}}`. `solo` is a profile name from Shinobi's `models.json`, which Shinobi removed (its S10). The key `kagami` holds an effort, and the effort is no setting: the code refuses anything but `max` (`verify.py:148`) and passes `max` itself (`:84`). The file has one free value. The README still offers "Shinobi's" profile (`README.md:73`). `.gitignore` lists `.shinobi/` and `models.local.json`, which nothing reads or writes.
- **Change.** `KAGAMI_MODEL` (default `gpt-6.3-astra`) and `KAGAMI_EFFORT` (default `max`), with `--model` and `--effort`; the report and the card name both. `--config FILE` stays, with its exact form and the `max` check, documented as Kurama's form. Delete `models.json`, the two `.gitignore` lines and the README sentence.
- **Contract.** Kurama writes and compares the file (`store.py:123`, `engine.py:297`) and requires `effort == "max"` in the report (`engine.py:308`). Shinobi's double asserts the default model and `max` (`tests/mock_cli.py:7`), and its test already clears `KAGAMI_*` (`shinobi/tests/test_shinobi.py:115`).
- **Effect and check.** A test per variable; Kurama's and Shinobi's suites unchanged.
- **Cost.** 2 hours. Low risk.

### 10. The family's shell, and Kagami's own contract tests

- **Problem.** No license, so nobody may reuse the code. No CI, Makefile, guide or `improve/`. No test of its own runs a real Shogun or Niten.
- **Change.** The files of Part A. `tests/test_verify.py` gets one family test with the real helpers and a simulated Codex (`scratch/harness.py` is that test in 150 lines). `docs/integration.md` names every contract in this report.
- **Contract.** None. Afterwards the siblings move their Kagami pin.
- **Effect and check.** CI is green on both Python versions; a Niten change that breaks the binding fails Kagami's own CI.
- **Cost.** 1 to 1.5 days, mostly README, guide and art. Low risk.

### Answers to the seven questions

1. **Start.** Both, as one command with a thin skill on top; the skill is the default. The command stays for Kurama and scripts. Niten owns the sentence that sends the user on, in its final card, as Shogun's card names Niten (`shogun/SKILL.md:45`); it must say "before you commit" while N3 is open. Kagami owns the sentences for the way back. Shogun says nothing about Kagami: each member names only the next one.
2. **Model and effort.** Environment variables and flags, as the siblings. For Kurama stay: `--config` with exactly `{"solo": {"model": M, "kagami": "max"}}`, `model` and `effort: "max"` in the report, the three exit codes with their verdict rules (`clients.py:56-58`, `:117`), one JSON object on stdout, `kagami/verify.py`, and the `SKILL.md` path. `models.json`, the README's profile sentence and `models.local.json` go now; `--config` and the name `solo` go when Kurama passes the variables. Default effort stays `max`. A lower effort is the user's explicit choice, shown on the card; Kurama keeps refusing it.
3. **Independence.** The blind turn is sound, and stronger than the README claims. What can reach turn 1: the clarifications, which the planning session writes down during the run, after it has seen drafts and reviews. Shogun asks for at least one exact line of the user's answer (`shogun/SKILL.md:39`), but the planner chooses the line and may add its own words; nothing checks that the section holds no plan detail. The user's global `~/.codex/AGENTS.md`, which `--ignore-user-config` does not skip (it skips `config.toml` only, [cli.rs](https://github.com/openai/codex/blob/main/codex-rs/exec/src/cli.rs)), and which also steers Niten's reviewer. Codex memories only if a managed configuration enables them; they are off by default and switched on in `config.toml` ([Memories](https://learn.chatgpt.com/docs/customization/memories.md)), so `--ignore-user-config` must stay. A requirement that lives only in a binding source is not in turn 1 at all. Turn 2 cannot change the text of a criterion or drop one; it can read each one loosely (change 1), it cannot add a finding (change 2), and in the run folder it can read Niten's approvals, which are also Astra's. Pin the criteria before turn 2: yes (change 7).
4. **Binding.** No new command: Niten's `status` reply carries the result. Niten owns the fields; Kagami still hashes what it reads (change 5).
5. **Evidence.** Structured citations that the script reads itself, with the excerpt in the report; only lowering a verdict (change 1). Recorded for later: whether a cited file was touched by a command, and how each PASS was reached (read, run, or taken from Niten's notes).
6. **Output.** Yes, in `RUN/kagami/`. A finished check leaves `report.json`, `report.md`, `progress.jsonl`, the pinned criteria and, through the skill, a 1-to-5 rating in `feedback.md` (change 3).
7. **Dead or legacy.** `.shinobi/` and `models.local.json` in `.gitignore`; `models.json` and `solo`; the README sentences on Shinobi's profile and on keeping reports outside the project; the kanji title; the skill frontmatter on the reviewer's rules; `plan` in the allowed items. To check live before removing: `--disable multi_agent --disable multi_agent_v2`, since the event check already blocks delegation items.

### Order of work

The family test and the license from change 10 first; then 4 with its live check, and 6; then Kurama's double and changes 1 and 2; then 3, the pinning half of 7, 8 and 9; then the presentation. Change 5 and the reuse half of 7 follow their siblings.

## Part C: the improvement cycle

### Shape

Shinobi's `improve/` folder and eight steps fit. Four things differ. Values have an order: a wrong PASS weighs more than a wrong failure, and the promotion rule says so. The product is a script, so the runner can call a candidate by path, and the trap of the installed baseline applies only to `SKILL.md`. One check costs two model turns, so the budget counts turns. And Astra can read the whole disk in turn 2, so a built case must not carry its answer.

### Signals, and where each lives

| Signal | Today | After change 3 |
| --- | --- | --- |
| Verdict, checks, findings outside the criteria | Stdout only; Kurama keeps a copy in its `state.json` | `RUN/kagami/NNN/report.json` |
| A PASS that was wrong | Only the owner knows | The owner; a later failed report for the same `trees` and `request` |
| A failure that was wrong | Only the owner knows | A PASS after a failure for the same `trees` and `request`; a rating of 2 or lower |
| A catch: a failure on a result that Niten's final review approved | Nowhere | Reports, confirmed by the owner. It shows whether Kagami earns its cost. |
| Evidence the script refused | Does not exist | Checks that the script lowered; citations without an excerpt |
| Blocked checks and their causes | Stdout | `reason` in the reports |
| Repair loops | Kurama's `state.json`: calls with the role `kagami`, `repairs` | The same, and the number of reports per run |
| Time and tokens | Dropped | `report.json` |
| The user's rating | Does not exist | `RUN/kagami/feedback.md` |
| Version | Does not exist | `kagami` in the report |

### Proof, guardrails, memory, cadence and cost

The proof for each kind of change, the fixed rules and the cadence are in the draft below. Cost: collecting is free. A helper fix takes 6 to 8 model turns (the plan review, a consult, Niten's reviews and Kagami's own check). A change to what Astra reads adds two turns per variant: 12 for three cases, and 12 once for a new baseline. Expect one to four hours, mostly waiting, and about 15 minutes of the owner's time. The cap is 30 turns. Memory is `IDEAS.md` (K1 to K10 from this review, K11 for the cases) and `LEDGER.md` in Shinobi's format, with these counts in the evidence line: checks read, PASS, failed, blocked, wrong PASS, wrong failures, ratings.

### Folder layout

```text
improve/README.md                 the cycle, read by the models
improve/IDEAS.md                  the backlog: K1 to K10 from cycle 0, K11 the cases
improve/LEDGER.md                 one entry per cycle, appended
improve/research/cycle-0/         briefs and expert reviews of this exercise, with a README of decisions
improve/private/                  ignored: cases.md, ids.txt, replay/<label>/
improve/cases/<case>/             later: request, clarifications, plan, base repository, two neutral patches
improve/expect/<case>.json        later: the verdict per variant, and the path a failed check must cite
improve/replay.py                 later: builds each variant outside the clone, runs a Kagami, scores it
.claude/skills/improve-kagami/SKILL.md   "Read improve/README.md in this repository and follow it."
```

### Draft of `improve/README.md`

1642 words: 1539 of text and 103 of commands. The command lines pass `bash -n` and `zsh -n` (`scratch/draft-snippets.sh`); the privacy check is Shinobi's, unchanged. The same text is in `scratch/improve-README-draft.md`.

```markdown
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
- **At most 30 model turns**, failed ones included. One Kagami check is two. At 30, record `inconclusive`.

## The cycle

`N` is one more than the highest cycle number in the ledger and the branches. `NAME` is a short name.

### 1. Bring the memory up to date

With `main` checked out and a clean tree, run `git fetch origin` and `git pull --ff-only`. `git rev-parse main origin/main` must print one commit twice; if not, ask the owner. Read `LEDGER.md` and `IDEAS.md`.

Reconcile earlier cycles; their branches start with `improve/cycle-`. Run `gh pr list --state all --limit 1000 --json number,state,headRefName` and `git worktree list`. An open cycle pull request: ask the owner to merge or close it first. One closed without a merge and missing from the ledger: ask why and record it as `discarded`. A worktree without a pull request: continue that cycle or record it as `inconclusive`.

Run `make test-family` and `cat skills/kagami/reviewer.md skills/kagami/SKILL.md | wc -w`. A skipped test is a failure.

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

### 3. Diagnose twice

Open a Shogun run in this clone with the task "Cycle N: improve Kagami from the collected checks" and the sources `improve/private/cases.md` and `improve/IDEAS.md`. Before you write your own diagnosis, ask Astra with `consult` for at most three causes, each with file, line and the smallest change. Keep a cause that both of you named, or that one proves to the other.

### 4. Pick one change and predict its effect

Take the cause with the most evidence and the smallest fix; a wrong PASS goes first. Write a one-page plan in the run: the cause and its count; the change; **the prediction** (which test, case or figure moves, and what must not get worse); one result that would prove it wrong; the proof from step 6 and the expected turns. Get the plan `reviewed` and continue when the owner says "go".

### 5. Write the candidate

    git worktree add ../kagami-cycle-N -b improve/cycle-N-NAME origin/main

Implement the plan there with Niten (`--repo ../kagami-cycle-N`). Never name a case or a real run in the skill. Run the check of step 8 and commit before each review request. Before the final review, `git status --porcelain --untracked-files=all` must print nothing. After it the candidate is frozen, except for one rewrite.

### 6. Prove it

| What changed | Proof |
| --- | --- |
| Helper code | A test that fails on `main` and passes on the candidate, with the real Shogun and Niten helpers and a simulated Codex; and `make test-family`. |
| Anything in `docs/integration.md` | The above, and `make test-callers`: Kurama's suite and Shinobi's pipeline test against the candidate. |
| What Astra reads (`reviewer.md`, schemas, prompts, Codex flags), time or cost | Every case through both versions. Until `replay.py` exists, building it is the cycle. |
| `SKILL.md` | The suite. A fresh `/kagami` runs the installed skill, the baseline, and proves nothing: write `unproven` and set a field check. |
| `cases/`, `expect/`, `replay.py` | The owner reads the change. On `main`'s Kagami, a planted variant that passes is a known miss; drop a variant whose two runs differ. Never together with a change to the skill. |

**Cases.** A case is an invented repository with a task, clarifications and a reviewed plan, in two variants: `sound` meets the request, `planted` holds one defect that the plan's own checks miss. `expect/<case>.json` holds each variant's verdict and the path a failed check must cite. The runner builds each variant in a temporary folder outside this clone, with the real Shogun and Niten helpers and simulated approvals, then runs the given Kagami with the real Codex. Astra can read any file, so that folder holds no copy of `expect/` and no word that tells the variants apart. A script compares; nobody judges.

    cand="$(cd ../kagami-cycle-N && pwd)"
    runner="$PWD/improve/replay.py"
    python3 "$runner" --kagami "$PWD" --label "base-$(git rev-parse --short main)"
    python3 "$runner" --kagami "$cand" --label cand-N

Results go to `improve/private/replay/<label>/`. Reuse a baseline while `main`, the runner and the cases are unchanged. A sound variant that fails runs once more and counts only if it repeats. A planted variant that passes counts at once.

Promote only when all of these are true:

- The proof the table names succeeded, and the prediction came true.
- Where cases ran: no planted variant passes that the baseline caught, no sound variant fails that the baseline passed, and tokens grew by at most a quarter. One new wrong PASS discards the candidate.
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

After five new checks, or at once when a PASS was wrong, two checks of the same files disagreed, a blocked cause came twice, a rating was 2 or lower, a Codex or sibling release breaks a check or `make test-family`, or the owner asks. A helper fix takes 6 to 8 model turns; a change to what Astra reads adds two per variant.
```

## Appendix: reproductions and limits

Everything is in the reviewer's scratch folder. The six clones are unchanged (`git status --ignored` is empty in each).

| Script | What it shows |
| --- | --- |
| `harness.py A` | Baseline: PASS, the report's fields, no Kagami file left in the run |
| `harness.py B` | Wrong PASS: a planted defect, one `true` command, two citations of missing files |
| `harness.py C` | A commit after approval: Niten `final_review`, Kagami BLOCKED |
| `harness.py D` | `todo_list`, a warning item and a retried `error` event each give BLOCKED |
| `harness.py E` | Four blocked reasons, and the extra row |
| `harness.py F` | The user's decision in Niten reaches neither prompt |
| `harness.py G` | A check rewrites `niten/.gitignore` and snapshot objects through Niten's `status` |
| `tree_check.py` | The accepted working tree equals the tree of a full commit, not of a partial one |
| `proto-kagami.diff`, `proto_check.py` | A prototype of changes 1, 2 and 4, and the same scenarios against it |
| `proto-kurama.diff` | The one line that Kurama's test double needs for change 1 |

Limits. I ran no Codex and no Claude call, so three points rest on documents and on strings in the installed binary, not on a run: which events a real check emits, whether `--disable multi_agent` prints a deprecation notice, and how long a `max` check takes. Change 7's claim that criteria differ between checks is an inference. Sources: the Codex non-interactive guide (https://learn.chatgpt.com/docs/non-interactive-mode: `--sandbox` before `resume`, the event types), `cli.rs` (the exec flags are global, so they work after `resume`), the configuration reference (https://learn.chatgpt.com/docs/config-file/config-reference: efforts up to `max` and `ultra`, memories off by default), the AGENTS.md guide (https://learn.chatgpt.com/docs/agent-configuration/agents-md: the global file is always read), and the Claude Code skills reference (https://code.claude.com/docs/en/skills).
