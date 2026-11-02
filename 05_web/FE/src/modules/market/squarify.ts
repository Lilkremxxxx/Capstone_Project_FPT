/** Squarified treemap (Bruls et al.), dependency-free; items keep their fields and gain x/y/w/h. */
export type Cell<T> = T & { x: number; y: number; w: number; h: number };

export function squarify<T extends { value: number }>(items: T[], x: number, y: number, w: number, h: number): Cell<T>[] {
  const total = items.reduce((s, i) => s + i.value, 0);
  if (!total || w <= 0 || h <= 0) return [];
  const out: Cell<T>[] = [];
  const scale = (w * h) / total;
  let row: { item: T; area: number }[] = [];
  const rest = items.map((item) => ({ item, area: item.value * scale })).filter((r) => r.area > 0);
  let X = x, Y = y, W = w, H = h;
  const worst = (r: typeof row, side: number) => {
    const s = r.reduce((a, b) => a + b.area, 0);
    const mx = Math.max(...r.map((i) => i.area)), mn = Math.min(...r.map((i) => i.area));
    return Math.max((side * side * mx) / (s * s), (s * s) / (side * side * mn));
  };
  const layout = (r: typeof row) => {
    const s = r.reduce((a, b) => a + b.area, 0);
    if (W >= H) {
      const cw = s / H; let cy = Y;
      r.forEach((i) => { const ch = i.area / cw; out.push({ ...i.item, x: X, y: cy, w: cw, h: ch }); cy += ch; });
      X += cw; W -= cw;
    } else {
      const ch = s / W; let cx = X;
      r.forEach((i) => { const cw = i.area / ch; out.push({ ...i.item, x: cx, y: Y, w: cw, h: ch }); cx += cw; });
      Y += ch; H -= ch;
    }
  };
  while (rest.length) {
    const next = rest[0];
    const side = Math.min(W, H);
    if (!row.length || worst([...row, next], side) <= worst(row, side)) { row.push(next); rest.shift(); }
    else { layout(row); row = []; }
  }
  if (row.length) layout(row);
  return out;
}
