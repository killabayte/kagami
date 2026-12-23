# Ideas

One entry per idea. Status is `open`, `accepted N` (merged in cycle N), `rejected N` with the condition that reopens it, or `watch`. Code references are for commit 3b224d9, the state before cycle 0, unless an entry says otherwise.

Two independent reviews, Fable 5.2 and Astra 6.3 at `xhigh` (2026-12-17), produced these ideas; see `research/cycle-0/`. Cycle 0 applied the Kagami side of most of them. What is still open needs a sibling change or the case runner (K11). The Kurama follow-up covers K9, K13, K14 and K16. K7 still needs measurement.

## K1. A PASS needs evidence that the script can find (accepted 0)

- **Problem.** Evidence was any non-empty string, and one successful command was enough (`verify.py:36`, `:54-71`, `:119-132`). Both reviewers reproduced a PASS, exit code 0, with one `true` command and citations of files that do not exist.
- **Change.** Each check carries `lines` (repository, path, line range, exact quote). Kagami reads every cited range from the working tree that Niten's final review accepted (Niten's object store), so ignored files, links and the Shogun run never count, and it returns no quote or excerpt for an unconfirmed citation. A PASS without a line citation it can confirm becomes BLOCKED with `reviewer_verdict: "PASS"`. The script only lowers a verdict. Command citations were tried in rounds 1 to 10 and removed: matching a cited command to one that ran needs shell parsing, and every round found a new way it went wrong, while a command never decided a PASS alone.
- **Check.** `TestEvidence`, `FamilyTest.test_invented_citation_is_not_a_pass`.
- **Open.** Whether a cited file also appeared in a command of turn 2 is not recorded yet (Fable): a relevance signal for a later cycle.

## K2. A defect that no criterion covers has a place (accepted 0)

- **Problem.** Turn 2 had to return exactly one row per criterion. An extra row for a regression outside the criteria blocked the run after both paid turns (Fable, reproduced).
- **Change.** `other`: non-PASS findings outside the criteria, counted for the verdict.
- **Check.** `test_precedence`, `test_reason_names_the_decisive_finding`.

## K3. Every check leaves a report, and a PASS can be checked later (accepted 0)

- **Problem.** Kagami printed JSON and stored nothing (`verify.py:183-185`). A rerun could not find a current PASS, nothing showed whether a commit is the accepted result, and there was no rating.
- **Change.** `RUN/kagami/` with its own `.gitignore` (`*`), as Niten does: per check `report.json`, `report.md`, `criteria.json` (before turn 2) and `progress.jsonl`; `feedback.md`. Commands `status` (does the PASS still hold: same Niten result, or `HEAD^{tree}` equals the accepted tree in every repository), `progress` and `feedback`. Astra preferred a state folder outside the project; the run folder with its own ignore file keeps reports next to Niten's patches, and Git never lists them (tested).
- **Check.** `test_report_stays_out_of_git`, `test_status`, `FamilyTest.test_accepted_result_and_commit`.

## K4. Kagami reads the Codex event stream as Codex sends it today (accepted 0; live check open)

- **Problem.** `plan` is not a Codex item; `todo_list`, warning items and a retried top-level `error` each blocked a paid run; a missing `status` counted as success; `stdout.splitlines()` split a JSON line at U+2028 (both reviewers).
- **Change.** Quiet items `agent_message`, `reasoning`, `todo_list`, `error`; `command_execution` only in turn 2, completed with exit code 0 and `status: completed`; any other item blocks and is named; top-level `error` events become warnings; a model reroute blocks; one `turn.started` at most; lines split on newline characters only; events streamed to `progress.jsonl`.
- **Check.** `TestEvents`, `TestCodexProcess`.
- **Codex 0.178 (follow-up, 2026-12-19).** A call of a tool that has no item type of its own now arrives as `tool_call` with the tool's name. A wait (`sleep`) and a look at an image (`view_image`) arrive in every thread, also in the resumed thread of turn 2. A function call, such as a note to the user (`send_message_to_user_async`), and the tool `exec`, through which a model in Code Mode runs every command, arrive in a new thread only: the start of a thread asks for these events and a resume does not (`exec/src/lib.rs` at 0.178.0-alpha.5, 0.178.0, 0.179.0, 0.180.0-alpha.8 and main). In turn 2 these four are quiet. Every other tool that Codex reports, and every reported tool in turn 1, blocks with its name in the reason. Open for the owner: a note or a wait in turn 1 blocks, because turn 1 allows no tool; `view_image` is not a command, and the list lets it pass in turn 2 because it only reads. Add a tool only after a block names it.
- **Live check (cycle 0).** Two checks with the real Codex at `max` on the invented case of `FamilyTest`: see `research/cycle-0/live-check.md`. The event types matched, and the first check showed that Astra numbered repositories from 0, which the turn-2 prompt and the rules now fix.

## K5. Niten reports its own result (open, Niten)

- **Problem.** Kagami recomputes Niten's version and reads its private `session.json` (`verify.py:94-116`). Niten's `changed_sources` checks only the sources it pinned, so a source added after the start, or a removed implementation link, passed (Astra, reproduced). A user decision accepted in Niten reached no prompt (Fable, reproduced).
- **Change.** Done in Kagami: the source paths must equal Niten's pins, an implementation link must point where it did, and accepted decisions go to turn 2 only. Open in Niten: `status` (or an `acceptance` command) reports `version`, `binding`, `repos`, `final`, the source inventory with drift, and `accepted`, under its lock; then Kagami drops the private read. Coordinate with Niten N5.
- **Check.** `FamilyTest.test_unreviewed_source_blocks_before_any_model_call`; `test_blind_then_inspect` for the decisions.

## K6. A blocked check says what to do (accepted 0)

- **Problem.** Reasons were Python command lines, "returned non-zero exit status 2" or "Niten incomplete or sources changed" (Fable, reproduced). Two 1,800-second turns and two Niten calls could outlast Kurama's 3,600-second call (Astra).
- **Change.** Niten's own stderr, its status and changed sources, Codex's `turn.failed` or `error` message, a missing Codex or Niten named with its variable; one deadline of 3,300 seconds for the whole check.
- **Check.** `test_unreviewed_source_blocks_before_any_model_call`, `test_change_during_the_check_blocks`, `test_failure_reason`, `test_deadline_stops_what_a_launcher_started`.

## K7. The same request keeps the same criteria (open, measure first)

- **Problem.** Every check derives new criteria, so a repair can be judged against other criteria than the ones it failed, and the repair loop need not converge (Fable, inferred from the code).
- **Change.** Criteria are now kept per check (`criteria.json`). Open: reuse them for a later check of the same request and reviewer text, with one fresh turn. Kurama's double asserts a blind call before each inspection and reserves two units, so reuse waits for Kurama. Measure with K11 first.

## K8. `/kagami`, and Niten names it (skill accepted 0; Niten sentence open)

- **Problem.** A user started Kagami with two absolute paths and read raw JSON. Nothing told the user that the check exists or that it must run before the commit.
- **Change.** A thin skill that runs the helper and shows the card; Claude never judges. Astra argued for a command only, because a Claude wrapper adds a participant; the skill keeps the verdict in the script and only relays it, which keeps the family's `/name` flow. Open in Niten: the final card names "/kagami before you commit".

## K9. Settings as in the family (accepted 0; Kurama follow-up)

- **Change.** `KAGAMI_MODEL`, `KAGAMI_EFFORT`, `KAGAMI_NITEN`, `KAGAMI_CODEX`; `models.json` removed. Kurama now passes the variables. Remove `--config`.

## K10. The family's shell and Kagami's own contract tests (accepted 0)

- README, guide, cover, license, CI with pinned siblings, Makefile, installer, `docs/integration.md`, a family test with real Shogun and Niten, `make test-callers`.

## K11. Invented acceptance cases with a planted defect, scored by a script (accepted, issue #9)

- **Change.** `improve/cases/<case>/` (request, clarifications, reviewed plan, base repository, variants of the change with the executor's notes for Niten's reviews), `improve/expect/<case>.json` (verdict, and for a failure the words its decisive row names and the path it cites), `improve/replay.py` (builds each variant outside the clone with real Shogun and Niten and simulated approvals, runs a given Kagami with the real Codex, scores). The first cases came with issue #9: a UI request with an observed, a failed, a skipped and an outdated browser check and a report that the source contradicts, a source-only label and a task without UI. Every change to what Astra reads waits for it.
- **Open.** The staging boundary (PASS against PLAN_DEFECT) and the later correction (PASS against IMPLEMENTATION_DEFECT) from the first plan.
- **Check.** `tests/test_replay.py`.

## K12. Criteria name the request blocks they cover (open, measure with K11)

- **Problem.** Turn 1 can drop an obligation, and turn 2 then passes every criterion it was given (Astra).
- **Change.** Number the task and clarification blocks; each criterion names its blocks, and every block is covered or marked superseded. Keep `criteria` a list of strings for Kurama. Risk: false blocks from over-segmentation.

## K13. Kurama never reuses a receipt for another result (accepted, Kurama follow-up)

- **Problem.** After an interruption, Kurama consumed a saved PASS for a result that changed and passed Niten's final review again (Astra, reproduced).
- **Change.** In Kurama's `verify`, compare the receipt's `version` and `result_sha256` with the live result before using it.

## K14. Reviewer text never becomes a user clarification (Kurama side accepted, Kurama follow-up; Shogun open)

- **Problem.** Kurama writes Kagami observations into Background as JSON that keeps U+2028; Kagami's `splitlines()` turned one into a `## Clarifications` section (Astra, reproduced). A direct clarification holding a `## ` line loses what follows (Shogun).
- **Change.** Done in Kagami: sections split on newline characters only. Kurama escapes line separators. Still open until Shogun quotes direct clarifications as Shinobi does (Shinobi S4), and later exposes user turns as data.

## K15. A commit after Niten's final review keeps the check possible (open, Niten N3)

- **Problem.** Committing the approved change turns Niten's `complete` into `final_review`, so Kagami refuses (Fable, reproduced).
- **Change.** Niten N3. Until then the skill, the README and the reason say "check before you commit", and `status` confirms a commit that equals the accepted tree.

## K16. Kurama's tests speak today's Kagami contract (accepted, Kurama follow-up)

- **Problem.** Kurama's simulated Codex sends a bare `command_execution` item and a check with no citation, so 10 of its 29 tests fail against cycle 0: no successful inspection, then BLOCKED. Its tests also inherit `KAGAMI_CODEX`, so an exported real CLI would be called from the offline suite (both round-2 reviewers).
- **Change.** The simulated inspection now has a completed command and a confirmed citation. Tests use an isolated environment. CI and `make test-callers` run both callers.

## K17. The global Codex instructions reach the reviewer (watch)

- `--ignore-user-config` skips `config.toml`, not `~/.codex/AGENTS.md` (Fable). A dedicated `CODEX_HOME` would isolate it but needs the user's login there. The README asks the user to keep that file free of project hints.
- Tools of the user's Codex account reached the reviewer too (one live listing with Kagami's flags, 2026-12-19, Codex 0.178.0-alpha.5): the six `collaboration` tools, although the flags turn `multi_agent` and `multi_agent_v2` off, and the tools of each app that an account connects. A call of one blocked the check, but only after the call: by the Codex source at that tag, an app tool that the app marks as read-only needs no approval, so `codex exec` would run it. No app tool was called to confirm that. Since issue #7 the Codex call carries `--disable apps` and `-c agents.enabled=false`. The same listing then holds five direct tools (`wait`, `request_user_input_async`, `send_message_to_user_async`, `exec`, `sleep`) and 13 tools inside the `exec` cell, all Codex's own, in a new thread and in a resumed one. The key `agents.enabled` exists from Codex 0.145.0, so the README asks for that version. Watch: a newer Codex can bring another group of tools. After a Codex upgrade, ask the reviewer with Kagami's flags to list the tools it can call.

## K18. Stale family references (accepted, Kurama follow-up)

- Shinobi’s follow-up names Kurama and tests Kagami a686267. Its old S10 note about a shared models file is obsolete.

## K19. Niten's review patches follow Git replacement objects (open, Niten)

- **Problem.** Kagami reads Niten's trees with `GIT_NO_REPLACE_OBJECTS`, Niten writes its review patches without it. A `git replace` set up in the repository before Niten starts can hide a source deletion from Niten's final patch while Kagami, reading the real trees, sees the deletion as reviewed (Astra, round 7). It needs a replacement object the user created in their own repository.
- **Change.** Niten sets `GIT_NO_REPLACE_OBJECTS=1` for its snapshots and patches, as Kagami does. Astra confirmed that this restores the deletion in the patch.

## K20. Sources the accepted result cannot show (idea, Niten)

- **Problem.** A Shogun source that links to a file inside a repository is pinned by Niten as an implementation file, by path only. If Git ignores that file, a later change to it is invisible to Niten and to Kagami (Astra, round 4). Cycle 0 guarded this in Kagami and dropped the guard in the simplification, because it needs an unusual setup and Shogun itself reports the source change.
- **Change.** Niten pins the content of an implementation source that its snapshot does not hold, and reports it in `changed_sources`.

## K21. A UI requirement needs a matching browser observation (accepted, issue #9)

- **Problem.** Source alone cannot show that a keyboard user reaches a button in a narrow window. Turn 2 received no executor notes: the reviewer found them on its own in any folder of Niten's reviews. In the invented cases of K11, on 0b9ea03, a criterion whose scenario a proven defect had stopped came back BLOCKED, which outranks the defect and sent it to the user (two variants in every run), and keyboard criteria passed on an observation of the last commit although the accepted working tree had changed the narrow layout since (three runs of four).
- **Change.** Turn 2 receives `final_review`: the accepted `head` and `work_tree` of each repository, and the executor's notes of the Niten final review that produced the accepted result, tied to it by the attempt's folder, the request's fields and Niten's digest (`final_review()`). Notes that cannot be tied are `null`, and a new final review during the check blocks it. The reviewer's rules: source proves markup and literal labels; UI behaviour that source cannot establish needs a matching observation of the accepted working tree; reports and screenshots never replace one; a proven defect gives its verdict to the criteria it stops; otherwise BLOCKED with the exact check to rerun.
- **Open.** `status` keeps a PASS when Niten's final review runs again with other notes for the same files. The report records the attempt and a digest of the notes, but Kurama's receipt compares only `version` and `result_sha256`. Niten's skill could ask the executor to record, with every browser check, the commit and a clean tree or the tree itself.
- **Check.** `TestFinalReview`, `test_blind_then_inspect`, `test_change_during_the_check_blocks`, `FamilyTest.test_only_the_accepted_final_notes_reach_turn_two`; the cases of K11.

## K22. Count the turns of a cycle before the first one (accepted, issue #14)

- **Problem.** The cycle allows 30 model turns. A change to what Astra reads must run every case through both versions: seven variants of two turns on two versions are 28. The consult, the plan review, a stage review, the final review and the check by the installed Kagami add at least six, so such a cycle needs 34 unless a baseline can be reused. The text named no way out, and a cycle would have met the cap in the middle of its proof.
- **Change.** Step 2 counts the turns both ways, without the cases and with them, before the first turn is spent. Above the cap the owner is asked to raise it to the higher count, and the ledger records the cap that the owner allowed. If the owner refuses, the cycle ends as `no change` with the idea kept open. The rule of 30 turns says that only the owner allows more, and that a call or check that would pass the estimate or the cap waits for the owner. Step 4 confirms the count for the chosen change. The ledger's form has a place for the two counts and the cap. The closing estimate of the guide names both costs of the cases: two turns per variant with a reusable baseline, four without one.
- **Left out.** A cycle that only records a baseline, so that the next one can reuse it. It would split one comparison over two budgets and pass the owner's cap without the owner.
- **Check.** No test: the text is read by the model that runs a cycle. The first cycle that changes what Astra reads shows whether the count was right.

## K23. The judge reads which findings the user accepted (accepted, issue #13)

- **Problem.** Niten records which findings the user accepted. Kagami passed on the scope, the note and the last feedback of each record only. Its judge could not tell which limitation the user accepted, and the digest that guards a PASS did not change when the accepted findings changed.
- **Change.** From Niten's issue 19 on, a record of an acceptance has `details` with the text of each finding. `decision()` adds `findings` to a decision, with `id`, `severity` and `detail` of each usable entry: an object with a nonempty string `id` and a string `detail`. A record with no usable entry gives the three keys as before, so its digest stays and a stored PASS still holds. The path of Niten's review stays out of the judge's input and of the digest: a moved run is the same decision. The second turn and the digest use the same decisions. `reviewer.md` is unchanged.
- **Check.** `test_accepted_findings_come_with_their_text`, `test_blind_then_inspect`, `test_status` and, with a real Niten, `FamilyTest.test_accepted_findings_reach_the_judge`.

## K24. A case with an accepted finding (accepted, issue #17)

- **Problem.** K23 let the judge read which findings the user accepted, and was proven with a simulated judge only. The runner never called Niten's `accept`, so no case could show what a real judge does with an accepted limitation.
- **Change.** A variant may hold `accept.json`: the variant whose change it delivers, the finding that the simulated reviewer of Niten's final review keeps open, the feedback of the next round and the user's note. The runner takes it through `revise`, `ask_user` and the real `accept`. `retries` has the pair `capped` and `waived`: one change that caps the wait at four seconds, without and with the acceptance.
- **Design.** Agreed with Astra in a consult before the proof turns; the consult was itself a counted turn. The note names only the finding's ID: "accepted as delivered" could be read as accepting every deviation. Her review of the branch then tightened the scoring of `capped`. Its row must name the cap or a clamp as a whole word, say outright that the wait does not double, or give the figures 4 and 8, and it must cite line 7 or 20 of `fetch.py`, where the cap is set and applied. "The waits double correctly, but the default is wrong" and "the test captures the waits" no longer fit.
- **Check.** `test_an_accepted_variant_is_the_same_change_as_the_one_it_names`, `test_every_variant_is_a_complete_delivery_that_does_not_name_itself`, `test_a_capped_wait_must_be_named_as_one`. Both variants twice on the Kagami of `main`: as expected all four times.
- **Open.** One case and one kind of limitation. An acceptance at a numbered stage, a critical finding, and two findings of which only one is accepted have no case. Which record of the finding the judge reads is not isolated. The field check of K23 on real checks stays open. With nine variants, a comparison of two versions costs 36 replay turns, and 42 with the six of a cycle, before any repeat: above the cap of 30, so K22's way through the owner applies.
