import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { BenchmarkPage } from "./BenchmarkPage";

const row = {
  session: "2026-10-22", ticker: "FPT", outcome: null, excess_pct: null,
  agent_label: "DOWN", agent_p_up: 0.2, agent_p_down: 0.5, agent_p_flat: 0.3,
  team_label: null, team_p_up: null, team_p_down: null, team_p_flat: null,
};
const API: Record<string, unknown> = {
  "/benchmark/status": { n_sealed: 1, first: "2026-10-22", last: "2026-10-22", n_scored: 0 },
  "/benchmark/leaderboard": { cumulative: [], paired: [] },
  "/benchmark/sessions?limit=30": [{ session: "2026-10-22", sealed_at: "2026-10-22T15:14:38Z", n_systems: 3 }],
  "/benchmark/sessions/2026-10-22": {
    session: "2026-10-22", sealed_at: "2026-10-22T15:14:38Z", files: { "gemini.json": "46f0a46256d82bb4" },
    runs: [{ system: "gemini", started_at: "2026-10-22T14:53:41Z", sha: "46f0" }, { system: "naive_flat", started_at: null, sha: "1b41" }, { system: "team", started_at: null, sha: "8a72" }],
    rows: [row],
  },
  "/benchmark/sessions/2026-10-22/FPT": {
    ...row,
    agent_explanation: "[DỰ BÁO 5 PHIÊN: GIẢM GIÁ] Luận điểm chính: khối ngoại bán <b>ròng</b> Kết luận: giảm",
    team_explanation: null,
  },
};
vi.mock("@/shared/api/http", () => ({ apiRequest: (path: string) => Promise.resolve(API[path]) }));

describe("BenchmarkPage", () => {
  it("expands the explanations right under the clicked row", async () => {
    render(<QueryClientProvider client={new QueryClient()}><BenchmarkPage /></QueryClientProvider>);
    const open = await screen.findByRole("button", { name: "FPT" });
    fireEvent.click(open);
    const tr = open.closest("tr")!;
    const detail = tr.nextElementSibling as HTMLElement;
    expect(await within(detail).findByText("Luận điểm chính:")).toBeTruthy();
    expect(within(detail).getByText(/<b>ròng<\/b>/)).toBeTruthy(); // text, not parsed HTML
    expect(within(detail).getByText(/Model của nhóm đang hoàn thiện/)).toBeTruthy();
    expect(open.getAttribute("aria-expanded")).toBe("true");
    fireEvent.click(open);
    expect(tr.nextElementSibling?.querySelector("section")).toBeFalsy();
    fireEvent.click(open);
    fireEvent.click(await screen.findByText("▲ Thu gọn"));
    expect(tr.nextElementSibling?.querySelector("section")).toBeFalsy();
  });

  it("skips the start time of systems that have none (naive baselines)", async () => {
    render(<QueryClientProvider client={new QueryClient()}><BenchmarkPage /></QueryClientProvider>);
    expect(await screen.findByText(/bắt đầu chạy lúc/)).toBeTruthy();
    expect(screen.queryByText(/1970/)).toBeNull();
    expect(screen.getByText(/FinSTAR \(model của nhóm\): file phiên này không ghi giờ chạy/)).toBeTruthy();
    expect(screen.queryByText(/Mốc: luôn ĐI NGANG:/)).toBeNull();
  });
});
