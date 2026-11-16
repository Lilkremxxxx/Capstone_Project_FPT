import { describe, expect, it } from "vitest";

import { BACKFILL_NOTE, dmy, expectedResultDate, interval, num, parseExplanation, significant, topProb } from "./api";

describe("benchmark helpers", () => {
  it("formats vi numbers and dates", () => {
    expect(num(12.5, 1)).toBe("12,5");
    expect(dmy("2026-10-22")).toBe("22/10/2026");
    expect(num(null)).toBe("–");
  });
  it("flags significance only when the CI excludes 0", () => {
    expect(significant(0.1, 0.4, 40)).toBe(true);
    expect(significant(-0.4, -0.1, 40)).toBe(true);
    expect(significant(-0.1, 0.2, 40)).toBe(false);
    expect(significant(null, null, 40)).toBe(false);
    expect(significant(0.06, 0.06, 1)).toBe(false); // 1 phiên: KTC rộng 0, không nói được gì
    expect(interval(0.06, 0.06)).toBe("");
    expect(interval(0.1, 0.2)).toBe(" [0,10; 0,20]");
  });
  it("skips weekends for the expected result date", () => {
    expect(expectedResultDate("2026-10-22")).toBe("29/10/2026"); // Thu + 5 trading days
  });
  it("parses explanation sections and keeps text raw", () => {
    const parts = parseExplanation("[DỰ BÁO 5 PHIÊN: TĂNG]\nLuận điểm chính: a <b>x</b>\n\nKết luận: ok");
    expect(parts).toEqual([
      { head: "[DỰ BÁO 5 PHIÊN: TĂNG]", body: "" },
      { head: "Luận điểm chính:", body: "a <b>x</b>" },
      { head: "Kết luận:", body: "ok" },
    ]);
  });
  it("splits sections written on a single line (real Gemini output)", () => {
    expect(parseExplanation("[DỰ BÁO 5 PHIÊN: GIẢM GIÁ] Luận điểm chính: a. Bằng chứng: b. Kết luận: c.")).toEqual([
      { head: "[DỰ BÁO 5 PHIÊN: GIẢM GIÁ]", body: "" },
      { head: "Luận điểm chính:", body: "a." },
      { head: "Bằng chứng:", body: "b." },
      { head: "Kết luận:", body: "c." },
    ]);
  });
  it("shows the top class probability", () => {
    expect(topProb("UP", 0.45, 0.2, 0.35)).toBe("TĂNG 45,0%");
    expect(topProb(null, null, null, null)).toBe("–");
  });
  it("uses the updated backfill note wording", () => {
    expect(BACKFILL_NOTE).toContain("(sự cố kỹ thuật, 10–13/11)");
    expect(BACKFILL_NOTE).not.toContain("lỗi tài khoản agy");
  });
});
