import { renderHook } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { useAuth } from "@/app/providers/AuthProvider";
import { INTERNAL_PERMISSION } from "@/app/providers/internal";
import { useVisibleNav } from "./nav";

vi.mock("@/app/providers/AuthProvider", () => ({
  useAuth: vi.fn(),
}));

describe("useVisibleNav", () => {
  it("with permissions [] and is_superuser false, the nav does not contain 'MLOps' and 'Pipeline'; with ['ops:read'] it does", () => {
    vi.mocked(useAuth).mockReturnValue({
      user: { is_superuser: false } as any,
      permissions: [],
    } as any);

    const { result, rerender } = renderHook(() => useVisibleNav());
    const labelsWithoutOps = result.current.map((item) => item.label);
    expect(labelsWithoutOps).not.toContain("MLOps");
    expect(labelsWithoutOps).not.toContain("Pipeline");
    expect(labelsWithoutOps).not.toContain("Dự báo");
    expect(labelsWithoutOps).not.toContain("Dữ liệu");

    vi.mocked(useAuth).mockReturnValue({
      user: { is_superuser: false } as any,
      permissions: [INTERNAL_PERMISSION],
    } as any);

    rerender();
    const labelsWithOps = result.current.map((item) => item.label);
    expect(labelsWithOps).toContain("MLOps");
    expect(labelsWithOps).toContain("Pipeline");
    expect(labelsWithOps).toContain("Dự báo");
    expect(labelsWithOps).toContain("Dữ liệu");
  });

  it("shows all internal items when user is superuser even if permissions is empty", () => {
    vi.mocked(useAuth).mockReturnValue({
      user: { is_superuser: true } as any,
      permissions: [],
    } as any);

    const { result } = renderHook(() => useVisibleNav());
    const labels = result.current.map((item) => item.label);
    expect(labels).toContain("MLOps");
    expect(labels).toContain("Pipeline");
    expect(labels).toContain("Dự báo");
    expect(labels).toContain("Dữ liệu");
  });
});
