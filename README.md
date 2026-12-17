# Kagami · 鏡

Kagami checks a completed [Niten](https://github.com/killabayte/niten) change against the user's original request. A single Codex reviewer first writes acceptance criteria without seeing the plan. It then inspects the implementation and returns evidence for each criterion.

[Quick start](#quick-start) · [How it works](#how-it-works) · [Verdicts](#verdicts) · [Review instructions](skills/kagami/SKILL.md) · [Tests](#tests)

## Quick start

Use macOS or Linux, Python 3.9+, Git and an authenticated Codex CLI. Start with a completed Niten run for a reviewed [Shogun](https://github.com/killabayte/shogun) plan. Keep the three trusted checkouts together in a tools directory outside the project under review.

```sh
git clone https://github.com/killabayte/kagami.git
cd kagami
python3 verify.py --help
```

Set `RUN` to the actual Shogun run directory, then run the verifier from the Kagami checkout.

```sh
RUN="/absolute/path/to/project/.shogun/plans/RUN_ID"
NITEN="$PWD/../niten/skills/niten/scripts/niten.py"
python3 verify.py "$RUN" --niten "$NITEN"
```

Use the same Niten helper that produced the implementation. Kagami reads its local [review instructions](skills/kagami/SKILL.md) directly. No separate skill installation is required.

## How it works

A change can follow a plan perfectly and still miss a user constraint. Suppose the task says to change staging only. Kagami records that boundary before reading a plan that might accidentally include production.

```mermaid
flowchart TD
    A["Niten status and source checks"] --> B{"Complete and current?"}
    B -->|No| X["BLOCKED"]
    B -->|Yes| C["Turn 1 · Derive criteria from the request"]
    C --> D["Turn 2 · Inspect the plan and repositories"]
    D --> E{"Same result and complete evidence?"}
    E -->|No| X
    E -->|Yes| F{"All criteria pass?"}
    F -->|Yes| G["PASS"]
    F -->|No| H["Report the responsible stage"]
```

1. **Check the handoff.** Kagami checks Niten status, the Shogun review ID, the four bound input files and the final Niten snapshot. Changed external sources stop the run.
2. **Derive criteria.** A fresh Codex thread receives the task and ordered clarification sections from the Shogun context. The first turn allows no tool calls.
3. **Inspect.** The same thread receives the numbered criteria, plan and repository paths. Kagami requires at least one successful command and exactly one verdict with evidence for each criterion.
4. **Recheck.** Kagami repeats the handoff checks. A different thread, a changed result or incomplete evidence blocks acceptance.

## Verdicts

The command prints JSON to standard output. For mixed results, the first applicable row wins.

| Verdict | Next step |
| --- | --- |
| `REQUIREMENT_CONFLICT` | Ask the user to resolve incompatible requirements. |
| `BLOCKED` | Restore missing evidence or access, then verify again. |
| `RESEARCH_GAP` | Return the missing fact to [Shinobi](https://github.com/killabayte/shinobi). |
| `PLAN_DEFECT` | Revise the plan with Shogun and obtain a fresh review. |
| `IMPLEMENTATION_DEFECT` | Return the failing criterion and evidence to Niten. |
| `PASS` | Every criterion passed for this result. |

**Exit codes** · `0` means PASS. `1` means the reviewer returned a non-passing verdict, including a reviewer-reported block. `2` means verification could not complete. Inspect `verdict` and `route` before automating recovery. The standalone command reports the next step and leaves repairs and retries to the caller.

A completed review includes `criteria`, `checks`, the Codex thread ID, the requested model and effort, and two identifiers.

- `version` identifies the reviewed Shogun inputs using Niten's version calculation.
- `result_sha256` identifies Niten's final snapshot, including repository paths, HEAD, index and working trees. A repair can change this digest while the plan stays the same.

Keep any saved report outside the project. Re-run verification after a correction.

## Model and data boundaries

[models.json](models.json) requests `gpt-6.3-astra` with `max` effort. Pass `--config /path/to/models.json` to use a compatible `solo` profile, including Shinobi's. The wrapper requires the literal effort setting `max`. The output records requested settings. Confirm access in the client before using a new profile.

Codex must support JSON events, structured output, thread persistence and `exec resume`. The wrapper requests read-only access, disables web search and delegation, and checks tool events after each turn. The first-turn separation is a prompt boundary. A successful command alone cannot establish that the evidence is relevant or correct.

Use a trusted, isolated workspace without credentials or production access. Approved inputs and inspected content can reach the model provider. Codex retains thread data according to client settings. Niten's status command can maintain lock, ignore and snapshot metadata. Kagami does not apply repairs, push commits or deploy changes.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

Tests use simulated model events. They cover missing inspections, prohibited tools, incomplete evidence, mixed verdicts and changes during review. [Shinobi's integration test](https://github.com/killabayte/shinobi#development) accepts `SHINOBI_TEST_KAGAMI` set to this checkout and exercises the handoff through Shogun and Niten.
