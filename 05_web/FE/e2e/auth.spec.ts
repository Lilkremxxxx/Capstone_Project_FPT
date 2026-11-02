import { expect, test } from "@playwright/test";

import { login, OWNER } from "./helpers";

test("login page renders in Vietnamese", async ({ page }) => {
  await page.goto("/login");
  await expect(page.getByLabel("Email")).toBeVisible();
  await expect(page.getByLabel("Mật khẩu")).toBeVisible();
  await expect(page.getByRole("button", { name: "Đăng nhập", exact: true })).toBeVisible();
});

test("wrong password is rejected, owner can sign in", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill(OWNER.email);
  await page.getByLabel("Mật khẩu").fill("definitely-wrong-password");
  await page.getByRole("button", { name: "Đăng nhập", exact: true }).click();
  await expect(page).toHaveURL(/\/login/);
  const errors = await login(page);
  expect(errors).toEqual([]);
});

test("privacy policy and terms are public", async ({ page }) => {
  for (const [path, title] of [["/privacy", "Chính sách quyền riêng tư"], ["/terms", "Điều khoản sử dụng"]]) {
    await page.goto(path);
    await expect(page.getByRole("heading", { name: title })).toBeVisible();
    await expect(page).toHaveURL(new RegExp(path));
  }
});
