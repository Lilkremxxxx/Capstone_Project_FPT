/** Pure technical indicators over a close series; `null` where the window is not full yet. */

/** RSI with Wilder smoothing. */
export function rsi(closes: number[], n = 14): (number | null)[] {
  const out: (number | null)[] = closes.map(() => null);
  if (closes.length <= n) return out;
  let gain = 0;
  let loss = 0;
  for (let i = 1; i <= n; i++) {
    const d = closes[i] - closes[i - 1];
    if (d > 0) gain += d;
    else loss -= d;
  }
  gain /= n;
  loss /= n;
  out[n] = loss === 0 ? 100 : 100 - 100 / (1 + gain / loss);
  for (let i = n + 1; i < closes.length; i++) {
    const d = closes[i] - closes[i - 1];
    gain = (gain * (n - 1) + Math.max(d, 0)) / n;
    loss = (loss * (n - 1) + Math.max(-d, 0)) / n;
    out[i] = loss === 0 ? 100 : 100 - 100 / (1 + gain / loss);
  }
  return out;
}

/** shortcut: EMA seeded at the first value, not an SMA; the first ~26 bars are unreliable. */
function ema(values: number[], n: number): number[] {
  const k = 2 / (n + 1);
  const out = [values[0]];
  for (let i = 1; i < values.length; i++) out.push(values[i] * k + out[i - 1] * (1 - k));
  return out;
}

/** MACD histogram (12, 26, 9): MACD line minus its signal line. */
export function macdHist(closes: number[]): number[] {
  if (!closes.length) return [];
  const fast = ema(closes, 12);
  const slow = ema(closes, 26);
  const macd = fast.map((v, i) => v - slow[i]);
  const signal = ema(macd, 9);
  return macd.map((v, i) => v - signal[i]);
}

/** Bollinger %B (20, 2): 0 at the lower band, 1 at the upper band. */
export function bollingerPctB(closes: number[], n = 20, k = 2): (number | null)[] {
  return closes.map((c, i) => {
    if (i < n - 1) return null;
    const win = closes.slice(i - n + 1, i + 1);
    const mean = win.reduce((s, x) => s + x, 0) / n;
    const sd = Math.sqrt(win.reduce((s, x) => s + (x - mean) ** 2, 0) / n);
    return sd === 0 ? null : (c - (mean - k * sd)) / (2 * k * sd);
  });
}

/** Rebase a series so its first value is 100 (for comparing a stock with VN-Index). */
export function rebase(values: number[]): number[] {
  return values.map((v) => (v / values[0]) * 100);
}
