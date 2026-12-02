import { useSyncExternalStore } from "react";

// While the 3D relation graph is mounted it holds the animated background still: two WebGL render loops on one page
// compete for the same GPU, and the graph hides most of the background anyway.
let holds = 0;
const subs = new Set<() => void>();
const notify = () => subs.forEach((f) => f());

/** Pause the animated background; call the returned function to release (safe to call twice). */
export function holdBackground(): () => void {
  holds++;
  notify();
  let released = false;
  return () => {
    if (released) return;
    released = true;
    holds--;
    notify();
  };
}

export function useBackgroundHeld(): boolean {
  return useSyncExternalStore(
    (f) => {
      subs.add(f);
      return () => subs.delete(f);
    },
    () => holds > 0,
    () => false,
  );
}
