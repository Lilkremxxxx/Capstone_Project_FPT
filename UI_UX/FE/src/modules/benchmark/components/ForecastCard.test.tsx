import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import { ForecastCard } from "./ForecastCard";

const API: Record<string, unknown> = {
  "/benchmark/status": { n_sealed: 4, first: "2026-10-22", last: "2026-10-27", n_scored: 0 },
  "/benchmark/sessions/2026-10-22/FPT": {
    session: "2026-10-22", ticker: "FPT", outcome: "DOWN", excess_pct: -1.25,
    agent_label: null, agent_p_up: null, agent_p_down: null, agent_p_flat: null,
    team_label: "UP", team_p_up: 0.6, team_p_down: 0.3, team_p_flat: 0.1, agent_explanation: null, team_explanation: null,
  },
  "/benchmark/sessions/2026-10-27/FPT": {
    session: "2026-10-27", ticker: "FPT", outcome: null, excess_pct: null,
    agent_label: null, agent_p_up: null, agent_p_down: null, agent_p_flat: null,
    team_label: "UP", team_p_up: 0.45, team_p_down: 0.29, team_p_flat: 0.26, agent_explanation: null,
    team_explanation: "[DỰ BÁO 5 PHIÊN: MẠNH HƠN THỊ TRƯỜNG]\nLuận điểm chính: khối ngoại mua ròng\nKết luận: Kịch bản mạnh hơn thị trường.",
  },
};
vi.mock("@/shared/api/http", () => ({
  apiRequest: (path: string) => (path in API ? Promise.resolve(API[path]) : Promise.reject(new Error("HTTP 404"))),
}));

const show = (symbol: string, session?: string) =>
  render(<MemoryRouter><QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><ForecastCard symbol={symbol} session={session} /></QueryClientProvider></MemoryRouter>);

describe("ForecastCard", () => {
  it("shows the latest team forecast in market-relative words", async () => {
    show("FPT");
    expect(await screen.findByText("MẠNH HƠN THỊ TRƯỜNG")).toBeTruthy();
    expect(screen.getByText("45,0%")).toBeTruthy();
    expect(screen.getByText("Luận điểm chính:")).toBeTruthy();
    expect(screen.getByText(/5 phiên sau 27\/10\/2026/)).toBeTruthy();
  });

  it("shows an older session with its outcome and whether FinSTAR was right", async () => {
    show("FPT", "2026-10-22");
    expect(await screen.findByText(/✗ sai/)).toBeTruthy();
    expect(screen.getByText(/5 phiên sau 22\/10\/2026/)).toBeTruthy();
    expect(screen.getAllByText("yếu hơn thị trường")).toHaveLength(2); // thanh xác suất + kết quả thật
  });

  it("says so when the session has no forecast for the ticker", async () => {
    show("ITA");
    expect(await screen.findByText("Chưa có dự báo FinSTAR cho ITA ở phiên 27/10/2026.")).toBeTruthy();
  });
});
