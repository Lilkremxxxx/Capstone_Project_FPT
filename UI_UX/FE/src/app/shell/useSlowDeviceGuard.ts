import { useEffect, useState } from "react";

import { usePreferences } from "@/app/providers/PreferencesProvider";

const KEY = "fc.perfchecked";

/** Once per browser session, sample ~3 s of frames after sign-in. A median below ~30 fps means the glass effects over the
 *  animated background are too heavy for this device: switch the animated background off and tell the user how to undo it. */
export function useSlowDeviceGuard(): { notice: boolean; dismiss: () => void } {
  const { prefs, update } = usePreferences();
  const [notice, setNotice] = useState(false);

  useEffect(() => {
    try {
      if (sessionStorage.getItem(KEY) || !prefs.animated_bg) return;
    } catch {
      return;
    }
    let raf = 0;
    let last = 0;
    const dts: number[] = [];
    const t0 = performance.now();
    const tick = (now: number) => {
      if (document.visibilityState === "visible" && last) dts.push(now - last);
      last = now;
      if (now - t0 < 4000) {
        raf = requestAnimationFrame(tick);
        return;
      }
      try { sessionStorage.setItem(KEY, "1"); } catch { /* private mode: just checks again next load */ }
      const sorted = [...dts.slice(10)].sort((a, b) => a - b); // skip the first frames: mount and lazy-load work
      const median = sorted[Math.floor(sorted.length / 2)] ?? 0;
      if (sorted.length > 30 && median > 1000 / 30) {
        update({ animated_bg: false });
        setNotice(true);
      }
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
    // once per session, whatever the prefs do afterwards
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return { notice, dismiss: () => setNotice(false) };
}
