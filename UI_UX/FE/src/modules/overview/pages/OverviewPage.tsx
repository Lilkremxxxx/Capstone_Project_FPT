import { motion } from "framer-motion";
import { Plus } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";

import { usePreferences } from "@/app/providers/PreferencesProvider";
import { useCanSeeInternal } from "@/app/providers/internal";
import { Button } from "@/components/ui/button";
import { SimpleSelect } from "@/components/ui/select";
import { itemVariants, listVariants } from "@/design/motion";
import { relativeTime } from "@/lib/utils";
import { useOverview, useQuotes } from "@/modules/market/api";
import { FlowAndEventsCards } from "@/modules/market/components/FlowAndEvents";
import { Kpi } from "@/modules/market/components/Kpi";
import { Movers } from "@/modules/market/components/Movers";
import { NewsList } from "@/modules/market/components/NewsList";
import { StockGrid } from "@/modules/market/components/StockGrid";
import { TickerTape } from "@/modules/market/components/TickerTape";
import { Treemap } from "@/modules/market/components/Treemap";
import { WatchCard } from "@/modules/market/components/WatchCard";
import { applyQuotes, arrow, money, pct, tone, toneClass } from "@/modules/market/format";
import { useLeaderboard, useStats } from "@/modules/mlops/api";

const dateVi = (iso: string | null) => (iso ? new Date(iso + "T00:00:00").toLocaleDateString("vi-VN", { weekday: "long", day: "2-digit", month: "2-digit", year: "numeric" }) : "–");

export function TransformerOpsBlock({ asOf }: { asOf: string | null }) {
  const lb = useLeaderboard(false);
  const mlStats = useStats();

  return (
    <motion.article variants={itemVariants} className="surface p-4">
      <h2 className="text-sm font-semibold">Transformer Ops</h2>
      {lb.data?.length ? (
        <ul className="mt-1 space-y-1 text-sm">
          {lb.data.slice(0, 4).map((r) => (
            <li key={r.id} className="flex justify-between gap-2">
              <Link to={`/app/mlops?run=${r.id}`} className="truncate hover:underline">
                {r.name} <span className="text-muted-foreground">· {r.experiment?.name}</span>
              </Link>
              <span className="font-mono text-xs">{r.val?.mcc != null ? `MCC ${r.val.mcc.toFixed(3)}` : r.status}</span>
            </li>
          ))}
          <li className="text-xs text-muted-foreground">{mlStats.data?.runs_running ?? 0} đang chạy · {mlStats.data?.runs_total ?? 0} run</li>
        </ul>
      ) : (
        <p className="mt-1 text-sm text-muted-foreground">Chưa có run nào.</p>
      )}
      <h2 className="mt-4 text-sm font-semibold">Pipeline dữ liệu</h2>
      <p className="mt-1 text-sm text-muted-foreground">Dữ liệu tới ngày {asOf ?? "–"}.</p>
    </motion.article>
  );
}

export function OverviewPage() {
  const canSeeInternal = useCanSeeInternal();
  const ov = useOverview();
  const quotes = useQuotes();
  const { prefs, update } = usePreferences();
  const [showAll, setShowAll] = useState(false);
  const [adding, setAdding] = useState(false);

  if (ov.isError) return <div className="p-8 text-sm text-destructive">Không tải được dữ liệu thị trường: {(ov.error as Error).message}</div>;
  if (!ov.data) return <div className="p-8 text-sm text-muted-foreground">Đang tải thị trường…</div>;

  const data = applyQuotes(ov.data, quotes.data);
  const bySym = Object.fromEntries(data.stocks.map((s) => [s.symbol, s]));
  const vni = data.vnindex, vLast = vni.at(-1)?.v, vPrev = vni.at(-2)?.v;
  const vPct = vLast && vPrev ? (vLast / vPrev - 1) * 100 : null;
  const live = Boolean(quotes.data?.day && ov.data.as_of && quotes.data.day > ov.data.as_of); // worker is ahead of the daily table
  const toggle = (sym: string) => update({ watchlist: prefs.watchlist.includes(sym) ? prefs.watchlist.filter((s) => s !== sym) : [...prefs.watchlist, sym].slice(0, 8) });

  return (
    <motion.div variants={listVariants} initial="initial" animate="animate" className="space-y-4 p-4 md:p-6">
      <motion.div variants={itemVariants}><TickerTape data={data} /></motion.div>

      <motion.header variants={itemVariants} className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight md:text-3xl">Tổng quan</h1>
          <p className="text-sm text-muted-foreground">
            Phiên {dateVi(data.as_of)} · 48 mã HOSE ·{" "}
            {live ? <span className="text-up">● Intraday 1m, cập nhật {relativeTime(quotes.data!.updated_at)}</span> : <span>dữ liệu cuối ngày{canSeeInternal && quotes.data?.last_error ? " · worker lỗi" : ""}</span>}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button size="sm" variant="outline" className="print:hidden" onClick={() => window.print()}>Xuất PDF</Button>
          {adding ? (
            <SimpleSelect aria-label="Chọn mã theo dõi" value="" placeholder="Chọn mã…" options={data.stocks.filter((s) => !prefs.watchlist.includes(s.symbol)).map((s) => ({ value: s.symbol, label: `${s.symbol} · ${data.sectors[s.sector]}` }))} onChange={(v) => { toggle(v); setAdding(false); }} className="w-56" />
          ) : (
            <Button size="sm" onClick={() => setAdding(true)} disabled={prefs.watchlist.length >= 8}><Plus /> Theo dõi</Button>
          )}
        </div>
      </motion.header>

      <section className="grid grid-cols-2 gap-3 lg:grid-cols-4" aria-label="Chỉ số chính">
        <Kpi label="VN-Index" value={vLast?.toFixed(2) ?? "–"} delta={`${arrow(vPct)} ${pct(vPct)}`} deltaClass={toneClass[tone(vPct)]} spark={vni.slice(-30).map((v) => v.v)} tone={tone(vPct)} />
        <Kpi label="Độ rộng 48 mã" value={<><span className="text-up">{data.breadth.up}</span> / <span className="text-down">{data.breadth.down}</span> / <span className="text-flat">{data.breadth.flat}</span></>} delta="tăng / giảm / đứng" />
        <Kpi label="GTGD 48 mã" value={money(data.breadth.total_value)} delta="VND, khớp lệnh" />
        <Kpi label="Khối ngoại ròng" value={money(Math.abs(data.breadth.foreign_net))} delta={data.breadth.foreign_net >= 0 ? "▲ mua ròng" : "▼ bán ròng"} deltaClass={toneClass[tone(data.breadth.foreign_net)]} />
      </section>

      <section className="grid gap-3 xl:grid-cols-2" aria-label="Danh sách theo dõi">
        {prefs.watchlist.filter((s) => bySym[s]).map((s) => (
          <WatchCard key={s} stock={bySym[s]} sectorName={data.sectors[bySym[s].sector] ?? ""} onRemove={() => toggle(s)} />
        ))}
        {!prefs.watchlist.length ? <p className="surface p-5 text-sm text-muted-foreground">Chưa theo dõi mã nào. Bấm ★ trên lưới hoặc “Theo dõi”.</p> : null}
      </section>

      <motion.div variants={itemVariants} className="flex justify-center">
        <Button variant="outline" onClick={() => setShowAll((v) => !v)} aria-expanded={showAll}>{showAll ? "Thu gọn" : "Xem thêm 48 mã"} {showAll ? "▴" : "▾"}</Button>
      </motion.div>
      {showAll ? <StockGrid stocks={data.stocks} sectors={data.sectors} watchlist={prefs.watchlist} onToggle={toggle} /> : null}

      <section className="grid gap-3 lg:grid-cols-[3fr_2fr]">
        <motion.article variants={itemVariants} className="surface p-4">
          <div className="mb-2 flex items-baseline justify-between"><h2 className="text-sm font-semibold">Bản đồ nhiệt theo ngành</h2><span className="text-[11px] text-muted-foreground">kích thước = vốn hoá · màu = % thay đổi</span></div>
          <Treemap stocks={data.stocks} sectors={data.sectors} />
        </motion.article>
        <motion.article variants={itemVariants} className="surface p-4">
          <h2 className="mb-2 text-sm font-semibold">Top biến động</h2>
          <Movers stocks={data.stocks} />
        </motion.article>
      </section>

      <FlowAndEventsCards />

      <section className="grid gap-3 lg:grid-cols-3">
        <motion.article variants={itemVariants} className={canSeeInternal ? "surface p-4 lg:col-span-2" : "surface p-4 lg:col-span-3"}>
          <h2 className="mb-1 text-sm font-semibold">Tin mới (48 mã)</h2>
          <NewsList items={data.news} />
        </motion.article>
        {canSeeInternal ? <TransformerOpsBlock asOf={ov.data.as_of} /> : null}
      </section>
    </motion.div>
  );
}
