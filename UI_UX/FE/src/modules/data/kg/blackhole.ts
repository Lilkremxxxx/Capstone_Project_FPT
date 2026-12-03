// Interstellar-style black hole for the 3D view. Port of Nam's FinSTAR_KG_viz/blackhole.js (unchanged maths):
// a camera-facing quad ray-marches light around a Schwarzschild hole (units of rs); rays bend with a'' = -1.5 h^2 x / r^5,
// so the far side of the accretion disk shows above and below the shadow. Decorative only ("VN48" anchor).
import * as THREE from "three";

const VERT = /* glsl */ `
varying vec3 vW;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0);
  vW = w.xyz - (modelMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
  gl_Position = projectionMatrix * viewMatrix * w;
}`;

const FRAG = /* glsl */ `
precision highp float;
uniform float uTime, uRs, uRB, uIn, uOut, uGain, uRing;
uniform vec3 uN, uE1, uE2, uCam;
varying vec3 vW;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * noise(p); p = p * 2.03 + 17.1; a *= 0.5; } return s; }

vec4 disk(vec3 q, vec3 v) {
  float r = length(q);
  if (r < uIn || r > uOut) return vec4(0.0);
  float ang = atan(dot(q, uE2), dot(q, uE1));
  float spin = uTime * 1.6 / pow(r, 1.5);
  float a = ang + spin;
  vec2 uv = vec2(cos(a), sin(a));
  float n1 = fbm(uv * 2.5 + vec2(r * 2.8, 0.0));
  float n2 = fbm(vec2(r * 7.0, 0.0) + uv * 0.8 + n1 * 1.5);
  float rings = 0.55 + 0.45 * sin(r * 11.0 + n1 * 6.0);
  float tex = mix(n2, rings, 0.22);
  float edge = smoothstep(uIn, uIn * 1.12, r) * (1.0 - smoothstep(uOut * 0.55, uOut, r));
  float temp = pow(uIn / r, 1.7);
  vec3 vel = normalize(cross(uN, q));
  float dop = clamp(1.0 + 0.16 * dot(vel, -normalize(v)), 0.8, 1.2);
  float I = edge * (0.25 + temp) * (0.35 + 1.0 * tex) * dop * dop;
  vec3 hot = vec3(1.0, 0.95, 0.86), warm = vec3(1.0, 0.68, 0.32), cool = vec3(0.85, 0.32, 0.08);
  vec3 c = mix(cool, warm, smoothstep(0.05, 0.45, temp));
  c = mix(c, hot, smoothstep(0.45, 1.0, temp * dop));
  float alpha = clamp(edge * (0.55 + 0.6 * tex) * (0.6 + 0.4 * temp), 0.0, 0.95);
  return vec4(c * I, alpha);
}

void main() {
  vec3 ro = uCam / uRs, rd = normalize(vW - uCam);
  float b = dot(ro, rd), c = dot(ro, ro) - uRB * uRB, h = b * b - c;
  if (h < 0.0) discard;
  vec3 p = ro + rd * max(-b - sqrt(h), 0.0), v = rd;
  vec3 L = cross(p, v);
  float h2 = dot(L, L), impact = sqrt(h2);
  vec3 col = vec3(0.0);
  float a = 0.0, minR = 1e5;
  bool captured = false;
  for (int i = 0; i < MAX_STEPS; i++) {
    float r = length(p);
    minR = min(minR, r);
    if (r < 1.0) { captured = true; break; }
    if (r > uRB + 0.01 && dot(p, v) > 0.0) break;
    float dt = clamp(0.06 * r * r / (r + 2.0), 0.015, 0.45) * STEP_SCALE;
    vec3 acc = -1.5 * h2 * p / pow(r, 5.0);
    vec3 vn = v + acc * dt, pn = p + vn * dt;
    float s0 = dot(p, uN), s1 = dot(pn, uN);
    if (s0 * s1 < 0.0) {
      vec4 d = disk(mix(p, pn, s0 / (s0 - s1)), vn);
      col += (1.0 - a) * d.rgb;
      a += (1.0 - a) * d.a;
      if (a > 0.97) break;
    }
    p = pn; v = vn;
  }
  // screen polar angle around the hole, turning the way the disk turns as seen from this camera, rigidly at the disk's
  // inner-edge speed (W = 219 turns per 3600 s, so the uTime wrap has no jump). Ring and shadow share it: one body.
  vec3 cdir = normalize(-ro), e1 = cross(cdir, uN);
  e1 = dot(e1, e1) < 1e-4 ? uE1 : normalize(e1);
  vec3 pc = ro - rd * dot(ro, rd);
  float W = 6.2831853 * 219.0 / 3600.0, turn = dot(uN, ro) >= 0.0 ? 1.0 : -1.0;
  float ang = atan(dot(pc, cross(cdir, e1)), dot(pc, e1)) + turn * uTime * W;
  vec2 cs = vec2(cos(ang), sin(ang));
  float ring = exp(-pow((minR - 1.52) * 9.0, 2.0)) * (captured ? 0.0 : 1.0) * (0.7 + 0.6 * fbm(cs * 3.0));
  col += (1.0 - a) * vec3(1.0, 0.86, 0.62) * ring * 1.3 * uRing;
  if (captured) {
    // the shadow is not flat black (reference clip): faint amber gas spirals in, an inner dashed ring at ~0.78 of the rim
    float rr = length(pc) / 2.6;
    float sa = ang + 2.4 * log(max(rr, 0.05));
    float gas = fbm(vec2(cos(sa), sin(sa)) * 2.2 + vec2(rr * 4.0, 0.0));
    float inner = exp(-pow((rr - 0.78) * 22.0, 2.0)) * smoothstep(0.35, 0.7, fbm(cs * 5.0 + 3.0));
    col += (1.0 - a) * vec3(1.0, 0.62, 0.3) * (smoothstep(0.1, 1.0, rr) * gas * gas * 0.16 + inner * 0.3);
  }
  float halo = exp(-max(impact - 2.6, 0.0) * 0.55) * (captured ? 0.0 : 1.0) * (1.0 - smoothstep(uRB * 0.5, uRB * 0.95, impact)); // fades out before the quad edge
  col += (1.0 - a) * vec3(1.0, 0.55, 0.22) * halo * 0.16;
  if (captured) a = 1.0;
  col = vec3(1.0) - exp(-col * uGain);
  float alpha = clamp(max(a, max(col.r, max(col.g, col.b))), 0.0, 1.0);
  gl_FragColor = vec4(col, alpha);
}`;

type Options = { rs?: number; rb?: number; rin?: number; rout?: number; gain?: number; lite?: boolean };

/** Disk in the world frame (normal near +y), as Nam's galaxy page uses it. `lite` (phones) halves the ray-march steps.
 *  update(camera, seconds, motion): `motion` = 0 keeps Nam's still disk plane; 1 lets the plane precess slowly (one
 *  quaternion turns uN, uE1, uE2 together, so the basis stays orthonormal) and the photon ring breathe a little. */
export function makeBlackHole({ rs = 9, rb = 15, rin = 2.6, rout = 11, gain = 0.95, lite = false }: Options = {}) {
  const uniforms = {
    uTime: { value: 0 },
    uRs: { value: rs },
    uRB: { value: rb },
    uIn: { value: rin },
    uOut: { value: rout },
    uGain: { value: gain },
    uRing: { value: 1 },
    uN: { value: new THREE.Vector3(0, 1, 0) },
    uE1: { value: new THREE.Vector3(1, 0, 0) },
    uE2: { value: new THREE.Vector3(0, 0, 1) },
    uCam: { value: new THREE.Vector3() },
  };
  const material = new THREE.ShaderMaterial({
    uniforms,
    defines: { MAX_STEPS: lite ? 110 : 220, STEP_SCALE: lite ? "2.0" : "1.0" },
    vertexShader: VERT,
    fragmentShader: FRAG,
    transparent: true,
    premultipliedAlpha: true,
    depthWrite: false,
    blending: THREE.NormalBlending,
  });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(2 * rb * rs, 2 * rb * rs), material);
  mesh.frustumCulled = false;
  const wp = new THREE.Vector3(), axis = new THREE.Vector3(), q = new THREE.Quaternion();
  const TILT = 0.1; // radians the disk normal leans while it precesses
  function update(camera: THREE.Camera, seconds: number, motion = 0) {
    mesh.getWorldPosition(wp);
    mesh.quaternion.copy(camera.quaternion);
    uniforms.uCam.value.copy(camera.position).sub(wp);
    uniforms.uTime.value = seconds;
    const a = seconds * 0.035; // one precession turn in ~3 minutes
    axis.set(Math.cos(a), 0, Math.sin(a));
    q.setFromAxisAngle(axis, TILT * motion);
    uniforms.uN.value.set(0, 1, 0).applyQuaternion(q);
    uniforms.uE1.value.set(1, 0, 0).applyQuaternion(q);
    uniforms.uE2.value.set(0, 0, 1).applyQuaternion(q);
    uniforms.uRing.value = 1 + 0.06 * motion * Math.sin(seconds * 0.9);
  }
  return { mesh, update };
}
