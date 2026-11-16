import { describe, expect, it } from "vitest";

import { CATEGORY_LABEL, isCategoryVisible, isOpsCategory, timeAgo } from "@/modules/notifications/api";

describe("timeAgo", () => {
  const now = Date.parse("2026-10-18T12:00:00Z");
  it("buckets seconds, minutes, hours and days in Vietnamese", () => {
    expect(timeAgo("2026-10-18T11:59:40Z", now)).toBe("vừa xong");
    expect(timeAgo("2026-10-18T11:55:00Z", now)).toBe("5 phút trước");
    expect(timeAgo("2026-10-18T09:00:00Z", now)).toBe("3 giờ trước");
    expect(timeAgo("2026-10-16T12:00:00Z", now)).toBe("2 ngày trước");
  });
  it("never goes negative when the server clock is ahead", () => {
    expect(timeAgo("2026-10-18T12:00:30Z", now)).toBe("vừa xong");
  });
});

describe("notification categories visibility", () => {
  it("does not expose Knowledge_OS in labels", () => {
    expect(CATEGORY_LABEL).not.toHaveProperty("knowledge");
    expect(Object.values(CATEGORY_LABEL)).not.toContain("Knowledge_OS");
  });

  it("identifies ops categories", () => {
    expect(isOpsCategory("resource")).toBe(true);
    expect(isOpsCategory("service")).toBe(true);
    expect(isOpsCategory("container")).toBe(true);
    expect(isOpsCategory("script")).toBe(true);
    expect(isOpsCategory("security")).toBe(false);
  });

  it("drops knowledge for all users", () => {
    expect(isCategoryVisible("knowledge", false)).toBe(false);
    expect(isCategoryVisible("knowledge", true)).toBe(false);
  });

  it("restricts ops categories to internal viewers", () => {
    for (const cat of ["resource", "service", "container", "script"]) {
      expect(isCategoryVisible(cat, false)).toBe(false);
      expect(isCategoryVisible(cat, true)).toBe(true);
    }
  });

  it("allows security category for everyone", () => {
    expect(isCategoryVisible("security", false)).toBe(true);
    expect(isCategoryVisible("security", true)).toBe(true);
  });
});
