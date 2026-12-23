# Ledger

One entry per cycle, including `no change`, `inconclusive` and discarded candidates. Append at the end. Never edit an earlier entry. Write counts and causes in your own words; never copy text, IDs or names from a real run.

```markdown
## Cycle N, YYYY-MM-DD: <the change in a few words> (merged | discarded | inconclusive | no change)
Evidence: kagami <commit>; <n> checks read: <n> PASS, <n> failed, <n> blocked; <n> wrong PASS; <n> wrong failures; <n> PASS lowered by the evidence check; <n> ratings, median <x>; ideas used: <IDs>.
Earlier cycles: cycle <n> (#<pull request>) merged | discarded (<the owner's reason>) | inconclusive; field check: <figure> was <x>, is now <y>.
Cause: <your words>, seen in <n> checks.
Change: <files, one sentence>. Words the models read: <before> -> <after>.
Prediction: <test, case or figure; direction; what must not get worse; what would disprove it>.
Proof: <test name; replay labels and results; sibling suites; Niten's final review>.
Result: <prediction true or false; decision>.
Turns: <Codex turns, failed ones included>; counted before the first turn: <n> without the cases, <n> with them; the cap, if the owner allowed more than 30: <n>.
Field check to do: after <n> checks on the new version, expect <figure> to be <y>.
```

## Cycle 0, 2026-12-17: alignment with the family, and a design review (merged)
Evidence: kagami 3b224d9; no real checks read; 15 offline tests and a 190-line helper before; after: 16 offline tests, 4 family tests with real Shogun and Niten, Shinobi's suite, a 735-line helper, and six live checks with the real Codex; Kurama's suite waits for its test double (K16).
Earlier cycles: none.
Cause: two independent reviews of the helper, the reviewer's rules, the tests and every sibling contract (Fable 5.2 and Astra 6.3, `xhigh`), then review rounds on the merged result for blocking defects only.
Change: README, guide, cover, license, CI, Makefile, installer, `/kagami` skill and `improve/` in the family's form; the helper moved to `skills/kagami/scripts/kagami.py` behind the same `verify.py`; K1 to K4, K6, K9 and K10 applied; `models.json` removed. Words the models read: 174 -> see `research/cycle-0/README.md`.
Prediction: none.
Proof: `make test`, `make test-family`, `make test-callers`; the review rounds are in `research/cycle-0/`.
Result: ideas K1 to K18 recorded in `IDEAS.md`.
Turns: 0 inside Kagami; the reviews ran outside it.
Field check to do: after five real checks, every check has a report and a rating, no PASS was lowered for a citation that existed, and no check was blocked by a Codex event that carries no tool.

## Kurama follow-up · 2026-12-18 (candidate)

K9 and K16 on a686267. Drop the profile file after Kurama switched to the environment. All 19 family tests and both callers passed. Kurama cac8011 also addresses K13 and its part of K14. Move the branch pin after merge. K7 awaits measurement. No live calls.

## Release 1.0.0 · 2026-12-19 (merged)

Earlier entry: the Kurama follow-up (K9, K16; Kurama's side of K13 and K14) merged as #1. Merged since: the caller pins (#2) and the Omokage row of the family table (#3).
Cause: the pre-release review by Fable 5.2 and Astra 6.3.
Change: `status` compares the last commit without the folders of Shogun runs, at any depth and in every repository, as Niten's snapshot now does (Niten N6); `progress` takes the minutes from the saved report, or from the recorded events while the check runs, because the attempt folder's modification time moved when the criteria were saved; the README states the unconfirmed-PASS exception; the skill no longer denies `Task`, an alias of `Agent`; the pin table gives way to `ci.yml`; CI and `make test-callers` no longer need Tengu. Words the models read: one fewer.
Proof: `make test-family` (19 tests), `make test-callers`. The `progress` figure has no test: it is display only.
Field check to do: none.

## Codex 0.178 follow-up · 2026-12-19 (candidate)

Base 0bbeabf, outside a cycle. Issue #5. No real check read.
Cause: from Codex 0.178.0-alpha.5, the installed CLI, a call of a tool that has no item type of its own arrives as a `tool_call` item with the tool's name. Kagami blocked on every item type it did not know. Live turns on an invented fixture showed what arrives. In the resumed thread of turn 2: `sleep` and `view_image`. In a new thread also `exec`, through which `gpt-6.3-astra` in Code Mode runs every command, and a function call such as `send_message_to_user_async` (one live turn). So a check blocked in turn 2 when the reviewer waited or looked at an image. The reason named the item type and not the tool.
Change: in turn 2 a `tool_call` for `exec`, `send_message_to_user_async`, `sleep` or `view_image` is quiet. Every other tool blocks, and so does every tool in turn 1, as before. The reason names the tool of every blocked item that has one (K4). The integration notes say that Kurama records a rating with `feedback`. K17 has a new watch note on the account tools that reach the reviewer. Words the models read: unchanged.
Prediction: none of these calls blocks turn 2, which still needs a command that succeeds. A reported tool in turn 1 and an unlisted one in turn 2 block and are named. No check that passed before fails. Disproved by a block whose reason names one of the four tools in turn 2.
Proof: `test_code_mode_wraps_a_command_in_a_tool_call` and two tests of `FamilyTest`, whose simulated reviewer now waits before its command, fail on 0bbeabf with `tool_call item in turn 2` and pass here; `make test-family` (20 tests), `make test-callers` (Shinobi 23 tests, Kurama 29). A recorded live turn 2 with a wait, an image view and two commands is blocked by the validator of 0bbeabf and accepted by this one. Two live checks gave PASS: the invented case of `FamilyTest` in 36 s with three commands, on the first version of this change, and an invented case about an image in 74 s with two commands, on this version. In both, the reviewer ran commands and called no other tool.
Turns: 17 Codex turns, 12 at `low` for the item types and the tool list and 5 at `max`; the review turns are in the pull request.
Field check to do: in each live check, count the `tool_call` rows of turn 2 in `progress.jsonl`, which keeps no tool name, and read every blocked reason that names a tool before adding it to the list.

## Account tools follow-up · 2026-12-19 (candidate)

Base 8be7339, outside a cycle. Issue #7. No real check read.
Cause: the reviewer could call tools that Kagami's rules exclude. A live listing with Kagami's flags (Codex 0.178.0-alpha.5, `gpt-6.3-astra`) held twelve direct tools, six of them the `collaboration` tools that start and steer other agents. Inside the `exec` cell it held 13 tools of Codex's own and the tools of each app that the Codex account connects. The flags `--disable multi_agent` and `--disable multi_agent_v2` do not remove the agent tools: by the Codex source at that tag, the model's own entry selects them unless `multi_agent_v2` is on or `agents.enabled` is false (`multi_agent_version_for_model`). By the same source, an app tool that the app marks as read-only needs no approval (`requires_mcp_tool_approval`), so `codex exec` would run the call. Every other app call would ask for an approval, and `codex exec` cancels each such request. Kagami blocks on the item of a call, after the call.
Change: the Codex call carries `--disable apps` and `-c agents.enabled=false`. The README asks for Codex 0.145 or later and names the apps among the things that are off. The integration note names the reply fields that the `retro` command of Kurama 1.4.0 reads. Words the models read: unchanged.
Prediction: no check that passed before fails, turn 1 costs fewer input tokens, and no check blocks on a `mcp_tool_call` or `collab_tool_call` item. Disproved by a block that names one of those items, or by a Codex start error that names `apps` or `agents.enabled` on a CLI from 0.145.
Proof: two tests of `FamilyTest`, whose simulated reviewer now refuses a call without the two settings, fail on 8be7339 and pass here; `make test-family` (20 tests), `make test-callers` (Shinobi 23 tests, Kurama 29 with one skipped: the memory test needs Omokage, which this target does not link). With the new flags the same listing held five direct tools and 13 in the cell, none from an app and none for agents, in a new thread and in a resumed one. Two live checks of an invented case about an image gave PASS: the first with `--disable apps` alone in 81 s, the second with both settings in 66 s and three commands. Turn 1 of the second used 10,720 input tokens, against 12,751 for the same case before the change. Release tags of Codex read: `apps` and both feature flags are known in each of the 11 tags read from 0.118.0 to 0.180.0-alpha.8; `agents.enabled` is absent in 0.144.0 and present in 0.145.0 and in each later tag read. Before that the `agents` table takes each unknown key as a role, so an older CLI is expected to stop at start. That, and the statement about app calls, rest on the source: no old CLI was run and no app tool was called.
Turns: 7 Codex turns, 3 at `low` for the listings (one of them with Shogun's flags) and 4 at `max` in the two live checks; the review turns are in the pull request.
Field check to do: after each Codex upgrade, repeat the listing with Kagami's flags and compare the names with the five tools in K17.

## Replay cases · 2026-12-20 (candidate)

Base 0b9ea03, outside a cycle. Issue #9, first of two pull requests. No real check read.
Cause: nothing showed what Kagami decides when a request needs a browser observation, and `improve/README.md` asks for cases before a change to what Astra reads (K11).
Change: `improve/replay.py` builds each variant in a temporary folder with the real Shogun and Niten helpers and simulated approvals, sends the variant's executor notes through Niten's reviews, runs a given Kagami with the real Codex and scores the reply against `improve/expect/`. Three invented cases: a History button that a keyboard user must reach in a 360 px window (an observed, a failed, a skipped and an outdated browser check, and a success report that the source contradicts), a literal label, and a task without UI. A failure must be the reviewer's own, name the expected concepts in one row and, where asked, cite the path; `never_pass` names criteria that must not pass whatever the verdict. `tests/test_replay.py`. Words the models read: unchanged.
Prediction: none; this measures 0b9ea03.
Proof: `make test-family` (27 tests), also with the helpers pinned in CI and on Python 3.9. Four runs of 0b9ea03, the last on the final runner and cases. The observed check, the skipped check and the label met their expectation in every run, the task without UI in three (the fourth failed on a runner defect, since fixed: a copy kept the time of an equally long file, so Git missed the change, and Kagami said so). The failed and the contradicted check came back BLOCKED in all four: a criterion whose scenario the proven defect had stopped was blocked, and BLOCKED outranks the defect. In three runs keyboard criteria passed on an observation of the last commit while the accepted working tree had changed the narrow layout since. Final run: 4 of 7, 1,058,358 tokens. After it the outdated variant's pattern also accepts a row that names both the clean commit and the accepted tree; the saved replies were scored again, and main's score did not change.
Turns: 58 Kagami turns at `max` on 0b9ea03 (one first job and four full runs); Astra at `xhigh` reviewed the design and the cases in six turns, together with the second pull request.
Field check to do: none.

## UI evidence · 2026-12-20 (candidate)

Base 0d27a3a (the replay cases), outside a cycle. Issue #9, second of two pull requests. No real check read.
Cause: in the cases of the first pull request on 0b9ea03, a criterion whose scenario a proven defect had stopped came back BLOCKED, which outranks the defect and sent it to the user (two variants, all four runs). Keyboard criteria passed on an observation of the last commit while the accepted working tree had changed since (three runs of four). Turn 2 received no executor notes: the reviewer looked for them in any folder of Niten's reviews.
Change: turn 2 receives `final_review`: the accepted `head` and `work_tree` of each repository, and the executor's notes of the Niten final review that produced the accepted result, tied to it by the attempt's folder, the request's fields and Niten's digest; otherwise `null`. A new final review during the check blocks it. The report records the attempt and a digest of the notes. `reviewer.md` (Astra's wording): source proves markup and literal labels; UI behaviour that source cannot establish needs a matching observation of the accepted working tree; reports and screenshots never replace one; a proven defect gives its verdict to the criteria it stops; otherwise BLOCKED with the exact check to rerun. `status` is unchanged. Words the models read: 719 -> 719.
Prediction: the failed and the contradicted check become IMPLEMENTATION_DEFECT; no keyboard criterion passes on missing or outdated evidence; the observed check, the label and the task without UI stay PASS; tokens do not grow. Disproved by a wrong PASS, or by a source-only requirement blocked for want of an observation.
Proof: `TestFinalReview`, `test_blind_then_inspect`, `test_change_during_the_check_blocks` and `FamilyTest.test_only_the_accepted_final_notes_reach_turn_two` fail on 0b9ea03 and pass here; `make test-family` (30 tests), `make test-callers` (Shinobi 51 tests, Kurama 41 with the memory test skipped). One final pair on the final code and wording: main 4 of 7, candidate 5 of 7 as scored then, 6 of 7 after the outdated variant's pattern also accepted a row that names both the clean commit and the accepted tree (saved replies scored again, no new run). Tokens 1,058,358 -> 754,028 (29% fewer), time 521 s -> 462 s. The candidate's miss: in the label case the reviewer passed every criterion, and Kagami lowered one PASS whose quote was not exact, the existing safeguard; the stopping rule agreed with Astra allowed no repeat. An earlier candidate pair, before the rule was limited to what source cannot establish, blocked a criterion about a button's label.
Result: prediction true, except the label case, whose miss the change did not cause.
Turns: 28 Kagami turns at `max` in the final pair and 14 in the earlier candidate run; Astra's reviews are counted in the first pull request's entry.
Field check to do: after five real checks with a UI requirement, count criteria blocked for want of an observation that the source alone proves (expect 0), and checks lowered for an inexact quote.

## The turn cap and the replay · 2026-12-23 (candidate)

Base 7562bdb, outside a cycle. Issue #14 and K22, from the review of the seven projects on 2026-12-23. No real check read, and no code changed.
Cause: the cycle's cap of 30 turns and its proof for a change to what Astra reads did not fit together. Seven variants on two versions are 28 turns, and the cycle's own reviews and the installed Kagami's check add at least six. Found by reading; no cycle has met the cap in this way.
Change: `improve/README.md`, with K22 and the form at the top of this ledger. Step 2 counts the turns both ways before the first one. The owner is asked when a count is above the cap, and only the owner allows more. A refusal before the first turn ends the cycle as `no change`, a later one as `inconclusive`. A call or check that would pass the estimate or the cap waits for the owner. Step 4 confirms the count for the chosen change. The form gains the two counts and the cap. Words the models read in `reviewer.md` and `SKILL.md`: unchanged.
Prediction: the next cycle that changes what Astra reads states its count before its first turn, and either reuses a baseline, or has the owner's allowance in its entry, or ends as `no change`. A cycle may end exactly at its cap. Disproved by a cycle that passes its estimate or its cap without the owner's approval, or that starts a fresh comparison without the allowance it needs.
Proof: none by a run. The design and the wording of the cap rule were agreed with Astra before the text was written; her review corrected step 2, which had let a cycle go on after a refusal. `make test`.
Result: not known until such a cycle runs.
Turns: 0 inside Kagami; the design answer and the review ran outside it.
Field check to do: at the next cycle that changes what Astra reads, compare the count of step 2 with the turns that the cycle spent, and look for a turn above the estimate or the cap that no approval covers.

## Accepted findings with their text · 2026-12-23 (candidate)

Base 7562bdb with the change for issue #14, outside a cycle. Issue #13 and K23, from the review of the seven projects on 2026-12-23; Niten's side is its issue #19. No real check read.
Cause: Niten records which findings the user accepted. Kagami passed on the scope, the note and the last feedback of each record, so its judge could not tell which limitation the user accepted, and the digest that guards a PASS did not change with the accepted findings. Found by reading; no wrong PASS is on record.
Change: `decision()` in `kagami.py` adds `findings` to a decision, with `id`, `severity` and `detail` of each usable entry of the record's `details`. A record with no usable entry gives the three keys as before. Turn 2 and the digest of the report use the same decisions; the path of Niten's review stays out of both. `docs/integration.md` names the field. CI moves its Niten pin from e03879c to 0344c50, the first commit of Niten's `main` that writes `details`; the other three pins stay. Words the models read in `reviewer.md` and `SKILL.md`: unchanged. What Astra reads in turn 2: `user_decisions` gains `findings` when Niten recorded the text, and is the same otherwise.
Prediction: a judge that reads the accepted finding stops reporting that limitation as a defect of the result, and a PASS no longer holds after the accepted text changes. Nothing changes for a run without an acceptance or with a record of an earlier Niten. Disproved by a stored PASS that stops holding for such a run.
Proof: `test_accepted_findings_come_with_their_text` and `FamilyTest.test_accepted_findings_reach_the_judge` fail with the helper of the base and pass here; the second one runs a real Niten through revise, a repeated finding and `accept`, and also fails with Niten at the old pin. A record without `details` gives the digest `d5f0b6be134fbfa8`, which the helper of the base gives for the same record. `test_blind_then_inspect` and `test_status` now carry a finding through turn 2, the digest and `status`; they pass with the helper of the base too, because they hand the decisions in. With Shogun 27ab7a9, Niten 0344c50, Shinobi 9ae0916 and Kurama ad59dec, the pins of CI: `make test-family` 32 tests, none skipped; `make test-callers` Shinobi 23 tests, Kurama 29 with the memory test skipped.
No replay: the runner calls Niten's `start` and `review` and never `accept`, so no variant in `improve/expect/` has an acceptance. Turn 2 reads the same input in all seven on both versions, and the cases cannot tell the versions apart.
Result: prediction true as far as the tests go. The effect on a real judge is not measured.
Turns: 0 inside Kagami; counted before the first turn: 0 without the cases, 0 with them, as no call was planned; the review ran outside it.
Field check to do: at the next three real checks of a run with an accepted finding, read whether a decisive row names that finding as a defect (expect none), and whether `status` holds until the acceptance changes.
