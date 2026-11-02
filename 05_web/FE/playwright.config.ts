import { defineConfig } from "@playwright/test";

// Runs against the production instance on 127.0.0.1:8940 (override with E2E_BASE_URL). Owner credentials come from E2E_EMAIL/E2E_PASSWORD, falling
// back to BOOTSTRAP_ADMIN_* in ../BE/.env. Headless Chrome needs the swiftshader flags on this GPU-less minipc.
export default defineConfig({
  testDir: "./e2e",
  timeout: 60_000,
  workers: 1,
  use: {
    baseURL: process.env.E2E_BASE_URL ?? "http://127.0.0.1:8940",
    trace: "retain-on-failure",
    channel: "chrome",
    launchOptions: { args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] },
    viewport: { width: 1440, height: 1000 },
  },
});
