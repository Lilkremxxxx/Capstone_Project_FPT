import { describe, expect, it } from "vitest";

import {
  alphaToTransparency,
  applyPrefs,
  computeCssState,
  DEFAULT_PREFS,
  sanitizePrefs,
  transparencyToAlpha,
} from "@/design/prefs";

const env = { systemDark: false, systemReduceTransparency: false, systemReduceMotion: false };

describe("computeCssState", () => {
  it("maps the slider values to CSS variables", () => {
    const { vars } = computeCssState({ ...DEFAULT_PREFS, glass_alpha: 0.3, glass_blur: 30 }, env);
    expect(vars["--glass-alpha"]).toBe("0.3");
    expect(vars["--glass-blur"]).toBe("30px");
  });

  it("makes everything opaque when transparency is reduced by the user or the system", () => {
    const byUser = computeCssState({ ...DEFAULT_PREFS, reduce_transparency: true }, env);
    const bySystem = computeCssState(DEFAULT_PREFS, { ...env, systemReduceTransparency: true });
    for (const state of [byUser, bySystem]) {
      expect(state.reduceTransparency).toBe(true);
      expect(state.vars["--glass-blur"]).toBe("0px");
    }
  });

  it("follows the system theme only when theme is 'system'", () => {
    const dark = { ...env, systemDark: true };
    expect(computeCssState({ ...DEFAULT_PREFS, theme: "system" }, dark).dark).toBe(true);
    expect(computeCssState({ ...DEFAULT_PREFS, theme: "light" }, dark).dark).toBe(false);
  });

  it("stops the animated background when motion is reduced", () => {
    expect(computeCssState({ ...DEFAULT_PREFS, reduce_motion: true }, env).animatedBg).toBe(false);
    expect(computeCssState(DEFAULT_PREFS, { ...env, systemReduceMotion: true }).animatedBg).toBe(false);
  });
});

describe("sanitizePrefs", () => {
  it("clamps out-of-range and junk values", () => {
    const p = sanitizePrefs({ glass_alpha: 9, glass_blur: -4, theme: "neon" as never });
    expect(p.glass_alpha).toBe(0.6);
    expect(p.glass_blur).toBe(8);
    expect(p.theme).toBe("system");
  });
});

describe("transparency slider mapping", () => {
  it("round-trips and is inverted (more transparent = lower alpha)", () => {
    expect(transparencyToAlpha(0)).toBe(0.6);
    expect(transparencyToAlpha(100)).toBe(0.04);
    expect(alphaToTransparency(0.04)).toBe(100);
    expect(alphaToTransparency(transparencyToAlpha(40))).toBe(40);
  });
});

describe("applyPrefs", () => {
  it("writes variables and the dark class onto the root element", () => {
    const root = document.createElement("html");
    applyPrefs({ ...DEFAULT_PREFS, theme: "dark", glass_blur: 12 }, root);
    expect(root.style.getPropertyValue("--glass-blur")).toBe("12px");
    expect(root.classList.contains("dark")).toBe(true);
  });
});
