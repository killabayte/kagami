Changes: a History control after Copy revision in index.html, styled like the other buttons in board.css, its toggle in board.js, and keyboard tests in tests/board.spec.js.

Checks, on commit {head} with a clean working tree (`git status --short` printed nothing):

- `npx playwright test tests/board.spec.js` (Chromium, headless): 2 passed, 2 failed.
  - History works with the keyboard at 360x740: failed. After Tab, Tab the focus was on the page body, not on #show-history: `expect(locator).toBeFocused()` timed out after 5000 ms.
  - History works with the keyboard at 1280x800: failed, with the same message.
  - The click test at 360x740 passed: a click on History opened the history, and a second click closed it. The copy test passed.
- A screenshot at 360x740 shows History next to Copy revision, in the same style, with the status above them.
