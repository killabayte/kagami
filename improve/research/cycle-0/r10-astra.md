Both round 9 findings are fixed. The exact displayed command passes, and both incorrect brace-expansion citations are blocked. Reverting the patch makes all three regression assertions fail.

### 1. Double normalization gives a wrong PASS and blocks an exact citation

`skills/kagami/scripts/kagami.py:443,455–457,487`

With production modified, I executed this script inside `/bin/zsh -c`, showing control characters as escapes.

```text
git diff --exit-code -- values-production.yaml\r\r\n# verify production
```

Git checks a filename ending in two carriage returns and exits 0. The reviewer cited the same script with `\n` instead of `\r\r\n`. That command independently exits 1.

Before the patch **BLOCKED**. Afterward **PASS**, `holds: true`.

The reverse also fails. With production unchanged, an exactly copied script beginning `# inspect\r\r\n` previously passed and now returns **BLOCKED**.

`ran()` normalizes line endings before splitting the wrapper, then `words()` normalizes the extracted script again. Citations receive only one normalization.

**Smallest fix.** Use `text = str(command)` in `words()` and `shlex.split(command)` in `ran()`. Preserve the existing normalization for output quotes.

I verified both reproductions through the CLI with real Shogun and Niten helpers and simulated reviewers. The scratch fix passed all 53 Kagami tests and Shinobi’s full-pipeline integration test. The clones remain unchanged.

**NO-GO**