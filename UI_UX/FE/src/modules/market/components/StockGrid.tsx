import { Star } from "lucide-react";
import { Link } from "react-router-dom";

import type { StockRow } from "@/modules/market/api";
import { Sparkline } from "@/modules/market/components/Sparkline";
import { money, pct, price, tone, toneClass } from "@/modules/market/format";

/** The 48 mini cards (flat fill, no backdrop blur). Star toggles the watchlist, the card opens the detail page. */
export function StockGrid({ stocks, sectors, watchlist, onToggle }: { stocks: StockRow[]; sectors: Record<string, string>; watchlist: string[]; onToggle: (s: string) => void }) {
  return (
    <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-6">
      {stocks.map((s) => {
        const watched = watchlist.includes(s.symbol);
        return (
          <div key={s.symbol} className="relative rounded-xl border border-foreground/10 bg-foreground/[0.04] p-3 transition-colors hover:bg-foreground/[0.08]">
            <Link to={`/app/market/${s.symbol}`} className="block">
              <div className="flex items-baseline justify-between"><span className="font-semibold">{s.symbol}</span><span className={`font-mono text-xs ${toneClass[tone(s.pct)]}`}>{pct(s.pct)}</span></div>
              <div className="truncate text-[11px] text-muted-foreground">{sectors[s.sector] ?? s.sector}</div>
              <Sparkline values={s.spark} tone={tone(s.pct)} className="my-1 h-8 w-full" />
              <div className="flex items-baseline justify-between font-mono text-xs"><span>{price(s.close)}</span><span className="text-muted-foreground">{money(s.value)}</span></div>
            </Link>
            <button onClick={() => onToggle(s.symbol)} aria-pressed={watched} aria-label={`${watched ? "Bỏ theo dõi" : "Theo dõi"} ${s.symbol}`} className="absolute right-1.5 top-1.5 rounded-md p-1 text-muted-foreground hover:bg-foreground/10">
              <Star className={`size-3.5 ${watched ? "fill-flat text-flat" : ""}`} />
            </button>
          </div>
        );
      })}
    </div>
  );
}
