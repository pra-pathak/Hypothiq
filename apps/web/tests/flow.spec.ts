import { test, expect } from "@playwright/test";
import { spawn } from "node:child_process";
test("plan, valid and blocked simulations, review, export and deletion", async ({
  page,
}) => {
  await page.goto("/workspace");
  await page.getByRole("button", { name: "Calculate sample size" }).click();
  await page.getByLabel("Approve this fixed").check();
  await page.getByRole("button", { name: "Lock plan" }).click();
  await page.getByRole("button", { name: "Run simulation" }).click();
  async function drain() {
    await expect(page.getByText(/Processing ·/)).toBeVisible();
    await new Promise<void>((resolve, reject) => {
      const worker = spawn(
        "uv",
        ["run", "--locked", "python", "-m", "infra.drain"],
        { cwd: "../.." },
      );
      worker.on("exit", (code) =>
        code ? reject(Error("worker failed")) : resolve(),
      );
    });
  }
  await drain();
  await expect(
    page.getByText("CONSIDER PHASED ROLLOUT", { exact: true }),
  ).toBeVisible({ timeout: 30000 });
  await page.getByLabel("Rationale").fill("Review checkout errors");
  await page.getByRole("button", { name: "Save review" }).click();
  await expect(page.getByText(/defer · Review checkout errors/)).toBeVisible();
  const download = page.waitForEvent("download");
  await page.getByText("Export MD").click();
  expect((await download).suggestedFilename()).toContain("synthetic-");
  await page.getByLabel("Scenario").selectOption("srm");
  await page.getByRole("button", { name: "Run simulation" }).click();
  await drain();
  await expect(page.getByText("INVESTIGATE", { exact: true })).toBeVisible({
    timeout: 30000,
  });
  await expect(page.getByText(/Two-sided p /)).toHaveCount(0);
  await page.getByText("Workspace settings").click();
  page.on("dialog", (dialog) => dialog.accept());
  await page.getByText("Delete workspace").click();
  await expect(page.getByText("Experiments · 0")).toBeVisible();
});
