import { readyOnly, type ValuationDay, useFundamentals, useValuationHistory } from "@/modules/market/api";
import { money } from "@/modules/market/format";

/** P/E and P/B lines over time on one scale; each value only counts from the BCTC publication date (BE side). */
function ValuationLines({ days }: { days: ValuationDay[] }) {
  const vals = days.flatMap((d) => [d.pe, d.pb]).filter((v): v is number => v != null);
  if (days.length < 2 || !vals.length) return <p className="text-sm text-muted-foreground">Chưa đủ dữ liệu lịch sử.</p>;
  const lo = Math.min(...vals), hi = Math.max(...vals), span = hi - lo || 1;
  const line = (pick: (d: ValuationDay) => number | null) =>
    days.flatMap((d, i) => {
      const v = pick(d);
      return v == null ? [] : [`${(i / (days.length - 1)) * 100},${2 + (1 - (v - lo) / span) * 36}`];
    }).join(" ");
  return (
    <div>
      <svg viewBox="0 0 100 40" preserveAspectRatio="none" className="h-32 w-full" role="img" aria-label="P/E và P/B theo thời gian">
        <polyline points={line((d) => d.pe)} fill="none" stroke="rgb(var(--up))" strokeWidth="0.8" vectorEffect="non-scaling-stroke" />
        <polyline points={line((d) => d.pb)} fill="none" stroke="currentColor" strokeOpacity="0.5" strokeDasharray="2 2" strokeWidth="0.6" vectorEffect="non-scaling-stroke" />
      </svg>
      <div className="flex justify-between font-mono text-[10px] text-muted-foreground"><span>{days[0].date}</span><span>{days.at(-1)?.date}</span></div>
      <div className="mt-1 flex gap-3 text-[11px] text-muted-foreground">
        <span>P/E (đường liền)</span><span>P/B (đường nét đứt)</span>
        <span className="font-mono">P/E hiện tại {days.at(-1)?.pe?.toFixed(1) ?? "–"}</span>
      </div>
    </div>
  );
}

/** Grouped bars per quarter, all series on one scale; `null` values draw nothing. */
function QuarterBars({ labels, series }: { labels: string[]; series: { name: string; color: string; values: (number | null)[] }[] }) {
  const max = Math.max(...series.flatMap((s) => s.values.map((v) => Math.abs(v ?? 0))), 1);
  const group = 100 / labels.length;
  const bar = group / (series.length + 1);
  return (
    <div>
      <svg viewBox="0 0 100 40" preserveAspectRatio="none" className="h-32 w-full" role="img" aria-label={series.map((s) => s.name).join(" và ")}>
        <line x1="0" x2="100" y1="20" y2="20" stroke="currentColor" strokeOpacity="0.2" strokeWidth="0.3" vectorEffect="non-scaling-stroke" />
        {labels.map((lab, i) =>
          series.map((s, j) => {
            const v = s.values[i];
            if (v == null) return null;
            const h = (Math.abs(v) / max) * 18;
            return (
              <rect key={`${lab}-${s.name}`} x={i * group + bar * (j + 0.5)} width={bar} y={v >= 0 ? 20 - h : 20} height={h} fill={s.color} opacity="0.85">
                <title>{`${lab} · ${s.name}: ${money(v)}`}</title>
              </rect>
            );
          }),
        )}
      </svg>
      <div className="flex justify-between font-mono text-[10px] text-muted-foreground">{labels.map((l) => <span key={l}>{l}</span>)}</div>
      <div className="mt-1 flex gap-3 text-[11px] text-muted-foreground">
        {series.map((s) => <span key={s.name} className="inline-flex items-center gap-1"><i className="inline-block size-2 rounded-sm" style={{ background: s.color }} />{s.name}</span>)}
      </div>
    </div>
  );
}

/** Quarter-by-quarter lines on one shared scale; solid or dashed per series. */
function QuarterLines({ labels, series }: { labels: string[]; series: { name: string; solid: boolean; values: (number | null)[] }[] }) {
  const vals = series.flatMap((s) => s.values).filter((v): v is number => v != null);
  if (!vals.length) return <p className="text-sm text-muted-foreground">Chưa đủ dữ liệu.</p>;
  const lo = Math.min(...vals), span = Math.max(...vals) - lo || 1;
  const n = Math.max(labels.length - 1, 1);
  return (
    <div>
      <svg viewBox="0 0 100 40" preserveAspectRatio="none" className="h-32 w-full" role="img" aria-label="ROE và nợ vay theo quý">
        {series.map((s) => (
          <polyline
            key={s.name}
            points={s.values.flatMap((v, i) => (v == null ? [] : [`${(i / n) * 100},${2 + (1 - (v - lo) / span) * 36}`])).join(" ")}
            fill="none"
            stroke="currentColor"
            strokeOpacity={s.solid ? 0.9 : 0.5}
            strokeDasharray={s.solid ? undefined : "2 2"}
            strokeWidth="0.8"
            vectorEffect="non-scaling-stroke"
          />
        ))}
      </svg>
      <div className="flex justify-between font-mono text-[10px] text-muted-foreground">{labels.map((l) => <span key={l}>{l}</span>)}</div>
    </div>
  );
}

const pct = (v: number | null) => (v == null ? "–" : (v * 100).toFixed(1) + "%");
const x1 = (v: number | null) => (v == null ? "–" : v.toFixed(1));

export function FundamentalsPanel({ symbol }: { symbol: string }) {
  const f = useFundamentals(symbol);
  const val = useValuationHistory(symbol);
  if (f.isError) return <p className="text-sm text-muted-foreground">Chưa lấy được BCTC. Thử lại sau.</p>;
  const d = readyOnly(f.data);
  if (!d) return <p className="text-sm text-muted-foreground">Đang tải BCTC từ nguồn…</p>;
  const q = d.quarters;
  const labels = q.map((r) => `${String(r.year).slice(2)}Q${r.q}`);
  const cells: [string, string][] = [
    ["P/E (TTM)", x1(d.ratios.pe)],
    ["P/B", x1(d.ratios.pb)],
    ["EPS TTM (VND)", d.ratios.eps == null ? "–" : Math.round(d.ratios.eps).toLocaleString("vi-VN")],
    ["ROE TTM", pct(d.ratios.roe)],
    ["ROA TTM", pct(d.ratios.roa)],
    ["Nợ vay / vốn CSH", d.is_bank ? "N/A (ngân hàng)" : x1(d.ratios.debt_to_equity)],
    ["LNST quý, so cùng kỳ", d.yoy_npat_pct == null ? "–" : `${d.yoy_npat_pct > 0 ? "+" : ""}${d.yoy_npat_pct.toFixed(1)}%`],
    ["Doanh thu TTM", money(d.ttm.revenue)],
    ["LNST TTM (công ty mẹ)", money(d.ttm.npat)],
    ["CFO TTM", d.is_bank ? "N/A (ngân hàng)" : money(d.ttm.cfo)],
  ];
  return (
    <div className="space-y-4">
      <p className="text-xs text-muted-foreground">Vietcap · quý {d.latest} · công bố {d.public_date?.slice(0, 10) ?? "–"} · giá {d.price_date?.slice(0, 10) ?? "–"}</p>
      <dl className="grid grid-cols-2 gap-x-4 gap-y-2 text-sm sm:grid-cols-5">
        {cells.map(([k, v]) => <div key={k}><dt className="text-[11px] text-muted-foreground">{k}</dt><dd className="font-mono">{v}</dd></div>)}
      </dl>
      <div className="grid gap-4 md:grid-cols-2">
        <div>
          <p className="mb-1 text-xs text-muted-foreground">Doanh thu theo quý (VND)</p>
          <QuarterBars labels={labels} series={[{ name: "Doanh thu", color: "currentColor", values: q.map((r) => r.revenue) }]} />
        </div>
        <div>
          <p className="mb-1 text-xs text-muted-foreground">LNST so với CFO theo quý (VND)</p>
          <QuarterBars labels={labels} series={[{ name: "LNST", color: "rgb(var(--up))", values: q.map((r) => r.npat) }, { name: "CFO", color: "rgb(var(--down))", values: q.map((r) => r.cfo) }]} />
        </div>
        <div>
          <p className="mb-1 text-xs text-muted-foreground">P/E và P/B theo thời gian (3 năm, theo ngày công bố BCTC)</p>
          {Array.isArray(val.data) ? <ValuationLines days={val.data} /> : <p className="text-sm text-muted-foreground">{val.isError ? "Chưa lấy được lịch sử." : "Đang tải lịch sử…"}</p>}
        </div>
        <div>
          <p className="mb-1 text-xs text-muted-foreground">Tăng trưởng LNST so cùng kỳ năm trước (%)</p>
          <QuarterBars labels={labels} series={[{ name: "YoY", color: "currentColor", values: q.map((r) => r.yoy_npat_pct) }]} />
        </div>
        <div>
          <p className="mb-1 text-xs text-muted-foreground">ROE TTM (đường liền) và nợ vay / vốn CSH (nét đứt) theo quý</p>
          <QuarterLines labels={labels} series={[{ name: "ROE TTM", solid: true, values: q.map((r) => r.roe_ttm) }, { name: "Nợ / vốn", solid: false, values: q.map((r) => r.debt_to_equity) }]} />
        </div>
      </div>
    </div>
  );
}
