# Integration

What the sibling projects rely on. Change any of it only together with the sibling, and keep the tests in `tests/test_kagami.py` that name it.

## Commands

`python3 verify.py RUN [--niten PATH] [--config FILE]` is the stable entry point. It runs `skills/kagami/scripts/kagami.py verify` with the same arguments. `RUN` is a Shogun run folder (`.shogun/plans/<id>`) or its `plan.md`.

| Command | Input | Output |
| --- | --- | --- |
| `verify RUN [--niten PATH] [--config FILE]` | none | One JSON object (below). Exit code `0` for PASS, `1` for any other verdict from the reviewer, `2` when the check could not complete. |
| `status RUN [--niten PATH]` | none | `report`, `attempt`, `verdict`, `route`, `finished`, `holds`, `note`, sometimes `detail`. A PASS holds only while the reviewed Shogun inputs still give the report's `version`, Niten reports no changed source, Niten's newest approved trees still equal `trees` and its user decisions still give `decisions`. Then either every repository's `HEAD^{tree}`, without the Shogun run folder, equals `trees`, or Niten is `complete`. The newest PASS counts unless a later check reached another verdict; a later check blocked before any verdict is shown as `latest`. |
| `progress RUN` | none | `attempt`, `running`, `turn`, `commands`, `minutes`, `quiet_seconds` |
| `feedback RUN` | stdin: `{"rating": 1-5, "change": "..."}` | `feedback`, `rating`, `attempt` |

`status`, `progress` and `feedback` print `{"error": "..."}` and exit with code 2 on a bad run path or input.

### The `verify` reply

A completed check prints `verdict`, `route` (`user`, `Shinobi`, `Shogun`, `Niten` or `done`), `next`, `criteria` (strings, numbered from 1 by position), `checks`, `other`, `model`, `effort`, `thread`, `version`, `result_sha256`, `trees`, `decisions`, `request`, `kagami`, `warnings`, `usage`, `inspected` (the number of successful read-only commands in turn 2), `seconds`, `started`, `finished`, `attempt` and `report`. Fields are only added.

- Each check has `id`, `verdict`, `evidence` (a string), `lines` (`repo` numbered from 1, `path`, `start`, `end`, `quote`, and after the check `excerpt` and sometimes `problem`). A line citation counts only for a regular file of the working tree that Niten's final review accepted, read from Niten's object store (`niten/<version>/objects-<n>`) with Git replacement objects ignored, and only when the cited lines hold the quote exactly: only line endings and line breaks at its ends are normalized, and every space counts, indentation included. Commands are not evidence: a `commands` field a caller still sends is dropped. An unconfirmed line citation keeps its location and `problem`, and Kagami clears its `quote` and `excerpt`. Text from an ignored file therefore never reaches the report or a caller through a citation. `evidence` is the reviewer's free text, which no script can filter; the reviewer's rules forbid quoting secrets or ignored files there. A PASS that Kagami could not confirm becomes `BLOCKED` and keeps `reviewer_verdict: "PASS"`.
- `other` holds defects that no criterion covers. They are never PASS and count for the verdict. An unconfirmed PASS decides the verdict only when the reviewer reported no defect.
- Any verdict but PASS also carries `reason`: the verdict and the evidence of every check and `other` row with that verdict.
- `version` identifies the reviewed Shogun inputs with Niten's version calculation. `result_sha256` identifies Niten's final snapshot. `trees` holds the working tree of each repository from that snapshot, which `status` compares with `HEAD^{tree}` after a commit. `decisions` is a digest of the user decisions Niten recorded.
- A check that could not complete prints `verdict: "BLOCKED"`, `route: "user"`, `reason`, and `report` when a report was written.

## Settings

| Variable | Default | Meaning |
| --- | --- | --- |
| `KAGAMI_MODEL` | `gpt-6.3-astra` | Codex reviewer model |
| `KAGAMI_EFFORT` | `max` | One of `high`, `xhigh`, `max`, `ultra`. The report records it. |
| `KAGAMI_NITEN` | the installed `skills/niten/scripts/niten.py` under `$CLAUDE_CONFIG_DIR` or `~/.claude` | Trusted Niten helper, overridden by `--niten` |
| `KAGAMI_CODEX` | `codex` on `PATH` | Codex CLI |

`--config FILE` takes Kurama's pinned profile, exactly `{"solo": {"model": "MODEL", "kagami": "max"}}`. It wins over the environment, and any other effort is refused.

## Files

Kagami writes only inside the Shogun run, in `RUN/kagami/`:

- `.gitignore` with `*`, written first, as Niten does for `RUN/niten/`. Every file is written through a temporary file and renamed into place.
- One folder per check, `001/`, `002/` and so on: `progress.jsonl` (event types and times, no content), `criteria.json` (written before turn 2), `report.json` (the printed reply) and `report.md` (the card the skill shows).
- `feedback.md`: one entry per rating.

Shogun's review fingerprint covers `context.md` and `sources/`, and Niten's snapshot leaves the run folder out, so these files change neither status.

## What each sibling uses

| Sibling | Uses |
| --- | --- |
| Shogun | Kagami reads `state.json` (`review.id`), `task.md`, `context.md`, `settings.json` and `plan.md`. Turn 1 receives `task.md` and the `## Clarifications` sections of `context.md`, found as Shogun finds sections: lines that start with `## `, split on newline characters only. |
| Niten | Kagami calls `niten.py status RUN` and requires `status: complete` and no `changed_sources`. It recomputes Niten's version (`binding()` in `niten.py`) and reads `niten/<version>/session.json`: `binding`, `repos`, `final`, `sources` and `accepted`, and the accepted trees in `niten/<version>/objects-<n>`. The files under `sources/` must be the ones Niten pinned at start,, each resolving to the same target. Accepted user decisions go to turn 2 only. This read of Niten's private file stays until Niten reports these fields itself (K5 in `improve/IDEAS.md`). |
| Shinobi | `RESEARCH_GAP` sends the user back to Shinobi. Shinobi's `test_full_pipeline` copies `tests/mock_cli.py` as its `codex` command and runs `verify.py RUN --niten PATH` from the checkout in `SHINOBI_TEST_KAGAMI`. |
| Kurama | Writes `kagami.json` in the `--config` form, calls `verify.py RUN --niten PATH --config FILE`, accepts exit codes 0, 1 and 2, and checks `model`, `effort == "max"`, `criteria`, check `id`s, non-empty `evidence` and `reason`. Its `doctor` requires `skills/kagami/SKILL.md`. Its simulated Codex (`tests/provider.py`) must send `status: "completed"` on the inspection command and one confirmed line citation per PASS, and its tests must drop `KAGAMI_*` variables (K16). |
| Tengu | Reviews this repository (`skills/tengu/targets.json`). |

## Tested revisions

| Sibling | Commit | Where |
| --- | --- | --- |
| Shogun | e6a372e | CI and `make test-family` |
| Niten | b346afa | CI and `make test-family` |
| Shinobi | 355d937 | CI and `make test-callers` run its suite with this checkout as Kagami |
| Kurama | 1b0da77 | Not run yet: its simulated Codex sends no citation and no command `status`, so 10 of its 29 tests fail against this checkout. Its real engine needs no change. K16 in `improve/IDEAS.md` holds the change; Kurama's work is planned after the other members. |

To move a pin, run `make test-family` and `make test-callers` against the new sibling commit, then update `.github/workflows/ci.yml` and this table in the same pull request.
