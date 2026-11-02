import { motion } from "framer-motion";
import { X } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";

import { itemVariants } from "@/design/motion";
import { type Interval, type StockRow, useOhlcv } from "@/modules/market/api";
import { CandleChart } from "@/modules/market/components/CandleChart";
import { arrow, money, pct, price, tone, toneClass } from "@/modules/market/format";

export const INTERVALS: Interval[] = ["1m", "5m", "15m", "1D", "1W"];

export function IntervalTabs({ value, onChange }: { value: Interval; onChange: (i: Interval) => void }) {
  return (
    <div className="inline-flex rounded-lg border border-foreground/10 p-0.5 text-xs" role="tablist" aria-label="Khung thời gian">
      {INTERVALS.map((i) => (
        <button key={i} role="tab" aria-selected={value === i} onClick={() => onChange(i)} className={`rounded-md px-2 py-1 font-mono ${value === i ? "bg-foreground/15 font-semibold" : "text-muted-foreground hover:bg-foreground/10"}`}>{i}</button>
      ))}
    </div>
  );
}

/** One watched ticker: price strip + candle chart with an interval switch. */
export function WatchCard({ stock, sectorName, onRemove }: { stock: StockRow; sectorName: string; onRemove?: () => void }) {
  const [interval, setInterval] = useState<Interval>("1D");
  const q = useOhlcv(stock.symbol, interval);
  const t = tone(stock.pct);
  return (
    <motion.article variants={itemVariants} className="surface flex flex-col gap-3 p-4" data-testid={`watch-${stock.symbol}`}>
      <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
        <Link to={`/app/market/${stock.symbol}`} className="text-lg font-bold tracking-tight hover:underline">{stock.symbol}</Link>
        <span className={`font-mono text-xl font-semibold ${toneClass[t]}`}>{price(stock.close)}</span>
        <span className={`rounded-full px-2 py-0.5 font-mono text-xs ${toneClass[t]} bg-${t}/15`}>{arrow(stock.pct)} {pct(stock.pct)}</span>
        <span className="ml-auto flex gap-3 font-mono text-[11px] text-muted-foreground">
          <span>Trần {price(stock.ceiling)}</span><span>TC {price(stock.ref)}</span><span>Sàn {price(stock.floor)}</span><span>KL {money(stock.volume)}</span>
        </span>
        {onRemove ? <button onClick={onRemove} aria-label={`Bỏ theo dõi ${stock.symbol}`} className="rounded-md p-1 text-muted-foreground hover:bg-foreground/10"><X className="size-4" /></button> : null}
      </div>
      <div className="flex items-center justify-between gap-2">
        <IntervalTabs value={interval} onChange={setInterval} />
        <span className="truncate text-xs text-muted-foreground">{sectorName} · vốn hoá {money(stock.market_cap)}</span>
      </div>
      <div className="h-56">
        {q.data?.bars.length ? (
          <CandleChart bars={q.data.bars} interval={interval} refPrice={q.data.ref} ceiling={q.data.ceiling} floor={q.data.floor} className="h-full" />
        ) : (
          <div className="grid h-full place-items-center text-sm text-muted-foreground">{q.isLoading ? "Đang tải…" : "Chưa có dữ liệu khung này"}</div>
        )}
      </div>
    </motion.article>
  );
}
