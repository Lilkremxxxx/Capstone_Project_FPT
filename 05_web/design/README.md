# Thiết kế FinSTAR Console — Phase 0: chọn template

## Xem
- Chạy server tĩnh (đang chạy nền từ phiên 19/10/2026): `cd UI_UX/design/templates && python3 -m http.server 5181 --bind 0.0.0.0`
- Trên minipc: http://127.0.0.1:5181/ · qua Tailscale: http://100.82.138.69:5181/
- `index.html` = gallery 10 template (thumbnail + mô tả) · `view.html?t=t01-aurora` = trình xem có thanh chuyển (← → hoặc phím 1–0, H ẩn thanh).
- Thêm `?static=1` vào URL template để tắt motion (dùng khi chụp ảnh).

## Cấu trúc
- `templates/shared/base.css` — token mặc định + layout (sidebar / topbar / floating / rail) + glass 2 lớp (`.glass` card, `.chrome` nav/tape) + `.flat-card` không blur cho lưới 48 mã.
- `templates/shared/core.js` — render trang Tổng quan từ `data/snapshot.json`: ticker tape, 5 KPI, 2 chart watchlist (Lightweight Charts: nến + volume + MA20/50 + đường tham chiếu), nút "Xem thêm 48 mã" (sparkline SVG, click đổi chart), treemap ngành (squarify, màu diverging theo %), top tăng/giảm, khối ngoại, tin mới, card Transformer Ops (demo), card Pipeline (demo). Motion preset GSAP theo `FINSTAR_TEMPLATE.motion`, tôn trọng `prefers-reduced-motion`.
- `templates/shared/bg.js` — nền: `aurora` (shader fbm), `liquid` (MeshPhysicalMaterial transmission/ior/iridescence + env map tự sinh), `nebula` (points additive), `grid` (lưới perspective), `ocean` (caustic shader), `dust` (bụi vàng + torus kim loại), `css` (blob gradient, không WebGL).
- `templates/tNN-*.html` — mỗi template chỉ gồm: link font, `:root` token, vài dòng CSS riêng, `FINSTAR_TEMPLATE` (layout, motion, 2 mã watchlist) và lệnh `FinstarBG.mount(...)`.
- `templates/data/snapshot.json` — xuất chỉ đọc từ `fin_cap` (`finstar.ohlcv_daily` 90 phiên gần nhất, `macro_series.vnindex`, `news.news_articles_daily`), đơn vị VND. Khối `mlops_demo` và `pipeline_demo` là số giả để minh họa.
- `templates/thumbs/` — ảnh chụp headless Chrome 1440×900.

## 10 template
| # | File | Nền | Glass | Layout | Motion | Font |
|---|---|---|---|---|---|---|
| 01 | t01-aurora | shader aurora tím-xanh | blur 24 / α .10 | sidebar | stagger back.out | Inter |
| 02 | t02-frost | CSS bokeh sáng | blur 30 / α .50 | sidebar | fade-up | Inter |
| 03 | t03-neon | lưới 3D xanh lá, chấm | blur 14 / α .035 | topbar | ticker + đếm số | Space Grotesk |
| 04 | t04-liquid | cầu kính PBR | blur 34 / α .12 | floating | parallax chuột | Inter |
| 05 | t05-obsidian | bụi vàng + torus | blur 20 / α .05 | topbar | reveal clip | Manrope |
| 06 | t06-ocean | caustic + tia sáng | blur 24 / α .08 | rail (icon) | wave | Inter |
| 07 | t07-sunset | shader cam-hồng-tím | blur 28 / α .14 | sidebar, bento lệch | flip 3D | Plus Jakarta Sans |
| 08 | t08-mono | CSS noise xám | blur 10 / α .05 | sidebar | minimal | IBM Plex |
| 09 | t09-cyber | lưới 3D cyan + particle | blur 18 / α .06, góc vát | topbar | scan | Rajdhani |
| 10 | t10-nebula | particle tinh vân | blur 26 / α .09 | sidebar, chart full-bleed | drift + lift | Sora |

## Sau khi chốt
Ghi bộ token đã chọn (có thể ghép nền/layout/motion từ các bản khác nhau) vào `design/DESIGN.md`; FE React (Phase 1) áp token vào `src/app/styles.css` theo đúng cấu trúc 3 lớp glass của Linux-Dashboard.
