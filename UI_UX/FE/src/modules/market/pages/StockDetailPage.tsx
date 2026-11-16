import { Star } from "lucide-react";
import { useState } from "react";
import { Link, useParams } from "react-router-dom";

import { useCanSeeInternal } from "@/app/providers/internal";
import { usePreferences } from "@/app/providers/PreferencesProvider";
import { ForecastCard } from "@/modules/benchmark/components/ForecastCard";
import { fetchSimilar, type Interval, type SimilarNews, useOhlcv, useOverview, useQuotes, useStock } from "@/modules/market/api";
import { CandleChart } from "@/modules/market/components/CandleChart";
import { NewsList } from "@/modules/market/components/NewsList";
import { FundamentalsPanel } from "@/modules/market/components/FundamentalsPanel";
import { TechPanels } from "@/modules/market/components/TechPanels";
import { IntervalTabs } from "@/modules/market/components/WatchCard";
import { applyQuotes, arrow, money, pct, price, tone, toneClass } from "@/modules/market/format";

const TABS = ["Tổng quan", "Kỹ thuật", "Tài chính", "Tin tức", "ESG"] as const;

function Archive({ items }: { items: { id: number; title: string; time: string | null; url: string | null }[] }) {
  const [open, setOpen] = useState<number | null>(null);
  const [sim, setSim] = useState<SimilarNews[]>([]);
  const find = async (id: number) => { setOpen(id); setSim(await fetchSimilar(id)); };
  if (!items.length) return null;
  return (
    <div className="mt-4 border-t border-foreground/10 pt-3">
      <h3 className="mb-1 text-sm font-semibold">Kho tin lịch sử</h3>
      {items.map((n) => (
        <div key={n.id} className="py-1 text-sm">
          <div className="flex gap-2"><span className="min-w-0 flex-1 truncate"><span className="font-mono text-[11px] text-muted-foreground">{(n.time ?? "").slice(0, 10)}</span> {n.title}</span><button onClick={() => find(n.id)} className="shrink-0 text-xs underline">Tương tự</button></div>
          {open === n.id ? <ul className="ml-4 mt-1 space-y-0.5 text-xs text-muted-foreground">{sim.map((s) => <li key={s.id}><span className="font-mono">{Math.round(s.similarity * 100)}%</span> {s.ticker} · {s.title}</li>)}</ul> : null}
        </div>
      ))}
    </div>
  );
}
type Row = Record<string, number | string | null>;

const DAILY: [string, string, (v: number) => string][] = [
  ["open", "Mở cửa", price], ["high", "Cao nhất", price], ["low", "Thấp nhất", price], ["avg_price", "Giá TB", price],
  ["volume", "Khối lượng", money], ["matched_value", "GTGD", money], ["deal_value", "Thoả thuận", money], ["adv20", "KLTB 20 phiên", money],
  ["foreign_buy_val", "NN mua", money], ["foreign_sell_val", "NN bán", money], ["foreign_owned_pct", "NN sở hữu", (v) => (v * 100).toFixed(2) + "%"], ["foreign_current_room", "Room còn", money],
  ["buy_order_vol", "KL đặt mua", money], ["sell_order_vol", "KL đặt bán", money], ["shares_outstanding", "CP lưu hành", money], ["market_cap", "Vốn hoá", money],
];
const FEATS: [string, string, string][] = [
  ["rsi14", "RSI 14", "RSI 14 phiên"],
  ["macd_h", "MACD hist", "Biểu đồ cột MACD"],
  ["pctb", "%B Bollinger", "%B dải Bollinger"],
  ["ma50gap", "Gap MA50", "Độ lệch MA50"],
  ["obv20", "OBV 20", "Khối lượng cân bằng (OBV) 20 phiên"],
  ["fnet20", "NN ròng 20", "Khối ngoại mua ròng 20 phiên"],
  ["rng20", "Biên độ 20", "Biên độ giá 20 phiên"],
  ["downvol20", "Down-vol 20", "Biến động chiều giảm 20 phiên"],
  ["ret1", "Lợi suất 1", "Lợi suất 1 phiên"],
  ["ret20", "Lợi suất 20", "Lợi suất 20 phiên"],
  ["ret60", "Lợi suất 60", "Lợi suất 60 phiên"],
  ["obc5", "OBC 5", "Chỉ báo OBC 5 phiên"],
];
const ANNUAL: [string, string, (v: number) => string][] = [["annual_return", "Lợi suất năm", (v) => (v * 100).toFixed(1) + "%"], ["volatility_ann", "Biến động", (v) => (v * 100).toFixed(1) + "%"], ["max_drawdown", "Max drawdown", (v) => (v * 100).toFixed(1) + "%"], ["avg_matched_value", "GTGD TB", money], ["fown_change", "Δ NN sở hữu", (v) => (v * 100).toFixed(2) + "%"], ["n_traded", "Phiên GD", String]];

function Grid({ row, fields }: { row: Row; fields: [string, string, (((v: number) => string) | undefined)?, string?][] }) {
  return (
    <dl className="grid grid-cols-2 gap-x-4 gap-y-2 text-sm sm:grid-cols-4">
      {fields.map(([k, label, f, tip]) => (
        <div key={k}><dt className="text-[11px] text-muted-foreground" title={tip}>{label}</dt><dd className="font-mono">{row[k] == null ? "–" : typeof row[k] === "number" ? (f ?? ((v: number) => v.toFixed(3)))(row[k] as number) : String(row[k])}</dd></div>
      ))}
    </dl>
  );
}

export function StockDetailPage() {
  const symbol = (useParams().symbol ?? "").toUpperCase();
  const canSeeInternal = useCanSeeInternal();
  const [interval, setInterval] = useState<Interval>("1D");
  const [tab, setTab] = useState<(typeof TABS)[number]>("Tổng quan");
  const detail = useStock(symbol);
  const ohlcv = useOhlcv(symbol, interval);
  const ov = useOverview();
  const quotes = useQuotes();
  const { prefs, update } = usePreferences();

  if (detail.isError) return <div className="p-8 text-sm text-destructive">{(detail.error as Error).message} <Link to="/app/market" className="underline">← Thị trường</Link></div>;
  if (!detail.data) return <div className="p-8 text-sm text-muted-foreground">Đang tải {symbol}…</div>;
  const d = detail.data;
  const row = ov.data ? applyQuotes(ov.data, quotes.data).stocks.find((s) => s.symbol === symbol) : undefined;
  const closeV = row?.close ?? (d.daily?.close as number | null);
  const pctV = row?.pct ?? null;
  const watched = prefs.watchlist.includes(symbol);
  const esg = d.esg ? Object.entries(d.esg).filter(([k, v]) => (k.startsWith("norm_") || k.startsWith("state_") || k.startsWith("log_")) && v != null) : [];
  const feats: [string, string, (((v: number) => string) | undefined)?, string?][] = FEATS.map(([k, short, vi]) => [
    k,
    canSeeInternal ? short : vi,
    undefined,
    short,
  ]);

  return (
    <div className="space-y-4 p-4 md:p-6">
      <header className="flex flex-wrap items-end gap-x-4 gap-y-2">
        <div>
          <p className="text-xs uppercase tracking-wider text-muted-foreground"><Link to="/app/market" className="hover:underline">Thị trường</Link> · {d.sector_name}</p>
          <h1 className="text-3xl font-bold tracking-tight">{symbol}</h1>
        </div>
        <span className={`font-mono text-3xl font-semibold ${toneClass[tone(pctV)]}`}>{price(closeV)}</span>
        <span className={`rounded-full px-2 py-0.5 font-mono text-sm ${toneClass[tone(pctV)]}`}>{arrow(pctV)} {pct(pctV)}</span>
        <span className="font-mono text-xs text-muted-foreground">Trần {price(row?.ceiling)} · TC {price(row?.ref)} · Sàn {price(row?.floor)} · phiên {row?.last_date ?? d.daily?.date}</span>
        {row && ov.data?.as_of && row.last_date < ov.data.as_of && (
          <span className="rounded-full bg-foreground/10 px-2 py-0.5 text-xs text-muted-foreground">Đã đóng cửa — giá là phiên cuối cùng có giao dịch ({row.last_date.split("-").reverse().join("/")})</span>
        )}
        <button onClick={() => update({ watchlist: watched ? prefs.watchlist.filter((s) => s !== symbol) : [...prefs.watchlist, symbol].slice(0, 8) })} aria-pressed={watched} className="ml-auto inline-flex items-center gap-1 rounded-md border border-foreground/15 px-3 py-1.5 text-sm hover:bg-foreground/10">
          <Star className={`size-4 ${watched ? "fill-flat text-flat" : ""}`} /> {watched ? "Đang theo dõi" : "Theo dõi"}
        </button>
      </header>

      <section className="surface p-4">
        <div className="mb-2 flex items-center justify-between"><IntervalTabs value={interval} onChange={setInterval} /><span className="text-xs text-muted-foreground">MA20 · MA50 · khối lượng · trần/TC/sàn</span></div>
        <div className="h-[420px]">
          {ohlcv.data?.bars.length ? <CandleChart bars={ohlcv.data.bars} interval={interval} refPrice={ohlcv.data.ref} ceiling={ohlcv.data.ceiling} floor={ohlcv.data.floor} visible={interval === "1W" ? 80 : 120} className="h-full" /> : <div className="grid h-full place-items-center text-sm text-muted-foreground">{ohlcv.isLoading ? "Đang tải…" : "Chưa có dữ liệu khung này"}</div>}
        </div>
      </section>

      <ForecastCard symbol={symbol} />

      {interval === "1D" && ohlcv.data?.bars.length ? (
        <section className="surface p-4"><TechPanels bars={ohlcv.data.bars} index={ohlcv.data.index} /></section>
      ) : null}

      <div className="flex flex-wrap gap-2" role="tablist">
        {TABS.map((t) => <button key={t} role="tab" aria-selected={tab === t} onClick={() => setTab(t)} className={`rounded-full border px-4 py-1.5 text-sm ${tab === t ? "border-foreground/40 bg-foreground/15" : "border-foreground/15 hover:bg-foreground/10"}`}>{t}</button>)}
      </div>

      <section className="surface p-4">
        {tab === "Tổng quan" && (d.daily ? <Grid row={d.daily} fields={DAILY} /> : <p className="text-sm text-muted-foreground">Không có dữ liệu ngày.</p>)}
        {tab === "Kỹ thuật" && (d.features ? <><p className="mb-2 text-xs text-muted-foreground">{String(d.features.date)}</p><Grid row={d.features} fields={feats} /></> : <p className="text-sm text-muted-foreground">Chưa có đặc trưng kỹ thuật.</p>)}
        {tab === "Tài chính" && <div className="mb-6"><FundamentalsPanel symbol={symbol} /></div>}
        {tab === "Tài chính" && (d.annual.length ? (
          <table className="w-full text-sm"><thead className="text-xs text-muted-foreground"><tr><th className="px-2 py-1 text-left">Năm</th>{ANNUAL.map(([k, l]) => <th key={k} className="px-2 py-1 text-right font-medium">{l}</th>)}</tr></thead>
            <tbody>{d.annual.map((r) => <tr key={String(r.year)} className="border-t border-foreground/5"><td className="px-2 py-1 font-semibold">{String(r.year)}{r.is_partial_year ? "*" : ""}</td>{ANNUAL.map(([k, , f]) => <td key={k} className="px-2 py-1 text-right font-mono text-xs">{r[k] == null ? "–" : f(r[k] as number)}</td>)}</tr>)}</tbody></table>
        ) : <p className="text-sm text-muted-foreground">Chưa có tổng kết năm.</p>)}
        {tab === "Tin tức" && (<><NewsList items={d.news.map((n) => ({ ...n, ticker: symbol }))} showTicker={false} /><Archive items={d.archive.map((n) => ({ id: n.id, title: n.title, time: n.time, url: n.url }))} /></>)}
        {tab === "ESG" && (canSeeInternal && esg.length ? <><p className="mb-2 text-xs text-muted-foreground">Báo cáo năm {String(d.esg!.fiscal_year)}</p><dl className="grid grid-cols-2 gap-x-4 gap-y-2 text-sm sm:grid-cols-4">{esg.map(([k, v]) => <div key={k}><dt className="truncate text-[11px] text-muted-foreground">{k.replace(/^(norm|state|log)_/, "")}</dt><dd className="font-mono">{typeof v === "number" ? v.toFixed(3) : String(v)}</dd></div>)}</dl></> : <p className="text-sm text-muted-foreground">{esg.length ? "Chi tiết điểm ESG chỉ hiển thị cho thành viên nhóm." : "Chưa có dữ liệu ESG."}</p>)}
      </section>
    </div>
  );
}
