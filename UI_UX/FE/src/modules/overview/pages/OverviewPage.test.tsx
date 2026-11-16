import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { useCanSeeInternal } from "@/app/providers/internal";
import { useLeaderboard, useStats } from "@/modules/mlops/api";
import { OverviewPage } from "./OverviewPage";

// jsdom has no ResizeObserver; the charts on this page need one.
globalThis.ResizeObserver ??= class { observe() {} unobserve() {} disconnect() {} } as unknown as typeof ResizeObserver;

vi.mock("@/app/providers/internal", () => ({
  INTERNAL_PERMISSION: "ops:read",
  useCanSeeInternal: vi.fn(),
}));

vi.mock("@/app/providers/PreferencesProvider", () => ({
  usePreferences: () => ({ prefs: { watchlist: [] }, update: vi.fn() }),
}));

vi.mock("@/modules/market/api", async (importOriginal) => ({
  ...(await importOriginal<object>()),
  useForeignFlow: () => ({ data: undefined, isError: false }),
  useForeignFlowDaily: () => ({ data: undefined, isError: false }),
  useOverview: () => ({
    isError: false,
    data: {
      as_of: "2026-11-16",
      unit: "VND",
      breadth: { up: 20, down: 20, flat: 8, total_value: 10000000000, foreign_net: 500000000 },
      vnindex: [{ t: "2026-11-16", v: 1250.5 }],
      macro: {},
      sectors: { VN30: "VN30" },
      stocks: [],
      news: [],
    },
  }),
  useQuotes: () => ({
    data: { day: "2026-11-16", last_error: "worker timeout", updated_at: "2026-11-16T10:00:00Z" },
  }),
}));

vi.mock("@/modules/mlops/api", () => ({
  useLeaderboard: vi.fn(() => ({ data: [] })),
  useStats: vi.fn(() => ({ data: { runs_total: 0, runs_running: 0 } })),
}));

describe("OverviewPage", () => {
  let queryClient: QueryClient;

  beforeEach(() => {
    queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    vi.clearAllMocks();
  });

  it("hides Transformer Ops, worker error, and does not fire mlops queries for normal users", () => {
    vi.mocked(useCanSeeInternal).mockReturnValue(false);

    render(
      <MemoryRouter>
        <QueryClientProvider client={queryClient}>
          <OverviewPage />
        </QueryClientProvider>
      </MemoryRouter>,
    );

    expect(screen.queryByText("Transformer Ops")).toBeNull();
    expect(screen.queryByText("Pipeline dữ liệu")).toBeNull();
    expect(screen.queryByText(/worker lỗi/)).toBeNull();
    expect(useLeaderboard).not.toHaveBeenCalled();
    expect(useStats).not.toHaveBeenCalled();

    // Market parts stay
    expect(screen.getAllByText("VN-Index").length).toBeGreaterThan(0);
    expect(screen.getByText("Tin mới (48 mã)")).toBeTruthy();
  });

  it("shows Transformer Ops, worker error, and fires mlops queries for internal users", () => {
    vi.mocked(useCanSeeInternal).mockReturnValue(true);

    render(
      <MemoryRouter>
        <QueryClientProvider client={queryClient}>
          <OverviewPage />
        </QueryClientProvider>
      </MemoryRouter>,
    );

    expect(screen.getByText("Transformer Ops")).toBeTruthy();
    expect(screen.getByText("Pipeline dữ liệu")).toBeTruthy();
    expect(screen.getByText(/worker lỗi/)).toBeTruthy();
    expect(useLeaderboard).toHaveBeenCalled();
    expect(useStats).toHaveBeenCalled();
  });
});
