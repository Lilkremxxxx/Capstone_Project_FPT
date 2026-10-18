> **Đã thay thế (18/10/2026 13:42), không chạy:** `finstar_gt.ground_truth_v7` trên DB đã có đủ 79.676 lời giải thích, chứa nguyên văn mọi đích của v7_bang. Xem mục 7 của `../REVIEW_GROUND_TRUTH.md`.

# Ground truth v7_bang

Bản v7 dựng lại từ DB `fin_cap` (18/10/2026), dùng cho model 2 head: head 1 dự báo (`label_direction`, `excess_return_5d`), head 2 sinh lời giải thích. Thư mục này là bản sao pipeline của `../Data_GroundTruth/` (bản chốt, giữ nguyên); mọi file sinh ra nằm trong `data/` của thư mục này.

## Kết quả

| | |
|---|---|
| File | `data/ground_truth_v7_bang.parquet` (79.676 dòng × 116 cột), checksum và thống kê trong `data/GT_V7_BANG_MANIFEST.json` |
| DB (chưa nạp) | `finstar_gt.ground_truth_v7_bang`, spec `data/db_specs/finstar_gt_v7_bang.json` |
| Nguồn | `data/snapshot_20261018/`: 22 bảng export thẳng từ DB bằng `scripts/00_export_snapshot_db.py` (schema `finstar`, `news`, `esg`, `bctc`, `finstar_gt`), sha256 trong `SNAPSHOT_MANIFEST.json` |

Trong khoảng ngày của mẫu, DB ngày 18/10 trùng snapshot 17/10 (so từng ô: `finstar.*` chỉ thêm 2 phiên 15–16/10; `news.*`, `esg.*` giống hệt; `bctc.train_ready_v5` giống ở nhãn, split, đầu vào số). Vì vậy dữ kiện của các mẫu không đổi, trừ 16 mẫu (xem Hạn chế).

## Một dòng gồm gì

| Nhóm cột | Dùng cho | Nguồn |
|---|---|---|
| `sample_id`, `ticker`, `date`, `split`, `prediction_at` | khóa | `finstar_gt.ground_truth_v6` |
| `label_direction` (-1 FLAT, 0 DOWN, 1 UP), `excess_return_5d`, `forward_return_5d` (điểm %) | nhãn head 1 | v6 (= `bctc.train_ready_v5`) |
| `ohlcv_window` (60×5), `tabular_feature_vector` (8), `tabular_mask_vector` (8), `macro_tabular` (12), `bctc_*`, `raw_*`, `media_*`, `esg_*` | đầu vào số | v6 |
| `fact_sheet_vi` | **đầu vào chữ** (cả 2 head): 6 dữ kiện do `08_selector.py` chọn, không dùng nhãn, dạng `- (góc nhìn; chiều) câu dữ kiện` | `gt_selected` + diễn giải `interpretations.py` |
| `kich_ban`, `nguoc_kich_ban` | prompt của head 2 sau token DECISION (khi train dùng nhãn thật, khi suy luận dùng nhãn dự báo) | theo nhãn |
| `explanation_v7` | **đích head 2** | tầng 2 (Gemini Flash qua agy) |
| `has_explanation` | **mặt nạ loss head 2** | đạt C1–C7 và viết từ đúng request hiện tại |
| `gt_<modality>_vi` (7 cột) | ground truth tầng 1 theo modality (ablation, baseline) | `06_layer1.py` |
| `selected_facts_json`, `sources_json` | dữ kiện đầy đủ + `source_span` để chấm trích dẫn | `gt_selected` |
| `C1_structure` … `C7_honesty`, `l2_audit_ok`, `l2_writer`, `facts_changed` | kiểm duyệt và nguồn gốc lời giải thích | `12_l2_audit.py` |
| `n_tokens_fact_sheet`, `n_tokens_explanation` | ngân sách ngữ cảnh (tokenizer Qwen2.5-1.5B) | |

## Cách dùng khi train

- Head 1 train trên đủ 79.676 mẫu (split giữ nguyên v5, embargo 5 phiên).
- Head 2 chỉ tính loss ở dòng `has_explanation = True`: train 42.909, val 4.846, test 11.882, embargo 422. Phần thiếu phân bố đều theo năm, nhãn và mã, nên che loss không làm lệch mẫu. Không trộn template tầng 1 vào đích (hai văn phong).
- Chuỗi đầu vào gợi ý: `[6 patch OHLCV] [tabular] fact_sheet_vi [DECISION] [DỰ BÁO 5 PHIÊN: …] explanation_v7`. Fact sheet p50 350 / p99 483 token; fact sheet + lời giải thích p99 881 token, nên vừa ngữ cảnh 1.024 cùng khoảng 30–60 token số.
- Mọi con số trong `explanation_v7` có trong `fact_sheet_vi` (kiểm trong `tests/test_v7_bang.py`), nên model không bị dạy bịa số. Prompt chữ của v6 **không** dùng được làm đầu vào cho đích này (100% mẫu có số không nằm trong prompt v6).
- 31% lời giải thích có `nguoc_kich_ban = True` (dữ kiện phần lớn ngược nhãn, kết luận mở đầu bằng câu thừa nhận). Báo cáo độ nhất quán riêng cho nhóm này khi đánh giá.

## Chạy lại

```bash
export FINCAP_ENV="D:/Learning/FPT/Semester 9/AI Capstone/BCTC_Crawler/.env"
export PYTHONPATH=scripts PYTHONUTF8=1      # PYTHONUTF8: script cũ mở file không ghi encoding, Windows mặc định cp1252
python scripts/00_export_snapshot_db.py 20261018          # chỉ đọc DB; không ghi đè snapshot đã có
python scripts/01_skeleton.py && python scripts/02_tech_bctc.py && python scripts/v6_news.py && python scripts/v6_esg.py
for m in v7_feat_ohlcv v7_feat_news v7_feat_market v7_feat_bctc v7_esg_quality v7_feat_esg v7_memory v7_feat_sector; do python scripts/$m.py; done
python scripts/06_layer1.py && python scripts/08_selector.py && python scripts/10_l2_requests.py --all
# gom requests_p/*.json thành data/work/l2_full/l2_requests.parquet (đoạn code ở mục Ghi chú)
python scripts/15_v7_assemble.py        # lấy lời giải thích Gemini từ ../Data_GroundTruth/data/work/l2_full
python -m pytest -q tests                 # 57 test pipeline + 7 test v7_bang
```

Lấp các mẫu còn thiếu bằng 2 worker Gemini trong herdr: đưa Claude orchestrator file `worker_prompts/ORCHESTRATOR_L2_AGY.md` (công cụ `scripts/17_l2_agy_io.py`; vòng `r1` đã tạo sẵn trong `data/work/l2_agy/r1/`).

Sinh thêm lời giải thích trên GPU máy này: `scripts/16_l2_run_local.py --ids <file> --out data/work/l2_local/out_<tên>.jsonl --model <model> --host <ollama>`; chạy lại `15_v7_assemble.py` để nhận các bản đạt kiểm duyệt (chỉ file `out*.jsonl` được đọc).

## Hạn chế

- 19.617 mẫu chưa có lời giải thích: 18.516 chưa chạy tầng 2, 1.090 đã viết nhưng trượt kiểm duyệt, 11 có dữ kiện đổi so với lúc chạy Gemini.
- Thử `qwen3.5:9b` (Ollama, GPU RTX 5060 Ti) trên 48 mẫu: đạt C1–C7 47,9% (Gemini 98,2%); Ollama chạy kiến trúc lai của Qwen3.5 với 1 chuỗi nên không song song được (khoảng 6,6 giây/mẫu). Chưa dùng.
- `v7_feat_news` chọn tiền lệ không tất định khi có nhiều loại tin cùng mức nổi bật: 16 mẫu khác bản chốt ở 1 dữ kiện tiền lệ (ví dụ CII 30/03/2020: "Phát hành nợ" ↔ "Thay đổi sở hữu"). Các khác biệt còn lại so với bản chốt chỉ là sai số dấu phẩy động.
- Các hạn chế dữ liệu của v6 vẫn giữ (BCTC cũ > 120 ngày: train 6,7%, val 19,8%, test 15,4%; lỗi dữ liệu ESG trong `reports/ESG_DATA_QUALITY.md`).

## Ghi chú

Gom request thành bảng (đoạn code dùng khi dựng bản này):

```python
import glob, json, pandas as pd
rows = [{"sample_id": r["sample_id"], "ma": r["ma"], "phien": r["phien"], "kich_ban": r["kich_ban"],
         "nguoc_kich_ban": bool(r["nguoc_kich_ban"]), "du_kien_json": json.dumps(r["du_kien"], ensure_ascii=False)}
        for f in sorted(glob.glob("data/work/l2_full/requests_p/batch_*.json")) for r in json.load(open(f, encoding="utf-8"))]
pd.DataFrame(rows).to_parquet("data/work/l2_full/l2_requests.parquet", index=False)
```
