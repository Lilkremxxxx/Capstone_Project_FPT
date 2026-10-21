import { type FlowDay, type FlowWeek, useForeignFlow, useForeignFlowDaily, useMacroEvents } from "@/modules/market/api";
import { money, pct, tone, toneClass } from "@/modules/market/format";

/** Daily net foreign value (bars) and running total (line on its own scale), 48 tickers. */
export function ForeignDailyChart({ data }: { data: FlowDay[] }) {
  const max = Math.max(...data.map((d) => Math.abs(d.net)), 1);
  const cumMin = Math.min(...data.map((d) => d.cum));
  const span = Math.max(...data.map((d) => d.cum)) - cumMin || 1;
  const w = 100 / data.length;
  const line = data.map((d, i) => `${i * w + w / 2},${2 + (1 - (d.cum - cumMin) / span) * 36}`).join(" ");
  return (
    <svg viewBox="0 0 100 40" preserveAspectRatio="none" className="h-40 w-full" role="img" aria-label="Dòng tiền khối ngoại theo ngày">
      <line x1="0" x2="100" y1="20" y2="20" stroke="currentColor" strokeOpacity="0.2" strokeWidth="0.3" vectorEffect="non-scaling-stroke" />
      {data.map((d, i) => {
        const h = (Math.abs(d.net) / max) * 18;
        return (
          <rect key={d.date} x={i * w + w * 0.15} width={w * 0.7} y={d.net >= 0 ? 20 - h : 20} height={h} fill={`rgb(var(--${d.net >= 0 ? "up" : "down"}))`} opacity="0.7">
            <title>{`${d.date}: ${money(d.net)}`}</title>
          </rect>
        );
      })}
      <polyline points={line} fill="none" stroke="currentColor" strokeWidth="0.6" vectorEffect="non-scaling-stroke" opacity="0.8" />
    </svg>
  );
}

export function ForeignDailyCard() {
  const flow = useForeignFlowDaily(60);
  const last = flow.data?.at(-1);
  return (
    <article className="surface p-4">
      <div className="mb-1 flex items-baseline justify-between gap-2">
        <h2 className="text-sm font-semibold">Khối ngoại mua/bán ròng theo ngày</h2>
        {last ? <span className={`font-mono text-xs ${toneClass[tone(last.net)]}`}>{last.date} {money(last.net)} · lũy kế {money(last.cum)}</span> : null}
      </div>
      {flow.data ? <ForeignDailyChart data={flow.data} /> : <p className="text-sm text-muted-foreground">Đang tải…</p>}
      <p className="text-[11px] text-muted-foreground">60 phiên gần nhất · cột = mua − bán ròng · đường = lũy kế từ phiên đầu dữ liệu · tổng 48 mã</p>
    </article>
  );
}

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
