import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";

import { usePreferences } from "@/app/providers/PreferencesProvider";
import type { StockRow } from "@/modules/market/api";
import { heat, money, pct } from "@/modules/market/format";
import { squarify } from "@/modules/market/squarify";

const SECTOR_COLORS = ["#4f8cff", "#8b6cff", "#2bb5a0", "#f0a04b", "#e4567a", "#38bdf8", "#a3e635", "#f59e0b", "#c084fc", "#94a3b8"];

/** Sector → stock treemap: size = market cap, colour = % change. Plain divs, no blur. */
export function Treemap({ stocks, sectors, height = 300 }: { stocks: StockRow[]; sectors: Record<string, string>; height?: number }) {
  const box = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(0);
  const { prefs } = usePreferences();
  const dark = prefs.theme !== "light";

  useEffect(() => {
    if (!box.current) return;
    const ro = new ResizeObserver(([e]) => setWidth(e.contentRect.width));
    ro.observe(box.current);
    return () => ro.disconnect();
  }, []);

  const keys = Object.keys(sectors);
  const groups = keys
    .map((key, i) => ({ key, color: SECTOR_COLORS[i % SECTOR_COLORS.length], items: stocks.filter((s) => s.sector === key && s.market_cap > 0), value: 0 }))
    .map((g) => ({ ...g, value: g.items.reduce((a, s) => a + s.market_cap, 0) }))
    .filter((g) => g.value > 0)
    .sort((a, b) => b.value - a.value);
  const cells = width
    ? squarify(groups, 0, 0, width, height).flatMap((g) =>
        squarify(g.items.map((s) => ({ ...s, value: s.market_cap })).sort((a, b) => b.value - a.value), g.x + 1, g.y + 1, Math.max(g.w - 2, 1), Math.max(g.h - 2, 1)).map((c) => ({ ...c, color: g.color })),
      )
    : [];

  return (
    <div>
      <div ref={box} className="relative w-full overflow-hidden rounded-xl" style={{ height }}>
        {cells.map((c) => (
          <Link
            key={c.symbol}
            to={`/app/market/${c.symbol}`}
            title={`${c.symbol} ${pct(c.pct)} · ${money(c.market_cap)}`}
            className="absolute flex flex-col items-center justify-center overflow-hidden text-white outline outline-1 outline-background/60 transition-[filter] hover:brightness-110"
            style={{ left: c.x, top: c.y, width: c.w, height: c.h, background: heat(c.pct, dark), boxShadow: `inset 0 0 0 2px ${c.color}55` }}
          >
            {c.w > 46 && c.h > 30 ? (
              <>
                <b className="text-xs font-semibold">{c.symbol}</b>
                <small className="font-mono text-[10px] opacity-90">{pct(c.pct)}</small>
              </>
            ) : null}
          </Link>
        ))}
      </div>
      <div className="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-[11px] text-muted-foreground">
        {groups.map((g) => (
          <span key={g.key} className="inline-flex items-center gap-1"><i className="inline-block size-2 rounded-sm" style={{ background: g.color }} />{sectors[g.key]}</span>
        ))}
      </div>
    </div>
  );
}
