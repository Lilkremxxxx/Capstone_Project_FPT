import { expect, it } from "vitest";

import { squarify } from "@/modules/market/squarify";

it("tiles the whole rectangle proportionally to value", () => {
  const cells = squarify([{ id: "a", value: 6 }, { id: "b", value: 3 }, { id: "c", value: 1 }], 0, 0, 100, 50);
  const area = cells.reduce((s, c) => s + c.w * c.h, 0);
  expect(area).toBeCloseTo(5000, 3);
  const a = cells.find((c) => c.id === "a")!;
  expect(a.w * a.h).toBeCloseTo(3000, 3);
  cells.forEach((c) => { expect(c.x).toBeGreaterThanOrEqual(0); expect(c.x + c.w).toBeLessThanOrEqual(100.001); expect(c.y + c.h).toBeLessThanOrEqual(50.001); });
  expect(squarify([{ value: 0 }], 0, 0, 10, 10)).toEqual([]);
});
