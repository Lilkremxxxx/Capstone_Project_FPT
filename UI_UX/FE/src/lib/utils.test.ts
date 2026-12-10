import { describe, expect, it } from "vitest";

import { safeUrl } from "@/lib/utils";

describe("safeUrl", () => {
  it("keeps http and https links", () => {
    expect(safeUrl("https://vnexpress.net/a?b=1")).toBe("https://vnexpress.net/a?b=1");
    expect(safeUrl("http://cafef.vn")).toBe("http://cafef.vn/");
  });

  it("drops everything else", () => {
    for (const bad of ["javascript:alert(1)", "JaVaScRiPt:alert(1)", "data:text/html,<b>x</b>", "vbscript:x", "//evil.example", "not a url", "", null, undefined]) {
      expect(safeUrl(bad)).toBeNull();
    }
  });
});
