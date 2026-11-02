import type { Overview } from "@/modules/market/api";
import { arrow, pct, price, tone, toneClass } from "@/modules/market/format";

/** Scrolling strip: index, breadth, macro, then the 48 tickers. CSS marquee; reduce-motion stops it. */
export function TickerTape({ data }: { data: Overview }) {
  const vni = data.vnindex;
  const vLast = vni.at(-1)?.v, vPrev = vni.at(-2)?.v;
  const vPct = vLast && vPrev ? (vLast / vPrev - 1) * 100 : null;
  const items: { b: string; v: string; p: number | null }[] = [
    { b: "VN-Index", v: vLast?.toFixed(2) ?? "–", p: vPct },
    { b: "Độ rộng", v: `${data.breadth.up}▲ ${data.breadth.down}▼ ${data.breadth.flat}■`, p: null },
    { b: "USD/VND", v: price(data.macro.usdvnd_vcb_sell), p: null },
    { b: "Brent", v: data.macro.brent?.toFixed(1) ?? "–", p: null },
    { b: "DXY", v: data.macro.dxy?.toFixed(2) ?? "–", p: null },
    ...data.stocks.map((s) => ({ b: s.symbol, v: price(s.close), p: s.pct })),
  ];
  const track = items.map((t, i) => (
    <span key={i} className="inline-flex items-center gap-2 px-4 text-xs">
      <b className="font-semibold">{t.b}</b>
      <span className="font-mono">{t.v}</span>
      {t.p != null && t.p !== 0 ? <span className={`font-mono ${toneClass[tone(t.p)]}`}>{arrow(t.p)} {pct(t.p)}</span> : null}
    </span>
  ));
  return (
    <div className="glass-chrome overflow-hidden whitespace-nowrap rounded-2xl py-2" aria-label="Bảng giá chạy">
      <div className="tape-track inline-block">{track}{track}</div>
    </div>
  );
}
