# Triển khai FinSTAR Console (minipc)

```
Internet ─► Cloudflare (DNS) ─► tunnel finstar-console ─► 127.0.0.1:8940 (API + UI build)
Tailscale 100.82.138.69 ─► dev 8945 (uvicorn --host 0.0.0.0) ─── PC GPU đẩy run qua clients/finstar_push.py
```

| Thành phần | Unit (user) | Ghi chú |
|---|---|---|
| API + UI | `finstar-console.service` | uvicorn 127.0.0.1:8940, `EnvironmentFile=BE/.env.production`, MemoryMax 700M |
| Worker intraday | `finstar-console-worker.service` | vnstock 1m, `INTRADAY_RPM` trong `BE/.env` |
| Worker MLOps | `finstar-console-mlops.service` | chấm `preds_*.parquet` |
| Tailscale | `finstar-console-tailscale.service` | cùng app, nghe 100.82.138.69:8945 (PC GPU đẩy run, ≤200 MB), docs tắt; thay dev nohup |
| Backup | `finstar-console-backup.timer` | 03:45 hằng ngày, `pg_dump finstar_app` + `BE/.env` → `~/backups/finstar-console`, giữ 14 ngày |
| Tunnel | `finstar-console-cloudflared.service` | locally managed: `~/.config/finstar-console/cloudflared.yml` |

## Lần đầu

```bash
cd ~/FPT_Capstone/UI_UX
sh deploy/install.sh finstar.lilkremxxx.pp.ua     # ghi BE/.env.production + copy unit
sh deploy/update.sh                               # uv sync, alembic, pnpm build, restart, health
systemctl --user enable --now finstar-console finstar-console-worker finstar-console-mlops finstar-console-backup.timer
# tunnel (một lần): cloudflared tunnel create finstar-console; cloudflared tunnel route dns finstar-console finstar.lilkremxxx.pp.ua
#   viết ~/.config/finstar-console/cloudflared.yml theo deploy/cloudflared.yml.example rồi
systemctl --user enable --now finstar-console-cloudflared
```

Dev instance (8945) không chạy loop nào trong API; các worker là process riêng, chỉ chạy một bản (unit prod).

## Cập nhật

`sh deploy/update.sh` → build UI (cần ~1,5 GB RAM trống), migrate, restart 3 unit, `curl /api/v1/health/live`.

## Dừng khẩn

```bash
systemctl --user stop finstar-console-cloudflared     # ngắt internet, app vẫn chạy ở loopback
systemctl --user stop finstar-console finstar-console-worker finstar-console-mlops
```
Xoá hẳn hostname: xoá CNAME `finstar` trong Cloudflare DNS (zone `lilkremxxx.pp.ua`), `cloudflared tunnel delete finstar-console`.

## Ghi chú 20/10/2026

- `~/.cloudflared/cert.pem` chỉ được uỷ quyền cho zone `lilkremxxx.pp.ua`, nên hostname public là `finstar.lilkremxxx.pp.ua`
  (không phải `taskmanage.pp.ua`). Lần `route dns` đầu tiên đã tạo nhầm bản ghi thừa
  `finstar.taskmanage.pp.ua.lilkremxxx.pp.ua` — vô hại, xoá tay trong Cloudflare DNS.
- Tunnel id `d053904f-1609-4b29-9d2b-4f8acc8017cc`, 4 kết nối. Cloudflare chèn script Web Analytics bị CSP chặn → 1 lỗi
  console vô hại (tắt Web Analytics trong Cloudflare nếu muốn sạch).
- Cloudflare free giới hạn body ~100 MB: artifact lớn hơn đẩy qua Tailscale `100.82.138.69:8945` (cùng DB).
- Quy tắc WAF chặn IP ngoài Việt Nam (như Linux Dashboard) là việc làm tay trên dashboard, chưa bật.

## Cập nhật 20/10 (sau rà soát)

- Hostname chính `finstar.taskmanage.pp.ua` (đã vào ingress + `WEB_ORIGIN` + redirect Google). **Cần thêm tay** trong Cloudflare DNS
  (zone taskmanage.pp.ua): CNAME `finstar` → `d053904f-1609-4b29-9d2b-4f8acc8017cc.cfargotunnel.com`, proxied.
  `finstar.lilkremxxx.pp.ua` vẫn chạy song song.
- Google sign-in: client id/secret lấy từ Linux Dashboard, đã nằm trong `BE/.env`. Thêm vào Google Console → Authorized redirect URIs:
  `https://finstar.taskmanage.pp.ua/api/v1/auth/google/callback`.
- Không còn tiến trình dev nohup (Vite/uvicorn 8945). Dev UI: `pnpm dev` trong FE cần BE dev riêng; e2e mặc định chạy vào 127.0.0.1:8940.
- Worker intraday: chu kỳ 120 s (~6.100 lượt/phiên, dưới hạn 10.000/ngày của key free).

## Cập nhật 20/10 (tunnel taskmanage)

- Zone `taskmanage.pp.ua` nằm ở tài khoản Cloudflare khác với cert cloudflared cũ, nên tunnel cũ (`finstar-console` d053904f, zone lilkremxxx) trả lỗi 1033.
  Đã tạo tunnel mới **remotely managed** `finstar-console` (id `1b0ac0be-7fcd-479a-97a9-a09cbaa0a8da`) trong đúng tài khoản qua API (khoá `CLF_API_KEY` trong `Agent_4_me/.env`),
  ingress duy nhất `finstar.taskmanage.pp.ua → http://127.0.0.1:8940`, token ở `~/.config/finstar-console/tunnel.token` (600).
- Unit `finstar-console-cloudflared` chạy bằng `--token-file` (giống Linux Dashboard). `finstar.lilkremxxx.pp.ua` không còn phục vụ; tunnel cũ d053904f và bản ghi
  `finstar.lilkremxxx.pp.ua` / `finstar.taskmanage.pp.ua.lilkremxxx.pp.ua` có thể xoá tay.
- Tắt khẩn: `systemctl --user stop finstar-console-cloudflared`. Xoá hẳn: xoá CNAME `finstar` và tunnel trong Cloudflare.

## Cập nhật 20/10 (domain finstar.pp.ua)

- Hostname chính `https://finstar.pp.ua` (zone cùng tài khoản với tunnel). Tunnel `finstar-console` (ingress cấu hình từ xa qua API):
  `finstar.pp.ua`, `www.finstar.pp.ua`, `finstar.taskmanage.pp.ua` → 127.0.0.1:8940. DNS: CNAME proxied tới `<tunnel-id>.cfargotunnel.com`
  (đã thay các bản ghi A parking 135.181.41.169 của nhà đăng ký ở gốc và www; bản ghi `*` A và các NS parked còn nguyên).
- `www.finstar.pp.ua` hiện trả 307 (rule chuyển hướng sẵn có ở Cloudflare, không phải từ app).
- `WEB_ORIGIN` và `GOOGLE_REDIRECT_URI` dùng finstar.pp.ua. Google Console cần redirect URI `https://finstar.pp.ua/api/v1/auth/google/callback`
  (giữ cả URI taskmanage nếu muốn dùng song song). Privacy/Terms: `https://finstar.pp.ua/privacy`, `/terms`.
