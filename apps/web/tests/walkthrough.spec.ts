import { test, expect } from "@playwright/test";
import { execFileSync } from "node:child_process";
test.skip(process.env.RECORD_DEMO !== "yes", "Optional local recording");
test.use({
  video: { mode: "on", size: { width: 1360, height: 860 } },
  viewport: { width: 1360, height: 860 },
});
test("record fictional walkthrough", async ({ page }) => {
  test.setTimeout(360000);
  const pause = (ms = 5500) => page.waitForTimeout(ms);
  async function see(selector: string, ms = 5500) {
    const element = page.locator(selector).first();
    await element.evaluate((e) =>
      e.scrollIntoView({ behavior: "smooth", block: "center" }),
    );
    await pause(ms);
  }
  await page.goto("/");
  await pause();
  await page.locator("summary").nth(2).click();
  await see("details[open]");
  await page.getByText("Plan an experiment →").click();
  await expect(page.getByText("Calculate sample size")).toBeEnabled();
  await pause(6500);
  await see('input[name="mde"]', 7000);
  await page.getByText("Calculate sample size").click();
  await see("input[name=approved]", 7000);
  await page.getByText("Power by total assigned users").click();
  await see("meter:nth-of-type(1)", 5000);
  await page.getByText("Power by total assigned users").click();
  await page.getByLabel("Approve this fixed").check();
  await pause(2500);
  await page.getByRole("button", { name: "Lock plan" }).click();
  await see("select[name=scenario]", 6000);
  async function simulate() {
    await page.getByText("Run simulation").click();
    await expect(page.getByText(/Processing ·/)).toBeVisible();
    execFileSync("uv", ["run", "--locked", "python", "-m", "infra.drain"], {
      cwd: "../..",
    });
    await expect(page.getByText(/Processing ·/)).toHaveCount(0, {
      timeout: 30000,
    });
  }
  await simulate();
  await see(".check", 8500);
  await see(".check:nth-last-child(2)", 6500);
  await see(".whisker", 9500);
  await page.getByText("Exploratory segments").click();
  await see("details[open] table", 7500);
  await page.getByText("Exploratory segments").click();
  await page.getByText("Supplementary methods · exploratory").click();
  await see("details[open] pre", 7500);
  await page.getByText("Supplementary methods · exploratory").click();
  await page.getByText("What is the effect?").click();
  await see('section:has-text("Evidence guide")', 7000);
  await page
    .getByLabel("Rationale")
    .pressSequentially(
      "Review implementation cost and monitor checkout errors before expanding.",
      { delay: 55 },
    );
  await page.getByText("Save review").click();
  await pause(4000);
  const download = page.waitForEvent("download");
  await page.getByText("Export MD").click();
  await download;
  await pause(3000);
  await see("select[name=scenario]", 3500);
  await page.getByLabel("Scenario").selectOption("srm");
  await pause(3500);
  await simulate();
  await see(".check", 7000);
  await see('section:has-text("Inference withheld")', 7000);
  await page.getByText("Workspace settings").click();
  page.on("dialog", (dialog) => dialog.accept());
  await page.getByText("Delete workspace").click();
  await expect(page.getByText("Experiments · 0")).toBeVisible();
  await page.goto("/uplift");
  await pause(12500);
  await see("details[open] table", 7500);
  await page.goto("/methods");
  await pause(14000);
  await see("table", 11500);
  await page.goto("/");
  await pause(4000);
});
