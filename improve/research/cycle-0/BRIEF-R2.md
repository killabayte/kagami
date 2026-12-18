# Kagami: expert brief, round 2 (blocking defects only)

## Context

In round 1 you and another expert reviewed Kagami 3b224d9 independently (`BRIEF-R1.md`, `r1-astra.md`, `r1-fable.md` in this folder). The merged result is now in the working tree of the `kagami` clone in your folder, uncommitted on top of 3b224d9: run `git status` and `git diff HEAD` there, and read the new files. `improve/research/cycle-0/README.md` records how the two reports were merged and how the disagreements were decided; `improve/IDEAS.md` lists what was applied (K1 to K4, K6, K8 to K10) and what stays open for siblings.

The main changes:

- The helper is `skills/kagami/scripts/kagami.py` (`verify`, `status`, `progress`, `feedback`); the root `verify.py` calls `verify` with the same arguments for Kurama and Shinobi.
- Evidence: each check has `lines` (repo, path, start, end, quote) and `commands` (command, quote). The script confirms them; a PASS without a confirmed citation becomes BLOCKED. `other` holds defects outside the criteria.
- Codex events as Codex sends them today; one deadline of 3,300 seconds; reasons that say what to do.
- Source paths must equal Niten's pins; accepted Niten decisions go to turn 2 only; clarifications split on newline characters only.
- Reports in `RUN/kagami/NNN/` with `RUN/kagami/.gitignore` = `*`.
- Settings `KAGAMI_MODEL`, `KAGAMI_EFFORT`, `KAGAMI_NITEN`, `KAGAMI_CODEX`; `models.json` removed; `--config` kept in Kurama's exact form.
- A thin `/kagami` operator skill (`skills/kagami/SKILL.md`); Astra's rules moved to `skills/kagami/reviewer.md`; `install.py`.
- README, guide (`site/`), cover, LICENSE, CI, Makefile, `docs/integration.md`, `improve/`.
- The `kurama` clone holds one uncommitted change to its test double (`tests/provider.py`, idea K16), which this Kagami needs.

All suites pass: `make test`, `make test-family` (real Shogun and Niten) and `make test-callers` (Shinobi's 23 tests and Kurama's 29 against this checkout), each run from the `kagami` clone with `FAMILY=..`.

## Your task

Work alone. Do not read the other expert's round-2 output. Change nothing in the six clones; copy what you need into a scratch folder inside your working folder. Make no paid model call.

Report **blocking defects only**: something that makes a PASS wrong, blocks a sound change, breaks a sibling (Shogun, Niten, Shinobi, Kurama, Tengu), loses or leaks private data, or makes a documented command or claim false. Reproduce each one with the real helpers, disposable Git repositories and a simulated Codex, or cite `file:line` exactly. Polish, style and ideas that are already listed as open in `improve/IDEAS.md` are out of scope unless the merged change made them worse.

Check at least:

1. The evidence check (`read_lines`, `ground`, `bare`): can a PASS still pass on evidence that does not exist or that lies outside the reviewed result? Does it block sound evidence that a real Codex reviewer would give (paths, quotes with whitespace or Unicode, CRLF files, command wrapping)?
2. The event stream and the subprocess (`validate_events`, `turn`): real Codex JSONL, timeouts, a killed process, large output, stderr.
3. The handoff (`snapshot`): the source inventory check against Niten's pins, symlinks, nested folders, a run outside the repository, multiple repositories.
4. Records: can `RUN/kagami/` change Shogun's or Niten's status, reach Git, or be confused between checks? `status`, `progress`, `feedback`.
5. Kurama and Shinobi contracts: exit codes, stdout, `--config`, `verify.py` arguments, the `SKILL.md` path, the mock that Shinobi copies.
6. The skill, the README, `docs/integration.md` and the guide: anything false.

## Output

At most six findings, most severe first. For each: the defect, the reproduction or `file:line`, and the smallest fix. Then one line: **GO** (no blocking defect) or **NO-GO**. Under 1,200 words.
