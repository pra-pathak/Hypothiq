import { test, expect } from "@playwright/test";
for (const width of [375, 1280])
  test("keyboard inspection at " + width, async ({ page }) => {
    await page.setViewportSize({ width, height: 800 });
    await page.goto("/");
    await expect(page.getByText(/DemoCart .* Synthetic data/)).toBeVisible();
    await page.locator("summary").last().press("Enter");
    await expect(page.getByText("50", { exact: true })).toBeVisible();
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(width);
  });
