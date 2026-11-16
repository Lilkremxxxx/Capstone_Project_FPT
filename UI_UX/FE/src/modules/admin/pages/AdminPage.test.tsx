import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { useAuth } from "@/app/providers/AuthProvider";
import { AdminPage } from "./AdminPage";

vi.mock("@/app/providers/AuthProvider", () => ({
  useAuth: vi.fn(),
}));

vi.mock("@/modules/admin/api", () => ({
  adminApi: {
    stats: vi.fn().mockResolvedValue({ total_users: 10, pending_users: 2, active_refresh_sessions: 5 }),
  },
}));

vi.mock("@/modules/admin/components/UsersTab", () => ({
  UsersTab: () => <div data-testid="users-tab" />,
  errorText: (err: unknown) => String(err),
}));

vi.mock("@/modules/admin/components/AuditTab", () => ({
  AuditTab: () => <div data-testid="audit-tab" />,
}));

describe("AdminPage role preview controls", () => {
  let queryClient: QueryClient;

  beforeEach(() => {
    queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    vi.clearAllMocks();
  });

  it("renders role preview controls when canPreview is true and triggers setPreview", () => {
    const setPreview = vi.fn();
    vi.mocked(useAuth).mockReturnValue({
      user: { is_superuser: true } as any,
      canPreview: true,
      setPreview,
    } as any);

    render(
      <QueryClientProvider client={queryClient}>
        <AdminPage />
      </QueryClientProvider>,
    );

    expect(screen.getByText("Xem thử giao diện với quyền:")).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: "Người dùng" }));
    expect(setPreview).toHaveBeenCalledWith("normal");
    expect(screen.queryByRole("button", { name: "Thành viên nhóm" })).toBeNull(); // two roles only since 16/11
  });

  it("does not render role preview controls when canPreview is false", () => {
    vi.mocked(useAuth).mockReturnValue({
      user: { is_superuser: false } as any,
      canPreview: false,
      setPreview: vi.fn(),
    } as any);

    render(
      <QueryClientProvider client={queryClient}>
        <AdminPage />
      </QueryClientProvider>,
    );

    expect(screen.queryByText("Xem thử giao diện với quyền:")).toBeNull();
    expect(screen.queryByRole("button", { name: "Người dùng" })).toBeNull();
  });
});
