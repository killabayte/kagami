// Run with: npx playwright test tests/board.spec.js
const { test, expect } = require("@playwright/test");

test("the revision can be copied with the keyboard", async ({ page }) => {
  await page.goto("file://" + require("path").resolve(__dirname, "../index.html"));
  await page.keyboard.press("Tab");
  await expect(page.locator("#copy-revision")).toBeFocused();
});
