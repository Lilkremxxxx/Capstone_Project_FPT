import { describe, expect, it } from "vitest";

import { timeAgo } from "@/modules/notifications/api";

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
