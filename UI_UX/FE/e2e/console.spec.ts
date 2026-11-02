import { expect, test } from "@playwright/test";

import { login } from "./helpers";

test("overview shows the 48-ticker market with charts", async ({ page }) => {
  const errors = await login(page);
  await expect(page.locator('[data-testid^="watch-"]').first()).toBeVisible();
  await page.getByRole("button", { name: /Xem thêm 48 mã/ }).click();
  expect(await page.locator('a[href^="/app/market/"]').count()).toBeGreaterThan(48);
  await expect(page.getByRole("heading", { name: "Bản đồ nhiệt theo ngành" })).toBeVisible();
  expect(errors).toEqual([]);
});

test("market table and stock detail with intraday chart", async ({ page }) => {
  const errors = await login(page);
  await page.goto("/app/market");
  await expect(page.locator("tbody tr")).toHaveCount(48);
  await page.getByRole("link", { name: "FPT", exact: true }).first().click();
  await expect(page).toHaveURL(/\/app\/market\/FPT/);
  await page.getByRole("tab", { name: "5m", exact: true }).click();
  await expect(page.getByRole("img", { name: "Biểu đồ nến" })).toBeVisible();
  await page.getByRole("tab", { name: "Tin tức" }).click();
  expect(errors).toEqual([]);
});

test("data explorer browses fin_cap read-only and the owner console runs SELECT", async ({ page }) => {
  const errors = await login(page);
  await page.goto("/app/data");
  await expect(page.getByRole("button", { name: /fin_cap/ })).toBeVisible();
  await page.getByRole("button", { name: /^ohlcv_daily/ }).click();
  await expect(page.locator("table tbody tr").first()).toBeVisible();
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.getByRole("button", { name: /Quay lại/ }).click();
  await expect(page.getByRole("dialog")).toHaveCount(0);
  const sql = page.getByRole("textbox").first();
  await sql.fill("select stock_id, close from finstar.ohlcv_daily order by date desc limit 3");
  await page.getByRole("button", { name: /Chạy/ }).click();
  await expect(page.getByText("stock_id").first()).toBeVisible();
  expect(errors).toEqual([]);
});

test("pipeline health is read-only", async ({ page }) => {
  const errors = await login(page);
  await page.goto("/app/pipeline");
  await expect(page.getByText(/ohlcv_daily/).first()).toBeVisible();
  await expect(page.getByText(/auto-crawl/).first()).toBeVisible();
  expect(errors).toEqual([]);
});

test("mlops leaderboard, run detail and locked test split", async ({ page }) => {
  const errors = await login(page);
  await page.goto("/app/mlops");
  await expect(page.getByText("demo_fake_signal").first()).toBeVisible();
  await page.getByText("demo_fake_signal").first().click();
  await expect(page).toHaveURL(/run=/);
  await expect(page.getByText("Kết quả chấm", { exact: false })).toBeVisible();
  await expect(page.getByText("macro_f1").first()).toBeVisible();
  expect(errors).toEqual([]);
});

test("predictions page compares model with ground truth", async ({ page }) => {
  const errors = await login(page);
  await page.goto("/app/predictions");
  await expect(page.getByRole("heading", { name: "Ground truth (explanation_vi)" })).toBeVisible();
  await expect(page.getByText(/Lịch sử dự đoán/)).toBeVisible({ timeout: 20_000 });
  expect(errors).toEqual([]);
});
