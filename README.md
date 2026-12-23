[![Kagami acceptance guide](media/kagami-cover.webp)](https://killabayte.github.io/kagami/)

# Kagami

Kagami checks a finished [Niten](https://github.com/killabayte/niten) change against what you first asked for. One Codex reviewer, Astra, writes the acceptance criteria before it sees the plan. Then it inspects the change and cites the lines behind each verdict. Kagami reads every citation itself, so a PASS needs evidence that exists.

[Interactive guide](https://killabayte.github.io/kagami/#walkthrough) · [Offline guide](https://github.com/killabayte/kagami/archive/refs/heads/gh-pages.zip) · [Quick start](#quick-start) · [Settings](#settings) · [Integration](docs/integration.md)

## Quick start

You need Python 3.9 or later, Git, Claude Code and an authenticated Codex CLI 0.145 or later on macOS or Linux, and the [Niten skill](https://github.com/killabayte/niten#quick-start) with its Shogun run.

```sh
git clone https://github.com/killabayte/kagami.git
cd kagami
python3 install.py
```

The installer links `~/.claude/skills/kagami` (or `$CLAUDE_CONFIG_DIR/skills/kagami`) to this clone and says whether it finds the Codex CLI. Keep the clone in place. When Niten reports the work complete, and before you commit, ask in the same Claude Code session:

> /kagami Check the result against my request.

A check takes two turns of Astra at `max` effort, often 20 minutes or more. Claude runs it in the background, shows a short card at the end and asks you to rate the check from 1 to 5. For scripts, call the command directly:

```sh
python3 verify.py /path/to/project/.shogun/plans/RUN_ID
```

## How a change is accepted

A change can follow a plan perfectly and still miss what you asked. Suppose the task says to change staging only. Kagami records that boundary before it reads a plan that might also touch production.

```mermaid
flowchart TD
    A["Niten: complete"] --> B{"Inputs reviewed and unchanged?"}
    B -->|No| X["BLOCKED"]
    B -->|Yes| C["Turn 1 · Criteria from your request only"]
    C --> D["Turn 2 · Inspect the plan and the repositories"]
    D --> E{"Every citation found, result unchanged?"}
    E -->|No| X
    E -->|Yes| F{"Every criterion passes?"}
    F -->|Yes| G["PASS"]
    F -->|No| H["The stage that must fix it"]
```

1. **Check the handoff.** Niten must report the work complete. The four Shogun files must be the ones Niten built from, and the sources must be the ones it saw at start. A source added later was never reviewed, so it stops the check.
2. **Criteria.** A fresh Codex thread receives your task and your corrections, nothing else. The first turn allows no tool. Kagami keeps the numbered criteria before the next turn.
3. **Inspection.** The same thread receives the plan, the repositories, any decision you took during Niten's reviews, and the notes of the Niten final review that accepted the result. It must run at least one read-only command and return one verdict per criterion, with the lines that decide it. A defect that no criterion covers goes into a separate list.
   Some requirements only a browser can show, such as a button that a keyboard user reaches in a narrow window. Such a requirement passes only when those notes record that scenario succeeding on the accepted files. A recorded failure of that behaviour is a defect. A check that was skipped, could not start or ran on other files blocks, and the reason names the check to run. Record its result in Niten's final review, then check again.
4. **Evidence.** Kagami reads each cited line range from the result Niten accepted and looks for the quoted text. A PASS needs at least one cited line range, and every citation must be confirmed, or the PASS becomes BLOCKED. Kagami then repeats the handoff check: a change during the check blocks it.

## Verdicts

For mixed results, the first applicable row wins. A PASS that was lowered to `BLOCKED` for an unconfirmed citation decides the verdict only when the reviewer reported no defect.

| Verdict | Next step |
| --- | --- |
| `REQUIREMENT_CONFLICT` | You decide which requirement wins, then the plan is revised. |
| `BLOCKED` | Restore the missing evidence or access, then check again. |
| `RESEARCH_GAP` | Research the missing fact with [Shinobi](https://github.com/killabayte/shinobi), then revise the plan. |
| `PLAN_DEFECT` | Revise the plan with [Shogun](https://github.com/killabayte/shogun) and get a fresh review. |
| `IMPLEMENTATION_DEFECT` | Repair the failed points with Niten, then check again. |
| `PASS` | Commit and deliver. |

Kagami reports the next step and leaves repairs and retries to you or to [Kurama](https://github.com/killabayte/kurama). The command exits with `0` for PASS, `1` for any other verdict and `2` when the check could not complete.

## What a check leaves behind

Kagami writes into the Shogun run, in `RUN/kagami/`, next to Niten's folder. Its own `.gitignore` keeps the folder out of Git.

| File | Content |
| --- | --- |
| `001/report.md` | The card: the result, each criterion with its evidence and cited lines, the next step |
| `001/report.json` | The full reply: criteria, checks, models, identifiers, warnings, token counts, time |
| `001/criteria.json` | The criteria, kept before the second turn |
| `001/progress.jsonl` | Event types and times, no content |
| `feedback.md` | Your ratings |

`report.json` holds two identifiers. `version` names the reviewed Shogun inputs. `result_sha256` names Niten's final snapshot: a repair changes it while the plan stays the same.

## Check again

- `kagami.py status RUN` shows the latest report and whether its PASS still holds. It holds while the request, the sources, Niten's approved result and your decisions in Niten are the ones the check saw, and the working tree or the last commit in every repository is that result. Commit everything Niten built, and nothing else, to keep it; the Shogun run folder does not count.
- A commit after Niten's final review reopens the final review in Niten, so a new check waits for it. Check before you commit.
- After a repair, check again. Each check is a new folder and a new Codex thread. An old PASS never counts for a new result.

## Settings

| Setting | Default | How to change it |
| --- | --- | --- |
| Reviewer | Codex `gpt-6.3-astra` | `KAGAMI_MODEL` |
| Effort | `max` | `KAGAMI_EFFORT`: `high`, `xhigh`, `max` or `ultra`. The report and the card name it. |
| Niten helper | `~/.claude/skills/niten/scripts/niten.py` | `KAGAMI_NITEN`, or `--niten PATH`. Use the helper that built the change. |
| Codex CLI | `codex` on `PATH` | `KAGAMI_CODEX` |

The skill sets no Claude model: Claude only runs the command and shows the card. The Codex call uses a read-only sandbox, ignores your Codex `config.toml`, turns web search, delegation and the apps of your Codex account off, and runs in an empty temporary folder. Kagami checks the event stream after each turn: a tool in the first turn, a file change, a web search or a model reroute blocks the check.

## Data and safety

- **Hosted model.** Your request, the plan, the notes of Niten's final review and what Astra reads in the repositories go to the model provider. Codex keeps the thread according to your client settings. Your global `~/.codex/AGENTS.md` still applies to the reviewer, so keep it free of project hints.
- **Read-only, with limits.** Astra reads the code and runs read-only commands. It does not run your test suite, open a browser or deploy anything, and Kagami never repairs, commits or pushes. A trusted, isolated workspace without credentials or production access is still the right place for a check.
- **What the script proves.** Kagami confirms that each cited line and quote exists in the files Niten's final review accepted, read from Niten's own snapshot. Quotes must match exactly, spaces and indentation included. Commands Astra runs are how it inspects, not evidence. Ignored files never count, and nothing is quoted from a citation it cannot confirm. Kagami passes on only the notes of the final review that produced the accepted result, never those of an earlier attempt. Whether the evidence is relevant and sufficient, and whether an observation matches the accepted files, is Astra's judgment, and the card shows it to you.
- **Plain-text records.** Reports quote code. They stay in the ignored run folder: keep it private and delete old runs according to your retention policy. Niten's `status`, which Kagami calls, can update Niten's lock, ignore and snapshot files.

## The family

| Project | Role |
| --- | --- |
| [Shinobi](https://github.com/killabayte/shinobi) | Research and evidence |
| [Shogun](https://github.com/killabayte/shogun) | Plan: Opus writes, Codex Astra reviews |
| [Niten](https://github.com/killabayte/niten) | Implement: Opus builds each stage, Astra reviews it |
| **Kagami** | Independent acceptance of the finished change |
| [Kurama](https://github.com/killabayte/kurama) | Runs the whole chain, with your approval of the plan |
| [Omokage](https://github.com/killabayte/omokage) | Reviewed project memory with limited context per skill |
| [Tengu](https://github.com/killabayte/tengu) | Periodic review of all of the above |

[docs/integration.md](docs/integration.md) lists the commands, files and fields the siblings rely on.

## Development

- Run `make test` for the offline suite with a simulated Codex. Run `make test-family` to also check a real reviewed Shogun run and a completed Niten result from clones next to this one (`FAMILY=/path` to point elsewhere), and `make test-callers` to run Shinobi’s and Kurama’s suites against this checkout. None of them needs model credits.
- Read the [skill](skills/kagami/SKILL.md), the [reviewer's rules](skills/kagami/reviewer.md) or the [Python helper](skills/kagami/scripts/kagami.py).
- To improve Kagami from real checks, open Claude Code in this clone and say "run the Kagami improvement cycle". The models follow [improve/README.md](improve/README.md).
- `python3 improve/replay.py --kagami PATH --label NAME` runs invented cases through the Kagami at `PATH` with the real Codex and scores each verdict: 9 checks, 18 Codex turns, often 15 minutes or more for the seven older ones; the two newest took under a minute each. It needs the Shogun and Niten clones next to this one and never runs in CI.
- To preview the guide, run `python3 -m http.server 8000 --directory site` and open `http://localhost:8000/`. To publish the committed guide, run `make publish-site`. This updates `gh-pages`.

[MIT license](LICENSE) · Font licenses for [DM Sans](site/assets/fonts/dm-sans-LICENSE.txt) and [Instrument Serif](site/assets/fonts/instrument-serif-LICENSE.txt)
