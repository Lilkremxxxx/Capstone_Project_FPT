import { type FlowWeek, useForeignFlow, useMacroEvents } from "@/modules/market/api";
import { money, pct, tone, toneClass } from "@/modules/market/format";

/** Weekly net foreign value of the 48 tickers: bars up = net buy, down = net sell (plain SVG). */
export function ForeignFlowChart({ data }: { data: FlowWeek[] }) {
  const max = Math.max(...data.map((d) => Math.abs(d.net)), 1);
  const w = 100 / data.length;
  return (
    <svg viewBox="0 0 100 40" preserveAspectRatio="none" className="h-28 w-full" role="img" aria-label="Dòng tiền khối ngoại theo tuần">
      <line x1="0" x2="100" y1="20" y2="20" stroke="currentColor" strokeOpacity="0.2" strokeWidth="0.3" vectorEffect="non-scaling-stroke" />
      {data.map((d, i) => {
        const h = (Math.abs(d.net) / max) * 19;
        return (
          <rect key={d.week} x={i * w + w * 0.15} width={w * 0.7} y={d.net >= 0 ? 20 - h : 20} height={h} fill={`rgb(var(--${d.net >= 0 ? "up" : "down"}))`} opacity="0.85">
            <title>{`Tuần ${d.week}: ${money(d.net)}`}</title>
          </rect>
        );
      })}
    </svg>
  );
}

export function FlowAndEventsCards() {
  const flow = useForeignFlow(16);
  const events = useMacroEvents(8);
  const last = flow.data?.at(-1);
  return (
    <section className="grid gap-3 lg:grid-cols-2">
      <article className="surface p-4">
        <div className="mb-1 flex items-baseline justify-between"><h2 className="text-sm font-semibold">Dòng tiền khối ngoại theo tuần</h2>{last ? <span className={`font-mono text-xs ${toneClass[tone(last.net)]}`}>tuần này {money(last.net)}</span> : null}</div>
        {flow.data ? <ForeignFlowChart data={flow.data} /> : <p className="text-sm text-muted-foreground">Đang tải…</p>}
        <p className="text-[11px] text-muted-foreground">16 tuần gần nhất · mua − bán, tổng 48 mã</p>
      </article>
      <article className="surface p-4">
        <h2 className="mb-1 text-sm font-semibold">Sự kiện vĩ mô gần đây</h2>
        <ul className="divide-y divide-foreground/10 text-sm">
          {(events.data ?? []).map((e, i) => (
            <li key={i} className="flex justify-between gap-2 py-1"><span className="truncate"><span className="font-mono text-[11px] text-muted-foreground">{e.date}</span> {e.name}</span><span className={`font-mono text-xs ${toneClass[tone(e.change_pct)]}`}>{e.value?.toLocaleString("vi-VN")} {e.change_pct != null ? `(${pct(e.change_pct * 100)})` : ""}</span></li>
          ))}
        </ul>
      </article>
    </section>
  );
}
