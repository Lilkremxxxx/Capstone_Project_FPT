# FinSTAR Console — backend

FastAPI backend của FinSTAR Console (auth, users, admin, health, notifications). Phần Phase 1, được cắt gọn từ
`Linux-Dashboard/backend`: cùng cấu trúc module/router/service, cùng Alembic (chỉ quản lý DB `finstar_app`, schema `app`).
Kế hoạch toàn dự án: `../docs/PLAN.md`.

## Chạy dev

```bash
cd UI_UX/BE
cp .env.example .env            # nếu chưa có: DATABASE_URL, SECRET_KEY, BOOTSTRAP_ADMIN_* (xem app/core/config.py)
uv sync                         # tạo .venv (Python >= 3.12)
uv run alembic upgrade head     # tạo schema `app` + role/permission mặc định trong finstar_app
uv run python -m app.bootstrap_admin          # tạo owner từ BOOTSTRAP_ADMIN_* (chạy lại = không đổi gì)
uv run uvicorn app.main:app --host 127.0.0.1 --port 8945 --reload
uv run pytest -q                # tự migrate DB `<db>_test` (finstar_app_test), không đụng DB thật
uv run ruff check . && uv run ruff format --check .
```

Docs API (chỉ ngoài production): <http://127.0.0.1:8945/api/v1/docs>.

## Worker intraday (Phase 2)

Process riêng, kéo nến 1 phút của 48 mã từ vnstock 4.x (nguồn VCI, bản Community: dùng cho học tập/nghiên cứu) vào
`finstar_app.market.intraday_bars` + `last_quotes`; 5m/15m được gộp từ 1m khi đọc.

```bash
uv sync --group worker                                   # cài vnstock/vnai từ index vnstocks.com (chỉ 2 gói này)
uv run python -m app.workers.intraday --backfill-days 180   # một lần, ~16 phút ở hạn mức khách
uv run python -m app.workers.intraday                    # vòng lặp: trong giờ HOSE, một lượt 48 mã ~160 s
uv run python -m app.workers.intraday --once             # đồng bộ hôm nay rồi thoát
```

Hạn mức vnai đếm phía client và **kill process** khi vượt: khách 20 lượt/phút (5.000/ngày), có API key miễn phí
60 lượt/phút (10.000/ngày). Mặc định worker đi 18 lượt/phút; đăng ký key tại vnstocks.com (lưu ở
`~/.vnstock/api_key.json`) rồi đặt `INTRADAY_RPM=55` để chu kỳ về ~90 s. API chưa bao giờ import vnstock/pandas.

## Architecture

- `app/core`: config, security, middleware, exceptions, logging
- `app/db`: SQLAlchemy base, engine/session, model registry
- `app/api`: top-level router and exception wiring
- `app/modules/*`: feature modules with router/service/repository/models/schemas
- `alembic`: migration environment and version scripts

## Worker MLOps (Phase 4)

```bash
uv run python -m app.workers.mlops            # chấm `preds_*.parquet` xếp hàng (poll 10 s); --once để chạy một lượt
```

Hợp đồng API cho máy GPU: `../docs/MLOPS_API.md`; client không cần cài gì: `clients/finstar_push.py`.
Backend dev cần `--host 0.0.0.0` để PC gọi qua Tailscale (`100.82.138.69:8945`).

## Production

Xem `../docs/deploy.md` (`deploy/install.sh`, `deploy/update.sh`, unit `finstar-console*`).
