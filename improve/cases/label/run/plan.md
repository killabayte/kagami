## Stage 1: Rename the copy button

- In `index.html`, change the text of `#copy-revision` from `Copy revision` to `Copy commit`. Keep its id.

Checks: `git grep -n "Copy revision"` finds nothing, and `git diff --stat` names only `index.html`.
