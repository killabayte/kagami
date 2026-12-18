Round 8’s finding is fixed. The expanded inner command now returns BLOCKED, while the correctly copied nested wrapper passes. The Shogun, Niten and Shinobi integration checks passed.

### 1. An exact command citation now blocks a sound change

`kagami.py:454,489–490`

With production unchanged, I executed and cited exactly the same displayed command.

```sh
/bin/zsh -lc "grep '^environment: production$' values-production.yaml"
```

It exited 0 with the expected output. Before the patch **PASS**. Afterward **BLOCKED**. The `$` anchor prevents unwrapping the citation, while Kagami always unwraps the event.

**Smallest fix.** Accept identical command text before comparing normalized forms. Still require the output quote.

### 2. The new unchanged-script guarantee is false

`docs/integration.md:22` · `kagami.py:454`

With production modified and QA unchanged, I ran this inside Codex’s outer zsh wrapper.

```sh
/bin//sh -c 'git diff --exit-code -- values-'{qa,production}.yaml
```

Brace expansion gives `sh` two arguments. It checks only QA and exits 0. The cited inner command checks both files and exits 1. Kagami returns **PASS**, `holds: true`.

This behavior predates the patch, but contradicts its new guarantee.

**Smallest fix.** Require a single literal script argument before unwrapping nested shells. Reject unquoted brace expansion.

I verified both fixes together in scratch. All six evidence tests passed.

**NO-GO**