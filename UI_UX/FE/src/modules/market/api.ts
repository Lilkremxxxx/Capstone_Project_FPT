import { useQuery } from "@tanstack/react-query";

import { apiRequest } from "@/shared/api/http";

export type StockRow = {
  symbol: string;
  sector: string;
  last_date: string;
  open: number | null;
  high: number | null;
  low: number | null;
  close: number;
  prev_close: number | null;
  ref: number | null;
  ceiling: number | null;
  floor: number | null;
  change: number | null;
  pct: number | null;
  volume: number;
  rvol: number | null;
  value: number;
  foreign_net_val: number;
  market_cap: number;
  fown_pct: number | null;
  rsi14: number | null;
  spark: number[];
};

export type NewsItem = {
  ticker: string;
  title: string;
  time: string | null;
  source: string | null;
  catalyst: string | null;
  url: string | null;
  summary: string | null;
};

export type Overview = {
  as_of: string | null;
  unit: string;
  breadth: { up: number; down: number; flat: number; total_value: number; foreign_net: number };
  vnindex: { t: string; v: number }[];
  macro: Record<string, number>;
  sectors: Record<string, string>;
  stocks: StockRow[];
  news: NewsItem[];
};

export type Quote = {
  price: number;
  open: number;
  high: number;
  low: number;
  volume: number;
  ref: number | null;
  change: number | null;
  pct: number | null;
  ts: string;
};

export type Quotes = {
  as_of: string | null;
  day: string | null;
  updated_at: string | null;
  last_error: string | null;
  quotes: Record<string, Quote>;
};

export type Interval = "1m" | "5m" | "15m" | "1D" | "1W";
export type Bar = { t: string | number; o: number; h: number; l: number; c: number; v: number };
export type Ohlcv = { symbol: string; interval: Interval; ref: number | null; ceiling: number | null; floor: number | null; bars: Bar[]; index?: { t: string; v: number }[] };

export type StockDetail = {
  symbol: string;
  sector: string | null;
  sector_name: string;
  daily: Record<string, number | string | null> | null;
  prev_close: number | null;
  features: Record<string, number | string | null> | null;
  annual: Record<string, number | string | null>[];
  news: (NewsItem & { context: string | null; is_useful: boolean | null })[];
  archive: (NewsItem & { id: number })[];
  esg: Record<string, number | string | null> | null;
};

export const marketApi = {
  overview: () => apiRequest<Overview>("/market/overview"),
  quotes: () => apiRequest<Quotes>("/market/quotes"),
  ohlcv: (symbol: string, interval: Interval, limit = 400) =>
    apiRequest<Ohlcv>(`/market/ohlcv/${symbol}?interval=${interval}&limit=${limit}&with_index=${interval === "1D"}`),
  stock: (symbol: string) => apiRequest<StockDetail>(`/market/stocks/${symbol}`),
};

export const useOverview = () =>
  useQuery({ queryKey: ["market", "overview"], queryFn: marketApi.overview, staleTime: 60_000, refetchInterval: 60_000 });
// shortcut: 10 s polling instead of SSE; switch to /market/stream when MLOps adds SSE in Phase 4.
export const useQuotes = () =>
  useQuery({ queryKey: ["market", "quotes"], queryFn: marketApi.quotes, refetchInterval: 10_000 });
export const useOhlcv = (symbol: string, interval: Interval) =>
  useQuery({
    queryKey: ["market", "ohlcv", symbol, interval],
    queryFn: () => marketApi.ohlcv(symbol, interval, interval === "1m" ? 800 : 400),
    staleTime: 30_000,
    refetchInterval: interval === "1W" ? false : 60_000,
  });
export const useStock = (symbol: string) =>
  useQuery({ queryKey: ["market", "stock", symbol], queryFn: () => marketApi.stock(symbol), staleTime: 60_000 });

export type FlowWeek = { week: string; net: number; buy: number; sell: number };
export type FlowDay = { date: string; net: number; buy: number; sell: number; cum: number };
export const useForeignFlowDaily = (days = 60) =>
  useQuery({ queryKey: ["market", "flow-daily", days], queryFn: () => apiRequest<FlowDay[]>(`/market/foreign-flow/daily?days=${days}`), staleTime: 600_000 });
export type MacroEvent = { date: string; type: string; name: string; value: number | null; change_pct: number | null };
export type SimilarNews = NewsItem & { id: number; similarity: number };
export const useForeignFlow = (weeks = 16) =>
  useQuery({ queryKey: ["market", "flow", weeks], queryFn: () => apiRequest<FlowWeek[]>(`/market/foreign-flow?weeks=${weeks}`), staleTime: 600_000 });
export const useMacroEvents = (limit = 8) =>
  useQuery({ queryKey: ["market", "events", limit], queryFn: () => apiRequest<MacroEvent[]>(`/market/events?limit=${limit}`), staleTime: 600_000 });
export const fetchSimilar = (id: number) => apiRequest<SimilarNews[]>(`/market/news/${id}/similar?limit=4`);

export type Fundamentals = {
  symbol: string;
  is_bank: boolean;
  latest: string;
  public_date: string | null;
  price: number | null;
  price_date: string | null;
  shares: number | null;
  ttm: { revenue: number | null; npat: number | null; cfo: number | null };
  ratios: { eps: number | null; bvps: number | null; pe: number | null; pb: number | null; roe: number | null; roa: number | null; debt_to_equity: number | null };
  yoy_npat_pct: number | null;
  quarters: {
    year: number;
    q: number;
    revenue: number | null;
    npat: number | null;
    cfo: number | null;
    equity: number | null;
    assets: number | null;
    yoy_npat_pct: number | null;
    roe_ttm: number | null;
    debt_to_equity: number | null;
  }[];
};
/** One ticker per request; the backend serialises upstream calls, so the screener fills in as each returns. */
/** 202 while the backend fetches Vietcap in the background; the query polls until the data arrives. */
export type Pending = { status: "loading"; symbol: string };
export const isPending = <T,>(d: T | Pending | undefined): d is Pending => !!d && typeof d === "object" && "status" in d;
export const readyOnly = <T,>(d: T | Pending | undefined): T | undefined => (d && !isPending(d) ? d : undefined);
const pollWhilePending = (q: { state: { data: unknown } }) => (isPending(q.state.data) ? 4000 : false);
export const fundamentalsQuery = (symbol: string) => ({
  queryKey: ["market", "fundamentals", symbol],
  queryFn: () => apiRequest<Fundamentals | Pending>(`/market/fundamentals/${symbol}`),
  staleTime: 3_600_000,
  retry: false,
  refetchInterval: pollWhilePending,
});
export const useFundamentals = (symbol: string) => useQuery(fundamentalsQuery(symbol));
export type ValuationDay = { date: string; pe: number | null; pb: number | null };
export const useValuationHistory = (symbol: string) =>
  useQuery({
    queryKey: ["market", "valuation", symbol],
    queryFn: () => apiRequest<ValuationDay[] | Pending>(`/market/valuation-history/${symbol}`),
    staleTime: 3_600_000,
    retry: false,
    refetchInterval: pollWhilePending,
  });
