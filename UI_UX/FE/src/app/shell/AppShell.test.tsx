import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { useAuth } from "@/app/providers/AuthProvider";
import { AppShell } from "./AppShell";

vi.mock("@/app/providers/AuthProvider", () => ({
  useAuth: vi.fn(),
}));

vi.mock("@/app/shell/Sidebar", () => ({
  Sidebar: () => <div data-testid="sidebar" />,
}));

vi.mock("@/app/shell/TabBar", () => ({
  TabBar: () => <div data-testid="tabbar" />,
}));

vi.mock("@/modules/notifications/NotificationBell", () => ({
  NotificationBell: () => <div data-testid="notification-bell" />,
}));

vi.mock("@/app/shell/useSlowDeviceGuard", () => ({
  useSlowDeviceGuard: () => ({ notice: false, dismiss: vi.fn() }),
}));

describe("AppShell preview banner", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("(c) the banner renders and 'Thoát xem thử' clears it", () => {
    const setPreview = vi.fn();
    vi.mocked(useAuth).mockReturnValue({
      preview: "normal",
      setPreview,
      user: { is_superuser: false } as any,
    } as any);

    render(
      <MemoryRouter>
        <AppShell />
      </MemoryRouter>,
    );

    expect(screen.getByText("Đang xem thử với quyền: Người dùng")).toBeTruthy();
    const exitBtn = screen.getByRole("button", { name: "Thoát xem thử" });
    expect(exitBtn).toBeTruthy();

    fireEvent.click(exitBtn);
    expect(setPreview).toHaveBeenCalledWith(null);
  });

  it("renders teammate preview banner text", () => {
    vi.mocked(useAuth).mockReturnValue({
      preview: "teammate",
      setPreview: vi.fn(),
      user: { is_superuser: false } as any,
    } as any);

    render(
      <MemoryRouter>
        <AppShell />
      </MemoryRouter>,
    );

    expect(screen.getByText("Đang xem thử với quyền: Thành viên nhóm (teammate)")).toBeTruthy();
  });

  it("does not render preview banner when preview is null", () => {
    vi.mocked(useAuth).mockReturnValue({
      preview: null,
      setPreview: vi.fn(),
      user: { is_superuser: true } as any,
    } as any);

    render(
      <MemoryRouter>
        <AppShell />
      </MemoryRouter>,
    );

    expect(screen.queryByText(/Đang xem thử với quyền:/)).toBeNull();
    expect(screen.queryByRole("button", { name: "Thoát xem thử" })).toBeNull();
  });
});
