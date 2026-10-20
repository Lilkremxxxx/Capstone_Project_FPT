/* FinSTAR Console mockup core: renders the "Tổng quan" page from data/snapshot.json.
   A template sets window.FINSTAR_TEMPLATE = { name, layout, motion, watch:[2 symbols] } before loading this file. */
(function () {
  const T = Object.assign({ name: "Template", layout: "sidebar", motion: "stagger", watch: ["FPT", "HPG"] }, window.FINSTAR_TEMPLATE || {});
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches || /static=1/.test(location.search);
  const css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const rgbVar = (n, a = 1) => `rgba(${css(n).split(/\s+/).join(",")},${a})`;
  const fmt = new Intl.NumberFormat("vi-VN");
  const money = (v) => v >= 1e12 ? (v / 1e12).toFixed(2) + " nghìn tỷ" : v >= 1e9 ? (v / 1e9).toFixed(1) + " tỷ" : v >= 1e6 ? (v / 1e6).toFixed(1) + " tr" : fmt.format(Math.round(v));
  const price = (v) => fmt.format(Math.round(v));
  const pct = (v) => (v > 0 ? "+" : "") + v.toFixed(2) + "%";
  const cls = (v) => (v > 0 ? "up" : v < 0 ? "down" : "flat");
  const arrow = (v) => (v > 0 ? "▲" : v < 0 ? "▼" : "■");
  const SECTOR_COLORS = ["#4f8cff", "#8b6cff", "#2bb5a0", "#f0a04b", "#e4567a", "#38bdf8", "#a3e635", "#f59e0b", "#c084fc", "#94a3b8"];
  const ICONS = {
    home: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></svg>',
    chart: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 19V5M4 19h16"/><path d="M8 15l3-4 3 2 5-6"/></svg>',
    brain: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 4a4 4 0 0 0-4 4v1a3 3 0 0 0-2 5 3 3 0 0 0 2 5h8a3 3 0 0 0 2-5 3 3 0 0 0-2-5V8a4 4 0 0 0-4-4z"/><path d="M12 4v15"/></svg>',
    ops: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4M7 10l2 2 4-4"/></svg>',
    db: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/></svg>',
    pipe: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="5" cy="12" r="2"/><circle cx="19" cy="6" r="2"/><circle cx="19" cy="18" r="2"/><path d="M7 12h4a2 2 0 0 0 2-2V8a2 2 0 0 1 2-2h2M7 12h4a2 2 0 0 1 2 2v2a2 2 0 0 0 2 2h2"/></svg>',
    shield: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/></svg>',
    key: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="8" cy="14" r="4"/><path d="M11 11l9-9M16 6l3 3M14 8l3 3"/></svg>',
    search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
  };
  const NAV = [["Tổng quan", "home", true], ["Thị trường", "chart"], ["Dự báo", "brain"], ["MLOps", "ops"], ["Dữ liệu", "db"], ["Pipeline", "pipe"], ["Quản trị", "shield"], ["Bảo mật", "key"]];

  function spark(values, { w = 120, h = 34, color, fill = true } = {}) {
    const min = Math.min(...values), max = Math.max(...values), span = max - min || 1;
    const pts = values.map((v, i) => [(i / (values.length - 1)) * w, h - 2 - ((v - min) / span) * (h - 4)]);
    const d = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" ");
    const id = "g" + Math.random().toString(36).slice(2, 8);
    return `<svg class="spark" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" aria-hidden="true">
      <defs><linearGradient id="${id}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="${color}" stop-opacity="0.35"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></linearGradient></defs>
      ${fill ? `<path d="${d} L${w} ${h} L0 ${h} Z" fill="url(#${id})"/>` : ""}<path d="${d}" fill="none" stroke="${color}" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>`;
  }

  // squarified treemap (Bruls et al.) — small, dependency-free
  function squarify(items, x, y, w, h) {
    const total = items.reduce((s, i) => s + i.value, 0); const out = []; let row = [], rest = items.slice();
    const worst = (r, side) => { const s = r.reduce((a, b) => a + b.area, 0); const mx = Math.max(...r.map(i => i.area)), mn = Math.min(...r.map(i => i.area)); return Math.max((side * side * mx) / (s * s), (s * s) / (side * side * mn)); };
    items.forEach(i => i.area = (i.value / total) * w * h);
    const layout = (r, X, Y, W, H) => { const s = r.reduce((a, b) => a + b.area, 0); if (W >= H) { const cw = s / H; let cy = Y; r.forEach(i => { const ch = i.area / cw; out.push({ ...i, x: X, y: cy, w: cw, h: ch }); cy += ch; }); return [X + cw, Y, W - cw, H]; } const chh = s / W; let cx = X; r.forEach(i => { const cw = i.area / chh; out.push({ ...i, x: cx, y: Y, w: cw, h: chh }); cx += cw; }); return [X, Y + chh, W, H - chh]; };
    let X = x, Y = y, W = w, H = h;
    while (rest.length) { const i = rest[0]; const side = Math.min(W, H); if (!row.length || worst(row.concat(i), side) <= worst(row, side)) { row.push(i); rest.shift(); } else { [X, Y, W, H] = layout(row, X, Y, W, H); row = []; } }
    if (row.length) layout(row, X, Y, W, H);
    return out;
  }

  function heat(p) { // diverging: down red ← neutral → up green, by |pct| up to 4%
    const t = Math.max(-1, Math.min(1, p / 4));
    const mix = (a, b, k) => a.map((c, i) => Math.round(c + (b[i] - c) * k));
    const neutral = [60, 66, 86], up = [38, 166, 154], down = [239, 83, 80];
    const c = t >= 0 ? mix(neutral, up, t) : mix(neutral, down, -t);
    return `rgb(${c.join(",")})`;
  }

  async function main() {
    const data = await (await fetch("data/snapshot.json")).json();
    const stocks = data.stocks; const bySym = Object.fromEntries(stocks.map(s => [s.symbol, s]));
    const vni = data.vnindex; const vLast = vni.at(-1).v, vPrev = vni.at(-2).v, vPct = (vLast / vPrev - 1) * 100;
    const sectorKeys = Object.keys(data.sectors); const secColor = Object.fromEntries(sectorKeys.map((k, i) => [k, SECTOR_COLORS[i % SECTOR_COLORS.length]]));
    document.body.classList.add("layout-" + T.layout, "motion-" + T.motion);

    const tape = [{ b: "VN-Index", v: vLast.toFixed(2), p: vPct }, { b: "Độ rộng", v: `${data.breadth.up}▲ ${data.breadth.down}▼ ${data.breadth.flat}■`, p: 0 }, { b: "USD/VND", v: fmt.format(data.macro.usdvnd_vcb_sell), p: 0 }, { b: "Brent", v: data.macro.brent.toFixed(1), p: 0 }, { b: "DXY", v: data.macro.dxy.toFixed(2), p: 0 }]
      .concat(stocks.map(s => ({ b: s.symbol, v: price(s.close), p: s.pct })));
    const tapeHtml = tape.map(t => `<span class="tape-item"><b>${t.b}</b><span class="num">${t.v}</span>${t.p ? `<span class="num ${cls(t.p)}">${arrow(t.p)} ${pct(t.p)}</span>` : ""}</span>`).join("");

    const sorted = stocks.slice().sort((a, b) => b.pct - a.pct);
    const gain = sorted.slice(0, 5), lose = sorted.slice(-5).reverse();
    const fBuy = stocks.filter(s => s.foreign_net_val > 0).sort((a, b) => b.foreign_net_val - a.foreign_net_val).slice(0, 4);
    const fSell = stocks.filter(s => s.foreign_net_val < 0).sort((a, b) => a.foreign_net_val - b.foreign_net_val).slice(0, 4);
    const run = data.mlops_demo.runs, running = run.find(r => r.status === "running"), best = run.filter(r => r.mcc != null).sort((a, b) => b.mcc - a.mcc)[0];

    const kpi = (label, value, delta, dcls, sparkVals, color) => `<div class="kpi glass hover" data-anim><div class="label">${label}</div><div class="value num">${value}</div>${delta ? `<div class="delta ${dcls}">${delta}</div>` : ""}${sparkVals ? spark(sparkVals, { color }) : ""}</div>`;
    const up = css("--up"), down = css("--down"), accent = css("--accent");

    document.getElementById("app").innerHTML = `
    <div class="shell">
      <aside class="nav chrome" data-anim-nav>
        <div class="nav-logo"><i></i><span>FinSTAR</span></div>
        <ul class="nav-list">${NAV.map(([l, i, a]) => `<li><a class="nav-item${a ? " active" : ""}" href="#">${ICONS[i]}<span class="nav-label">${l}</span></a></li>`).join("")}</ul>
        <div class="nav-foot"><div class="nav-user"><span class="avatar">NB</span><div><div style="font-weight:600">nhatbang</div><div class="muted" style="font-size:11px">owner · minipc</div></div></div></div>
      </aside>
      <main>
        <div class="tape chrome" data-anim><div class="tape-track">${tapeHtml}${tapeHtml}</div></div>
        <header class="page-head" data-anim>
          <div><h1>Tổng quan</h1><div class="sub muted">Phiên ${new Date(data.as_of).toLocaleDateString("vi-VN", { weekday: "long", day: "2-digit", month: "2-digit", year: "numeric" })} · 48 mã HOSE · <span class="chip live">Intraday 1m</span></div></div>
          <div class="head-actions"><div class="search glass">${ICONS.search}<span>Tìm mã, tin, run…</span><kbd class="muted" style="margin-left:auto;font-size:11px">⌘K</kbd></div><button class="btn btn-primary">+ Theo dõi</button></div>
        </header>
        <section class="kpis">
          ${kpi("VN-Index", vLast.toFixed(2), `${arrow(vPct)} ${pct(vPct)}`, cls(vPct), vni.slice(-30).map(v => v.v), vPct >= 0 ? up : down)}
          ${kpi("Độ rộng 48 mã", `<span class="up">${data.breadth.up}</span> / <span class="down">${data.breadth.down}</span> / <span class="flat">${data.breadth.flat}</span>`, "tăng / giảm / đứng", "muted")}
          ${kpi("GTGD 48 mã", money(data.breadth.total_value), "VND, khớp lệnh", "muted", stocks.slice(0, 1)[0].candles.slice(-30).map(c => c.v), accent)}
          ${kpi("Khối ngoại ròng", money(Math.abs(data.breadth.foreign_net)), (data.breadth.foreign_net >= 0 ? "▲ mua ròng" : "▼ bán ròng"), cls(data.breadth.foreign_net), null)}
          ${kpi("Model tốt nhất", `MCC ${best.mcc.toFixed(3)}`, `${best.name} · IC ${best.ic}`, "muted", running.loss, css("--accent-2"))}
        </section>
        <section class="watch">
          ${T.watch.map((sym, i) => watchCard(bySym[sym], i)).join("")}
        </section>
        <div class="watch-more" data-anim><button class="btn btn-ghost glass" id="more">Xem thêm 48 mã <span class="muted" id="more-count">▾</span></button></div>
        <section class="grid48" id="grid48" hidden>
          ${stocks.map(s => `<button class="mini flat-card" data-sym="${s.symbol}" data-anim-grid><div class="row"><span class="sym">${s.symbol}</span><span class="num ${cls(s.pct)}">${pct(s.pct)}</span></div><div class="sec">${data.sectors[s.sector]}</div>${spark(s.spark, { color: s.pct >= 0 ? up : down })}<div class="row"><span class="num">${price(s.close)}</span><span class="muted" style="font-size:11px">${money(s.value)}</span></div></button>`).join("")}
        </section>
        <section class="row2">
          <div class="card glass" data-anim><div class="card-head"><h2>Bản đồ nhiệt theo ngành</h2><span class="hint muted">kích thước = vốn hóa · màu = % thay đổi</span></div><div class="treemap" id="treemap"></div><div class="tm-legend">${sectorKeys.map(k => `<span><i style="background:${secColor[k]}"></i>${data.sectors[k]}</span>`).join("")}</div></div>
          <div class="card glass" data-anim><div class="card-head"><h2>Top biến động</h2><span class="chip">phiên ${data.as_of.slice(5).split("-").reverse().join("/")}</span></div>
            <div class="movers"><div><h3>Tăng mạnh</h3>${gain.map(s => `<div class="mv"><b>${s.symbol}</b><span class="num up">${pct(s.pct)}</span></div>`).join("")}</div><div><h3>Giảm mạnh</h3>${lose.map(s => `<div class="mv"><b>${s.symbol}</b><span class="num down">${pct(s.pct)}</span></div>`).join("")}</div></div>
            <div class="card-head" style="margin-top:6px"><h2>Khối ngoại</h2></div>
            <div class="movers"><div><h3>Mua ròng</h3>${fBuy.map(s => `<div class="mv"><b>${s.symbol}</b><span class="num up">${money(s.foreign_net_val)}</span></div>`).join("")}</div><div><h3>Bán ròng</h3>${fSell.map(s => `<div class="mv"><b>${s.symbol}</b><span class="num down">${money(-s.foreign_net_val)}</span></div>`).join("")}</div></div>
          </div>
        </section>
        <section class="row3">
          <div class="card glass" data-anim><div class="card-head"><h2>Tin mới (48 mã)</h2><span class="hint muted">news.news_articles_daily</span></div>${data.news.slice(0, 6).map(n => `<div class="news-item"><span class="t">${n.ticker}</span><div><div class="title">${n.title}</div><div class="src">${n.source || ""} · ${n.catalyst || "—"} · ${(n.time || "").slice(0, 10)}</div></div></div>`).join("")}</div>
          <div class="card glass" data-anim><div class="card-head"><h2>Transformer Ops</h2><span class="chip live">đang train</span></div>
            <div class="run"><div class="r"><b>${running.name}</b><span class="muted">${running.machine}</span></div><div class="r"><span class="muted">${running.encoder}</span><span class="num">epoch ${running.epoch}/${running.epochs}</span></div><div class="bar"><i data-width="${(running.epoch / running.epochs) * 100}%"></i></div>
            <svg class="loss" viewBox="0 0 200 56" preserveAspectRatio="none" aria-label="loss">${spark(running.loss, { w: 200, h: 56, color: css("--accent-2") }).replace(/<svg[^>]*>|<\/svg>/g, "")}</svg>
            ${run.filter(r => r.status === "done").map(r => `<div class="r"><span>${r.name} <span class="muted">· ${r.encoder}</span></span><span class="num">MCC ${r.mcc.toFixed(3)} · IC ${r.ic}</span></div>`).join("")}</div></div>
          <div class="card glass" data-anim><div class="card-head"><h2>Pipeline dữ liệu</h2><span class="chip up">OK 18:01</span></div>
            <div class="steps">${data.pipeline_demo.steps.map(s => `<span class="step" title="${s}"></span>`).join("")}</div>
            <div class="run">${data.pipeline_demo.steps.slice(0, 5).map((s, i) => `<div class="r"><span class="muted">${s}</span><span class="num up">✓ ${[182, 14, 1.5, 9, 3][i]}s</span></div>`).join("")}<div class="r"><span class="muted">Timer tiếp theo</span><span class="num">auto-crawl@news 21:00</span></div><div class="r"><span class="muted">Backup fin_cap</span><span class="num">4h · 7 bản</span></div></div></div>
        </section>
      </main>
    </div>`;

    function watchCard(s, i) {
      return `<div class="card glass" data-anim data-watch="${i}"><div class="watch-head"><span class="sym">${s.symbol}</span><span class="price num ${cls(s.pct)}">${price(s.close)}</span><span class="chip ${cls(s.pct)} num">${arrow(s.pct)} ${pct(s.pct)}</span><div class="meta num"><span>Trần ${price(s.ceiling)}</span><span>TC ${price(s.ref)}</span><span>Sàn ${price(s.floor)}</span><span>KL ${money(s.volume)}</span></div></div>
        <div class="card-head"><div class="tf"><button>1m</button><button>5m</button><button>15m</button><button class="active">1D</button><button>1W</button></div><span class="hint muted">${data.sectors[s.sector]} · vốn hóa ${money(s.market_cap)}</span></div>
        <div class="chart"><div id="chart-${i}"></div></div></div>`;
    }

    // charts (lightweight-charts v4)
    const charts = [];
    function mountChart(i, s) {
      const el = document.getElementById("chart-" + i); el.innerHTML = "";
      const chart = LightweightCharts.createChart(el, {
        layout: { background: { type: "solid", color: "transparent" }, textColor: rgbVar("--ink-2"), fontFamily: css("--font-num") || "monospace" },
        grid: { vertLines: { color: css("--grid-line") || "rgba(255,255,255,0.05)" }, horzLines: { color: css("--grid-line") || "rgba(255,255,255,0.05)" } },
        rightPriceScale: { borderVisible: false }, timeScale: { borderVisible: false, timeVisible: false },
        crosshair: { mode: 0 }, handleScroll: true, handleScale: true, autoSize: true,
      });
      const pf = { type: "price", precision: 0, minMove: 1 };
      const candles = chart.addCandlestickSeries({ upColor: up, downColor: down, borderVisible: false, wickUpColor: up, wickDownColor: down, priceFormat: pf });
      candles.setData(s.candles.map(c => ({ time: c.t, open: c.o, high: c.h, low: c.l, close: c.c })));
      const vol = chart.addHistogramSeries({ priceFormat: { type: "volume" }, priceScaleId: "" });
      vol.priceScale().applyOptions({ scaleMargins: { top: 0.78, bottom: 0 } });
      vol.setData(s.candles.map(c => ({ time: c.t, value: c.v, color: c.c >= c.o ? up + "66" : down + "66" })));
      const ma = (n) => s.candles.map((c, k, a) => k < n - 1 ? null : { time: c.t, value: a.slice(k - n + 1, k + 1).reduce((x, y) => x + y.c, 0) / n }).filter(Boolean);
      chart.addLineSeries({ color: accent, lineWidth: 1.5, priceLineVisible: false, lastValueVisible: false, priceFormat: pf }).setData(ma(20));
      chart.addLineSeries({ color: css("--accent-2"), lineWidth: 1.5, priceLineVisible: false, lastValueVisible: false, priceFormat: pf }).setData(ma(50));
      candles.createPriceLine({ price: s.ref, color: css("--flat"), lineWidth: 1, lineStyle: 2, title: "TC" });
      chart.timeScale().setVisibleLogicalRange({ from: s.candles.length - 60, to: s.candles.length + 2 });
      charts[i] = chart;
    }
    T.watch.forEach((sym, i) => mountChart(i, bySym[sym]));

    // treemap
    const tm = document.getElementById("treemap");
    const drawTreemap = () => {
      const W = tm.clientWidth, H = tm.clientHeight || 300; tm.innerHTML = "";
      const groups = sectorKeys.map(k => ({ key: k, value: stocks.filter(s => s.sector === k).reduce((a, s) => a + s.market_cap, 0), items: stocks.filter(s => s.sector === k) })).filter(g => g.value > 0).sort((a, b) => b.value - a.value);
      squarify(groups, 0, 0, W, H).forEach(g => {
        const cells = squarify(g.items.map(s => ({ ...s, value: s.market_cap || 1 })).sort((a, b) => b.value - a.value), g.x + 1, g.y + 1, Math.max(g.w - 2, 1), Math.max(g.h - 2, 1));
        cells.forEach(c => { const d = document.createElement("div"); d.className = "tm-cell"; d.style.cssText = `left:${c.x}px;top:${c.y}px;width:${c.w}px;height:${c.h}px;background:${heat(c.pct)};box-shadow:inset 0 0 0 2px ${secColor[g.key]}55`; d.title = `${c.symbol} ${pct(c.pct)} · ${money(c.market_cap)}`; if (c.w > 46 && c.h > 30) d.innerHTML = `<b>${c.symbol}</b><small class="num">${pct(c.pct)}</small>`; tm.appendChild(d); });
      });
    };
    drawTreemap(); new ResizeObserver(drawTreemap).observe(tm);

    // interactions
    const grid = document.getElementById("grid48"), more = document.getElementById("more");
    more.addEventListener("click", () => {
      const open = grid.hasAttribute("hidden");
      if (open) { grid.removeAttribute("hidden"); more.firstChild.textContent = "Thu gọn "; animateGrid(); } else { grid.setAttribute("hidden", ""); more.firstChild.textContent = "Xem thêm 48 mã "; }
    });
    grid.addEventListener("click", (e) => { const b = e.target.closest(".mini"); if (!b) return; const s = bySym[b.dataset.sym]; const card = document.querySelector('[data-watch="0"]'); card.outerHTML = watchCard(s, 0); mountChart(0, s); window.FinstarMotion && FinstarMotion.swapIn && FinstarMotion.swapIn(document.querySelector('[data-watch="0"]')); });
    document.querySelectorAll(".bar i").forEach(b => requestAnimationFrame(() => (b.style.width = b.dataset.width)));

    // motion presets (GSAP) — personality: Corporate/Premium per template; stagger budget < 500ms
    const M = window.FinstarMotion = {};
    const items = [...document.querySelectorAll("[data-anim]")];
    function animateGrid() { if (reduce || !window.gsap) return; gsap.from("[data-anim-grid]", { opacity: 0, y: 10, scale: 0.96, duration: 0.35, stagger: { each: 0.012, grid: "auto", from: "start" }, ease: "power3.out", clearProps: "transform" }); }
    M.swapIn = (el) => { if (reduce || !window.gsap) return; gsap.from(el, { opacity: 0, scale: 0.98, duration: 0.35, ease: "power3.out", clearProps: "all" }); };
    if (!reduce && window.gsap) {
      gsap.from("[data-anim-nav]", { x: -16, opacity: 0, duration: 0.5, ease: "power3.out", clearProps: "all" });
      const presets = {
        stagger: () => gsap.from(items, { opacity: 0, y: 18, scale: 0.97, duration: 0.45, stagger: 0.05, ease: "back.out(1.4)", clearProps: "transform,opacity" }),
        fade: () => gsap.from(items, { opacity: 0, y: 10, duration: 0.5, stagger: 0.04, ease: "power2.out", clearProps: "all" }),
        reveal: () => gsap.from(items, { opacity: 0, clipPath: "inset(0 0 100% 0 round 18px)", duration: 0.6, stagger: 0.06, ease: "power4.out", clearProps: "all" }),
        wave: () => gsap.from(items, { opacity: 0, y: 24, rotateX: -8, transformOrigin: "50% 0", duration: 0.55, stagger: { each: 0.045, ease: "sine.inOut" }, ease: "power3.out", clearProps: "all" }),
        minimal: () => gsap.from(items, { opacity: 0, duration: 0.3, stagger: 0.02, ease: "power1.out", clearProps: "all" }),
        drift: () => gsap.from(items, { opacity: 0, y: 30, duration: 0.8, stagger: 0.05, ease: "expo.out", clearProps: "all" }),
        scan: () => { gsap.from(items, { opacity: 0, x: -12, duration: 0.35, stagger: 0.035, ease: "power2.out", clearProps: "all" }); gsap.fromTo(".page-head h1", { backgroundPositionX: "200%" }, { backgroundPositionX: "0%", duration: 1.1, ease: "power2.out" }); },
        parallax: () => { gsap.from(items, { opacity: 0, y: 20, scale: 0.98, duration: 0.5, stagger: 0.045, ease: "power3.out", clearProps: "all" }); document.addEventListener("pointermove", (e) => { const dx = (e.clientX / innerWidth - 0.5), dy = (e.clientY / innerHeight - 0.5); gsap.to(".watch .card", { x: dx * 6, y: dy * 6, duration: 0.8, ease: "power2.out", overwrite: "auto" }); }); },
        flip: () => gsap.from(items, { opacity: 0, rotateY: -10, x: -10, transformPerspective: 800, duration: 0.5, stagger: 0.045, ease: "power3.out", clearProps: "all" }),
        ticker: () => { gsap.from(items, { opacity: 0, y: 8, duration: 0.3, stagger: 0.03, ease: "power2.out", clearProps: "all" }); document.querySelectorAll(".kpi .value").forEach(el => { const t = el.textContent.match(/^[\d.,]+$/) ? parseFloat(el.textContent.replace(/\./g, "").replace(",", ".")) : null; if (t == null) return; const o = { v: 0 }; gsap.to(o, { v: t, duration: 0.9, ease: "power3.out", onUpdate: () => (el.textContent = el.textContent.includes(".") && t < 10000 ? o.v.toFixed(2) : fmt.format(Math.round(o.v))) }); }); },
      };
      (presets[T.motion] || presets.stagger)();
      // ambient: slow breathing glow on the active nav + live chips (ambient layer, sine ease)
      gsap.to(".nav-item.active", { boxShadow: "inset 0 0 0 1px " + accent + "aa, 0 0 24px " + accent + "33", duration: 2.2, yoyo: true, repeat: -1, ease: "sine.inOut" });
    }
    document.title = `${T.name} · FinSTAR Console`;
  }
  main().catch(e => { document.getElementById("app").innerHTML = `<pre style="padding:24px">${e.stack}</pre>`; });
})();
