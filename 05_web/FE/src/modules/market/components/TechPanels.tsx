import { useMemo } from "react";

import type { Bar } from "@/modules/market/api";
import { bollingerPctB, macdHist, rebase, rsi } from "@/modules/market/indicators";

/** Points for a polyline on the 100x40 viewBox; `null` gaps are skipped. */
function points(vals: (number | null)[], lo: number, hi: number): string {
  const span = hi - lo || 1;
  const n = Math.max(vals.length - 1, 1);
  return vals
    .flatMap((v, i) => (v == null ? [] : [`${(i / n) * 100},${2 + (1 - (v - lo) / span) * 36}`]))
    .join(" ");
}

/** RSI 14, MACD histogram and %B from the daily bars already on the page; plus stock vs VN-Index rebased to 100. */
export function TechPanels({ bars, index }: { bars: Bar[]; index?: { t: string; v: number }[] }) {
  const closes = useMemo(() => bars.map((b) => b.c), [bars]);
  const r = useMemo(() => rsi(closes, 14), [closes]);
  const h = useMemo(() => macdHist(closes), [closes]);
  const pb = useMemo(() => bollingerPctB(closes), [closes]);
  const rel = useMemo(() => {
    if (!index) return null;
    const byDate = new Map(index.map((p) => [p.t, p.v]));
    const pairs = bars.flatMap((b) => {
      const v = byDate.get(String(b.t));
      return v == null ? [] : [{ s: b.c, i: v }];
    });
    if (pairs.length < 2) return null;
    return { stock: rebase(pairs.map((p) => p.s)), market: rebase(pairs.map((p) => p.i)) };
  }, [bars, index]);

  const lastRsi = r.at(-1);
  const lastPb = pb.at(-1);
  const maxAbs = Math.max(...h.map((v) => Math.abs(v)), 1e-9);
  const w = 100 / Math.max(h.length, 1);
  const relLo = rel ? Math.min(...rel.stock, ...rel.market) : 0;
  const relHi = rel ? Math.max(...rel.stock, ...rel.market) : 1;

  return (
    <div className="grid gap-4 md:grid-cols-2">
      <div>
        <div className="mb-1 flex justify-between text-xs text-muted-foreground">
          <span>RSI 14</span>
          <span className="font-mono">{lastRsi == null ? "–" : lastRsi.toFixed(1)} · %B {lastPb == null ? "–" : lastPb.toFixed(2)}</span>
        </div>
        <svg viewBox="0 0 100 40" preserveAspectRatio="none" className="h-20 w-full" role="img" aria-label="RSI 14">
          <line x1="0" x2="100" y1="12.8" y2="12.8" stroke="currentColor" strokeOpacity="0.2" strokeDasharray="2 2" strokeWidth="0.3" vectorEffect="non-scaling-stroke" />
          <line x1="0" x2="100" y1="27.2" y2="27.2" stroke="currentColor" strokeOpacity="0.2" strokeDasharray="2 2" strokeWidth="0.3" vectorEffect="non-scaling-stroke" />
          <polyline points={points(r, 0, 100)} fill="none" stroke="currentColor" strokeWidth="0.6" vectorEffect="non-scaling-stroke" />
        </svg>
        <div className="mb-1 mt-3 text-xs text-muted-foreground">MACD histogram (12, 26, 9)</div>
        <svg viewBox="0 0 100 40" preserveAspectRatio="none" className="h-20 w-full" role="img" aria-label="MACD histogram">
          <line x1="0" x2="100" y1="20" y2="20" stroke="currentColor" strokeOpacity="0.2" strokeWidth="0.3" vectorEffect="non-scaling-stroke" />
          {h.map((v, i) => {
            const bh = (Math.abs(v) / maxAbs) * 18;
            return <rect key={i} x={i * w} width={Math.max(w * 0.8, 0.1)} y={v >= 0 ? 20 - bh : 20} height={bh} fill={`rgb(var(--${v >= 0 ? "up" : "down"}))`} opacity="0.8" />;
          })}
        </svg>
      </div>
      {rel ? (
        <div>
          <div className="mb-1 flex justify-between text-xs text-muted-foreground">
            <span>So với VN-Index (gốc = 100)</span>
            <span className="font-mono">mã {rel.stock.at(-1)?.toFixed(1)} · VN-Index {rel.market.at(-1)?.toFixed(1)}</span>
          </div>
          <svg viewBox="0 0 100 40" preserveAspectRatio="none" className="h-20 w-full" role="img" aria-label="Mã so với VN-Index">
            <polyline points={points(rel.market, relLo, relHi)} fill="none" stroke="currentColor" strokeOpacity="0.4" strokeDasharray="2 2" strokeWidth="0.6" vectorEffect="non-scaling-stroke" />
            <polyline points={points(rel.stock, relLo, relHi)} fill="none" stroke="currentColor" strokeWidth="0.8" vectorEffect="non-scaling-stroke" />
          </svg>
        </div>
      ) : null}
    </div>
  );
}
