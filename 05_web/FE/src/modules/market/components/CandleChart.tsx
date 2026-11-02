import { createChart, type IChartApi, type SeriesMarker, type Time, type UTCTimestamp } from "lightweight-charts";
import { useEffect, useRef } from "react";

import { usePreferences } from "@/app/providers/PreferencesProvider";
import type { Bar, Interval } from "@/modules/market/api";

const cssVar = (n: string) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const rgb = (n: string, a = 1) => `rgba(${cssVar(n).split(/\s+/).join(",")},${a})`;
const HCM_OFFSET = 7 * 3600; // shortcut: lightweight-charts draws epoch times in UTC, shift so labels read Hồ Chí Minh time

const ma = (bars: Bar[], n: number, shift: (t: Bar["t"]) => UTCTimestamp | string) =>
  bars.map((b, i) => (i < n - 1 ? null : { time: shift(b.t), value: bars.slice(i - n + 1, i + 1).reduce((s, x) => s + x.c, 0) / n })).filter(Boolean) as { time: UTCTimestamp | string; value: number }[];

/** One lightweight-charts instance: candles + volume + MA20/MA50 + reference/ceiling/floor lines. */
export type Marker = SeriesMarker<Time>;

export function CandleChart({ bars, interval, refPrice, ceiling, floor, visible = 60, className, markers }: { bars: Bar[]; interval: Interval; refPrice: number | null; ceiling: number | null; floor: number | null; visible?: number; className?: string; markers?: Marker[] }) {
  const el = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi>();
  const saved = useRef<{ key: string; range: { from: number; to: number } } | null>(null);
  const { prefs } = usePreferences();
  const theme = prefs.theme; // colours are read from CSS at mount, so rebuild when the theme flips

  useEffect(() => {
    if (!el.current) return;
    const intraday = typeof bars[0]?.t === "number";
    const shift = (t: Bar["t"]) => (typeof t === "number" ? ((t + HCM_OFFSET) as UTCTimestamp) : t);
    const up = rgb("--up"), down = rgb("--down");
    const pf = { type: "price" as const, precision: 0, minMove: 1 };
    const chart = createChart(el.current, {
      layout: { background: { color: "transparent" }, textColor: rgb("--chrome-ink", 0.6), fontFamily: '"JetBrains Mono Variable", ui-monospace, monospace', fontSize: 11 },
      grid: { vertLines: { color: cssVar("--chart-grid") }, horzLines: { color: cssVar("--chart-grid") } },
      rightPriceScale: { borderVisible: false },
      timeScale: { borderVisible: false, timeVisible: intraday, secondsVisible: false },
      crosshair: { mode: 0 },
      autoSize: true,
    });
    chartRef.current = chart;
    const candles = chart.addCandlestickSeries({ upColor: up, downColor: down, borderVisible: false, wickUpColor: up, wickDownColor: down, priceFormat: pf });
    candles.setData(bars.map((b) => ({ time: shift(b.t), open: b.o, high: b.h, low: b.l, close: b.c })));
    const vol = chart.addHistogramSeries({ priceFormat: { type: "volume" }, priceScaleId: "" });
    vol.priceScale().applyOptions({ scaleMargins: { top: 0.78, bottom: 0 } });
    vol.setData(bars.map((b) => ({ time: shift(b.t), value: b.v, color: b.c >= b.o ? rgb("--up", 0.4) : rgb("--down", 0.4) })));
    if (bars.length > 50) {
      chart.addLineSeries({ color: "#3ec7d3", lineWidth: 1, priceLineVisible: false, lastValueVisible: false, priceFormat: pf }).setData(ma(bars, 20, shift));
      chart.addLineSeries({ color: "#6a8cff", lineWidth: 1, priceLineVisible: false, lastValueVisible: false, priceFormat: pf }).setData(ma(bars, 50, shift));
    }
    const line = (price: number | null, title: string, color: string) => price && candles.createPriceLine({ price, color, lineWidth: 1, lineStyle: 2, axisLabelVisible: false, title });
    if (interval !== "1W") { line(refPrice, "TC", rgb("--flat")); line(ceiling, "Trần", rgb("--up", 0.5)); line(floor, "Sàn", rgb("--down", 0.5)); }
    if (markers?.length) candles.setMarkers(markers);
    // A background refetch rebuilds the chart: restore the user's zoom when it is the same series (same interval + levels).
    const key = `${interval}:${ceiling}:${floor}`;
    chart.timeScale().setVisibleLogicalRange(saved.current?.key === key ? saved.current.range : { from: Math.max(0, bars.length - visible), to: bars.length + 2 });
    return () => {
      const range = chart.timeScale().getVisibleLogicalRange();
      if (range) saved.current = { key, range };
      chart.remove();
      chartRef.current = undefined;
    };
  }, [bars, interval, refPrice, ceiling, floor, visible, theme, markers]);

  return <div ref={el} className={className} role="img" aria-label="Biểu đồ nến" />;
}
