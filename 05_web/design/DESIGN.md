# FinSTAR Console — thiết kế đã chốt: T06 Ocean Depth (chốt 2026-10-19)

Mockup gốc: `design/templates/t06-ocean.html` (dùng `shared/base.css`, `shared/core.js`, `shared/bg.js`). Khi làm FE React, áp đúng token này vào `src/app/styles.css` theo cấu trúc 3 lớp glass của Linux-Dashboard.

## Token
```css
:root {
  --font-ui: "Inter", system-ui, sans-serif;
  --font-num: "JetBrains Mono", ui-monospace, monospace;
  --bg: #04101f;                 /* nền sau scene */
  --ink: 226 240 250;            /* chữ chính (RGB triplet) */
  --ink-2: 140 170 192;          /* chữ phụ */
  --accent: #3ec7d3;             /* cyan */
  --accent-2: #6a8cff;           /* xanh tím */
  --up: #2dd4a7;  --down: #ff6b7a;  --flat: #f2c94c;   /* tăng / giảm / tham chiếu-trần-sàn */
  --glass-blur: 24px; --glass-alpha: 0.08; --glass-chrome: 0.12;
  --glass-border: rgb(120 220 240 / 0.18);
  --glass-hi: inset 0 1px 0 rgb(180 240 255 / 0.25);
  --glass-shadow: 0 16px 48px rgb(0 10 30 / 0.6);
  --glass-sheen: 0.14;
  --grid-line: rgba(255,255,255,0.05);
  --radius: 22px; --radius-sm: 12px; --gap: 14px;
  --dur-quick: 150ms; --dur: 320ms; --ease: cubic-bezier(0.2, 0, 0, 1);
}
```
- Nav active: `color-mix(in srgb, var(--accent) 26%, transparent)`.
- Giá trị KPI: gradient chữ `linear-gradient(90deg, #fff, #bdf3ff)`.
- Nút chính: nền gradient accent → accent-2, chữ `#04101f`.
- Treemap: màu diverging theo % (đỏ `--down` ← xám trung tính → xanh `--up`), viền ngoài theo màu ngành, outline `--bg`.

## Lớp glass (như Linux-Dashboard)
| Lớp | Class mockup | Dùng cho | Blur |
|---|---|---|---|
| L1 | (nền trang) | container, không blur | — |
| L2 | `.glass` / `.chrome` | card, sidebar, tape | 24px, saturate 1.4 |
| L3 | popover/sheet | menu, sheet | mạnh hơn, fill 0.7 |
| — | `.flat-card` | lưới 48 mã (không blur, chỉ viền) | 0 |

## Layout
- Desktop: **rail** 72px bên trái, chỉ icon (tooltip tên mục); hover/active có nền accent. Mobile: tab bar dưới.
- Thứ tự nav: Tổng quan · Thị trường · Dự báo · MLOps · Dữ liệu · Pipeline · Quản trị · Bảo mật.
- Trang Tổng quan: tape → page head → 5 KPI → 2 chart watchlist → "Xem thêm 48 mã" (lưới sparkline) → treemap + top biến động/khối ngoại → tin mới + Transformer Ops + Pipeline.

## Nền
`FinstarBG.mount("ocean", { deep: "#04101f", mid: "#0b3a5c", light: "#3ec7d3" })` — shader caustic + tia sáng (xem `shared/bg.js` scene `ocean`). FE React: port thành component nền WebGL như `design/background/GradientBackground.tsx` của Linux-Dashboard, tắt khi người dùng bật "giảm chuyển động"/"giảm trong suốt".

## Motion
- Personality: Corporate/Premium. Vào trang: preset **wave** (`opacity 0 → 1, y 24, rotateX -8°, stagger 45ms, power3.out`, tổng < 500 ms).
- Hover card: `translateY(-2px)` 150 ms; nhấn nút: scale 0.97.
- Ambient: chip "live" pulse 1.8 s; nav active glow sine 2.2 s.
- Tôn trọng `prefers-reduced-motion` và pref giảm chuyển động trong app.

## Chart
- Lightweight Charts: nến `--up`/`--down`, volume 40% opacity, MA20 `--accent`, MA50 `--accent-2`, đường tham chiếu `--flat` nét đứt, giá không thập phân.
- Sparkline SVG 1.6px, fill gradient 35% → 0.
- Font số: JetBrains Mono, tabular-nums.
