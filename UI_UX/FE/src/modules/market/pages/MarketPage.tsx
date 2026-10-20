import { useMemo, useState } from "react";
import { Link } from "react-router-dom";

import { PageHeader } from "@/components/PageHeader";
import { FilterChips } from "@/components/ui/filter-chips";
import { Input } from "@/components/ui/input";
import { type StockRow, useOverview, useQuotes } from "@/modules/market/api";
import { Sparkline } from "@/modules/market/components/Sparkline";
import { applyQuotes, money, pct, price, tone, toneClass } from "@/modules/market/format";

type Key = "symbol" | "close" | "pct" | "volume" | "value" | "foreign_net_val" | "market_cap" | "rsi14" | "fown_pct";
const COLS: { key: Key; label: string; render: (s: StockRow) => string; cls?: (s: StockRow) => string }[] = [
  { key: "close", label: "Giá", render: (s) => price(s.close) },
  { key: "pct", label: "%", render: (s) => pct(s.pct), cls: (s) => toneClass[tone(s.pct)] },
  { key: "volume", label: "KL", render: (s) => money(s.volume) },
  { key: "value", label: "GTGD", render: (s) => money(s.value) },
  { key: "foreign_net_val", label: "NN ròng", render: (s) => money(s.foreign_net_val), cls: (s) => toneClass[tone(s.foreign_net_val)] },
  { key: "market_cap", label: "Vốn hoá", render: (s) => money(s.market_cap) },
  { key: "rsi14", label: "RSI14", render: (s) => (s.rsi14 == null ? "–" : s.rsi14.toFixed(1)) },
  { key: "fown_pct", label: "NN sở hữu", render: (s) => (s.fown_pct == null ? "–" : (s.fown_pct * 100).toFixed(1) + "%") },
];

export function MarketPage() {
  const ov = useOverview();
  const quotes = useQuotes();
  const [sector, setSector] = useState("all");
  const [q, setQ] = useState("");
  const [sort, setSort] = useState<{ key: Key; dir: 1 | -1 }>({ key: "value", dir: -1 });

  const data = ov.data ? applyQuotes(ov.data, quotes.data) : undefined;
  const rows = useMemo(() => {
    if (!data) return [];
    const needle = q.trim().toUpperCase();
    return data.stocks
      .filter((s) => (sector === "all" || s.sector === sector) && (!needle || s.symbol.includes(needle)))
      .sort((a, b) => { const x = a[sort.key] ?? -Infinity, y = b[sort.key] ?? -Infinity; return (x < y ? -1 : x > y ? 1 : 0) * sort.dir; });
  }, [data, sector, q, sort]);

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
            <FilterChips label="Ngành" value={sector} onChange={setSector} options={[{ value: "all", label: "Tất cả", count: data.stocks.length }, ...Object.entries(data.sectors).map(([value, label]) => ({ value, label, count: data.stocks.filter((s) => s.sector === value).length }))]} />
          </div>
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
