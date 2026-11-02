# FinSTAR Console — hợp đồng API MLOps (Transformer Ops)

Base URL: `http://100.82.138.69:8945/api/v1/mlops` (dev, qua Tailscale) · public: `https://finstar.lilkremxxx.pp.ua/api/v1/mlops`.
Cả hai ghi cùng DB `finstar_app`, nên push vào 8945 cũng hiện trên bản public.
Mọi request ghi dùng header `Authorization: Bearer fst_…` (token do owner tạo ở tab MLOps → Token máy; hiện một lần,
thu hồi được). Người dùng đăng nhập web chỉ đọc; owner cũng ghi được bằng JWT của mình.

Client sẵn: `UI_UX/BE/clients/finstar_push.py` (chỉ stdlib, copy sang PC là chạy). Xem docstring đầu file.

## Endpoint ghi (token máy)

| Method | Path | Body | Trả về |
|---|---|---|---|
| POST | `/machines/heartbeat` | `{name, gpu?, vram_gb?, status?, info?}` | `{name,status}` — gọi mỗi ≤3 phút để hiện "online" |
| POST | `/experiments` | `{name, direction?, encoder?, note?}` | upsert theo `name` |
| POST | `/runs` | `{experiment, name, machine?, config?, params_count?, vram_gb?}` | `{id}` — experiment tự tạo nếu chưa có |
| POST | `/runs/{id}/events` | `{epoch?, step?, metrics{}, message?}` | `{id}` — nguồn cho biểu đồ loss/metric live |
| POST | `/runs/{id}/artifacts?kind=preds` | multipart `file` (≤200 MB qua Tailscale 8945; ≤100 MB qua URL public vì Cloudflare free giới hạn body) | `{id, sha256, size, status:"queued"}` |
| POST | `/runs/{id}/finish` | `{status:"done"\|"failed", train_seconds?, vram_gb?, params_count?}` | `{id,status}` |

## Endpoint đọc (đăng nhập web)

`GET /machines`, `GET /experiments`, `GET /runs?experiment=`, `GET /runs/{id}` (events 500 cuối, artifacts, metrics),
`GET /runs/{id}/stream` (SSE: `event: run_event`, `data: {...}`; ping `: ping` mỗi 20 s), `GET /leaderboard`,
`GET /runs/{id}/predictions?ticker=&date=&split=&limit=`, `GET /stats`.

**Khoá split test** (WORK_SPLIT_V2 §5 — test chạy một lần ở cuối): metric và prediction của `split='test'` bị ẩn với mọi
người; owner thêm `?unlock=1` để xem. Việc ẩn làm ở API, không chỉ ở giao diện.

## Artifact `preds_<tên>.parquet`

Cột bắt buộc: `sample_id` (text, khớp `finstar_gt.ground_truth_final.sample_id`), `p_flat`, `p_down`, `p_up`,
`pred_excess`, `explanation`. Cột thừa bị bỏ qua. Dòng không khớp `sample_id` bị bỏ.

**Ánh xạ lớp**: `label_direction` −1 = FLAT → `p_flat`, 0 = DOWN → `p_down`, 1 = UP → `p_up`.
Nhãn dự đoán = argmax(p_flat, p_down, p_up) → {−1, 0, 1}.

## Chấm điểm (worker `app/workers/mlops.py`, tách process)

Tính riêng cho từng split có ≥10 dòng (train/val/test/embargo_*):

- **MCC** = `sklearn.metrics.matthews_corrcoef(y_true, y_pred)`
- **macro-F1** = `sklearn.metrics.f1_score(y_true, y_pred, labels=[-1,0,1], average="macro", zero_division=0)`
- **IC** = Spearman(`pred_excess`, `excess_return_5d`) (`scipy.stats.spearmanr`, bỏ NaN)
- **CI 95 %** = block bootstrap theo ngày: rút có hoàn lại tập ngày duy nhất (1000 lần, seed 0), tính lại ba
  metric trên các dòng của những ngày được rút, lấy phân vị 2.5 / 97.5.
- Confusion matrix 3×3 theo thứ tự [−1, 0, 1].

Khi `metrics.py` của nhóm (laptop 4060) hoàn thành, so khớp với công thức trên; sai khác phải ghi ở đây.

## Quy trình đề nghị trong training loop

```python
from finstar_push import FinstarRun, FinstarClient
FinstarClient(SERVER, TOKEN).heartbeat("PC1", gpu="RTX 4090", vram_gb=24, status="training")
run = FinstarRun(SERVER, TOKEN, experiment="T1+", name="qwen1.5b_lora_r16", machine="PC1", config=cfg, params_count=n_params)
for epoch in range(E):
    ...
    run.event(epoch=epoch, loss=train_loss, val_mcc=val_mcc, val_f1=val_f1)
df.to_parquet("preds_t1.parquet")          # cột theo §5
run.artifact("preds_t1.parquet")           # server chấm MCC/F1/IC + CI trong ~1 phút
run.finish(train_seconds=elapsed, vram_gb=peak_vram)
```
