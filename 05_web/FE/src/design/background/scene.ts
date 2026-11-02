import { Mesh, OrthographicCamera, PlaneGeometry, Scene, ShaderMaterial, Vector2, Vector3, WebGLRenderer } from "three";

// Loaded lazily (see GradientBackground) so three.js never blocks first paint.

const VERTEX = /* glsl */ `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = vec4(position.xy, 0.0, 1.0);
}`;

// "Ocean" scene ported from design/templates/shared/bg.js: deep→mid vertical gradient, caustic ripples and
// light rays tinted by uC, vignetted back to uBase. highp: uTime is unbounded and feeds sin().
// Only mixes the palette colours, so the contrast guarantee of the palette is preserved.
const FRAGMENT = /* glsl */ `
precision highp float;
uniform float uTime;
uniform vec2 uRes;
uniform vec2 uPointer;
uniform vec3 uBase; uniform vec3 uA; uniform vec3 uB; uniform vec3 uC;
varying vec2 vUv;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float caus(vec2 p, float t) {
  float v = 0.0;
  for (int i = 1; i < 4; i++) {
    float f = float(i);
    v += abs(sin(p.x * f * 2.0 + t * 0.4 * f + sin(p.y * f * 1.7 + t * 0.3))) / f;
  }
  return v;
}

void main() {
  vec2 uv = vUv + (uPointer - 0.5) * 0.02;
  vec2 p = uv * vec2(uRes.x / uRes.y, 1.0) * 3.0;
  float t = uTime;
  float c = caus(p, t);
  float rays = 0.0;
  for (int i = 0; i < 5; i++) {
    float f = float(i);
    rays += smoothstep(0.02, 0.0, abs(uv.x - 0.3 - f * 0.12 + (uv.y - 1.0) * 0.35 + sin(t * 0.2 + f) * 0.02)) * (1.0 - uv.y) * 0.08;
  }
  vec3 col = mix(uBase, uA, uv.y * 0.9);
  col += uC * pow(c * 0.35, 2.0) * 0.45 * (uv.y * 0.8 + 0.2);
  col += uC * rays;
  col = mix(uBase, col, smoothstep(1.4, 0.2, length(uv - vec2(0.5, 0.7))));
  col += (hash(gl_FragCoord.xy) - 0.5) * 0.012; // static grain: hides banding under the blur layers
  gl_FragColor = vec4(col, 1.0);
}`;

// Plain sRGB triplet: the shader writes straight to the canvas, so it must not go through three's
// linear colour management or the result would be darker than the CSS fallback.
const srgb = (hex: string) => {
  const n = parseInt(hex.trim().replace("#", ""), 16);
  return new Vector3(((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255);
};

export type BackgroundScene = {
  start: () => void;
  stop: () => void;
  renderOnce: () => void;
  setColors: (colors: { base: string; a: string; b: string; c: string }) => void;
  setPointer: (x: number, y: number) => void;
  resize: () => void;
  dispose: () => void;
};

// The gradient is soft and sits under blur layers, so a fraction of the resolution at a low frame rate is
// indistinguishable and keeps phones/tablets cool.
const RESOLUTION_SCALE = 0.4;
const FRAME_INTERVAL_MS = 1000 / 24;

export function createBackground(canvas: HTMLCanvasElement, onContextLost: () => void): BackgroundScene {
  const renderer = new WebGLRenderer({ canvas, antialias: false, alpha: false, powerPreference: "low-power" });
  renderer.setPixelRatio(1);
  const scene = new Scene();
  const camera = new OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const material = new ShaderMaterial({
    vertexShader: VERTEX,
    fragmentShader: FRAGMENT,
    uniforms: {
      uTime: { value: 0 },
      uRes: { value: new Vector2(1, 1) },
      uPointer: { value: new Vector2(0.5, 0.5) },
      uBase: { value: srgb("#04101f") },
      uA: { value: srgb("#0b3a5c") },
      uB: { value: srgb("#12507a") },
      uC: { value: srgb("#3ec7d3") },
    },
  });
  const mesh = new Mesh(new PlaneGeometry(2, 2), material);
  scene.add(mesh);

  const pointerTarget = new Vector2(0.5, 0.5);
  let raf = 0;
  let last = 0;
  let elapsed = 0;
  let running = false;

  const resize = () => {
    const w = Math.max(2, Math.round(canvas.clientWidth * RESOLUTION_SCALE));
    const h = Math.max(2, Math.round(canvas.clientHeight * RESOLUTION_SCALE));
    renderer.setSize(w, h, false);
    material.uniforms.uRes.value.set(w, h);
  };

  const renderOnce = () => {
    material.uniforms.uTime.value = elapsed;
    renderer.render(scene, camera);
  };

  const frame = (now: number) => {
    raf = requestAnimationFrame(frame);
    const dt = now - last;
    if (dt < FRAME_INTERVAL_MS) return;
    last = now;
    elapsed += dt / 1000;
    const pointer = material.uniforms.uPointer.value as Vector2;
    pointer.lerp(pointerTarget, 0.06);
    renderOnce();
  };

  const onLost = (event: Event) => {
    event.preventDefault();
    onContextLost();
  };
  canvas.addEventListener("webglcontextlost", onLost);

  resize();
  renderOnce();

  return {
    start() {
      if (running) return;
      running = true;
      last = performance.now();
      raf = requestAnimationFrame(frame);
    },
    stop() {
      running = false;
      cancelAnimationFrame(raf);
    },
    renderOnce,
    setColors({ base, a, b, c }) {
      material.uniforms.uBase.value.copy(srgb(base));
      material.uniforms.uA.value.copy(srgb(a));
      material.uniforms.uB.value.copy(srgb(b));
      material.uniforms.uC.value.copy(srgb(c));
      if (!running) renderOnce();
    },
    setPointer(x, y) {
      pointerTarget.set(x, y);
    },
    resize() {
      resize();
      if (!running) renderOnce();
    },
    dispose() {
      running = false;
      cancelAnimationFrame(raf);
      canvas.removeEventListener("webglcontextlost", onLost);
      mesh.geometry.dispose();
      material.dispose();
      renderer.dispose();
    },
  };
}
