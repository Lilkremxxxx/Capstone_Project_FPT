import { readFileSync } from "node:fs";
import { resolve } from "node:path";

import { expect, type Page } from "@playwright/test";

function fromEnvFile(key: string): string | undefined {
  try {
    const line = readFileSync(resolve(process.cwd(), "../BE/.env"), "utf8").split("\n").find((l) => l.startsWith(key + "="));
    return line?.slice(key.length + 1).replace(/^"|"$/g, "");
  } catch {
    return undefined;
  }
}

export const OWNER = {
  email: process.env.E2E_EMAIL ?? fromEnvFile("BOOTSTRAP_ADMIN_EMAIL") ?? "",
  password: process.env.E2E_PASSWORD ?? fromEnvFile("BOOTSTRAP_ADMIN_PASSWORD") ?? "",
};

/** Signs in as the owner (an existing account: the suite creates no users, so nothing needs cleaning up). */
export async function login(page: Page): Promise<string[]> {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  // Cloudflare injects its Web Analytics beacon, which our CSP blocks: a known, harmless console error on the public URL.
  page.on("console", (m) => m.type() === "error" && !m.text().includes("cloudflareinsights") && errors.push(m.text()));
  await page.goto("/login");
  await page.getByLabel("Email").fill(OWNER.email);
  await page.getByLabel("Mật khẩu").fill(OWNER.password);
  await page.getByRole("button", { name: "Đăng nhập", exact: true }).click();
  await page.waitForURL("**/app");
  await expect(page.getByRole("heading", { name: "Tổng quan" })).toBeVisible({ timeout: 20_000 });
  return errors;
}
