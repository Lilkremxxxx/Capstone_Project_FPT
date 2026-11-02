/* Background scenes for the mockups. Each scene mounts into #bg. THREE (r160 global build) and the CSS tokens are read at mount time.
   FinstarBG.mount(name, opts). Scenes: aurora, liquid, nebula, grid, ocean, dust, css (no WebGL). Honour prefers-reduced-motion by freezing after the first frame. */
window.FinstarBG = (function () {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches || /static=1/.test(location.search);
  const css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const col = (hex) => new THREE.Color(hex);
  function renderer(host) {
    const r = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "low-power" });
    r.setPixelRatio(Math.min(devicePixelRatio, 1.5)); r.setSize(innerWidth, innerHeight); host.appendChild(r.domElement);
    r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 0.9;
    return r;
  }
  function loop(step, r) {
    let raf, t0 = performance.now();
    const tick = (t) => { step((t - t0) / 1000); if (!reduce && !document.hidden) raf = requestAnimationFrame(tick); };
    raf = requestAnimationFrame(tick);
    document.addEventListener("visibilitychange", () => { if (!document.hidden && !reduce) raf = requestAnimationFrame(tick); });
    addEventListener("resize", () => { r.setSize(innerWidth, innerHeight); r.onResize && r.onResize(); });
  }
  // gradient equirect environment for PBR glass (no external HDR needed)
  function envFrom(r, stops) {
    const c = document.createElement("canvas"); c.width = 512; c.height = 256; const g = c.getContext("2d");
    const grd = g.createLinearGradient(0, 0, 0, 256); stops.forEach((s, i) => grd.addColorStop(i / (stops.length - 1), s)); g.fillStyle = grd; g.fillRect(0, 0, 512, 256);
    for (let i = 0; i < 6; i++) { g.fillStyle = "rgba(255,255,255," + (0.35 + Math.random() * 0.4) + ")"; g.beginPath(); g.ellipse(60 + i * 80, 40 + (i % 2) * 120, 50, 12, 0, 0, Math.PI * 2); g.fill(); }
    const tex = new THREE.CanvasTexture(c); tex.mapping = THREE.EquirectangularReflectionMapping; tex.colorSpace = THREE.SRGBColorSpace;
    const pm = new THREE.PMREMGenerator(r); const env = pm.fromEquirectangular(tex).texture; tex.dispose(); pm.dispose(); return env;
  }
  const scenes = {};

  // 1. Aurora: full-screen shader, domain-warped noise between 3 brand colours
  scenes.aurora = (host, o) => {
    const r = renderer(host), scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const u = { t: { value: 0 }, res: { value: new THREE.Vector2(innerWidth, innerHeight) }, c1: { value: col(o.c1 || "#1b2a6b") }, c2: { value: col(o.c2 || "#5b2fa8") }, c3: { value: col(o.c3 || "#0e8a7a") }, bg: { value: col(o.bg || css("--bg")) }, speed: { value: o.speed || 0.08 } };
    const m = new THREE.ShaderMaterial({ uniforms: u, vertexShader: "void main(){gl_Position=vec4(position,1.);}", fragmentShader: `
      precision highp float; uniform float t; uniform vec2 res; uniform vec3 c1,c2,c3,bg; uniform float speed;
      vec3 h(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
      float n(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);float a=h(i).x,b=h(i+vec3(1,0,0)).x,c=h(i+vec3(0,1,0)).x,d=h(i+vec3(1,1,0)).x,e=h(i+vec3(0,0,1)).x,g=h(i+vec3(1,0,1)).x,k=h(i+vec3(0,1,1)).x,l=h(i+vec3(1,1,1)).x;
        return mix(mix(mix(a,b,f.x),mix(c,d,f.x),f.y),mix(mix(e,g,f.x),mix(k,l,f.x),f.y),f.z);}
      float fbm(vec3 p){float v=0.,a=.5;for(int i=0;i<5;i++){v+=a*n(p);p*=2.02;a*=.5;}return v;}
      void main(){vec2 uv=gl_FragCoord.xy/res; vec2 p=uv*vec2(res.x/res.y,1.); float tt=t*speed;
        float q=fbm(vec3(p*1.2,tt)); float w=fbm(vec3(p*2.+q*1.5,tt*.7));
        vec3 c=mix(bg,c1,smoothstep(.2,.8,q)); c=mix(c,c2,smoothstep(.35,.9,w)); c=mix(c,c3,pow(smoothstep(.5,1.,fbm(vec3(p*3.-w,tt*.5))),2.)*.8);
        float vig=smoothstep(1.3,.3,length(uv-.5)); c=mix(bg,c,vig*.9+.1); gl_FragColor=vec4(c,1.);}` });
    scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m));
    r.onResize = () => u.res.value.set(innerWidth, innerHeight);
    loop((t) => { u.t.value = t + 40; r.render(scene, cam); }, r);
  };

  // 2. Liquid glass: floating spheres with MeshPhysicalMaterial transmission/ior/iridescence over a gradient env
  scenes.liquid = (host, o) => {
    const r = renderer(host), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, innerWidth / innerHeight, 0.1, 100); cam.position.z = 9;
    scene.background = col(o.bg || css("--bg")); scene.environment = envFrom(r, o.env || ["#5a7bff", "#1a1f3a", "#ff7ad9"]);
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShaderMaterial({ uniforms: { c1: { value: col(o.c1 || "#2b3dff") }, c2: { value: col(o.c2 || "#ff4fd8") }, bg: { value: col(o.bg || css("--bg")) }, t: { value: 0 } }, vertexShader: "varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: "precision highp float;varying vec2 v;uniform vec3 c1,c2,bg;uniform float t;void main(){float a=smoothstep(.6,0.,distance(v,vec2(.3+.05*sin(t*.3),.6)));float b=smoothstep(.55,0.,distance(v,vec2(.75,.3+.05*cos(t*.25))));gl_FragColor=vec4(mix(mix(bg,c1,a*.38),c2,b*.3),1.);}" })); glow.position.z = -12; scene.add(glow);
    const mat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 0, roughness: 0.08, transmission: 1, thickness: 1.2, ior: 1.5, iridescence: o.iridescence ?? 0.6, iridescenceIOR: 1.3, iridescenceThicknessRange: [120, 500], clearcoat: 1, clearcoatRoughness: 0.1, envMapIntensity: 1.2, attenuationColor: col(o.tint || "#cfe0ff"), attenuationDistance: 2.5 });
    const balls = []; const N = o.count || 7;
    for (let i = 0; i < N; i++) { const s = 0.35 + Math.random() * 0.75; const b = new THREE.Mesh(new THREE.SphereGeometry(s, 48, 48), mat); b.position.set((Math.random() - 0.5) * 13, (Math.random() - 0.5) * 7, -2.5 - Math.random() * 2); b.userData = { s, p: Math.random() * 6, v: 0.15 + Math.random() * 0.2 }; scene.add(b); balls.push(b); }
    scene.add(new THREE.AmbientLight(0xffffff, 0.4)); const key = new THREE.DirectionalLight(0xffffff, 1.2); key.position.set(3, 5, 6); scene.add(key);
    let mx = 0, my = 0; addEventListener("pointermove", (e) => { mx = (e.clientX / innerWidth - 0.5); my = (e.clientY / innerHeight - 0.5); });
    r.onResize = () => { cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); };
    loop((t) => { glow.material.uniforms.t.value = t; balls.forEach((b, i) => { b.position.y += Math.sin(t * b.userData.v + b.userData.p) * 0.002; b.position.x += Math.cos(t * b.userData.v * 0.7 + i) * 0.0015; b.rotation.y = t * 0.1; }); cam.position.x += (mx * 0.8 - cam.position.x) * 0.03; cam.position.y += (-my * 0.5 - cam.position.y) * 0.03; cam.lookAt(0, 0, 0); r.render(scene, cam); }, r);
  };

  // 3. Nebula: additive point cloud with slow drift and two tints
  scenes.nebula = (host, o) => {
    const r = renderer(host), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.1, 100); cam.position.z = 6;
    scene.background = col(o.bg || css("--bg")); scene.fog = new THREE.FogExp2(scene.background, 0.08);
    const N = o.count || 2600, pos = new Float32Array(N * 3), colr = new Float32Array(N * 3), c1 = col(o.c1 || "#7c5cff"), c2 = col(o.c2 || "#22d3ee"), c3 = col(o.c3 || "#ff6ab3");
    for (let i = 0; i < N; i++) { const a = Math.random() * Math.PI * 2, rad = Math.pow(Math.random(), 0.6) * 9, z = (Math.random() - 0.5) * 8; pos.set([Math.cos(a) * rad, Math.sin(a) * rad * 0.55 + Math.sin(a * 3) * 0.6, z], i * 3); const c = Math.random() < 0.15 ? c3 : c1.clone().lerp(c2, Math.random()); colr.set([c.r, c.g, c.b], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.BufferAttribute(colr, 3));
    const cv = document.createElement("canvas"); cv.width = cv.height = 64; const cx = cv.getContext("2d"); const gr = cx.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.35, "rgba(255,255,255,0.45)"); gr.addColorStop(1, "rgba(255,255,255,0)"); cx.fillStyle = gr; cx.fillRect(0, 0, 64, 64);
    const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: o.size || 0.22, map: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexColors: true, opacity: 0.85 })); scene.add(pts);
    r.onResize = () => { cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); };
    loop((t) => { pts.rotation.z = t * 0.012; pts.rotation.y = Math.sin(t * 0.05) * 0.15; cam.position.x = Math.sin(t * 0.07) * 0.4; r.render(scene, cam); }, r);
  };

  // 4. Grid: perspective floor grid scrolling toward camera + sparse particles (cyber)
  scenes.grid = (host, o) => {
    const r = renderer(host), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(55, innerWidth / innerHeight, 0.1, 100); cam.position.set(0, 1.6, 6); cam.lookAt(0, 0, -10);
    scene.background = col(o.bg || css("--bg")); scene.fog = new THREE.Fog(scene.background, 4, 26);
    const grid = new THREE.GridHelper(60, 60, col(o.c1 || "#22d3ee"), col(o.c2 || "#0e7490")); grid.material.transparent = true; grid.material.opacity = 0.35; grid.position.y = -1.2; scene.add(grid);
    const grid2 = grid.clone(); grid2.position.y = 5; grid2.material = grid.material.clone(); grid2.material.opacity = 0.12; scene.add(grid2);
    const N = 500, pos = new Float32Array(N * 3); for (let i = 0; i < N; i++) pos.set([(Math.random() - 0.5) * 40, Math.random() * 6 - 1, -Math.random() * 40], i * 3);
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); const pts = new THREE.Points(g, new THREE.PointsMaterial({ color: col(o.c1 || "#22d3ee"), size: 0.05, transparent: true, opacity: 0.8 })); scene.add(pts);
    const horizon = new THREE.Mesh(new THREE.PlaneGeometry(80, 10), new THREE.MeshBasicMaterial({ color: col(o.c1 || "#22d3ee"), transparent: true, opacity: 0.08 })); horizon.position.set(0, 1, -30); scene.add(horizon);
    r.onResize = () => { cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); };
    loop((t) => { grid.position.z = (t * (o.speed || 1.2)) % 1; grid2.position.z = grid.position.z; pts.position.z = (t * 0.6) % 2; r.render(scene, cam); }, r);
  };

  // 5. Ocean: deep caustic shader with light rays
  scenes.ocean = (host, o) => {
    const r = renderer(host), scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const u = { t: { value: 0 }, res: { value: new THREE.Vector2(innerWidth, innerHeight) }, deep: { value: col(o.deep || "#04101f") }, mid: { value: col(o.mid || "#0b3a5c") }, light: { value: col(o.light || "#3ec7d3") } };
    const m = new THREE.ShaderMaterial({ uniforms: u, vertexShader: "void main(){gl_Position=vec4(position,1.);}", fragmentShader: `
      precision highp float; uniform float t; uniform vec2 res; uniform vec3 deep,mid,light;
      float caus(vec2 p,float t){float v=0.;for(int i=1;i<4;i++){float f=float(i);v+=abs(sin(p.x*f*2.+t*.4*f+sin(p.y*f*1.7+t*.3)))/f;}return v;}
      void main(){vec2 uv=gl_FragCoord.xy/res; vec2 p=uv*vec2(res.x/res.y,1.)*3.; float c=caus(p,t); float rays=0.;
        for(int i=0;i<5;i++){float f=float(i);rays+=smoothstep(.02,0.,abs(uv.x-.3-f*.12+ (uv.y-1.)*.35 + sin(t*.2+f)*.02))*(1.-uv.y)*.08;}
        vec3 col=mix(deep,mid,uv.y*.9); col+=light*pow(c*.35,2.)*.45*(uv.y*.8+.2); col+=light*rays; col=mix(deep,col,smoothstep(1.4,.2,length(uv-vec2(.5,.7)))); gl_FragColor=vec4(col,1.);}` });
    scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m)); r.onResize = () => u.res.value.set(innerWidth, innerHeight);
    loop((t) => { u.t.value = t; r.render(scene, cam); }, r);
  };

  // 6. Dust: slow gold/metal particles + a dark vignette (obsidian)
  scenes.dust = (host, o) => {
    const r = renderer(host), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 50); cam.position.z = 8;
    scene.background = col(o.bg || css("--bg"));
    const N = o.count || 900, pos = new Float32Array(N * 3), sz = []; for (let i = 0; i < N; i++) { pos.set([(Math.random() - 0.5) * 20, (Math.random() - 0.5) * 12, (Math.random() - 0.5) * 10], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    const cv = document.createElement("canvas"); cv.width = cv.height = 32; const cx = cv.getContext("2d"); const gr = cx.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)"); cx.fillStyle = gr; cx.fillRect(0, 0, 32, 32);
    const pts = new THREE.Points(g, new THREE.PointsMaterial({ color: col(o.c1 || "#d4af37"), size: 0.07, map: new THREE.CanvasTexture(cv), transparent: true, opacity: 0.7, depthWrite: false, blending: THREE.AdditiveBlending })); scene.add(pts);
    const ring = new THREE.Mesh(new THREE.TorusKnotGeometry(2.2, 0.08, 220, 12, 2, 3), new THREE.MeshPhysicalMaterial({ color: col(o.c1 || "#d4af37"), metalness: 1, roughness: 0.25, envMap: envFrom(r, ["#fff1c2", "#2a2416", "#000"]), envMapIntensity: 1.5 })); ring.position.set(4.5, -1.5, -2); scene.add(ring);
    scene.add(new THREE.AmbientLight(0xffffff, 0.3)); const l = new THREE.PointLight(col(o.c1 || "#d4af37"), 30, 20); l.position.set(2, 3, 4); scene.add(l);
    r.onResize = () => { cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); };
    loop((t) => { pts.rotation.y = t * 0.02; pts.position.y = Math.sin(t * 0.2) * 0.2; ring.rotation.x = t * 0.08; ring.rotation.y = t * 0.12; r.render(scene, cam); }, r);
  };

  // 7. CSS-only scenes (no WebGL): animated mesh gradient blobs. opts.blobs = [{c, x, y, s}]
  scenes.css = (host, o) => {
    host.innerHTML = `<div class="css-bg">${(o.blobs || []).map((b, i) => `<i style="--c:${b.c};--x:${b.x};--y:${b.y};--s:${b.s};--d:${18 + i * 5}s;--dl:${-i * 3}s"></i>`).join("")}${o.noise ? '<b class="noise"></b>' : ""}</div>`;
    const st = document.createElement("style"); st.textContent = `.css-bg{position:absolute;inset:0;overflow:hidden;background:${o.bg || css("--bg")};filter:blur(${o.blur ?? 60}px) saturate(1.2)}.css-bg i{position:absolute;left:var(--x);top:var(--y);width:var(--s);height:var(--s);margin:calc(var(--s)/-2);border-radius:50%;background:radial-gradient(circle at 40% 40%,var(--c),transparent 70%);opacity:${o.opacity ?? 0.85};animation:blob var(--d) ease-in-out infinite alternate var(--dl)}@keyframes blob{to{transform:translate(12vw,-8vh) scale(1.25)}}.noise{position:absolute;inset:0;opacity:.05;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120'%3E%3Cfilter id='n'%3E%3CfeTurbulence baseFrequency='.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");filter:none}@media(prefers-reduced-motion:reduce){.css-bg i{animation:none}}`; document.head.appendChild(st);
  };

  return { mount(name, opts = {}) { const host = document.getElementById("bg"); try { scenes[name](host, opts); } catch (e) { console.warn("bg fallback", e); scenes.css(host, { blobs: [{ c: css("--accent"), x: "20%", y: "30%", s: "60vmax" }, { c: css("--accent-2"), x: "80%", y: "70%", s: "50vmax" }] }); } } };
})();
