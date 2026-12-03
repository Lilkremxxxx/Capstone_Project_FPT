import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";

import { describe, expect, it } from "vitest";

import { selectedEdges } from "@/modules/data/kg/galaxy";
import { isOn, type KgGraph } from "@/modules/data/kg/model";
import { resolveTour, TOUR } from "@/modules/data/kg/tour";

// The real export the BE serves: every stop must exist, and a stop with `from` must show the change it talks about.
const file = resolve(__dirname, "../../../../../BE/data/kg/kg_graph.json");

describe("3D tour", () => {
  it("skips a stop whose ticker or relation is missing", () => {
    const g = { nodes: [{ id: "VIC", label: "VIC", sector: null, p: [0, 0] as [number, number] }], edges: [] };
    expect(resolveTour(g)).toEqual([]);
  });

  it.skipIf(!existsSync(file))("every stop resolves on the served graph; appear / end stops change between from and t", () => {
    const g = JSON.parse(readFileSync(file, "utf8")) as KgGraph;
    const plan = resolveTour(g);
    expect(plan.map((s) => s.title)).toEqual(TOUR.map((s) => s.title));
    for (const s of plan) {
      const e = g.edges[s.edge];
      expect(e.conf).toBe("nam");
      if (s.from) expect(isOn(e, s.from)).not.toBe(isOn(e, s.t!));
      else expect(isOn(e, g.meta.updated)).toBe(true);
      // links are hidden unless selected: the stop selects its pair, so the relation it talks about is drawn on the day
      // it is on (the end date for an appearing one, the start date for one that ends)
      const day = s.from ? (isOn(e, s.t!) ? s.t! : s.from) : g.meta.updated;
      const active = g.edges.flatMap((x, k) => (isOn(x, day) ? [k] : []));
      expect(selectedEdges(g, active, { focus: null, pair: [s.i, s.j], sector: null })).toContain(s.edge);
    }
  });
});
