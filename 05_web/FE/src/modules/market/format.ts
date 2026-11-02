import type { Overview, Quotes, StockRow } from "@/modules/market/api";

const vi = new Intl.NumberFormat("vi-VN");

/** VND amounts: 1.23 nghìn tỷ / 45.6 tỷ / 7.8 tr. */
export const money = (v: number | null | undefined): string =>
  v == null ? "–" : Math.abs(v) >= 1e12 ? (v / 1e12).toFixed(2) + " nghìn tỷ" : Math.abs(v) >= 1e9 ? (v / 1e9).toFixed(1) + " tỷ" : Math.abs(v) >= 1e6 ? (v / 1e6).toFixed(1) + " tr" : vi.format(Math.round(v));
export const price = (v: number | null | undefined): string => (v == null ? "–" : vi.format(Math.round(v)));
export const pct = (v: number | null | undefined): string => (v == null ? "–" : (v > 0 ? "+" : "") + v.toFixed(2) + "%");
export const tone = (v: number | null | undefined): "up" | "down" | "flat" => (v == null || v === 0 ? "flat" : v > 0 ? "up" : "down");
export const arrow = (v: number | null | undefined): string => (v == null || v === 0 ? "■" : v > 0 ? "▲" : "▼");
export const toneClass = { up: "text-up", down: "text-down", flat: "text-flat" } as const;

/** Overlay live quotes on the daily rows when the worker has a newer day than fin_cap. */
export function applyQuotes(overview: Overview, quotes: Quotes | undefined): Overview {
  if (!quotes?.day || !overview.as_of || quotes.day <= overview.as_of) return overview;
  const stocks: StockRow[] = overview.stocks.map((s) => {
    const q = quotes.quotes[s.symbol];
    if (!q) return s;
    const ref = q.ref ?? s.close;
    const pctv = ref ? Math.round((q.price / ref - 1) * 10000) / 100 : null;
    return { ...s, last_date: quotes.day!, open: q.open, high: q.high, low: q.low, close: q.price, prev_close: ref, ref, change: q.change, pct: pctv, volume: q.volume, spark: [...s.spark.slice(-29), q.price] };
  });
  const trading = stocks.filter((s) => s.last_date === quotes.day); // suspended tickers (ITA) keep an old last_date
  const up = trading.filter((s) => (s.pct ?? 0) > 0).length;
  const down = trading.filter((s) => (s.pct ?? 0) < 0).length;
  return { ...overview, as_of: quotes.day, stocks, breadth: { ...overview.breadth, up, down, flat: trading.length - up - down } };
}

/** Diverging heat colour by % change, saturating at ±4%. */
export function heat(p: number | null, dark: boolean): string {
  const t = Math.max(-1, Math.min(1, (p ?? 0) / 4));
  const neutral = dark ? [40, 66, 92] : [196, 206, 220];
  const up = dark ? [45, 212, 167] : [13, 148, 118];
  const down = dark ? [255, 107, 122] : [220, 60, 80];
  const to = t >= 0 ? up : down;
  const k = Math.abs(t);
  return `rgb(${neutral.map((c, i) => Math.round(c + (to[i] - c) * k)).join(",")})`;
}
