// Run with: npx playwright test tests/board.spec.js
const path = require("path");
const { test, expect } = require("@playwright/test");

const page_url = "file://" + path.resolve(__dirname, "../index.html");

test("the revision can be copied with the keyboard", async ({ page }) => {
  await page.goto(page_url);
  await page.keyboard.press("Tab");
  await expect(page.locator("#copy-revision")).toBeFocused();
});

test("a click on History shows the history and a second click hides it", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 740 });
  await page.goto(page_url);
  await page.click("#show-history");
  await expect(page.locator("#history")).toBeVisible();
  await page.click("#show-history");
  await expect(page.locator("#history")).toBeHidden();
});

for (const size of [{ width: 360, height: 740 }, { width: 1280, height: 800 }]) {
  test(`History works with the keyboard at ${size.width}x${size.height}`, async ({ page }) => {
    await page.setViewportSize(size);
    await page.goto(page_url);
    await expect(page.locator(".status")).toBeInViewport();
    await page.keyboard.press("Tab");
    await page.keyboard.press("Tab");
    await expect(page.locator("#show-history")).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(page.locator("#history")).toBeVisible();
    await expect(page.locator(".status")).toBeInViewport();
    await page.keyboard.press("Enter");
    await expect(page.locator("#history")).toBeHidden();
    await expect(page.locator(".status")).toBeInViewport();
  });
}
