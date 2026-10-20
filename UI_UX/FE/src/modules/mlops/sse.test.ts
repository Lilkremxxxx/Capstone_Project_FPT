import { expect, it } from "vitest";

import { parseSseChunk } from "@/modules/mlops/sse";

it("parses complete events, skips pings, keeps the unfinished tail", () => {
  const { events, rest } = parseSseChunk(': connected\n\nid: 7\nevent: run_event\ndata: {"id":7}\n\n: ping\n\nevent: run_status\ndata: {"sta');
  expect(events).toEqual([{ id: "7", event: "run_event", data: '{"id":7}' }]);
  expect(rest).toBe('event: run_status\ndata: {"sta');
  expect(parseSseChunk(rest + 'tus":"done"}\n\n').events[0]).toEqual({ event: "run_status", data: '{"status":"done"}' });
});
