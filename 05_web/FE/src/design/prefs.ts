// Mirrors backend `Preferences` (app/modules/users/schemas.py); keep bounds in sync.
export type Theme = "light" | "dark" | "system";

export type Preferences = {
  glass_alpha: number;
  glass_blur: number;
  theme: Theme;
  reduce_motion: boolean;
  reduce_transparency: boolean;
  animated_bg: boolean;
  watchlist: string[];
};

export const ALPHA_MIN = 0.04;
export const ALPHA_MAX = 0.6;
export const BLUR_MIN = 8;
export const BLUR_MAX = 40;

export const DEFAULT_PREFS: Preferences = {
  glass_alpha: 0.14,
  glass_blur: 24,
  theme: "dark", // backend `Preferences.theme` default must match
  reduce_motion: false,
  reduce_transparency: false,
  animated_bg: true,
  watchlist: ["GMD", "HAH"], // design/DESIGN.md default pair
};

const STORAGE_KEY = "fc.prefs.v1";

export type PrefsEnv = { systemDark: boolean; systemReduceTransparency: boolean; systemReduceMotion: boolean };

export type CssState = {
  vars: Record<string, string>;
  dark: boolean;
  reduceTransparency: boolean;
  reduceMotion: boolean;
  animatedBg: boolean;
};

const clamp = (value: number, min: number, max: number) => Math.min(max, Math.max(min, value));

export function sanitizePrefs(input: Partial<Preferences> | null | undefined): Preferences {
  const p = { ...DEFAULT_PREFS, ...(input ?? {}) };
  return {
    glass_alpha: clamp(Number(p.glass_alpha) || DEFAULT_PREFS.glass_alpha, ALPHA_MIN, ALPHA_MAX),
    glass_blur: Math.round(clamp(Number(p.glass_blur) || DEFAULT_PREFS.glass_blur, BLUR_MIN, BLUR_MAX)),
    theme: p.theme === "light" || p.theme === "dark" ? p.theme : "system",
    reduce_motion: p.reduce_motion === true,
    reduce_transparency: p.reduce_transparency === true,
    animated_bg: p.animated_bg !== false,
    watchlist: Array.isArray(p.watchlist) && p.watchlist.length
      ? [...new Set(p.watchlist.map((s) => String(s).toUpperCase()))].slice(0, 8)
      : DEFAULT_PREFS.watchlist,
  };
}

export function readEnv(): PrefsEnv {
  const mq = (q: string) => typeof window !== "undefined" && window.matchMedia?.(q).matches === true;
  return {
    systemDark: mq("(prefers-color-scheme: dark)"),
    systemReduceTransparency: mq("(prefers-reduced-transparency: reduce)"),
    systemReduceMotion: mq("(prefers-reduced-motion: reduce)"),
  };
}

export function computeCssState(prefsIn: Preferences, env: PrefsEnv): CssState {
  const prefs = sanitizePrefs(prefsIn);
  const reduceTransparency = prefs.reduce_transparency || env.systemReduceTransparency;
  const reduceMotion = prefs.reduce_motion || env.systemReduceMotion;
  const dark = prefs.theme === "system" ? env.systemDark : prefs.theme === "dark";
  return {
    vars: {
      "--glass-alpha": String(reduceTransparency ? 0.92 : prefs.glass_alpha),
      "--glass-blur": `${reduceTransparency ? 0 : prefs.glass_blur}px`,
      "--glass-saturate": reduceTransparency ? "1" : "1.5",
    },
    dark,
    reduceTransparency,
    reduceMotion,
    animatedBg: prefs.animated_bg && !reduceMotion,
  };
}

export function applyPrefs(prefs: Preferences, root: HTMLElement = document.documentElement): CssState {
  const state = computeCssState(prefs, readEnv());
  for (const [name, value] of Object.entries(state.vars)) root.style.setProperty(name, value);
  root.classList.toggle("dark", state.dark);
  root.dataset.reduceTransparency = String(state.reduceTransparency);
  root.dataset.reduceMotion = String(state.reduceMotion);
  return state;
}

export function loadLocalPrefs(): Preferences {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    return sanitizePrefs(raw ? (JSON.parse(raw) as Partial<Preferences>) : null);
  } catch {
    return DEFAULT_PREFS;
  }
}

export function saveLocalPrefs(prefs: Preferences): void {
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(prefs));
  } catch {
    // Private mode or blocked storage: the DB copy is the source of truth anyway.
  }
}

// The slider speaks in "transparency" (more = clearer); the DB stores the fill alpha.
export const alphaToTransparency = (alpha: number) =>
  Math.round(((ALPHA_MAX - clamp(alpha, ALPHA_MIN, ALPHA_MAX)) / (ALPHA_MAX - ALPHA_MIN)) * 100);
export const transparencyToAlpha = (t: number) =>
  Number((ALPHA_MAX - (clamp(t, 0, 100) / 100) * (ALPHA_MAX - ALPHA_MIN)).toFixed(3));
