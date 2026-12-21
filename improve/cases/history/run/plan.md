## Stage 1: Add the History button

- In `index.html`, add a `History` button after `Copy revision` in `.actions`. It controls `#history` and reports its state with `aria-expanded`.
- In `board.js`, the button shows and hides `#history`.
- In `board.css`, let `.actions` wrap, so that both buttons stay inside a 360 px window without covering the status.
- In `tests/board.spec.js`, add a keyboard test at 360x740 and at 1280x800: from the start of the page, Tab reaches `History`, Enter opens the history, and the status stays visible.

Checks: run `npx playwright test tests/board.spec.js` on the working tree under review and record the result, the viewports and the commit.
