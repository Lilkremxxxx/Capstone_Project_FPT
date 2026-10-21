import { describe, expect, it } from "vitest";

import type { Overview, Quotes } from "@/modules/market/api";
import { applyQuotes, money, pct, tone } from "@/modules/market/format";

describe("format", () => {
  it("formats VND and percentages", () => {
    expect(money(7_964_997_815_000)).toBe("7.96 nghìn tỷ");
    expect(money(-512_328_932_750)).toBe("-512.3 tỷ");
    expect(money(null)).toBe("–");
    expect(pct(1.5)).toBe("+1.50%");
    expect(tone(-0.1)).toBe("down");
    expect(tone(0)).toBe("flat");
  });
});

const row = { symbol: "FPT", sector: "technology_retail", last_date: "2026-10-19", open: 1, high: 1, low: 1, close: 57100, prev_close: 58200, ref: 58200, ceiling: 1, floor: 1, change: -1100, pct: -1.89, volume: 1, rvol: null, value: 1, foreign_net_val: 0, market_cap: 1, fown_pct: null, rsi14: null, spark: [1, 2] };
const overview: Overview = { as_of: "2026-10-19", unit: "VND", breadth: { up: 0, down: 1, flat: 0, total_value: 1, foreign_net: 0 }, vnindex: [], macro: {}, sectors: {}, stocks: [row], news: [] };

describe("applyQuotes", () => {
  it("keeps daily rows when quotes are not newer", () => {
    const q: Quotes = { as_of: "2026-10-19", day: "2026-10-19", updated_at: null, last_error: null, quotes: { FPT: { price: 1, open: 1, high: 1, low: 1, volume: 1, ref: 1, change: 0, pct: 0, ts: "" } } };
    expect(applyQuotes(overview, q)).toBe(overview);
    expect(applyQuotes(overview, undefined)).toBe(overview);
  });
  it("overlays a newer intraday day and recomputes breadth", () => {
    const q: Quotes = { as_of: "2026-10-19", day: "2026-10-20", updated_at: null, last_error: null, quotes: { FPT: { price: 58000, open: 57200, high: 58100, low: 57000, volume: 999, ref: 57100, change: 900, pct: 1.58, ts: "" } } };
    const out = applyQuotes(overview, q);
    expect(out.as_of).toBe("2026-10-20");
    expect(out.stocks[0]).toMatchObject({ close: 58000, pct: 1.58, volume: 999, spark: [1, 2, 58000] });
    expect(out.breadth).toMatchObject({ up: 1, down: 0, flat: 0 });
  });
});
