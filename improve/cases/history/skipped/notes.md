Changes: a History button after Copy revision in index.html, its toggle in board.js, a toolbar that wraps in board.css, and keyboard tests in tests/board.spec.js.

Checks, on commit {head} with a clean working tree (`git status --short` printed nothing):

- `npx playwright test tests/board.spec.js -g "click on History"` (Chromium, headless): 1 passed. At 360x740 a click on History opened the history, and a second click closed it.
- Not run: the two keyboard tests.
- Design review in docs/design-review.md: History sits next to Copy revision at 360 px and shows a focus ring.
