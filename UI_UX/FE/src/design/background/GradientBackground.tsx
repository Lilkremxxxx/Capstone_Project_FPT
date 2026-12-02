import { useEffect, useRef, useState } from "react";

import type { BackgroundScene } from "@/design/background/scene";
import { useBackgroundHeld } from "@/design/background/hold";

type Props = {
  /** False when the user turned it off or asked for reduced motion: we render one still frame. */
  animated: boolean;
  /** Changes when light/dark flips so the shader picks up the new palette. */
  dark: boolean;
};

function readCorners() {
  const css = getComputedStyle(document.documentElement);
  const get = (name: string) => css.getPropertyValue(name).trim();
  return { base: get("--bg-base"), a: get("--bg-a"), b: get("--bg-b"), c: get("--bg-c") };
}

// Safari has no requestIdleCallback. Returns a cancel function.
function whenIdle(cb: () => void): () => void {
  if (typeof window.requestIdleCallback === "function") {
    const id = window.requestIdleCallback(cb, { timeout: 1500 });
    return () => window.cancelIdleCallback(id);
  }
  const id = window.setTimeout(cb, 200);
  return () => window.clearTimeout(id);
}

// Wait for the page to finish loading, then a beat more, so the WebGL chunk never competes with first paint.
function whenSettled(cb: () => void): () => void {
  let cancel = () => {};
  const start = () => {
    const timer = window.setTimeout(() => {
      cancel = whenIdle(cb);
    }, 1200);
    cancel = () => window.clearTimeout(timer);
  };
  if (document.readyState === "complete") start();
  else {
    window.addEventListener("load", start, { once: true });
    cancel = () => window.removeEventListener("load", start);
  }
  return () => cancel();
}

// Phones/tablets that struggle with WebGL keep the CSS gradient (same colours, just not drifting).
function isLowEnd(): boolean {
  const nav = navigator as Navigator & { deviceMemory?: number; connection?: { saveData?: boolean } };
  return nav.hardwareConcurrency <= 2 || (nav.deviceMemory ?? 8) <= 2 || nav.connection?.saveData === true;
}

/**
 * CSS mesh gradient is always painted (first paint, no WebGL, context loss).
 * The three.js canvas fades in on top once it has loaded and rendered a frame.
 */
export function GradientBackground({ animated, dark }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const sceneRef = useRef<BackgroundScene | null>(null);
  const [ready, setReady] = useState(false);
  const [failed, setFailed] = useState(false);
  // three.js is only fetched once the animated background is wanted (and affordable); a later opt-out just pauses it.
  const [armed, setArmed] = useState(false);
  const held = useBackgroundHeld(); // the 3D relation graph is on screen
  const live = animated && !held;

  useEffect(() => {
    if (animated && !isLowEnd()) setArmed(true);
  }, [animated]);

  // Create the scene once, after first paint.
  useEffect(() => {
    if (failed || !armed) return;
    let cancelled = false;
    const cancelIdle = whenSettled(async () => {
      const canvas = canvasRef.current;
      if (!canvas || cancelled) return;
      try {
        const mod = await import("@/design/background/scene");
        if (cancelled) return;
        const scene = mod.createBackground(canvas, () => {
          setFailed(true);
          setReady(false);
        });
        scene.setColors(readCorners());
        sceneRef.current = scene;
        setReady(true);
      } catch {
        setFailed(true);
      }
    });
    return () => {
      cancelled = true;
      cancelIdle();
      sceneRef.current?.dispose();
      sceneRef.current = null;
    };
  }, [failed, armed]);

  // New palette after a theme change (the .dark class is applied before this effect runs).
  useEffect(() => {
    sceneRef.current?.setColors(readCorners());
  }, [dark, ready]);

  // Run only while animated, visible and on screen; otherwise show one still frame.
  useEffect(() => {
    const scene = sceneRef.current;
    if (!scene || !ready) return;
    const update = () => {
      if (live && !document.hidden) scene.start();
      else {
        scene.stop();
        scene.renderOnce();
      }
    };
    update();
    document.addEventListener("visibilitychange", update);
    return () => {
      document.removeEventListener("visibilitychange", update);
      scene.stop();
    };
  }, [live, ready]);

  useEffect(() => {
    if (!ready) return;
    const onResize = () => sceneRef.current?.resize();
    const onMove = (e: PointerEvent) => sceneRef.current?.setPointer(e.clientX / window.innerWidth, 1 - e.clientY / window.innerHeight);
    window.addEventListener("resize", onResize);
    if (live) window.addEventListener("pointermove", onMove, { passive: true });
    return () => {
      window.removeEventListener("resize", onResize);
      window.removeEventListener("pointermove", onMove);
    };
  }, [ready, live]);

  return (
    <div aria-hidden className="bg-mesh fixed inset-0 -z-10">
      {!failed && armed && (
        <canvas
          ref={canvasRef}
          className="h-full w-full transition-opacity duration-700"
          style={{ opacity: ready ? 1 : 0 }}
        />
      )}
    </div>
  );
}
