# Kagami: expert brief, round 1 (independent review, family fit and self-improvement design)

## Context

Kagami is the owner's open-source acceptance tool: https://github.com/killabayte/kagami.
You read a clean clone of `main` (commit 3b224d9, 7 commits). Kagami checks a completed Niten change
against the user's original request. `verify.py` (190 lines) runs one fresh Codex thread (Astra 6.3,
`max` effort, read-only sandbox) in two turns: turn 1 sees only the task and the ordered
clarifications and writes acceptance criteria with no tools; turn 2 resumes the same thread with the
plan and repository paths, must run at least one successful command, and returns one verdict with
evidence per criterion. `skills/kagami/SKILL.md` is the reviewer's instruction text, read by
`verify.py`; it is not installed as a Claude Code skill. `models.json` holds `{"solo": {"model":
"gpt-6.3-astra", "kagami": "max"}}`. Verdicts route to the user, Shinobi, Shogun or Niten.

The family, each repository cloned side by side in your folder:

| Repository | Commit | Role | How it touches Kagami |
| --- | --- | --- | --- |
| shogun | e6a372e | Plan: Opus writes, Codex Astra reviews | Kagami reads the run's `state.json` (review id), `task.md`, `context.md` (sections starting `## Clarifications`), `settings.json`, `plan.md` |
| niten | b346afa | Implement a reviewed plan: Opus builds, Astra reviews each stage | Kagami calls `niten.py status RUN`, recomputes Niten's version hash and reads `niten/<version>/session.json` (`binding`, `repos`, `final`) |
| shinobi | 355d937 | Research before planning; aligned with the family today | `RESEARCH_GAP` routes to it. Its integration test copies `kagami/tests/mock_cli.py` as the `codex` command and runs `verify.py` (CI pins Kagami 3b224d9). Its `improve/IDEAS.md` S10 notes that Kagami's README still mentions Shinobi's `models.json`, which no longer exists |
| kurama | 1b0da77 | The orchestrator, formerly Murakumo (its engine package is still `musubi/`) | Writes `kagami.json` as `{"solo": {"model": M, "kagami": "max"}}`, refuses any other effort, calls `verify.py RUN --niten PATH --config FILE`, accepts exit codes 0, 1 and 2, checks `model`, `effort == "max"`, `criteria`, `checks` (ids, evidence) and `reason`; its `doctor` reads `kagami/skills/kagami/SKILL.md` (`musubi/clients.py`, `musubi/engine.py`, `musubi/store.py`, `musubi/cli.py`) |
| tengu | 9b18387 | Independent periodic reviewer of all of them | Lists Kagami as a target: "Independent acceptance verification and false passes", peers openai/evals and promptfoo |

Shogun, Niten and now Shinobi are the mature members. Each went through this same exercise and holds
the result in `improve/` (`README.md` = the cycle, `IDEAS.md`, `LEDGER.md`, `research/cycle-0/`) plus
a project skill `.claude/skills/improve-<name>/SKILL.md`. Shinobi's alignment is the newest and the
closest model for Kagami: read its `README.md`, `docs/integration.md`, `improve/README.md`,
`improve/IDEAS.md` and `improve/research/cycle-0/README.md` (what two review rounds found, and how
disagreements were decided). The earlier rounds found these traps; avoid them from the start: the
promotion rule must fit each kind of proof; every tracked change goes through a worktree and a pull
request; a cycle starts by syncing `main` and reconciling earlier cycle pull requests; private run
content stays out of everything Git or GitHub publishes; the installed skill is a link to the clone,
so a fresh session runs the baseline, not the candidate; shell snippets must work in zsh and bash;
a change to a sibling contract waits for the sibling.

The family shares a presentation: a README that opens with the cover art linked to a GitHub Pages
guide, then a link bar, a quick start, a short "how it works" section (a mermaid chart), tables for
settings and decisions, resume and safety notes, the family table, development notes, and a license
line; plain, short sentences; a static guide in `site/` (DM Sans and Instrument Serif, an indigo and
vermilion ukiyo-e illustration with a bird motif: Shogun two cranes, Niten two swallows, Shinobi an
owl; an interactive walkthrough with no framework); an MIT `LICENSE`; CI in `.github/workflows/`
with pinned sibling commits; a `Makefile`. Kagami has none of these. Its README uses a Japanese title.

Read before you start:
- Kagami: everything (about 450 lines). `python3 -m unittest discover -s tests` passes offline.
- Shinobi: the files named above, plus `skills/shinobi/SKILL.md`, `install.py`, `Makefile`,
  `.github/workflows/ci.yml`, `site/` and `tests/test_shinobi.py` (`test_full_pipeline`).
- Shogun: `README.md`, `.claude/skills/shogun/SKILL.md`, the `init`, `status` and `section` paths of
  `shogun.py`, `improve/README.md`. Niten: `README.md`, `skills/niten/SKILL.md`, the `status` path and
  session format of `niten.py`, `improve/README.md`.
- Kurama: `README.md`, `docs/design.md` and the Kagami paths named in the table. Tengu: `README.md`,
  `skills/tengu/SKILL.md`, `skills/tengu/targets.json`.

The owner's request (translated from Russian): "Start on the next one, Kagami. Take exactly the same
path as with Shinobi: review it, improve it and so on, and do the design. Use Fable 5.2 at xhigh and
Astra 6.3 at xhigh, in several rounds, until there is an ideal solution that fits the rest of the
ecosystem." The owner prefers designs that are simple but very effective. Murakumo is now Kurama;
do not spend effort on renaming inside Kurama.

## Your task

Work alone. Do not read other experts' output for Kagami. Do not change any file in the six
repositories. For reproductions, copy what you need into your own scratch folder inside your working
folder and use disposable Git repositories and simulated providers; make no paid model call. You may
use the web and documentation for current facts about the Codex CLI (`exec`, `resume`, `--json`
events, `--output-schema`, sandbox, `--ignore-user-config`, feature flags) and Claude Code skills.
Cite what you rely on with a link or a `file:line`.

### Part A: family fit and presentation

List what Kagami must take over from Shogun, Niten and Shinobi to look and work like a member of the
same family, and what must stay different and why. Cover the README (structure, voice, what to cut),
the `site/` guide (what its walkthrough should show for an acceptance check), the cover art (a
subject that fits a mirror next to the cranes, the swallows and the owl), `LICENSE`, CI, `Makefile`,
whether Kagami needs an installer and an installable Claude Code skill (`/kagami`) or stays a
command, `SKILL.md` conventions, and the naming. Be concrete: file names and the sections each holds.

### Part B: 5 to 10 system-design changes (improve, finish, remove)

Rank them by value to the user: no false PASS first, then no false failure, then the user's time and
cost, then fit with the family, then maintainability. For each give:
- **Problem:** what goes wrong today, with evidence (`file:line`, a quote, or a reproduction).
- **Change:** the smallest change that fixes it, concrete enough to become one pull request. A
  removal counts; say who still uses the removed part.
- **Contract:** which sibling depends on what you change, and the matching change it needs, or "none".
- **Effect and check:** how anyone can tell it worked.
- **Cost:** rough size (hours) and risk.

Answer at least these questions, each with a decision and its reason:
1. How should a user start Kagami after Niten finishes: a Claude Code skill, a command, or both?
   What should Niten or Shogun tell the user, and who owns that sentence?
2. Model and effort: `models.json` with a `solo` profile, the literal `max` check and Kurama's
   `kagami.json`. Is this the right interface next to the family's environment variables
   (`SHOGUN_REVIEWER`, `NITEN_REVIEW_MODEL`)? What must stay for Kurama, and what can go?
3. Independence: is the blind first turn sound? What can leak into turn 1, and what can turn 2 change
   that it should not (for example the criteria)? Should Kagami pin the criteria before turn 2?
4. Binding to Niten: Kagami recomputes Niten's version and reads `niten/<version>/session.json`.
   Should Niten expose a command for this instead, and which side owns it?
5. Evidence: "at least one successful command" and free-text evidence. How can a script make a false
   PASS harder without a second model (for example checking cited files and lines)?
6. Output: Kagami prints JSON and stores nothing. Should it keep its report in the Shogun run, so that
   a rerun, Kurama, Tengu and an improvement cycle can find it? What should a finished check leave
   behind (Shogun and Shinobi store a 1-to-5 rating)?
7. What is dead or legacy and should go (for example `.shinobi/` and `models.local.json` in
   `.gitignore`, the README line about Shinobi's `models.json`)?

Prefer real defects and gaps over polish. Say plainly what works well and must stay.

### Part C: a self-improvement cycle for Kagami

Design the folder (adapt Shinobi's `improve/`, or argue for another shape). Cover the signals and
where each lives (Kagami verdicts, false passes found later, Kurama repair loops, user ratings), the
proof for each kind of change (for example invented acceptance cases with a planted defect, scored by
a script), the guardrails, the memory, the cadence and the cost. Give the folder layout (one line per
file) and a full draft of the model-facing `improve/README.md`, at most about 1,500 words.

## Output

Write your report in English, in Markdown. Start with a one-paragraph summary. Then Part A, Part B
and Part C. Keep it as short as the content allows.
