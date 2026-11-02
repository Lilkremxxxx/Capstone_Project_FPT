import { describe, expect, it } from "vitest";

import { bollingerPctB, macdHist, rebase, rsi } from "@/modules/market/indicators";

describe("indicators", () => {
  it("RSI is 100 on a strictly rising series and null before the first full window", () => {
    const up = Array.from({ length: 30 }, (_, i) => 100 + i);
    const r = rsi(up, 14);
    expect(r.slice(0, 14).every((v) => v === null)).toBe(true);
    expect(r[29]).toBe(100);
  });

  it("MACD histogram keeps the input length and is 0 on a flat series", () => {
    const flat = Array(60).fill(50);
    const h = macdHist(flat);
    expect(h).toHaveLength(60);
    expect(h.every((v) => Math.abs(v) < 1e-9)).toBe(true);
  });

  it("%B is null on a flat window and above 1 after a spike", () => {
    const flat = Array(25).fill(10);
    expect(bollingerPctB(flat).every((v) => v === null)).toBe(true);
    const spike = [...Array(24).fill(10), 30];
    expect(bollingerPctB(spike)[24]!).toBeGreaterThan(1);
  });

  it("rebase sets the first value to 100", () => {
    expect(rebase([2, 4, 1])).toEqual([100, 200, 50]);
  });
});
