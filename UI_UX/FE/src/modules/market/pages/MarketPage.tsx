import { useMemo, useState } from "react";
import { useQueries } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { PageHeader } from "@/components/PageHeader";
import { FilterChips } from "@/components/ui/filter-chips";
import { Input } from "@/components/ui/input";
import { type StockRow, fundamentalsQuery, readyOnly, useOverview, useQuotes } from "@/modules/market/api";
import { ForeignDailyCard } from "@/modules/market/components/FlowAndEvents";
import { Sparkline } from "@/modules/market/components/Sparkline";
import { applyQuotes, money, pct, price, tone, toneClass } from "@/modules/market/format";

type Row = StockRow & { pe: number | null; pb: number | null; roe: number | null; yoy: number | null };
type Key = "symbol" | "close" | "pct" | "volume" | "rvol" | "value" | "foreign_net_val" | "market_cap" | "rsi14" | "fown_pct" | "pe" | "pb" | "roe" | "yoy";
const x1 = (v: number | null) => (v == null ? "–" : v.toFixed(1));
const COLS: { key: Key; label: string; render: (s: Row) => string; cls?: (s: Row) => string }[] = [
  { key: "close", label: "Giá", render: (s) => price(s.close) },
  { key: "pct", label: "%", render: (s) => pct(s.pct), cls: (s) => toneClass[tone(s.pct)] },
  { key: "volume", label: "KL", render: (s) => money(s.volume) },
  { key: "rvol", label: "RVOL", render: (s) => (s.rvol == null ? "–" : s.rvol.toFixed(2) + "x") },
  { key: "value", label: "GTGD", render: (s) => money(s.value) },
  { key: "foreign_net_val", label: "NN ròng", render: (s) => money(s.foreign_net_val), cls: (s) => toneClass[tone(s.foreign_net_val)] },
  { key: "market_cap", label: "Vốn hoá", render: (s) => money(s.market_cap) },
  { key: "pe", label: "P/E", render: (s) => x1(s.pe) },
  { key: "pb", label: "P/B", render: (s) => x1(s.pb) },
  { key: "roe", label: "ROE", render: (s) => (s.roe == null ? "–" : (s.roe * 100).toFixed(1) + "%") },
  { key: "yoy", label: "LNST YoY", render: (s) => (s.yoy == null ? "–" : (s.yoy > 0 ? "+" : "") + s.yoy.toFixed(1) + "%"), cls: (s) => toneClass[tone(s.yoy)] },
  { key: "rsi14", label: "RSI14", render: (s) => (s.rsi14 == null ? "–" : s.rsi14.toFixed(1)) },
  { key: "fown_pct", label: "NN sở hữu", render: (s) => (s.fown_pct == null ? "–" : (s.fown_pct * 100).toFixed(1) + "%") },
];

export function MarketPage() {
  const ov = useOverview();
  const quotes = useQuotes();
  const [sector, setSector] = useState("all");
  const [q, setQ] = useState("");
  const [maxPe, setMaxPe] = useState("");
  const [minRoe, setMinRoe] = useState("");
  const [sort, setSort] = useState<{ key: Key; dir: 1 | -1 }>({ key: "value", dir: -1 });

  const data = ov.data ? applyQuotes(ov.data, quotes.data) : undefined;
  // One request per ticker: each row fills in as its BCTC arrives; the backend serialises the upstream calls.
  const fund = useQueries({ queries: (data?.stocks ?? []).map((s) => fundamentalsQuery(s.symbol)) });
  const fmap = useMemo(() => new Map((data?.stocks ?? []).map((s, i) => [s.symbol, readyOnly(fund[i]?.data)])), [data, fund]);

  const rows = useMemo<Row[]>(() => {
    if (!data) return [];
    const needle = q.trim().toUpperCase();
    const peMax = maxPe ? Number(maxPe) : null;
    const roeMin = minRoe ? Number(minRoe) / 100 : null;
    return data.stocks
      .map((s) => {
        const f = fmap.get(s.symbol);
        return { ...s, pe: f?.ratios.pe ?? null, pb: f?.ratios.pb ?? null, roe: f?.ratios.roe ?? null, yoy: f?.yoy_npat_pct ?? null };
      })
      .filter((s) => (sector === "all" || s.sector === sector) && (!needle || s.symbol.includes(needle)))
      .filter((s) => (peMax == null || (s.pe != null && s.pe <= peMax)) && (roeMin == null || (s.roe != null && s.roe >= roeMin)))
      .sort((a, b) => { const x = a[sort.key] ?? -Infinity, y = b[sort.key] ?? -Infinity; return (x < y ? -1 : x > y ? 1 : 0) * sort.dir; });
  }, [data, fmap, sector, q, maxPe, minRoe, sort]);

  const th = (key: Key, label: string) => (
    <th key={key} className="cursor-pointer select-none px-2 py-2 text-right font-medium hover:text-foreground" onClick={() => setSort((s) => ({ key, dir: s.key === key ? (s.dir === 1 ? -1 : 1) : -1 }))} aria-sort={sort.key === key ? (sort.dir === 1 ? "ascending" : "descending") : "none"}>
      {label}{sort.key === key ? (sort.dir === 1 ? " ▲" : " ▼") : ""}
    </th>
  );

  return (
    <div className="space-y-4 p-4 md:p-6">
      <PageHeader eyebrow="Thị trường" title="48 mã nghiên cứu" description={data ? `Phiên ${data.as_of} · bấm một mã để xem chi tiết` : undefined} />
      {data ? (
        <>
          <div className="flex flex-wrap items-center gap-3">
            <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Tìm mã…" aria-label="Tìm mã" className="w-40" />
            <Input value={maxPe} onChange={(e) => setMaxPe(e.target.value)} placeholder="P/E ≤" aria-label="P/E tối đa" inputMode="decimal" className="w-24" />
            <Input value={minRoe} onChange={(e) => setMinRoe(e.target.value)} placeholder="ROE ≥ %" aria-label="ROE tối thiểu" inputMode="decimal" className="w-28" />
            <FilterChips label="Ngành" value={sector} onChange={setSector} options={[{ value: "all", label: "Tất cả", count: data.stocks.length }, ...Object.entries(data.sectors).map(([value, label]) => ({ value, label, count: data.stocks.filter((s) => s.sector === value).length }))]} />
          </div>
          <ForeignDailyCard />
          <div className="surface overflow-x-auto p-2">
            <table className="w-full text-sm">
              <thead className="text-xs text-muted-foreground">
                <tr>{th("symbol", "Mã")}<th className="px-2 py-2 text-left font-medium">Ngành</th><th className="px-2 py-2 font-medium">30 phiên</th>{COLS.map((c) => th(c.key, c.label))}</tr>
              </thead>
              <tbody>
                {rows.map((s) => (
                  <tr key={s.symbol} className="border-t border-foreground/5 hover:bg-foreground/5">
                    <td className="px-2 py-1.5 text-right"><Link to={`/app/market/${s.symbol}`} className="font-semibold hover:underline">{s.symbol}</Link></td>
                    <td className="truncate px-2 py-1.5 text-xs text-muted-foreground">{data.sectors[s.sector]}</td>
                    <td className="px-2 py-1.5"><Sparkline values={s.spark} tone={tone(s.pct)} className="h-6 w-24" /></td>
                    {COLS.map((c) => <td key={c.key} className={`px-2 py-1.5 text-right font-mono text-xs ${c.cls?.(s) ?? ""}`}>{c.render(s)}</td>)}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      ) : (
        <p className="text-sm text-muted-foreground">{ov.isError ? "Không tải được dữ liệu." : "Đang tải…"}</p>
      )}
    </div>
  );
}
