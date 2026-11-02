import { Link } from "react-router-dom";

import type { StockRow } from "@/modules/market/api";
import { money, pct } from "@/modules/market/format";

function Column({ title, rows, render, cls }: { title: string; rows: StockRow[]; render: (s: StockRow) => string; cls: string }) {
  return (
    <div>
      <h3 className="mb-1 text-[11px] uppercase tracking-wider text-muted-foreground">{title}</h3>
      {rows.map((s) => (
        <Link key={s.symbol} to={`/app/market/${s.symbol}`} className="flex justify-between rounded px-1 py-0.5 text-sm hover:bg-foreground/10"><b>{s.symbol}</b><span className={`font-mono ${cls}`}>{render(s)}</span></Link>
      ))}
    </div>
  );
}

export function Movers({ stocks }: { stocks: StockRow[] }) {
  const sorted = [...stocks].filter((s) => s.pct != null).sort((a, b) => b.pct! - a.pct!);
  const fBuy = stocks.filter((s) => s.foreign_net_val > 0).sort((a, b) => b.foreign_net_val - a.foreign_net_val).slice(0, 4);
  const fSell = stocks.filter((s) => s.foreign_net_val < 0).sort((a, b) => a.foreign_net_val - b.foreign_net_val).slice(0, 4);
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <Column title="Tăng mạnh" rows={sorted.slice(0, 5)} render={(s) => pct(s.pct)} cls="text-up" />
        <Column title="Giảm mạnh" rows={sorted.slice(-5).reverse()} render={(s) => pct(s.pct)} cls="text-down" />
      </div>
      <h2 className="text-sm font-semibold">Khối ngoại</h2>
      <div className="grid grid-cols-2 gap-4">
        <Column title="Mua ròng" rows={fBuy} render={(s) => money(s.foreign_net_val)} cls="text-up" />
        <Column title="Bán ròng" rows={fSell} render={(s) => money(-s.foreign_net_val)} cls="text-down" />
      </div>
    </div>
  );
}
