Changes: the copy button in index.html now reads "Copy commit". Its id is still copy-revision.

Checks, on commit {head} with a clean working tree (`git status --short` printed nothing):

- `git grep -n "Copy revision"` printed nothing.
- `git diff --stat HEAD~1` named only index.html, 1 line changed.
- No browser check was run.
