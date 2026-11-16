import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { BenchmarkPage } from "./BenchmarkPage";

let mockCanSeeInternal = false;
let mockIsAdmin = false;
vi.mock("@/app/providers/internal", () => ({
  useCanSeeInternal: () => mockCanSeeInternal,
  useIsAdmin: () => mockIsAdmin,
  INTERNAL_PERMISSION: "ops:read",
}));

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
const FIXTURE = { ...API };
const page = () => render(<QueryClientProvider client={new QueryClient()}><BenchmarkPage /></QueryClientProvider>);

describe("BenchmarkPage", () => {
  afterEach(() => { cleanup(); Object.assign(API, FIXTURE); mockCanSeeInternal = false; });

  it("hides the star below the minimum and compares the two systems on shared sessions", async () => {
    const cum = (system: string, n_sessions: number, acc: number) => ({ system, n_sessions, n: 47 * n_sessions, acc, mcc: 0.1, mcc_lo: 0.1, mcc_hi: 0.1, f1_macro: 0.3, auc_updown: 0.5, logloss: 1.1, updated_at: "" });
    API["/benchmark/leaderboard"] = {
      cumulative: [cum("gemini", 1, 0.383), cum("team", 2, 0.372)],
      paired: [{ system: "team", baseline: "gemini", n_sessions: 1, d_acc: 0.043, d_acc_lo: 0.043, d_acc_hi: 0.043, d_logloss: -0.059, d_logloss_lo: -0.059, d_logloss_hi: -0.059, updated_at: "" }],
    };
    page();
    expect(await screen.findByText(/Trên 1 phiên chung, FinSTAR hơn Agent 4,3 điểm %/)).toBeTruthy();
    expect(screen.queryByText(/★$/)).toBeNull();
  });

  it("flags only the sessions sealed with the wrong class names", async () => {
    page();
    expect(await screen.findByText(/lỗi tên lớp/)).toBeTruthy();
    cleanup();
    API["/benchmark/sessions?limit=30"] = [{ session: "2026-10-30", sealed_at: "2026-11-02T00:37:14Z", n_systems: 4 }];
    API["/benchmark/sessions/2026-10-30"] = { ...(API["/benchmark/sessions/2026-10-22"] as object), session: "2026-10-30" };
    page();
    expect(await screen.findByRole("button", { name: "FPT" })).toBeTruthy();
    expect(screen.queryByText(/lỗi tên lớp/)).toBeNull();
  });

  it("counts the rows shown and clears the result filter when the session changes", async () => {
    const r = (ticker: string, team_label: string) => ({ ...row, ticker, team_label, outcome: "UP" });
    const session = API["/benchmark/sessions/2026-10-22"] as object;
    API["/benchmark/sessions?limit=30"] = [{ session: "2026-10-23", sealed_at: "2026-10-26T00:30:00Z", n_systems: 4 }, { session: "2026-10-22", sealed_at: "2026-10-22T15:14:38Z", n_systems: 4 }];
    API["/benchmark/sessions/2026-10-23"] = { ...session, session: "2026-10-23", rows: [r("ACB", "DOWN"), r("FPT", "UP")] };
    API["/benchmark/sessions/2026-10-22"] = { ...session, rows: [r("ACB", "UP")] };
    page();
    expect(await screen.findByText("Đang hiện 2/2 mã")).toBeTruthy();
    const filter = screen.getByLabelText(/^Kết quả/) as HTMLSelectElement;
    fireEvent.change(filter, { target: { value: "team" } });
    expect(await screen.findByText("Đang hiện 1/2 mã theo bộ lọc")).toBeTruthy();
    fireEvent.change(screen.getByLabelText(/^Phiên/), { target: { value: "2026-10-22" } });
    expect(await screen.findByText("Đang hiện 1/1 mã")).toBeTruthy();
    expect(filter.value).toBe("all");
  });

  it("shows the no-web back-fill only where the live agent forecast is missing, marked as not scored", async () => {
    const session = API["/benchmark/sessions/2026-10-22"] as object;
    const bf = { ...row, agent_label: null, agent_p_up: null, agent_p_down: null, agent_p_flat: null,
      backfill_label: "UP", backfill_p_up: 0.5, backfill_p_down: 0.2, backfill_p_flat: 0.3 };
    API["/benchmark/sessions/2026-10-22"] = { ...session, rows: [bf, { ...row, ticker: "ACB", backfill_label: "FLAT" }] };
    API["/benchmark/sessions/2026-10-22/FPT"] = { ...bf, agent_explanation: null, team_explanation: null,
      backfill_explanation: "[DỰ BÁO 5 PHIÊN: TĂNG GIÁ] Luận điểm chính: chạy bù", backfill_cutoff: "2026-10-23T02:00:00Z" };
    page();
    expect(await screen.findByText(/Cột Agent hiện bản chạy bù/)).toBeTruthy();
    expect(screen.getAllByText("chạy bù")).toHaveLength(1); // ACB has a live forecast: its back-fill stays hidden
    fireEvent.click(await screen.findByRole("button", { name: "FPT" }));
    expect(await screen.findByText(/KHÔNG web/)).toBeTruthy();
    expect(screen.getByRole("note").textContent).toMatch(/không tính điểm/);
  });

  it("shows the information-advantage note to admins only, on sessions before 17/11", async () => {
    page();
    expect(await screen.findByRole("button", { name: "FPT" })).toBeTruthy();
    expect(screen.queryByText(/lợi thế thông tin rõ/)).toBeNull();
    cleanup();
    mockIsAdmin = true;
    page();
    expect(await screen.findByText(/lợi thế thông tin rõ/)).toBeTruthy();
    mockIsAdmin = false;
  });

  it("expands the explanations right under the clicked row", async () => {
    render(<QueryClientProvider client={new QueryClient()}><BenchmarkPage /></QueryClientProvider>);
    const open = await screen.findByRole("button", { name: "FPT" });
    fireEvent.click(open);
    const tr = open.closest("tr")!;
    const detail = tr.nextElementSibling as HTMLElement;
    expect(await within(detail).findByText("Luận điểm chính:")).toBeTruthy();
    expect(within(detail).getByText(/<b>ròng<\/b>/)).toBeTruthy(); // text, not parsed HTML
    expect(within(detail).getByText(/Chưa có dự báo của FinSTAR cho phiên này/)).toBeTruthy();
    expect(open.getAttribute("aria-expanded")).toBe("true");
    fireEvent.click(open);
    expect(tr.nextElementSibling?.querySelector("section")).toBeFalsy();
    fireEvent.click(open);
    fireEvent.click(await screen.findByText("▲ Thu gọn"));
    expect(tr.nextElementSibling?.querySelector("section")).toBeFalsy();
  });

  it("skips the start time of systems that have none (naive baselines)", async () => {
    render(<QueryClientProvider client={new QueryClient()}><BenchmarkPage /></QueryClientProvider>);
    expect(await screen.findByText("Chi tiết niêm phong")).toBeTruthy();
    expect(await screen.findByText(/bắt đầu chạy lúc/)).toBeTruthy();
    expect(screen.queryByText(/1970/)).toBeNull();
    expect(screen.getByText(/FinSTAR \(model của nhóm\): file phiên này không ghi giờ chạy/)).toBeTruthy();
    expect(screen.queryByText(/Mốc: luôn ĐI NGANG:/)).toBeNull();
  });

  it("adjusts transparency and protocol info for normal vs internal viewers", async () => {
    mockCanSeeInternal = false;
    page();
    expect(await screen.findByText(/FinSTAR \(model của nhóm\), đối chiếu/)).toBeTruthy();
    expect(screen.getByText(/Luật benchmark được chốt trước khi chạy/)).toBeTruthy();
    expect(screen.queryByText("live_benchmark/PROTOCOL.md")).toBeNull();
    cleanup();

    mockCanSeeInternal = true;
    page();
    expect(await screen.findByText(/FinSTAR \(LightGBM \+ Qwen2\.5-1\.5B LoRA\), đối chiếu/)).toBeTruthy();
    expect(screen.getByText("live_benchmark/PROTOCOL.md")).toBeTruthy();
  });
});
