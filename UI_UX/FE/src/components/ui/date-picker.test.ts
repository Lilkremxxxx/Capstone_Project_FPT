import { describe, expect, it } from "vitest";

import { buildMonth, toIso } from "@/components/ui/date-picker";

describe("buildMonth", () => {
  it("starts weeks on Monday and pads with empty cells", () => {
    const weeks = buildMonth(2026, 9); // October 2026 begins on a Thursday
    expect(weeks.every((w) => w.length === 7)).toBe(true);
    expect(weeks[0].slice(0, 3)).toEqual([null, null, null]);
    expect(weeks[0][3]?.getDate()).toBe(1);
    expect(weeks.flat().filter(Boolean)).toHaveLength(31);
  });

  it("handles a month that starts on Monday and a leap February", () => {
    expect(buildMonth(2026, 5)[0][0]?.getDate()).toBe(1); // June 2026 begins on a Monday: no leading blanks
    expect(buildMonth(2028, 1).flat().filter(Boolean)).toHaveLength(29);
    expect(buildMonth(2027, 1).flat().filter(Boolean)).toHaveLength(28);
  });

  it("never invents days outside the month", () => {
    const days = buildMonth(2026, 11).flat().filter((d): d is Date => d !== null);
    expect(days.every((d) => d.getMonth() === 11)).toBe(true);
  });
});

describe("toIso", () => {
  it("formats in local time with zero padding", () => {
    expect(toIso(new Date(2026, 0, 5))).toBe("2026-01-05");
    expect(toIso(new Date(2026, 11, 31))).toBe("2026-12-31");
  });
});
