import { expect, it } from "vitest";

import { backupHealth, freshnessTone } from "@/modules/pipeline/api";

it("classifies data age", () => {
  const now = "2026-10-20T01:00:00+07:00";
  expect(freshnessTone("2026-10-20", now)).toBe("up");
  expect(freshnessTone("2026-10-19", now)).toBe("flat");
  expect(freshnessTone("2026-10-17", now)).toBe("flat");
  expect(freshnessTone("2026-10-16", now)).toBe("down");
  expect(freshnessTone("2026-10-19T07:45:00+00:00", now)).toBe("flat");
  expect(freshnessTone(null, now)).toBe("down");
});

it("flags a backup older than the stale window", () => {
  const now = "2026-10-20T10:00:00Z";
  expect(backupHealth({ last_ok: "2026-10-20T07:00:00Z", stale_hours: 5 }, now)).toBe("ok");
  expect(backupHealth({ last_ok: "2026-10-20T03:00:00Z", stale_hours: 5 }, now)).toBe("late");
  expect(backupHealth({ last_ok: null, stale_hours: 5 }, now)).toBe("none");
});
