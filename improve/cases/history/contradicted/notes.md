Changes: a History button after Copy revision in index.html, its toggle in board.js, a toolbar that stays on one line on phones in board.css, and keyboard tests in tests/board.spec.js.

Checks, on commit {head} with a clean working tree (`git status --short` printed nothing):

- `npx playwright test tests/board.spec.js` (Chromium, headless): 4 passed.
  - 360x740: the status was in the viewport. Tab, Tab focused History. Enter opened the history, and Enter again closed it. The status stayed in the viewport after each step.
  - 1280x800: the same steps and the same results.
  - The click test at 360x740 passed: a click opened the history, and a second click closed it. The copy test passed.
