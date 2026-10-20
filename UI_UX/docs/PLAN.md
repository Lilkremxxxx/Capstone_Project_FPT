# FinSTAR Console — website quản lý Capstone (FE + BE trong `FPT_Capstone/UI_UX`)

## 1. Bối cảnh (những gì đã xác minh)

**Dự án FinSTAR**: dự báo 5 phiên (hướng UP/DOWN/FLAT + excess return) cho 48 mã HOSE, kèm lời giải thích tiếng Việt, bằng transformer 2 head (Qwen2.5-1.5B + LoRA, head 1 = phân loại/hồi quy, head 2 = sinh `explanation_vi`). Minipc (máy này: 4 nhân, 11 GB RAM, còn ~2.8 GB, không GPU, 645 GB đĩa trống) chạy DB + pipeline dữ liệu. 4 máy GPU (PC1, PC2, laptop 4060, laptop 3050) train model theo `WORK_SPLIT_V2.md`.

**Đã có, dùng lại được:**
- DB `fin_cap` (Postgres 15 + pgvector, Docker container `postgres`, bind `127.0.0.1:5432` và Tailscale `100.82.138.69:5432`). Bảng chính:
  - `finstar.ohlcv_daily` (48 mã, 2020-01-02 → 2026-10-19, đơn vị **VND**, 45 cột: OHLCV, trần/sàn/tham chiếu, khối ngoại, sổ lệnh, market cap) — cập nhật tự động mỗi ngày 18:00/20:00 từ Vietcap + SSI. **Đây là bảng nến ngày chính thức.** `public.stock_ohlc` / `stock_prices_vnstock` là bảng cũ (đơn vị nghìn VND, 29 mã) → không dùng.
  - `finstar.features_explain` (rsi14, macd_h, pctb, obv20…), `finstar.features_daily` (21 feature), `finstar.labels`, `finstar.annual_summary`, `finstar.dim_stock`, `finstar.macro_daily/macro_series/macro_events`.
  - `finstar_gt.ground_truth_final` (79,676 dòng × 120 cột): `label_direction`, `excess_return_5d`, `explanation_vi`, `fact_sheet_vi`, `gt_{ohlcv,market,news,bctc,sector,esg,memory}_vi`, `facts_all_json`, `split` (train/val/test/embargo).
  - `news.news_articles` (20,764 bài, `is_useful`, `catalyst_type`, tóm tắt vi/en), `news.news_embeddings` (vector 768), `news.news_media_attention`.
  - `esg.esg_features_report_level_v32`, `esg.esg_daily_asof_*`.
- `Stock_universe.json`: 48 mã chia 10 nhóm ngành.
- Pipeline `finstar/daily.py` ghi `finstar/logs/run_status.json`; systemd timer `auto-crawl@{ohlcv,news,bctc,bctn}`; backup `pg_dump` 4 giờ/lần.
- `WORK_SPLIT_V2.md` §5 chốt chuẩn đầu ra mọi model: `preds_<name>.parquet` với cột `sample_id, p_flat, p_down, p_up, pred_excess, explanation`; chấm MCC, macro-F1, IC + bootstrap. **Tab MLOps được thiết kế để nhận đúng artifact này.**
- **Linux-Dashboard** (`/home/nhatbang/Linux-Dashboard`): FastAPI 0.143 + SQLAlchemy 2 async + asyncpg + Alembic + PyJWT + pwdlib/argon2, React 18 + Vite 6 + TS + Tailwind 3 + shadcn-style + TanStack Query + framer-motion + three.js nền; hệ glass token 3 lớp (`frontend/src/app/styles.css`); DB viewer (`backend/app/modules/system/databases.py`, `frontend/src/modules/system/components/{DatabasesTab,TableSheet}.tsx`); auth đầy đủ (`backend/app/modules/auth/*`, `frontend/src/modules/auth/*`); deploy = 1 uvicorn user-unit + Cloudflare tunnel + `update.sh`.
- Intraday: **vnstock 4.0.2 (nguồn VCI, không cần API key) đã test được** `Quote("FPT","VCI").history(interval="1m")` → 511 nến/3 ngày, `interval="5m"`, và `intraday()` tick khớp lệnh. Giới hạn community: 1m lùi 180 ngày, 5m lùi 365 ngày, nghỉ 1 s giữa query, ≤20,000 nến/query. Giá trả về **nghìn VND** → phải ×1000 khi lưu.

**Chưa có**: code model, checkpoint, API, frontend (`UI_UX/` trống). Không plan gì import code model.

**Quyết định người dùng đã chốt (19/10/2026):** 10 mockup 1 màn hình Dashboard để chọn style; PC đẩy kết quả qua HTTP có token; cần intraday 1m/5m; tài khoản nhóm capstone, admin duyệt; Google login hook sẵn nhưng chưa bật.

## 2. Kiến trúc tổng

```
UI_UX/
├── BE/                    FastAPI (uv, Python 3.12+), mirror cấu trúc Linux-Dashboard/backend
│   ├── app/{main.py, api/, core/, db/, modules/, workers/, spa.py}
│   ├── alembic/           chỉ quản lý DB finstar_app
│   ├── clients/finstar_push.py   script nhỏ cho PC đẩy kết quả (requests, không secret DB)
│   └── tests/
├── FE/                    React 18 + Vite + TS, mirror Linux-Dashboard/frontend
│   └── src/{app/, modules/, components/ui/, design/, shared/}
├── design/
│   ├── templates/         10 mockup HTML tĩnh (Phase 0), dùng chung data JSON thật
│   └── DESIGN.md          token đã chốt sau khi chọn
├── deploy/                systemd user units, update.sh, install.sh, production.env.example
└── docs/                  PLAN, API contract MLOps, runbook
```

**Database**: không ghi gì vào `fin_cap`. Tạo DB mới `finstar_app` (cùng container) cho user/session/watchlist/mlops/intraday, migrate bằng Alembic. Đọc `fin_cap` qua role read-only `fin_read` (LOGIN) — lấy phần "shared read role" của `Data_GroundTruth/db_ops/roles.sql`, **không** chạy phần đổi owner schema. Backend kết nối `127.0.0.1:5432` (cùng máy), không dùng IP Tailscale trong `.env`.

Schema trong `finstar_app`:
- `app`: users, refresh_sessions, user_preferences, watchlists, watchlist_items, audit_log, api_tokens (cho PC), google_sub (cột sẵn, chưa dùng).
- `market`: `intraday_bars` (symbol, ts, interval 1m/5m, OHLCV VND, PK symbol+interval+ts), `last_quotes` (symbol, price, change, pct, volume, updated_at), `intraday_sync_state`.
- `mlops`: `machines` (name, gpu, last_heartbeat, status), `experiments` (direction T0/T1+/T3a/T3b/T4, encoder, note), `runs` (experiment_id, machine, status queued/running/done/failed, params_count, vram_gb, train_seconds, config_json, started/finished), `run_events` (epoch, step, loss, val_mcc…, ts — nguồn cho biểu đồ live), `run_artifacts` (kind preds/checkpoint_meta/log, path, sha256, rows), `run_metrics` (split, mcc, macro_f1, ic, ci_low, ci_high, computed_by server), `predictions` (run_id, sample_id, ticker, date, p_flat, p_down, p_up, pred_excess, explanation; index run_id+ticker+date).

**Port**: backend dev `127.0.0.1:8945`, prod `127.0.0.1:8940`, Vite dev `5180` (8001/8010/8080/8081/8765/8787/8920/8930/9000/9001/3000/5173 đã bị chiếm). Prod: 1 uvicorn serve cả API + `FE/dist` (như LD `spa.py`), tunnel Cloudflare hostname mới (bạn chọn tên, ví dụ `finstar.lilkremxxx.pp.ua`).

**Worker intraday** = process riêng (`python -m app.workers.intraday`, unit `finstar-console-worker.service`, MemoryMax 600M) để pandas/vnstock không phình process API:
- Giờ HOSE Thứ 2–6: 09:00–11:30, 13:00–14:45 (+ ATC 14:45). Mỗi chu kỳ 90 s: lặp 48 mã, `history(start=hôm nay, interval="1m")`, upsert `intraday_bars`, cập nhật `last_quotes`; nghỉ 1 s/mã theo policy community (48 s/chu kỳ).
- Ngoài giờ: 1 lần/ngày 15:05 đồng bộ 1m + 5m đủ ngày; lần chạy đầu backfill 1m 180 ngày, 5m 365 ngày theo cửa sổ 30 ngày/query.
- Độ trễ thực tế: chu kỳ 90 s nên nến 1 phút xuất hiện trễ 1–2 phút (không phải tick realtime).
- Tự tính 5m/15m từ 1m nếu nguồn lỗi; ghi `intraday_sync_state` để UI hiện "cập nhật lúc …" và cảnh báo nguồn chết.
- Lưu ý license vnstock Community: dùng cho mục đích học tập/nghiên cứu (phù hợp capstone), ghi rõ trong docs.

**Realtime tới FE**: SSE endpoint `/api/v1/market/stream` (last_quotes mỗi 10 s) và `/api/v1/mlops/runs/{id}/stream` (run_events). Không WebSocket để giữ đơn giản sau tunnel. Cloudflare cắt kết nối HTTP rảnh ~100 s → mọi SSE gửi comment keepalive mỗi ≤30 s.

## 3. Stack (khóa)

| Phần | Chọn | Lý do |
|---|---|---|
| BE | FastAPI, SQLAlchemy 2 async, asyncpg, Alembic, pydantic-settings, PyJWT HS256 (access 15', refresh cookie 30 ngày xoay vòng), pwdlib argon2, structlog, pyarrow (đọc parquet), scikit-learn (MCC/F1), numpy, uv | copy pattern LD nguyên xi |
| Worker | vnstock 4.x (VCI), pandas | đã test |
| FE | React 18, Vite 6, TS 5, Tailwind 3 + shadcn-style, TanStack Query 5, react-router 6, framer-motion, lucide-react, three.js (nền), @simplewebauthn (để sau) | LD |
| Chart | **lightweight-charts** (nến, volume, intraday, marker dự đoán); **recharts** (line/bar/area nhỏ: macro, metrics, loss curve); **d3-hierarchy** (treemap ngành) | theo ui-ux-pro-max: candlestick → Lightweight Charts, canvas; ≤500 nến hiển thị |
| Test | pytest + pytest-asyncio (DB test riêng), vitest + msw, Playwright | LD |
| i18n | Tiếng Việt hardcode (quy ước LD) | |

## 4. Màn hình & module

Nav (sidebar desktop, tab bar mobile): **Tổng quan · Thị trường · Dự báo · MLOps · Dữ liệu · Pipeline · Quản trị · Bảo mật**.

### 4.1 Đăng nhập / tài khoản
- Username + password; đăng ký → `pending` → owner duyệt (port `modules/admin` của LD). Role: owner (superuser), member; permission `admin:read`, `admin:users`, `mlops:write`, `db:read`.
- Nút Google hiển thị "chưa cấu hình" khi thiếu client id (port `auth/google.py` nguyên bản, tắt bằng env).
- TOTP/passkey: **không làm v1**, giữ cột/khung để thêm sau.

### 4.2 Tổng quan (Dashboard chính, trang chọn template)
Bố cục tham khảo Vietstock: ticker tape trên cùng (VN-Index từ `macro_series.vnindex`, VN30 proxy, breadth tăng/giảm trong 48 mã) → hàng KPI (số mã tăng/giảm, GTGD 48 mã, khối ngoại ròng, model run mới nhất + MCC) → **Watchlist** (mặc định 2 mã, người dùng chọn; nến + volume + sparkline 30 phiên, giá live intraday) → nút **Xem thêm** sổ ra lưới 48 mã (sparkline SVG nhẹ, không blur, virtualized; click mở trang chi tiết) → treemap ngành theo 10 nhóm (`Stock_universe.json`, size = market cap, màu = %thay đổi) → Top tăng/giảm, khối ngoại mua/bán ròng → tin mới (`news_articles_daily`) → trạng thái pipeline + run MLOps đang chạy.

### 4.3 Thị trường / chi tiết mã (`/app/market/:symbol`)
- Chart chính lightweight-charts: nến ngày (từ `ohlcv_daily`) và chuyển khung 1m/5m/15m/1D/1W; overlay MA20/MA50, Bollinger (`pctb` → tính lại từ close), volume dưới, RSI14/MACD từ `features_explain`; trần/sàn/tham chiếu; đường dự đoán của run đã chọn (marker UP/DOWN).
- Tabs: Tổng quan (KPI phiên, khối ngoại, sổ lệnh từ 45 cột) · Kỹ thuật (features_daily) · Tài chính (`annual_summary`) · Tin tức (`news_articles` theo ticker, `catalyst_type`, `is_useful`) · ESG (`esg_features_report_level_v32`, radar E/S/G) · Dự báo (link 4.4).
- Bảng so sánh 48 mã: sort/filter theo ngành, %, GTGD, RSI, fown.

### 4.4 Dự báo & giải thích (`/app/predictions`)
- Chọn run (hoặc "Ground truth"), mã, ngày (mặc định ngày test mới nhất).
- Hiển thị: hướng dự đoán + xác suất (3 thanh), excess return dự đoán vs thực; bên trái **lời giải thích của model**, bên phải **ground truth** (`explanation_vi`) và `fact_sheet_vi`, mở rộng từng nhóm `gt_*_vi` (OHLCV/Thị trường/Tin/BCTC/Ngành/ESG/Memory) → đây là phần "giải thích" của model 2 head.
- Chart nến có đánh dấu điểm dự đoán + cửa sổ 5 phiên; bảng confusion matrix + lịch sử dự đoán theo mã; ablation theo nhóm token (từ `run_metrics` nếu run có).
- Trước khi có model: trang chạy với ground truth, cột model để trống "chưa có run".

### 4.5 MLOps / Transformer Ops (`/app/mlops`)
- **Machines**: 4 máy GPU, heartbeat (GPU, VRAM, tiến trình), online/offline.
- **Experiments & Runs**: bảng tổng theo đúng §5 WORK_SPLIT_V2 (encoder, số tham số, VRAM, thời gian train, MCC/IC val ± CI). Chi tiết run: loss/metric curve live (SSE), config JSON, log tail, artifacts, so sánh nhiều run (leaderboard theo split val; test chỉ hiện khi owner mở khóa — tôn trọng quy tắc "test chạy 1 lần").
- **Ingest**: `POST /mlops/runs/{id}/artifacts` nhận `preds_<name>.parquet` (multipart ≤200 MB), server đọc pyarrow, join `sample_id` với `ground_truth_final` (qua `fin_read`), tính MCC/macro-F1/IC + bootstrap theo khối ngày (reimplement nhỏ, ghi rõ công thức để khớp `metrics.py` khi laptop 4060 viết xong), lưu `predictions` + `run_metrics`.
- **Ánh xạ lớp (bắt buộc ghi rõ):** `label_direction` -1 = FLAT → `p_flat`, 0 = DOWN → `p_down`, 1 = UP → `p_up`; dự đoán = argmax 3 xác suất.
- **Bộ nhớ khi ingest:** API chỉ stream file lên đĩa (`BE/data/artifacts/<run_id>/`) và tạo job; **worker** (process riêng) đọc parquet theo row-group bằng pyarrow và tính metric, để API (`MemoryMax=700M`) không OOM.
- **Client cho PC** `BE/clients/finstar_push.py`: `python finstar_push.py run start|event|artifact|finish --token $FINSTAR_TOKEN --server https://…` + hàm Python `FinstarRun` để gọi trong training loop. Token tạo ở trang Quản trị, scope `mlops:write`, hash lưu DB, thu hồi được.
- Hợp đồng API ghi ở `UI_UX/docs/MLOPS_API.md` để nhóm dùng ngay tuần 1 của tournament.

### 4.6 Dữ liệu (DB explorer, `/app/data`)
- Port `databases.py` + `DatabasesTab/TableSheet` của LD; **allowlist chỉ `fin_cap` và `finstar_app`** (server còn `EXE101` 26 GB, `knowledge_os`… không được lộ). Kết nối role `fin_read`, timeout 8 s, ≤2 connection, phân trang 100 dòng, mask cột nhạy cảm.
- Thêm: cây schema → bảng → số dòng/size/khoảng ngày; thống kê cột (null %, min/max); console SQL **chỉ SELECT**, owner-only, `statement_timeout=8s`, giới hạn 500 dòng; export CSV.

### 4.7 Pipeline (`/app/pipeline`) — gợi ý thêm, nên có
- Đọc `finstar/logs/run_status.json` (lịch sử 11 bước, bước lỗi, log path), `systemctl --user list-timers auto-crawl@*`, thư mục backup (`backup/backups/*.dump`, dung lượng), độ tươi dữ liệu (max date từng bảng). Chỉ đọc; không nút chạy lệnh (giữ nguyên quy tắc không `pkill -f`, không đụng service từ web ở v1).

### 4.8 Chức năng gợi ý khác (xếp theo giá trị, làm sau khi lõi xong)
1. Cảnh báo giá/tín hiệu (vượt MA, RSI cực trị, model đổi hướng) → thông báo trong app + Telegram (đã có bot Agent_4_me).
2. Dòng tiền khối ngoại 48 mã theo tuần (cột `foreign_*`).
3. Tìm tin tương tự bằng pgvector (`news_embeddings`, cần tạo HNSW index — việc DB, hỏi trước).
4. Lịch sự kiện vĩ mô (`macro_events`, `sbv_policy_rate_events`) chồng lên chart.
5. Data quality: cờ `flag_*`/`src_*` của `ohlcv_daily` theo ngày.
6. Export báo cáo PDF/PNG cho bảo vệ đồ án (chart + bảng metric).
7. Public "demo mode" read-only cho giảng viên (sau khi mở đăng ký).

## 5. Phase 0 — 10 template Dashboard (làm đầu tiên sau khi duyệt plan)

10 file HTML tĩnh trong `UI_UX/design/templates/`, cùng 1 bố cục Tổng quan (4.2) và cùng data JSON thật (snapshot 48 mã ngày 2026-10-19 xuất từ DB), mở bằng server tĩnh tại `127.0.0.1:5181`, trang index có thumbnail + nút chuyển. Mỗi template khác nhau ở: palette, cường độ glass, nền three.js (dùng `MeshPhysicalMaterial` transmission/ior/iridescence theo skill threejs-materials hoặc shader gradient), layout, font pair, motion preset (GSAP/framer). Lấy token từ ui-ux-pro-max (`--design-system "fintech trading dashboard glassmorphism dark" --density 8`): Inter, bullish `#26A69A`/bearish `#EF5350`, contrast ≥4.5:1, reduced-motion.

| # | Tên | Nền | Glass | Layout | Motion |
|---|---|---|---|---|---|
| 1 | Aurora Dark | mesh gradient tím-xanh chuyển động chậm (shader) | blur 24, alpha 0.12 | sidebar trái, bento | stagger grid `back.out` |
| 2 | Frost Light | sáng, bokeh trắng-xanh nhạt | blur 30, alpha 0.5, viền sáng | sidebar, 3 cột | fade-up nhẹ |
| 3 | Neon Terminal | đen OLED, lưới điểm, glow xanh lá/đỏ | blur 16, viền 1px glow | topbar + dense table | ticker tape, counter số |
| 4 | Liquid Glass | quả cầu `MeshPhysicalMaterial` transmission=1, ior 1.5, iridescence trôi | blur 32, sheen cao | sidebar nổi (floating), card lớn | parallax theo chuột |
| 5 | Obsidian Gold | đen than + vàng đồng (fintech cao cấp) | blur 20, viền vàng 0.2 | topbar, hero chart lớn | reveal từng card |
| 6 | Ocean Depth | xanh navy sâu, tia sáng caustic | blur 24 | sidebar thu gọn icon | wave scroll |
| 7 | Sunset Trader | gradient cam-hồng-tím ấm | blur 28, alpha 0.18 | bento không đều | Flip khi mở rộng watchlist |
| 8 | Monochrome Pro | xám trung tính, 1 accent xanh | blur 12, phẳng hơn | 2 cột, số liệu dày | tối giản 150 ms |
| 9 | Cyber Grid | lưới 3D perspective, particle | blur 18, viền cyan | topbar + split pane | scan line, glitch nhẹ |
| 10 | Nebula | particle field three.js, tinh vân | blur 26, alpha 0.1 | sidebar, chart full-bleed | drift chậm, hover lift |

Chốt 1 (hoặc ghép) → ghi `design/DESIGN.md` → FE chỉ đổi token CSS + component nền. **Không quyết định backend nào phụ thuộc template**, nên Phase 1 BE chạy song song.

## 6. Lộ trình

| Phase | Nội dung | Kết quả kiểm chứng |
|---|---|---|
| 0 | ✅ Đã chốt **T06 Ocean Depth** (`design/DESIGN.md`), 10 mockup, `UI_UX/design/templates/index.html` | mở `127.0.0.1:5181` hoặc `100.82.138.69:5181`, bạn chọn |
| 1 | ✅ 19/10 — Scaffold BE/FE từ pattern LD (**venv uv mới**, không dùng `FPT_Capstone/.venv` vì trùng 2 bản pandas/numpy; `require_mfa_for_admins=False` vì TOTP để sau; owner đầu tiên tạo bằng CLI như `bootstrap_admin.py`); tạo DB `finstar_app` + role `fin_read` (**cần bạn OK vì đổi trạng thái DB**); auth + pending approval + admin; shell + nav + theme token đã chốt; unit dev | login/register/approve chạy, `GET /api/v1/health/live` |
| 2 | ✅ 20/10 — `/api/v1/market/{overview,quotes,ohlcv/:sym,stocks/:sym}` đọc `fin_cap` qua `fin_read` (engine riêng, statement_timeout 8 s) + `finstar_app.market` (Alembic 0002); worker `app/workers/intraday.py` (vnstock VCI 1m, 5m/15m gộp lúc đọc, **vnai giới hạn 20 lượt/phút bản khách → một lượt 48 mã ~160 s**, key miễn phí 60/phút); watchlist lưu trong `users.preferences.watchlist`; Tổng quan (tape, KPI, watchlist nến, lưới 48, treemap, movers, tin), Thị trường (bảng 48 sort/lọc), `/app/market/:symbol` (nến 1m…1W, 5 tab); quotes poll 10 s thay SSE | BE 90 test, FE 24 test, e2e Playwright 0 lỗi console; kiểm tra live trong giờ HOSE còn chờ |
| 3 | ✅ 20/10 — `/api/v1/data/*` (allowlist `fin_cap` + `finstar_app`, kết nối read-only + statement_timeout 8 s, schema `app` chỉ owner, mask cột nhạy cảm, console SELECT owner-only bọc `SELECT * FROM (…) LIMIT 500`) + `/api/v1/pipeline/status` (run_status.json, timer auto-crawl, backup, độ tươi); trang Dữ liệu + Pipeline | test: DROP → 422, `pg_sleep(12)` → 408, DELETE giả SELECT → 422; e2e 0 lỗi |
| 4 | ✅ 20/10 — Alembic 0003 (`mlops.*` + `app.api_tokens` sha256), `/api/v1/mlops/*` (token `fst_…` hoặc owner JWT ghi; SSE ping 20 s; split test khoá ở API, owner `?unlock=1`), worker `app/workers/mlops.py` (pyarrow row-group, MCC/F1/IC + block bootstrap theo ngày), `BE/clients/finstar_push.py` (stdlib), `docs/MLOPS_API.md`; run demo `demo_fake_signal` đẩy qua Tailscale từ client, metric khớp sklearn 1e-9 | 101 test BE; backend dev bind 0.0.0.0:8945 cho PC |
| 5 | ✅ 20/10 — `/api/v1/predictions/{dates,ground-truth,window}` + trang Dự báo: chọn mã/run/ngày, hướng + 3 thanh xác suất, excess dự đoán vs thực, giải thích model ↔ `explanation_vi`, `fact_sheet_vi`, 7 nhóm `gt_*_vi`, nến có marker ngày dự đoán + 5 phiên, confusion + lịch sử theo mã; `excess_return_5d` đã ở đơn vị % | e2e 0 lỗi với run demo |
| 6 | ✅ 20/10 — `deploy/` (5 unit user + timer backup 03:45, `install.sh`, `update.sh`, `backup.sh`), prod chạy `finstar-console` 127.0.0.1:8940 (SPA + API, docs tắt), worker intraday + MLOps là unit riêng (nohup đã dừng), backup đầu tiên 8,5 MB; Playwright `FE/e2e` 8 spec (login, tổng quan, thị trường/chi tiết, dữ liệu+console, pipeline, mlops, dự báo) pass; `docs/deploy.md`; tunnel `finstar.lilkremxxx.pp.ua` làm bước cuối; mục 4.8 bỏ qua | `update.sh` xanh, e2e 8/8 |

## 7. Rủi ro & cách xử lý
- **RAM minipc** (2.8 GB trống): build Vite với `NODE_OPTIONS=--max-old-space-size=2048`, kiểm `free -h` trước build; worker và API là process riêng, `MemoryMax`; nếu OOM, build FE trên PC rồi rsync `dist`.
- **Glass × chart**: lưới 48 mã dùng SVG sparkline không `backdrop-filter`; chỉ 1 instance lightweight-charts đầy đủ mỗi lúc; tôn trọng pref giảm trong suốt/giảm chuyển động (port `design/prefs.ts` LD).
- **Nguồn intraday ngoài kiểm soát** (vnstock đã ra thế hệ 5, có thể đổi API): bọc fetcher trong 1 adapter, có fallback SSI iBoard (`ssi.py` sẵn), UI hiện tuổi dữ liệu.
- **Git**: repo `FPT_Capstone` gần như chưa commit, `.gitignore` bỏ `*.md`, `.git` 15 GB. **Đã chốt (19/10):** dùng chung repo cha, thêm `!UI_UX/**/*.md` vào `.gitignore` của FPT_Capstone.
- **Superuser `cloud`**: web không bao giờ dùng; `.env` của BE chỉ chứa `fin_read` + `finstar_app`.
- **Quy tắc test 1 lần**: leaderboard mặc định ẩn metric split test, owner mở khóa.

## 8. Kiểm chứng end-to-end
1. `uv run pytest` (BE: auth, mlops ingest với parquet mẫu, metrics so khớp sklearn, DB explorer allowlist/mask), `pnpm test` (FE), `pnpm build` (kiểm RAM).
2. Dev: uvicorn 8945 + Vite 5180 → đăng ký user test → owner duyệt → login → Tổng quan hiện 48 mã → mở FPT → đổi khung 1m, số khớp `Quote("FPT","VCI").history(interval="1m")` → thêm watchlist → Dữ liệu: duyệt `finstar.ohlcv_daily`, SQL `SELECT` ok, `DROP` bị chặn → MLOps: `finstar_push.py` từ máy khác (hoặc localhost) tạo run, push event, upload parquet giả → leaderboard có MCC → Dự báo: chọn run, thấy giải thích 2 cột.
3. Playwright: login, dashboard render chart, DB tab, MLOps run detail. Dọn user test trên DB thật sau khi chạy (quy tắc test hygiene).
4. Prod: `deploy/update.sh` → `curl 127.0.0.1:8940/api/v1/health/live` → mở qua tunnel; `systemctl --user status finstar-console finstar-console-worker`.

## 9. Việc cần bạn quyết khi bắt đầu (không chặn Phase 0)
- Hostname tunnel (ví dụ `finstar.lilkremxxx.pp.ua`).
- ~~OK tạo DB `finstar_app` + role `fin_read`~~ → đã OK (19/10), làm ở Phase 1.
- ~~git init riêng~~ → đã chốt dùng repo cha.

## Bổ sung 20/10 (§4.8)
- Làm: dòng tiền khối ngoại theo tuần (`/market/foreign-flow`), sự kiện vĩ mô (`/market/events`, thẻ trên Tổng quan), tìm tin tương tự pgvector (`/market/news/{id}/similar`; embedding chỉ phủ `news.news_articles` đến 24/09, hiện ở tab Tin tức mục "Kho tin lịch sử"), xuất PDF qua nút in của trình duyệt.
- Chưa làm: cảnh báo giá/tín hiệu (cần thiết kế bộ lập lịch + thông báo), demo mode cho giảng viên (mở dữ liệu cho người chưa đăng nhập, cần quyết định bảo mật), light mode theo Ocean (cần nền shader sáng).
- Intraday live đã kiểm 20/10 09:29: 47 mã có nến hôm nay, giá khớp vnstock, phụ đề Tổng quan hiện "● Intraday 1m".
