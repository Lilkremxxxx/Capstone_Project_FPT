import type { SetURLSearchParams } from "react-router-dom";

/**
 * Change several query params in ONE update. react-router 7 hands every `setParams(fn)` call a fresh copy of the
 * params of the last render, so calling it twice in one handler loses the first change. An empty value deletes the key.
 */
export function patchParams(setParams: SetURLSearchParams, patch: Record<string, string>) {
  setParams(
    (p) => {
      for (const [k, v] of Object.entries(patch)) {
        if (v) p.set(k, v);
        else p.delete(k);
      }
      return p;
    },
    { replace: true },
  );
}
