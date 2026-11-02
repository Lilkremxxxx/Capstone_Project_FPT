# Hồ sơ dữ kiện: kiểm chứng thời gian thực (live benchmark) FinSTAR

**Thời điểm đọc:** tối 30/10/2026, sau 22:10 (giờ VN). Mọi trạng thái dưới đây là ảnh chụp lúc đó.

**Rà lại:** 31/10/2026 01:17: `ledger.jsonl` vẫn 13 dòng, `predictions/2026-10-30/` vẫn chỉ có `team.json`, không có commit mới, `PROTOCOL.md` vẫn 191 dòng. Các số trong hồ sơ không đổi. Nhãn [KIỂM 31/10] là phần kiểm thêm trong lượt rà này.

**Nơi đọc:**
- Minipc `~/lb_runner/live_benchmark` là bản live (gốc của `ledger.jsonl`, `predictions/`, theo `NHIEM_VU_DEM.md`). Đường dẫn file ở dưới nếu không ghi gì thêm là tính từ thư mục này.
- `PC1 b2/` = `New_method_training/Seperate_task/b2/` trên PC1.
- Web = minipc `~/FPT_Capstone/UI_UX/`.

**Quy ước:**
- Số không có nhãn: chép từ file ghi trong ngoặc. Bảng chép từ CSV giữ dấu chấm thập phân của nguồn.
- **[TỰ TÍNH]:** số hồ sơ này tự tính từ file gốc, không có trong tài liệu nào, không phải số chính thức.
- **[KIỂM 30/10]:** hồ sơ này tự kiểm trực tiếp (hash, DB chỉ đọc, Task Scheduler, event log), không lấy từ tài liệu.

**Trạng thái commit (`git status` minipc):** `M PROTOCOL.md` (+13 dòng), `M team/predict_live.py`, `?? team/run_daily.ps1`, `?? predictions/2026-10-30/`. Nghĩa là các mục §8 ngày 29/10 (`started_at`), 30/10 (phiên 29, 30/10) và 30/10 22:05 (đổi lịch) **mới có ở bản làm việc, chưa commit** (T-041 chờ người dùng đồng ý). Commit §8 cuối cùng là `a422971` (29/10 09:34).

---

## 1. Mục đích và thiết kế thí nghiệm

### 1.1 Mục đích
- So khả năng đoán xu hướng 5 phiên và chất lượng lời giải thích của các hệ, trên những phiên **chưa xảy ra lúc dự báo**. Không hệ nào nhìn được tương lai, nên không có rò rỉ dữ liệu sau ngày t. Chạy tích luỹ từ 22/10/2026 đến ngày bảo vệ (`PROTOCOL.md` đầu file).
- Phép so là "cả hệ thống, thế giới mở": agent frontier có web so với hệ của nhóm so với mốc ngây thơ. Hai bên thấy thông tin khác nhau, "đó là điều phép so này đo, không phải lỗi thiết kế" (`PROTOCOL.md` §5). Không có phép so cùng thông tin (agent không web): quyết định ngày 22/10 không làm phép so này (§5, §8).

### 1.2 Mã và phiên (§1)
- 47 mã trong `universe.json` = 48 mã train trừ ITA (không có phiên giao dịch nào trong 90 ngày gần nhất). ITA vẫn ở dữ liệu train để tránh survivorship bias.
- Phiên t: mỗi phiên giao dịch. Dự báo cho đoạn từ đóng cửa t đến đóng cửa phiên thứ 5 sau t.

### 1.3 Nhãn (§2, `lib.labels_for`)
- k = 0,270749. Giá `finstar.ohlcv_daily`, cột `adj_close_pit`.
- excess = lợi suất 5 phiên − trung vị lợi suất 5 phiên của các mã hợp lệ trong 47 mã. Mã hợp lệ: có giao dịch ở t và cả t+1 đến t+5, có sigma.
- ĐI NGANG nếu |excess| < k × σ × √5. σ = độ lệch chuẩn 60 phiên (tối thiểu 20 phiên, `lib.py`) của (lợi suất ngày − trung vị cùng ngày), chỉ dùng dữ liệu đến hết t.
- Ngoài dải: TĂNG nếu excess > 0, GIẢM nếu excess < 0.

### 1.4 Lịch và giờ (§3, crontab minipc)
- Cron minipc `30 7 * * 1-5` chạy `supervise.sh` (night.sh + Claude kiểm tra); `0 8 * * 1-5` chạy `night.sh` dự phòng, tự thoát nếu đã niêm phong. Sáng thứ Hai dự báo phiên thứ Sáu.
- Dự báo phải xong **trước 09:00 phiên kế tiếp**. Mọi lượt gọi Gemini dừng ở 08:30 (từ 27/10; trước đó 08:40). `run_day.sh` từ chối chạy nếu sai điều kiện.
- Ngày không chạy được thì bỏ trống, không chạy bù sau 09:00 phiên kế tiếp (§3).
- Hệ `team`: xem mục 4.

### 1.5 Niêm phong (§3, `seal.py`, `seal_backfill.py`, `void_session.py`)
- `seal.py <t>`: sha256 của mọi file `.json` trong `predictions/<t>/` kèm giờ, ghi thêm một dòng vào `ledger.jsonl`, commit git (repo `~/lb_runner`), chép sang `~/FPT_Capstone/live_benchmark/`, rồi kiểm hash bản chép khớp ledger (`assert rs == entry["files"]`).
- Một phiên chỉ niêm phong một lần: `assert day not in {...}` trong `seal.py`.
- **Huỷ có ghi nhận** (`void_session.py`): chỉ khi người dùng quyết định, ghi ở §8, **trước khi có kết quả t+5 và trước 09:00 phiên kế tiếp** (script assert cả hai). Bản cũ chuyển sang `predictions_void/<ngày>_v<k>/`, dòng ledger cũ giữ nguyên, ledger thêm dòng `void`, DB chuyển sang `benchmark.predictions_void`. Quyết định phải có trước khi chạy bản mới.
- **Niêm phong bổ sung** (`seal_backfill.py`): chỉ thêm file mới cho phiên đã niêm phong, kiểm lại từng hash cũ, ghi dòng ledger mới có `backfill` và `prev_sealed_at`.
- **Bản chứng độc lập:** laptop `git fetch lb-minipc`, reflog ghi giờ kéo (§3, `NHIEM_VU_DEM.md`). Hồ sơ không kiểm được từ đây.

### 1.6 Chống gian lận
| Rủi ro | Cách chặn | Nguồn |
|---|---|---|
| Sửa luật sau khi thấy kết quả | Giao thức chốt 22/10 trước lượt đầu; mọi thay đổi ghi §8 kèm ngày, lý do; không áp ngược phiên đã niêm phong | `PROTOCOL.md` đầu file |
| Dự báo muộn | `run_day.sh` chỉ chạy khi t là phiên vừa xong và chưa tới 09:00 ngày làm việc kế tiếp | `run_day.sh` |
| Chạy lại chọn bản đẹp | `seal.py` từ chối phiên đã có; `NHIEM_VU_DEM.md` luật 2 | `seal.py` |
| Sửa file sau khi niêm phong | Hash trong ledger + git; ledger chỉ thêm dòng | `seal.py`, `NHIEM_VU_DEM.md` |
| Đổi model giữa chừng | sha256 model ghi §8; `team.json` mang `model_manifest_sha256`, `calib_sha256`, `lora_sha256`, `fact_sheets_sha256`; `gen_live_h2.py` assert sha LoRA | §8, `team/gen_live_h2.py` |
| Agent làm việc ngoài dự báo | agy chỉ còn quyền đọc web (chặn chạy lệnh, ghi, đọc file) | §8 22/10 |
| Giám sát can thiệp kết quả | Claude giám sát không có công cụ (`--tools ""`), chỉ chọn từ 5 việc cố định, script tự kiểm điều kiện | `supervise.sh`, `prompts/supervisor.md` |
| Web sửa dữ liệu | Backend chỉ SELECT từ schema `benchmark` | `BE/app/modules/benchmark/service.py` |
| Bản ghi trên DB bị đè | `publish_db.py` insert-only, chỉ điền `explanation` đang null | `publish_db.py` |

**Giới hạn của lớp chứng cứ (dữ kiện, không phải lỗi được ghi trong tài liệu):**
- `~/lb_runner` **không có git remote** [KIỂM 30/10: `git remote -v` rỗng].
- Từ 23/10 niêm phong chạy trên minipc, nên `~/FPT_Capstone/live_benchmark/` nằm **cùng máy** với bản gốc (`ssh minipc` trên chính minipc trỏ 127.0.0.1, `NHIEM_VU_DEM.md`). Chỉ bản laptop mới là bản khác máy.
- `~/FPT_Capstone/live_benchmark/` chỉ được chép `predictions/`, `ledger.jsonl`, `scores/`, báo cáo. Code và `PROTOCOL.md` ở đó là bản cũ 22/10 (77 dòng so với 191 dòng) [KIỂM 30/10].

### 1.7 Các hệ so sánh (§4)
| Hệ (file) | Định nghĩa | Thông tin dùng | Xác suất |
|---|---|---|---|
| `naive_flat.json` | Luôn ĐI NGANG | Không có | cố định p_flat 0,6 / p_down 0,2 / p_up 0,2 (`predict_naive.py`) |
| `naive_momentum.json` | Dấu của excess 5 phiên vừa qua, nếu vượt dải ĐI NGANG; trong dải thì FLAT | Giá đến hết t | FLAT 0,6/0,2/0,2; DOWN 0,25/0,5/0,25; UP 0,25/0,25/0,5 (`predict_naive.py`) |
| `gemini.json` | Gemini 3.8 Flash High (`gemini-3.8-flash-high`) qua agy, tự tìm web, prompt `prompts/agent_daily.md` (v2) | Thế giới mở: mọi thứ trên web đến lúc chạy, cộng bảng dữ liệu nhóm (mục 5) | agent tự cho, chuẩn hoá tổng = 1 |
| `team.json` | Head 1 `MHQc_live` + hiệu chỉnh; head 2 LoRA Qwen2.5-1.5B (`ck800` hoặc `ck1872`, mục 4) | Dữ liệu nhóm thu thập | hồi quy logistic 3 lớp trên điểm hạng |
| `claude.json` | **Không có.** Đổi sang Gemini ngày 22/10 vì chi phí (Claude khoảng 12 USD mỗi tối cho 47 mã). `predict_claude.py` giữ lại, không chạy (§8) | - | - |

Gemini chạy: 47 mã chia 10 lượt gọi, khoảng 5 mã mỗi lượt, 2 lượt song song mỗi tài khoản; lượt lỗi gọi lại một lần trên tài khoản khác; timeout mỗi lượt 1.500 giây (`predict_gemini.py`). Hết quota thì ghi thiếu, không đổi model (§7).

Prompt v2 khác v1 (`prompts/agent_daily.md`, `prompts/agent_daily_v1.md`, §8 22/10): thêm bảng 20 phiên OHLCV, chênh lệch so với trung vị 47 mã và khối ngoại ròng từ DB nhóm; thêm tần suất nhãn 60 phiên làm điểm xuất phát cho xác suất; bắt buộc ngày nguồn dd/mm/yyyy. Không hướng dẫn agent cách suy luận.

### 1.8 Đầu ra chuẩn
- Mọi hệ: JSON có `system`, `session`, `predictions[]`. Mỗi phần tử: `ticker`, `label` (UP/DOWN/FLAT), `p_flat`, `p_down`, `p_up`, `explanation`. Thứ tự lớp `lib.CLASSES = ["FLAT","DOWN","UP"]`.
- `gemini.json` thêm `n_expected`, `wall_s`, `started_at`; `gemini_raw.json` giữ nguyên văn câu trả lời từng lượt gọi làm chứng cứ.
- `team.json` thêm `score`, `n_expected`, `model_manifest_sha256`, `calib_sha256`, `news_cutoff`; từ phiên 29/10 có `started_at`; khi có lời giải thích thêm `explanation_model`, `lora_sha256`, `fact_sheets_sha256`, `gen`, `env`, `wording`.
- Lời giải thích Gemini: 120–220 từ, khuôn 5 phần (`[DỰ BÁO 5 PHIÊN: ...]`, Luận điểm chính, Bằng chứng, Bối cảnh, Yếu tố ngược chiều, Kết luận), tách sự kiện đã xác nhận với suy đoán, nêu điều kiện khiến dự báo sai, nguồn có ngày dd/mm/yyyy (`prompts/agent_daily.md`).
- Lời giải thích `team`: cùng khuôn; từ phiên 27/10 tiêu đề đổi thành MẠNH HƠN / YẾU HƠN / NGANG THỊ TRƯỜNG (§8 28/10).

### 1.9 Quy tắc chấm (§6, `score.py`, `run_day.sh`)
- **Khi nào:** `run_day.sh` gọi `score.py` ngay sau `seal.py`, tức khoảng 07:30–07:40 mỗi sáng làm việc. Phiên t chỉ có điểm khi DB đã có t+5 (`lib.labels_for` trả None nếu chưa). Lượt 08:00 thoát trước `score.py` nếu đã niêm phong.
- **Metric:** accuracy, MCC 3 lớp, F1 macro, AUC UP/DOWN (AUC của p_up − p_down trên các mã thật UP/DOWN), log-loss, trên mã hợp lệ. `score.py` tính log-loss tay vì sklearn giả định thứ tự cột khác.
- **Mã thiếu:** tính là ĐI NGANG, xác suất 1/3 mỗi lớp.
- **Bỏ qua:** file `_raw.json`; danh sách `EXCLUDED = {("2026-10-23","gemini")}`.
- **Phạm vi quét:** `score.py` duyệt thư mục `predictions/*`, không đọc ledger. `report.py` và `publish_db.py` thì đọc ledger.
- **KTC 95%:** bootstrap theo **phiên** (1.000 lần cho MCC; 2.000 lần cho chênh lệch ghép cặp, `score.py`).
- **Lời giải thích** (§6): hệ nhóm chấm bộ kiểm; agent chấm theo rubric R1–R7 + kiểm nguồn trích dẫn có thật. Mỗi tháng rút ngẫu nhiên 75 lời giải thích mỗi hệ (seed = yyyymm). Chưa thấy lần chấm nào (mục 9).

### 1.10 Kế hoạch phân tích (§6, chốt 22/10 trước khi có kết quả)
- **Giai đoạn:** 22/10/2026 đến khoảng 18/12/2026, dự kiến khoảng 42 phiên, báo cáo khi bảo vệ cuối tháng 12.
- **Thước đo chính:** chênh lệch **ghép cặp** (cùng mã, cùng phiên) của độ chính xác và log-loss giữa từng hệ và `naive_flat` / `naive_momentum`, và giữa `gemini` và `team` trên các phiên cả hai cùng có.
- **Thước đo phụ (mô tả):** MCC, F1 macro, AUC UP/DOWN theo hệ, có KTC.
- **Kiểm định dự kiến:** không có p-value; luật quyết định là KTC 95% bootstrap theo phiên, 2.000 lần.
- **Số phiên tối thiểu:** dưới 40 phiên chỉ báo cáo mô tả. Từ 40 phiên trở lên, chỉ kết luận "hệ A hơn hệ B" khi KTC của chênh lệch ghép cặp không chứa 0.
- **MCC:** chênh lệch MCC giữa các hệ dưới khoảng 60 phiên chỉ là sơ bộ. Đo trên val của LightGBM, ở 40 phiên khoảng 95% của MCC rộng khoảng 0,07. Vì giai đoạn chỉ có 42 phiên, kết luận về MCC trong báo cáo sẽ luôn ở mức sơ bộ.
- **Ngày thiếu:** ngày thiếu dự báo của một hệ thì loại khỏi phép so ghép cặp của hệ đó, không chạy bù.
- **Giới hạn đã ghi (§6, §7):** các cửa sổ 5 phiên chồng nhau nên số mẫu độc lập ít hơn nhiều so với số dòng; đến lúc bảo vệ chỉ có vài chục phiên, kết quả là bằng chứng sơ bộ.

### 1.11 Điều kiện chạy bù của hệ `team` (§4, quyết định 22/10)
Pipeline hằng ngày của nhóm chưa có lúc bắt đầu, nên `team.json` được chạy bù từ 22/10. Agent có web thì không chạy bù được; hệ nhóm thì được vì mọi đầu vào có mốc thời gian. Ba điều kiện:
1. **Model đóng băng trước khi chạy bù:** ghi sha256 vào §8, sau đó không train lại hay chỉnh theo kết quả các phiên benchmark.
2. **Đầu vào đúng thời điểm:** giá đến hết t; BCTC có `available_at` ≤ t; tin theo `publish_time`, không theo `crawled_at`. Giao thức định 2 bản: bản chính cắt tại `started_at` của agent, bản phụ cắt 14:15, "báo cáo cả hai". Thực tế chỉ có bản phụ (mục 5).
3. **Code pipeline đóng băng:** commit trước lần chạy bù đầu tiên (`b724a1d`, 26/10 19:03:07, trước backfill 19:03:23). Báo cáo phải ghi rõ "chạy bù đúng thời điểm", không phải chạy trực tiếp.

Phân loại theo phiên: `team` phiên 22, 23/10 là **chạy bù** (niêm phong 26/10, trước t+5 của cả hai phiên). Từ phiên 26/10 `team.json` có sẵn trước lần niêm phong đầu của phiên. Phần lời giải thích của 22, 23, 26/10 cũng là chạy bù (sinh đêm 27/10, chỉ dùng dữ liệu đến t, §8).

---

## 2. Trạng thái tới nay

### 2.1 Tổng quan
- **Đã niêm phong: 6 phiên** (22, 23, 26, 27, 28, 29/10) (`BAO_CAO_TONG_HOP.md`, `ledger.jsonl`). `ledger.jsonl` có 13 dòng.
- **Đã chấm: 1 phiên** (22/10, chấm 30/10 07:39) (`scores/SUMMARY.md`).
- **Chưa niêm phong: phiên 30/10.** Chỉ mới có `team.json` sha `eaaf80d1…`; `naive` và `gemini` sẽ chạy sáng 02/11; niêm phong 07:30 ngày 02/11.
- Phiên 23/10 đã có t+5 (30/10) nhưng chưa được chấm: `score.py` chỉ chạy lại lúc 07:30 sáng 02/11.

### 2.2 Niêm phong từng phiên (`ledger.jsonl`; commit `git log -- ledger.jsonl`)
| Phiên t | Niêm phong gốc | Commit | Niêm phong bổ sung |
|---|---|---|---|
| 22/10 | v1 22/10 22:14:38 → **huỷ** 23:01:53 → v2 22/10 23:08:34 | `ab59fb9` → `b73b4c2` → `e8125a1` | `team.json` 26/10 19:03:23 (`e0961a3`); `team_h2_raw.json` 27/10 09:37:41 (`c72665a`) |
| 23/10 | 26/10 07:30:22 | `a6dc9df` | `team.json` 26/10 19:03:23 (`cd35999`); `team_h2_raw.json` 27/10 09:37:41 (`5456700`) |
| 26/10 | 27/10 07:36:25 (đã gồm `team.json`) | `74e07c0` | `team_h2_raw.json` 27/10 09:37:42 (`dd52ba4`) |
| 27/10 | 28/10 07:38:03 | `4b58882` | không |
| 28/10 | 29/10 07:36:30 | `bec672d` | không |
| 29/10 | 30/10 07:39:33 | `f5ac0bf` | không |

**Toàn vẹn [KIỂM 30/10]:** sha256 mọi file trong dòng ledger hiệu lực của 6 phiên đều khớp cả `~/lb_runner` lẫn `~/FPT_Capstone/live_benchmark` (6/6/6/5/5/5 file).

### 2.3 Lượt chạy Gemini (`predictions/<t>/gemini.json`, `gemini_raw.json`)
| Phiên t | `started_at` | `wall_s` | Số mã | Tài khoản | Hạn gọi |
|---|---|---|---|---|---|
| 22/10 (v2) | 22/10 23:02:10 | 384 | 47/47 | acc2, 5, 6, 7 (3 lượt mỗi tài khoản) | 23/10 08:40 |
| 23/10 | 26/10 07:30:21 | 1 | **0/47** | 7 tài khoản | 26/10 08:40 |
| 26/10 | 27/10 07:30:18 | 367 | 47/47 | acc1, 2, 4, 5, 6, 7 | 27/10 08:30 |
| 27/10 | 28/10 07:30:16 | 467 | 47/47 | như trên | 28/10 08:30 |
| 28/10 | 29/10 07:30:18 | 372 | 47/47 | như trên | 29/10 08:30 |
| 29/10 | 30/10 07:30:19 | 553 | 47/47 | như trên | 30/10 08:30 |

Quota (`NHAT_KY_DEM.md`, `logs/`): `acc3` hết hoặc hỏng từ lượt 27/10 (0%) nên tự bị loại; 6 tài khoản còn lại 79–99% ở các lượt 28–30/10. Lượt 22/10 v2 quota gần cạn nên chỉ dùng 4 tài khoản. Các phiên 26–29/10 không phải gọi lại chunk nào (`logs/night_2026-10-27` đến `30.log`: `retried 0 chunks`).

### 2.4 Lượt chạy `team` (`daily.log`, `team.json`, §8)
| Phiên t | Head 1 chạy lúc | Nhãn trong file | calib sha | Lời giải thích |
|---|---|---|---|---|
| 22/10 | chạy bù, niêm phong 26/10 19:03:23; không có `started_at` | UP 25 / FLAT 22 | `0fa80839…` | ck800, file riêng `team_h2_raw.json`, sinh đêm 27/10 |
| 23/10 | như trên | UP 24 / FLAT 23 | `0fa80839…` | như trên |
| 26/10 | gửi tay 26/10 19:03:53 | UP 25 / FLAT 22 | `0fa80839…` | như trên |
| 27/10 | chạy bù 28/10 00:12:30 | UP 27 / DOWN 20 | `11d64508…` | ck800, trong `team.json` |
| 28/10 | 28/10 21:00:08 | DOWN 25 / UP 22 | `11d64508…` | **thiếu** (null 47/47) |
| 29/10 | `started_at` 29/10 21:00:11 | UP 24 / DOWN 23 | `11d64508…` | **thiếu** (null 47/47) |
| 30/10 | `started_at` 30/10 21:34:45 (chạy tay) | DOWN 25 / UP 22 | `11d64508…` | ck1872 47/47, chưa niêm phong |

### 2.5 Phân bố dự báo UP/DOWN/FLAT (đếm từ `predictions/<t>/*.json`; Gemini và momentum khớp `BAO_CAO_TONG_HOP.md`)
| Phiên t | gemini | naive_momentum | team (nhãn niêm phong) |
|---|---|---|---|
| 22/10 | 17/14/16 | 16/19/12 | 25/0/22 |
| 23/10 | 0/0/0 | 18/18/11 | 24/0/23 |
| 26/10 | 12/20/15 | 18/18/11 | 25/0/22 |
| 27/10 | 16/17/14 | 16/17/14 | 27/20/0 |
| 28/10 | 18/17/12 | 21/19/7 | 22/25/0 |
| 29/10 | 21/15/11 | 19/13/15 | 24/23/0 |
| 30/10 | chưa | chưa | 22/25/0 (chưa niêm phong) |

`naive_flat` luôn 0/0/47.

### 2.6 Kết quả phiên đã chấm: 22/10 (t+5 = 29/10)
Nhãn thật: DOWN 13, FLAT 15, UP 19 (`scores/SUMMARY.md`).

Từng phiên (`scores/per_session.csv`, cột `missing` = 0 cho mọi hệ). Một phiên duy nhất nên `scores/cumulative.csv` cho cùng số.

| Hệ | n | acc | MCC | F1 macro | AUC UP/DOWN | log-loss |
|---|---|---|---|---|---|---|
| gemini | 47 | 0.383 | 0.069 | 0.382 | 0.512 | 1.137 |
| naive_flat | 47 | 0.319 | 0.000 | 0.161 | 0.500 | 1.259 |
| naive_momentum | 47 | 0.234 | -0.147 | 0.243 | 0.261 | 1.238 |
| team | 47 | 0.426 | 0.107 | 0.329 | 0.413 | 1.078 |

Chênh lệch ghép cặp (`scores/SUMMARY.md`, `scores/paired.csv`; số phiên = 1):

| So sánh | Δ độ chính xác | Δ log-loss (âm = tốt hơn) |
|---|---|---|
| gemini − naive_flat | +0.064 | -0.122 |
| gemini − naive_momentum | +0.149 | -0.101 |
| naive_flat − naive_momentum | +0.085 | +0.021 |
| naive_momentum − naive_flat | -0.085 | -0.021 |
| team − naive_flat | +0.106 | -0.181 |
| team − naive_momentum | +0.191 | -0.160 |
| team − gemini | +0.043 | -0.059 |

**Đọc đúng:**
- 1 phiên, nên KTC trong file suy biến (cận dưới = cận trên = điểm), không mang thông tin. `SUMMARY.md`: "Mới 1 phiên (< 40): chỉ đọc mô tả, chưa kết luận".
- AUC của `team` 0.413 dưới 0,5 (`Process_phases/02_test_mot_lan_va_viet.md` cũng ghi).
- Phiên này `team` còn lỗi tên lớp T-032 (mục 3.1): số 42,6% chấm trên nhãn đã niêm phong, trong đó mọi "FLAT" thực ra là DOWN của model.

### 2.7 Số tham khảo T-032 cho phiên 22/10 [TỰ TÍNH, không phải số chính thức]
Tính từ `docs/team_label_fix_20261027.csv` (nhãn đổi lại tên) và `scores/outcomes.csv`. §8 quy định bảng này "chỉ để đọc, không vào phép chấm"; **điểm chính thức chấm theo nhãn đã niêm phong**.

| Bản | acc | MCC | F1 macro | log-loss | AUC UP/DOWN |
|---|---|---|---|---|---|
| Nhãn niêm phong (chính thức, tính lại khớp `per_session.csv`) | 0.426 (20/47) | 0.107 | 0.329 | 1.078 | 0.413 |
| Nhãn đổi lại tên (tham khảo) | 0.340 (16/47) | -0.007 | 0.262 | 1.118 | 0.413 |

Lý do chênh: 22 mã model nói DOWN nhưng niêm phong thành FLAT. Trong 22 mã đó có 9 mã thật sự FLAT (được tính đúng theo nhãn niêm phong) và 5 mã thật sự DOWN (đúng theo nhãn đổi tên). AUC không đổi vì cả hai cách đều giữ nguyên thứ tự theo `score`.

### 2.8 Mức trùng dự báo giữa các hệ [TỰ TÍNH, mô tả]
| Phiên t | gemini trùng momentum | gemini trùng team (nhãn niêm phong) |
|---|---|---|
| 22/10 | 17/47 | 13/47 |
| 26/10 | 19/47 | 11/47 |
| 27/10 | 21/47 | 10/47 |
| 28/10 | 23/47 | 15/47 |
| 29/10 | 25/47 | 13/47 |

### 2.9 Phiên bị huỷ, bị loại
| Trường hợp | Xử lý | Vì sao | Nguồn |
|---|---|---|---|
| Gemini + 2 naive, phiên 22/10 bản v1 | **Huỷ có ghi nhận** 22/10 23:01:53; file ở `predictions_void/2026-10-22_v1/` (4 file); DB `predictions_void` 141 dòng tag v1 [KIỂM 30/10] | Người dùng quyết định khoảng 23:00, trước 09:00 ngày 23/10, chưa có kết quả, trước khi chạy v2. Đánh giá v1: agent mất nhiều lượt tìm kiếm chỉ để lấy giá; xác suất làm tròn theo bậc 0,05 và lặp lại; nhiều nguồn chỉ ghi tháng; agy chạy được lệnh trên máy | `ledger.jsonl`, §8 |
| Gemini phiên 23/10 | **Loại khỏi mọi phép chấm** (không phải void: file vẫn niêm phong, 0 dự đoán) | Lỗi kỹ thuật, quyết định 26/10 trước khi có kết quả | §8, `score.py` `EXCLUDED` |
| Các hệ khác phiên 23/10 | Vẫn chấm | | §8 |
| Lời giải thích `team` phiên 28, 29/10 | Tính là **thiếu**, không chấm; head 1 vẫn chấm | PC1 tắt | §8 |

Không có phiên nào bị bỏ trống toàn bộ tính đến 30/10. 4 file bản v1 vẫn khớp hash ở dòng ledger đầu tiên [KIỂM 31/10].

---

## 3. Sự cố

### 3.1 T-032: lỗi tên lớp xác suất (phát hiện và sửa 27/10)
- **Lỗi:** `calibrate.py` và `predict_live.py` gọi lớp 0/1/2 là `p_down / p_flat / p_up`, thực ra lớp = `label_direction + 1` = FLAT / DOWN / UP. Hệ số đúng, chỉ sai tên (§8, `task_board.md`). Cũng có ở `phuong_an_A/prep.py`, `test_h2/prep_test.py` (`task_board.md`).
- **Bằng chứng:** trên Fval, ở nhóm điểm hạng thấp nhất, lớp 1 = 0,421, khớp tỷ lệ DOWN thật 0,429 (§8).
- **Ảnh hưởng:** phiên 22, 23, 26/10: mọi nhãn `FLAT` của `team` thực ra là DOWN (22 / 23 / 22 mã); `p_down` và `p_flat` đổi chỗ; nhãn UP và `score` đúng; lời giải thích của các mã đó viết theo kịch bản ĐI NGANG (§8). Điểm `score` của MHQc không bị ảnh hưởng. Test head 2 lần 1 và val A0_base cũng đổi chỗ (`task_board.md`).
- **Xử lý:** file niêm phong giữ nguyên, điểm chính thức chấm theo nhãn niêm phong; bảng tham khảo `docs/team_label_fix_20261027.csv` (141 dòng) chỉ để đọc. Từ phiên 27/10: tên lớp sửa, `calib.json` chỉ đổi trường `classes`, sha mới `11d64508…`; `calibrate.py`, `predict_live.py` tự kiểm "điểm thấp nhất thì DOWN cao nhất". Chạy lại 26/10 (không gửi): 22 FLAT → DOWN, 25 UP giữ nguyên, `score` y hệt. Commit `fc0ee74`.
- **Hệ quả:** từ phiên 27/10 head 1 gần như không ra FLAT (lớp ít nhất, khoảng 26% theo §8, khoảng 27% theo `BAO_CAO_CHINH.md`). Chuỗi `team` vì thế không đồng nhất: 3 phiên đầu dạng UP/FLAT, từ 27/10 dạng UP/DOWN.
- **Test head 2:** lần 2 kịch bản đúng C1–C7 97,4% (số chính); lần 1 97,3% bị đổi chỗ (`task_board.md`).

### 3.2 Phiên 23/10: Gemini 0/47
agy tự cập nhật 1.4.5 → 1.4.7 lúc 07:30:21, ghi đè binary đúng lúc 10 lượt gọi khởi động ("Text file busy"); script vẫn niêm phong lúc 07:30:22 (§8; `logs/night_2026-10-26.log`: `gemini: 0/47 valid predictions in 1 s`, `retried 10 chunks`). Không chạy lại. Từ phiên 26/10: agy 1.4.7, tắt tự cập nhật; cả đợt 0 mã thì `run_day.sh` chưa niêm phong mà đợi 1 phút gọi lại (đợt mới chỉ bắt đầu trước 08:15); hạn gọi dời về 08:30 (§8).

### 3.3 Task PC1 lỗi (26/10, 27/10)
- 26/10 tối: task `FinSTAR_TeamDaily` 21:00 lỗi `0x80070002` (Task Scheduler không tìm thấy `pwsh` bản Store); `team.json` 26/10 vẫn có vì đã gửi tay 19:03. Đã đổi sang đường dẫn đầy đủ (§8).
- 27/10 tối: PC1 tắt 18:46, bật lại 21:04 (event log, mục 3.9); `finish_20261027.ps1` dừng theo (log dừng ở 18:41:02). Task 21:00 chạy 21:09 lỗi `0x800710E0` (task đặt LogonType Interactive mà chưa đăng nhập). Phiên 27/10 chạy bù 28/10 00:12–00:22, gửi trước niêm phong (`Process_phases/01_tach_head_4_may.md` dòng 230; dòng đó ghi "khởi động lại 21:04", xem mục 8 dòng 18). Mục này **không thấy ghi trong §8**.

### 3.4 Phiên 28/10: lỡ head 2
Head 1 đúng giờ (21:00:08, DOWN 25 / UP 22). PC1 tắt từ menu Start 00:59 ngày 29/10 (Windows sự kiện 1074), bật lại 09:16, nên task 06:30 không chạy. `seal.py` 07:36 niêm phong `team.json` với `explanation` null 47/47. File giữ nguyên, lời giải thích tính là thiếu. **Bản chạy bù chỉ tham khảo:** `docs/team_20261028_h2_chay_bu.json` (sha `b36d38fd…`, khớp [KIỂM 30/10]), sinh 09:33 ngày 29/10, ck1872, C1–C7 97,9% (46/47; trượt C6 theo `explanations/REPORT_2026-10-28_2026-10-28.md`), từ chối 0%, ngược kịch bản đạt C7 23/23. Sinh sau giờ niêm phong nên không được coi là dự báo của phiên (§8). Phòng lần sau: bật WakeToRun; PC1 không được tắt qua đêm (§8).

### 3.5 Phiên 29/10: lỡ head 2
Head 1 đúng giờ (`started_at` 21:00:11, 47 mã). PC1 tắt 00:12 ngày 30/10, bật lại 09:35. `seal.py` 07:39 với `explanation` null 47/47; lượt tự chạy lại 09:42 bỏ qua vì đã niêm phong. Chưa có bản chạy bù (§8); minipc không có `live/fact_sheets_20261029.parquet` [KIỂM 30/10].

### 3.6 Phiên 30/10: head 1 trễ, head 2 sớm
- PC1 tắt 16:51 → 21:27 nên lỡ task 21:00. Lượt tự chạy lại 21:30:38 bị Windows từ chối (`0x800710E0`), không có dự báo. Đính chính §8: task 21:00 không bật StartWhenAvailable, chưa rõ cái gì kích hoạt lượt đó.
- Người dùng yêu cầu chạy bù: `run_daily.ps1 -T 2026-10-30` chạy tay 21:34 (`started_at` 21:34:45), 47 mã, DOWN 25 / UP 22. Sha sau head 1: `50200a10…` (`daily.log`).
- Head 2 chạy sớm bằng `run_h2_cron.ps1`, 21:35–21:46, vì PC1 đã tắt lúc 06:30 hai sáng liền. ck1872 47/47, C1–C7 97,9% (PVD trượt C5), từ chối 0%, ngược kịch bản đạt C7 21/21; sinh 205 giây. `team.json` sha `eaaf80d1…` (khớp [KIỂM 30/10]), chờ niêm phong 07:30 ngày 02/11.
- Lần đầu ck1872 vào phép chấm chuyển dần: dự kiến phiên 28/10 → 29/10 → **30/10** (§8).

### 3.7 Đổi lịch T-039 (30/10 khoảng 22:05, người dùng duyệt, §8)
Từ phiên 02/11: `run_daily.ps1` gọi `run_h2_cron.ps1` ngay sau head 1, trọn lượt khoảng 15 phút từ 21:00; task 06:30 giữ làm dự phòng. Thêm chốt: phiên đã có `team_with_expl.json` thì bỏ qua. Không đổi model, LoRA, cách sinh. Không áp ngược. **Chưa chạy thật qua Task Scheduler**, chờ tối 02/11 (`task_board.md` T-039, `Process_phases/02`). PC1 phải bật và đã đăng nhập khoảng 21:00–21:15 (`BAO_CAO_CHINH.md` §5).

### 3.8 Lỗi giám sát `status.py` (không có trong §8)
Lượt giám sát 30/10: `status.py` lỗi `KeyError 'wall_s'` (`logs/supervisor_2026-10-30.log`, `NHAT_KY_DEM.md`) vì dòng in dùng `j['wall_s']` cho mọi file có `started_at`, mà `team.json` từ phiên 29/10 có `started_at` nhưng không có `wall_s`. Giám sát không kiểm được sha, 3 lời giải thích mẫu, quota, publish, đĩa của phiên 29/10. Bản thân niêm phong và chấm không bị ảnh hưởng; sha phiên 29/10 đã kiểm tay [KIỂM 30/10]. Code `status.py` chưa đổi (ngày file 22/10), nên lỗi sẽ lặp ở các phiên sau.

### 3.9 Lịch tắt máy PC1 và cấu hình task [KIỂM 30/10: event log Id 1074/6005, `Get-ScheduledTask`]
| Tắt | Bật lại | Hệ quả |
|---|---|---|
| 27/10 00:50 | 27/10 00:56 | |
| 27/10 18:46 | 27/10 21:04 | lỡ 21:00 |
| 29/10 00:59 | 29/10 09:16 | lỡ head 2 phiên 28/10 |
| 29/10 15:36 | 29/10 18:58 | không ảnh hưởng |
| 30/10 00:12 | 30/10 09:35 | lỡ head 2 phiên 29/10 |
| 30/10 10:42 | 30/10 15:50 | không ảnh hưởng |
| 30/10 16:51 | 30/10 21:27 | lỡ 21:00 phiên 30/10 |

| Task | Giờ | StartWhenAvailable | WakeToRun | LogonType | Lần chạy cuối | Kết quả |
|---|---|---|---|---|---|---|
| `FinSTAR_TeamDaily` | 21:00 | False | True | Interactive | 30/10 21:30:38 | `0x800710E0` |
| `FinSTAR_TeamH2` | 06:30 | True | True | Interactive | 30/10 09:42:35 | `0x0` |

---

## 4. Pipeline live

### 4.1 Các bước theo thời gian (từ phiên 02/11; trước đó head 2 chạy 06:30 sáng hôm sau)
| # | Giờ | Máy | Script | Việc | Đầu ra |
|---|---|---|---|---|---|
| 1 | muộn nhất khoảng 20:21 (27–30/10) | minipc | job `auto-crawl@ohlcv` | Đưa giá phiên t vào DB | `finstar.ohlcv_daily` (§8) |
| 2 | 21:00 | PC1 gọi minipc | `run_daily.ps1` → `build_live_features.py --start T --end T` | Dựng đặc trưng bằng scaler đóng băng | `b2/daily/live_feats_<T>.parquet` |
| 3 | ngay sau | PC1 | `predict_live.py` | MHQc_live + hiệu chỉnh, 47 mã | `team_predictions/<T>/team.json` → scp sang `predictions/<T>/` trên minipc |
| 4 | ngay sau | minipc qua ssh | `run_h2_cron.ps1` → `run_h2_day.ps1` → `h2_facts/build_day.sh <T>` | Fact sheet, khoảng 7 phút, chỉ CPU, DB chỉ SELECT | `live/fact_sheets_<YYYYMMDD>.parquet` |
| 5 | ngay sau | PC1 GPU | `gen_live_h2.py` | Sinh + chấm C1–C7 + bộ kiểm chứng E3 | `explanations/<T>.parquet`, `team_with_expl.json` → scp đè `predictions/<T>/team.json` |
| 6 | 07:30 sáng hôm sau | minipc | `supervise.sh` → `night.sh` → `run_day.sh` | naive + Gemini, `seal.py`, `score.py` | ledger, git, `scores/` |
| 7 | ngay sau | minipc | `report.py`, `publish_db.py` | Báo cáo tổng hợp, nạp schema `benchmark` | `BAO_CAO_TONG_HOP.md`, DB |
| 8 | khi người dùng mở | minipc | FastAPI + React | Trang Benchmark, thẻ dự báo | Web (mục 7) |

Hai bản code `b2/` trên PC1 và `team/` trên minipc cùng sha cho 7 file: `predict_live.py`, `calibrate.py`, `run_daily.ps1`, `run_h2_cron.ps1`, `run_h2_day.ps1`, `build_live_features.py`, `gen_live_h2.py` [KIỂM 30/10].

### 4.2 Dựng đặc trưng bằng scaler đóng băng (`b2/build_live_features.py`)
- Nguồn: `finstar.ohlcv_daily`, `finstar.features_daily`, `finstar.macro_daily`, `news.news_media_attention_v2_4`, `news.news_media_attention_live`, `news.news_articles_input`, `news.news_articles_live`.
- Luật giống lúc train: giá trị = clip((x − center)/scale, ±5), `slog` = sign·log1p|x| trước; binary giữ nguyên; thiếu = NaN. Tham số lấy từ `token_spec.json` đóng băng.
- 8 cột sổ lệnh / khối ngoại lấy giá trị của phiên trước cùng mã: `obi5, szr5, fnet5, fown, fown_chg20, m_foreign, foreign_net_share, foreign_gross_share`.
- `center`, `scale` đọc từ `token_spec.json`; `build_live_features.py` không fit lại trên dữ liệu live.

### 4.3 Kiểm khớp 61/62 cột
- `build_live_features.py --check` so với token train 01/08–16/09/2026 (mặc định trong code).
- **Kết quả:** dựng 62 cột; 61/62 khớp, sai lệch ≤ 2,4e-7; riêng `news_n_articles_5s` lệch 0,5% dòng (DB thiếu vài bài so với snapshot); cột lịch khớp toàn bộ lịch sử (`Process_phases/01_tach_head_4_may.md` dòng 103). Đây là nguồn duy nhất của con số này.
- **Đếm cột:** manifest có 65 cột = tech 22, trade 6, media 18, macro 15, cal 3, sector 1 (`team/MHQc_live_manifest.json`). 62 cột dựng từ DB + 2 cột `policy_*` đóng băng từ phiên train cuối + `sector` (`predict_live.frozen_context`).

### 4.4 Head 1: MHQc_live
- MHQc: 5 LightGBM, mỗi model một kỳ hạn h = 1..5, 5 seed, 25 booster; điểm = TB 5 kỳ hạn của hạng trong ngày của (p_up − p_down), TB 5 seed (`team/MHQc_live_manifest.json`, `eval_mhqc/RESULTS.md`). Hạng trong ngày tính trên 47 mã.
- MHQc_live = MHQc bỏ 14 cột không dựng được cho phiên mới (`tab_0..5`, 8 cột `macro.mt_*`; nguồn dừng 23/09/2026 hoặc không có nguồn), còn 65 cột.
- Luật ghi trước "không kém hơn" (ngưỡng −0,005), `eval_mhqc/RESULTS.md`:

| AUC UP/DOWN | F2023 | F2024 | Fval | TB |
|---|---|---|---|---|
| MHQc (79 cột) | 0,5642 | 0,5446 | 0,5749 | 0,5612 |
| MHQc_live (65 cột) | 0,5621 | 0,5444 | 0,5720 | 0,5595 |

Chênh ghép cặp: F2023 −0,0020 [−0,009; +0,006]; F2024 −0,0002 [−0,006; +0,005]; Fval −0,0029 [−0,011; +0,004]. TB −0,0017: đạt.
- Train trên mọi dòng có nhãn đến 16/09/2026. `manifest.json` sha `8b4aa7134379d1a3f0bd8b16030ad99064c793610847662cd2ce665108031410` (§8; khớp PC1 và minipc [KIỂM 30/10]). Bảng `ready_to_train_v4_4` sha `d1d3f1b7…`, token sha `d0c512b1…` (manifest).
- **Không có số test riêng cho MHQc_live.** AUC test 0,520 [0,497; 0,544] là của MHQc 79 cột (`eval_mhqc/RESULTS.md`, `task_board.md` T-011).

### 4.5 Hiệu chỉnh xác suất (`b2/calibrate.py`, `b2/calib_report.csv`)
- Hồi quy logistic 3 lớp, C = 1, trên [s, s², (s − 0,5)·|s − 0,5|], s = điểm ngoài mẫu ∈ [0, 1]. Nhãn = lớp có xác suất cao nhất, chốt trước.
- Chấm: fit F2023 + F2024, chấm Fval: log-loss 1,0815 so với 1,0870 của mốc tỷ lệ lớp; đúng 0,4108 so với 0,3791; ECE 0,0227; giữ 10% / 20% / 50% dòng tự tin nhất đúng 0,470 / 0,445 / 0,430.
- Bản live fit lại trên điểm ngoài mẫu cả 3 fold dev, n = 28.756, không dùng test (`team/MHQc_live_calib.json`). sha hiện tại `11d645089ba60c8506f02e145f860f34caf3c10b905bf96b8c0016b618ad031d` (khớp [KIỂM 30/10]); sha trước sửa T-032 `0fa80839…`.
- Nhãn trong `calib_report.csv`: cột `pred_share_down/flat/up` = 0.00/0.46/0.54 vẫn mang tên cũ; đọc đúng sau T-032 là FLAT 0 / DOWN 0,46 / UP 0,54.

### 4.6 Fact sheet (`h2_facts/README.md`, `build_day.sh`)
- Chạy lại chuỗi GT v12 theo luật, không LLM, không GPU, không layer 2, dữ liệu DB đến ngày t. Đầu ra 47 dòng `fact_sheet_vi`, `selected_facts_json` (cờ ngược kịch bản cho C7).
- Thoát mã 2, không ghi gì, nếu DB thiếu dòng t (ít hơn 47 ở `ohlcv_daily` / `features_daily` / `features_explain`, hoặc không có `macro_daily`). Phiên bị bỏ thì không tự điền.
- **Kiểm nghiệm thu (26/10):** so 79.676 mẫu cũ với `ready_to_train_v4_4`: `fact_sheet_vi` 100%, `l2_input_json` 100%, `selected_facts_json` 99,92%, `facts_all_json` 94,41% (khác biệt chỉ ở `source_span`).
- **Không nhìn tương lai:** 22/10 và 23/10 ban đầu dựng với dữ liệu đến 26/10; dựng lại với dữ liệu đến đúng ngày đó: 47 + 47 tờ y hệt.

### 4.7 Sinh head 2 (`b2/gen_live_h2.py`, `b2/HEAD2_LIVE.md`, §8)
- Prompt như lúc train; kịch bản = nhãn head 1 trong `team.json`. Greedy, tối đa 480 token, repetition_penalty 1,05, lô 8 trong từng phiên. Môi trường unsloth 2026.10.6, transformers 5.17.0, torch 2.11.0+cu128 (trường `env`).
- Sinh trộn nhiều phiên trong một lô làm chữ đổi theo mã đi cùng lô (26/10 chỉ trùng 15/47), nên luôn sinh theo từng phiên. Chạy lại cùng môi trường cho y hệt chữ (3 lần).
- **Bộ kiểm chứng E3:** trượt C2/C3/C4 thì thay bằng câu từ chối `[KHÔNG ĐỦ BẰNG CHỨNG] …`.
- **Chữ hiển thị** (`market_wording`, từ phiên 27/10): đổi tiêu đề và dòng Kết luận sang "so với thị trường"; thân bài giữ nguyên. C1–C7 chấm trên **chữ gốc**, lưu ở `explanations/<ngày>.parquet` cột `explanation_gen`.
- **LoRA:**

| Đoạn | LoRA | sha `adapter_model.safetensors` |
|---|---|---|
| phiên 22–27/10 | `q15b` bước 800 (`ck800`) | `88879593fb3ca2db6cb8841c4821961d0c52ea26f1e7e15348f52148e570a120` |
| từ phiên 28/10 (vào chấm từ 30/10) | `q15b_ck1872` (chạy tiếp hết 1 epoch, 1.875 bước, chọn theo inner) | `0b257e72116c2688d8f652f0faf791bf7d6f07618ff1bdea5e79f5a0a9a86c9c` |

- **Không có số test cho ck1872.** 97,4% (1.000 mẫu) là của ck800, test đã dùng hết. Báo cáo ghi tách hai đoạn (§8).

Chất lượng theo phiên live (C1–C7 tự động, không phải chấm rubric):

| Phiên | LoRA | Kịch bản | Đạt C1–C7 | Từ chối | Ngược kịch bản / đạt C7 | Nguồn |
|---|---|---|---|---|---|---|
| 22/10 | ck800 | sai (T-032) | 100% | 0% | 11 / 100% | `HEAD2_LIVE.md` |
| 23/10 | ck800 | sai (T-032) | 95,7% | 0% | 10 / 90% | `HEAD2_LIVE.md` |
| 26/10 | ck800 | sai (T-032) | 97,9% | 0% | 12 / 100% | `HEAD2_LIVE.md` |
| 27/10 | ck800 | đúng | 97,9% | 0% | 25 / 96% | `explanations/REPORT_2026-10-27_2026-10-27.md` |
| 28/10 | ck1872 | đúng | 97,9% (bản tham khảo, không chấm) | 0% | 23 / 100% | `explanations/REPORT_2026-10-28_2026-10-28.md` |
| 29/10 | không có | | | | | |
| 30/10 | ck1872 | đúng | 97,9% | 0% | 21 / 100% | `h2_day.log` |

Thử trước khi đổi LoRA, cùng 188 mẫu 22–27/10 với kịch bản đã sửa tên lớp: ck800 97,3%, ck1872 98,9% (§8; bản ck1872 theo phiên 100 / 100 / 97,9 / 97,9%, `eval_live/q15b/REPORT_2026-10-22_2026-10-27.md`). Val 200 mẫu: ck800 97,5%, ck1872 99,5% (§8).

### 4.8 Thời điểm dữ liệu cắt
| Thành phần | Mốc | Nguồn |
|---|---|---|
| Giá, khối lượng head 1 | đến hết phiên t | §4, `build_live_features.py` |
| 8 cột sổ lệnh / khối ngoại head 1 | lùi 1 phiên (giá trị t−1) | `build_live_features.py` |
| Tin head 1 (media) | 14:15 ngày t (`decision_regime = 'intraday_atc'`, `team.json`: `news_cutoff`). Nhóm media chiếm 0,56% gain | §8 26/10 |
| Tin head 2 (fact sheet) | bài đăng đến 14:15 ngày t (Asia/Ho_Chi_Minh) | `h2_facts/README.md`, §8 27/10 |
| Vĩ mô | `finstar.macro_daily` theo ngày t; 2 cột chính sách đóng băng từ phiên train cuối. 6 phiên gần nhất `spx_age_days`, `usd_age_days`, `brent_age_days` = 1 (= 3 ở thứ Hai 26/10), `vni_age_days` = 0, nghĩa là số Mỹ, USD, dầu là của ngày trước t. Đọc lúc 31/10 01:17, không phải lúc chạy | `build_live_features.py`, `predict_live.py`, [KIỂM 31/10] |
| Khối ngoại trong fact sheet head 2 | **gồm cả phiên t**, không lùi 1 phiên như head 1. `v7_feat_market.py` cộng dồn 5 / 20 phiên không có `shift`. Kiểm số: FPT phiên 30/10 fact sheet ghi −22,8%; tính lại 20 phiên đến 30/10 ra −22,8%, lùi 1 phiên ra −23,1% | `h2_facts/scripts/v7_feat_market.py`, `h2_facts_live/fact_sheets_20261030.parquet`, [KIỂM 31/10] |
| BCTC trong fact sheet | không có báo cáo sau v5: đa số Q2/2026; MWG Q1/2026; SBT Q4/2025; SSI, VCI Q3/2025; VND Q2/2025. KQ quý 3 chỉ vào qua tin | `h2_facts/README.md` |
| Sự kiện rủi ro HOSE | đến 02/10/2026 | `h2_facts/README.md`, §8 |
| ESG | sổ v32 đóng băng; số HĐQT sai khoảng 38% so với PDF (T-009) | `h2_facts/README.md`, §8 |
| Tin tức bị thiếu | 26/09–21/10 không có trong DB; `news_n_articles_5s` đếm thiếu cho phiên 22–23/10 | §8 |
| `fown`, `fown_chg20` | NaN ở 16, 23, 26/10 | §8 |
| Gemini | web đến `started_at` (mục 2.3) | `gemini.json`, §3 |
| Giờ dựng fact sheet | trước 02/11: 06:30 sáng hôm sau (thực tế 27/10 lúc 00:19 ngày 28/10; 28/10 lúc 09:30 ngày 29/10; 30/10 lúc 21:41); từ 02/11: khoảng 21:00 | §8, ngày file `live/` |

### 4.9 Đưa lên web (`publish_db.py`)
- Đọc `lib.ledger()` nên **phiên chưa niêm phong không lên web** (30/10 chưa có trên DB [KIỂM 30/10]).
- Ghi vào schema `benchmark`: `sessions`, `predictions`, `outcomes`, `scores_session`, `scores_cumulative`, `scores_paired`, view `v_compare`. `sessions` và `predictions` chỉ insert (`on conflict do nothing`), trừ việc điền `explanation` đang null từ `team_h2_raw.json`. 4 bảng điểm xoá và nạp lại mỗi lần.
- Trạng thái DB [KIỂM 30/10]: `predictions` 1.081 dòng, `sessions` 6, `outcomes` 47. Mỗi phiên 47 dòng mỗi hệ; `team` có 47 lời giải thích ở 22, 23, 26, 27/10, 0 ở 28, 29/10; không có dòng `gemini` phiên 23/10.

### 4.10 Các chốt an toàn trong pipeline
| Tình huống | Pipeline làm gì | Nguồn |
|---|---|---|
| Phiên đã niêm phong hoặc không kiểm được ledger | `run_daily.ps1`, `run_h2_cron.ps1` bỏ qua, không gửi gì | `run_daily.ps1`, `run_h2_cron.ps1` |
| Phiên đã có `team_with_expl.json` | `run_daily.ps1` bỏ qua, để không đè bản có lời giải thích | `run_daily.ps1`, §8 30/10 |
| DB chưa có giá phiên t | `run_daily.ps1` ghi "không có phiên", thoát 0, không dự báo | `run_daily.ps1`, `daily.log` |
| DB chưa đủ dữ liệu cho fact sheet | `build_day.sh` thoát mã 2, không ghi gì | `build_day.sh` |
| Head 2 lỗi | `team.json` giữ `explanation = null`, task 06:30 chạy lại | §8 27/10, §8 30/10 |
| Sai thứ tự lớp | `predict_live.py` assert điểm thấp nhất cho DOWN cao nhất | `predict_live.py` |
| Thiếu mã, thiếu cột, thiếu ngành | `predict_live.py` assert đủ 47 mã, đủ cột, có ngành | `predict_live.py` |
| LoRA khác bản đã ghi | `gen_live_h2.py` assert sha | `gen_live_h2.py` |
| Fact sheet khác mã với `team.json` | `gen_live_h2.py` assert | `gen_live_h2.py` |
| PC1 tắt cả tối lẫn sáng | Phiên đó thiếu `team`; `seal.py` vẫn niêm phong các hệ còn lại | §3, §8 26/10 |

---

## 5. Khác biệt thông tin giữa FinSTAR và agent Gemini

| Khía cạnh | FinSTAR (`team`) | Gemini | Nguồn |
|---|---|---|---|
| Lúc chạy | 21:00 tối phiên t (head 1) | 07:30 sáng phiên kế tiếp; riêng 22/10 v2 chạy 23:02 | §3, §8, `gemini.json` |
| Mốc tin | 14:15 ngày t | đến `started_at`, gồm tin sau đóng cửa, qua đêm, sáng sớm | §4, §8, `team.json`, `gemini.json` |
| Phạm vi tin | tin 3 nguồn nhóm thu thập | toàn web, toàn ngành, tin vĩ mô, báo cáo CTCK, HOSE/HNX | §4, §5, `prompts/agent_daily.md` |
| Giá | đến hết t | bảng 20 phiên OHLCV, khối lượng, lợi suất, chênh trung vị 47 mã từ DB nhóm (prompt v2) | §8, `predict_gemini.py` |
| Khối ngoại / sổ lệnh | head 1 dùng giá trị lùi 1 phiên; fact sheet head 2 gồm cả phiên t (mục 4.8) | bảng có khối ngoại ròng đến phiên t, không có sổ lệnh | `build_live_features.py`, `v7_feat_market.py`, `predict_gemini.py` |
| Tần suất nhãn | model học từ train | prompt cho tần suất 60 phiên gần nhất (log 30/10: FLAT 28, DOWN 36, UP 36) | `prompts/agent_daily.md`, `logs/night_2026-10-30.log` |
| BCTC | số cũ (đa số Q2/2026), head 1 không dùng BCTC số | tự tìm KQKD mới nhất trên web | `h2_facts/README.md`, `Project_proposal.md` |
| Cách đoán | LightGBM trên đặc trưng số, argmax; từ phiên 27/10 chỉ ra UP/DOWN | LLM tự suy luận, 3 nhãn, tự cho xác suất | §8, `predictions/` |
| Lời giải thích | Sinh từ fact sheet đã kiểm, theo nhãn head 1, có bộ kiểm C1–C7 + E3 | Tự viết kèm nguồn; kiểm bằng giám sát 3 mẫu mỗi ngày, rubric R1–R7 theo kế hoạch | §6, §8, `prompts/supervisor.md` |

**Ghi nhận trong giao thức:**
- Lợi thế thời gian nghiêng về agent, được ghi nhận, **không giới hạn** (người dùng chọn 22/10) (§7, §8).
- "Bản chính" cắt tin tại `started_at` cho `team` **chưa dựng** vì media tính theo mốc giờ cố định; chỉ có "bản phụ" 14:15 (§8 26/10).
- Nhãn tính từ đóng cửa t nên chứa cả phản ứng giá lúc mở cửa t+1. Phase 7 đo được tin qua đêm làm giá lệch khoảng 0,4 điểm % lúc mở cửa. Một phần độ chính xác của agent có thể đến từ tin ra sau 14:45, mà nhà đầu tư quyết định lúc đóng cửa không có (§7).
- Web hiện đoạn: "Khác biệt thông tin: FinSTAR chỉ dùng dữ liệu nhóm thu thập (giá đến hết phiên, tin tức đến 14:15 của phiên). Agent tự tìm web đến lúc bắt đầu chạy (giờ ghi ở trên, thường 07:30 sáng phiên kế tiếp), nên thấy thêm tin ra sau giờ đóng cửa; lợi thế này nghiêng về agent." (`BenchmarkPage.tsx`).

- Sổ lệnh: khảo sát 22/10 không thấy nguồn miễn phí hay rẻ có ảnh chụp sổ lệnh lịch sử hoặc dư lệnh ATC của HOSE 2020–2026 (`docs/NGUON_SO_LENH.md`). Head 1 chỉ có chỉ số sổ lệnh lùi 1 phiên (`obi5`, `szr5`).

**Độ lệch giờ [TỰ TÍNH]:** từ 14:15 ngày t đến 07:30 phiên kế tiếp là 17 giờ 15 phút; phiên thứ Sáu đến 07:30 thứ Hai là 65 giờ 15 phút.

---

## 6. Lịch dự kiến đủ khoảng 40–42 phiên

Toàn bộ mục này là [TỰ TÍNH] theo lịch ngày làm việc, giả định **không có ngày nghỉ sàn và không phiên nào bị bỏ trống** từ 22/10 đến 25/12/2026. Chưa đối chiếu lịch nghỉ chính thức của HOSE. Giờ chấm theo `run_day.sh`: sáng làm việc kế tiếp sau t+5.

| Giai đoạn | Số phiên | Số thứ tự |
|---|---|---|
| 22–30/10 | 7 | #1–#7 |
| 02–30/11 | 21 | #8–#28 |
| 01–18/12 | 14 | #29–#42 |

| Mốc | Phiên t | t+5 | Có điểm lúc 07:30 ngày |
|---|---|---|---|
| #1 | 22/10 | 29/10 | 30/10 (đã xảy ra) |
| #2 | 23/10 | 30/10 | 02/11 |
| #7 | 30/10 | 06/11 | 09/11 |
| #22 | 20/11 | 27/11 | 30/11 |
| #36 | 10/12 | 17/12 | 18/12 |
| #37 | 11/12 | 18/12 | 21/12 |
| #40 | 16/12 | 23/12 | **24/12** |
| #41 | 17/12 | 24/12 | **25/12** |
| #42 | 18/12 | 25/12 | **28/12** |

Số phiên **đã có điểm** theo ngày (đếm tới 07:39 ngày đó, trong 42 phiên):

| Ngày | Tất cả hệ trừ gemini | gemini và cặp `team − gemini` (bỏ 23/10) |
|---|---|---|
| 30/11 | 22 | 21 |
| 15/12 | 33 | 32 |
| 18/12 | **36** | 35 |
| 21/12 | 37 | 36 |
| 24/12 | **40** | 39 |
| 25/12 | 41 | **40** |
| 28/12 | 42 | 41 |

**Điểm cần lưu ý cho báo cáo:**
- Ngưỡng 40 trong code và web tính trên phiên **đã chấm** (`score.py`: `A.session.nunique() < 40`; web: `n_sessions`).
- Đến 18/12 mới có khoảng 36 phiên đã chấm, không phải 40. Muốn đủ 40 phiên đã chấm cho mọi hệ phải chờ tới 24/12, cặp có `gemini` tới 25/12.
- Mọi phiên trước đó chỉ được báo cáo mô tả (§6).
- Ngày bảo vệ chính xác chưa có trong tài liệu, chỉ có "cuối tháng 12" (mục 9).

**Việc đã lên lịch gần:** 07:30 ngày 02/11 niêm phong 30/10, chấm 23/10 (T-040); tối 02/11 chạy thật lịch mới T-039.

**Lời giải thích theo lịch:**
- Chấm rubric theo tháng, seed = yyyymm (§6), nên trong giai đoạn có 3 đợt: 202610, 202611, 202612. Chưa đợt nào chạy.
- Hệ `team` chia 2 đoạn, báo riêng (§8): ck800 phiên 22, 23, 26, 27/10 (188 mẫu, 3 phiên đầu kịch bản sai T-032); ck1872 từ phiên 30/10. Phiên 28, 29/10 tính là thiếu.
- Vì `team` thiếu 2 phiên, lời giải thích `team` luôn ít hơn head 1 ít nhất 2 phiên (94 mẫu) [TỰ TÍNH].

---

## 7. Web FinSTAR Console: phần phục vụ kiểm chứng

Địa chỉ `https://finstar.pp.ua`, trang `/app/benchmark` (`UI_UX/docs/deploy.md`, `FE/src/app/shell/nav.tsx`). Cần đăng nhập (`router.py`: `Depends(get_current_principal)`). Backend chỉ SELECT từ schema `benchmark` (`service.py`). API: `/benchmark/status`, `/leaderboard`, `/sessions`, `/sessions/{phiên}`, `/sessions/{phiên}/{mã}`.

| Phần | Nội dung | Phục vụ gì |
|---|---|---|
| Dòng trạng thái | "Đã niêm phong N phiên (từ … đến …). M phiên đã có kết quả." | Thấy tiến độ |
| Ô "Cách chấm & giao thức" | Nhãn, kỳ hạn, metric, KTC, kết quả chính đã đăng ký trước | Công khai luật chấm |
| Bảng xếp hạng | acc, MCC [KTC], AUC UP/DOWN, log-loss, số phiên. Cảnh báo khi < 40 phiên | Kết quả cộng dồn |
| Bảng "So với mốc" | Δ acc, Δ log-loss kèm KTC; dấu ★ khi KTC không chứa 0 | Thước đo chính |
| Lịch sử theo ngày | Chọn phiên, tìm mã, lọc "hai bên khác nhau", lọc đúng/sai; mỗi mã: dự đoán agent, FinSTAR, kết quả thật hoặc ngày dự kiến | Soi từng dự báo |
| Khối "Minh bạch" | Giờ niêm phong, giờ mỗi hệ bắt đầu chạy (phiên 22–28/10 của FinSTAR ghi "file phiên này không ghi giờ chạy"), sha256 từng file (bấm xem đủ), đoạn khác biệt thông tin | Chứng minh không sửa sau |
| So sánh 2 cột | Nhãn, thanh xác suất 3 lớp, lời giải thích hai bên, excess thật | Soi chất lượng giải thích |
| Tab "Chạy thử ngay" | **Vô hiệu**, ghi "Sắp có" | Chưa làm |
| Thẻ "Dự báo FinSTAR" trên trang chi tiết mã (`ForecastCard.tsx`) | Nhãn so với thị trường, 3 xác suất, lời giải thích của `team` ở phiên niêm phong mới nhất | Sản phẩm cho người dùng cuối |

**Không thuộc kiểm chứng live:** tab MLOps, trang "Dự báo & giải thích" (run `72f70609…`) là dữ liệu **val**: 5.358 dự báo, MCC 0,068 [0,043; 0,093], IC 0,110 [0,074; 0,148] (`task_board.md` T-037). Không dùng số này như kết quả live.

**Điểm lệch cần biết:**
1. `benchmark.sessions.files` của 22/10 và 23/10 chỉ có 4 file (không có `team.json`, `team_h2_raw.json`), của 26/10 không có `team_h2_raw.json` [KIỂM 30/10], vì `publish_db.py` dùng `on conflict (session) do nothing`. Khối "Minh bạch" các phiên đó không hiện hash của FinSTAR, dù ledger có.
2. Dấu ★ theo code `significant(lo, hi)` chỉ xét KTC không chứa 0. Với 1 phiên KTC suy biến nên mọi dòng chênh khác 0 đều có ★, trong khi cùng trang cảnh báo "chỉ mô tả". Đọc từ code, chưa mở trình duyệt.
3. `ForecastCard.tsx` ghi "trung vị 48 mã HOSE"; luật chấm live là trung vị 47 mã (§2).
4. Phiên 22, 23, 26/10 web hiện `team` theo nhãn niêm phong (FLAT = ĐI NGANG), không hiện bản đổi tên.
5. Web có câu "mỗi phiên chỉ niêm phong một lần"; ledger có thêm dòng bổ sung cho `team.json`, `team_h2_raw.json`.
6. `expectedResultDate` chỉ bỏ thứ Bảy, Chủ nhật, không tính ngày nghỉ sàn (`api.ts`).
7. `BenchmarkPage.tsx` + test đang sửa chưa commit (T-041), đã deploy 29/10 11:54 (`Process_phases/02`). `benchmark.predictions_void` có 141 dòng nhưng code trang không hiện ghi chú bản huỷ.

---

## 8. Mâu thuẫn giữa các tài liệu

| # | Nội dung | Bên A | Bên B | Bản nên dùng |
|---|---|---|---|---|
| 1 | Giờ niêm phong phiên 22, 23, 26/10 | `BAO_CAO_TONG_HOP.md`: 27/10 09:37 (dòng ledger cuối, là backfill) | Ledger gốc và DB web: 22/10 23:08:34; 26/10 07:30:22; 27/10 07:36:25 | Bảng 2.2 |
| 2 | Hệ `team` | `BAO_CAO_TONG_HOP.md` (chuỗi gán cứng trong `report.py`): "sẽ được chạy bù sau", bảng từng phiên không có cột team | Đã có từ 22/10, đã chấm | Bên B |
| 3 | "Một lần" | §3, web: mỗi phiên niêm phong một lần | Ledger: 22, 23, 26/10 có dòng bổ sung, thêm file mới, hash cũ giữ nguyên | Viết rõ "file đã niêm phong không đổi; có thể thêm file mới" |
| 4 | Mốc tin `team` | §4 đ.2 và `WEB_BENCHMARK_PAGE_SPEC.md` §5: bản chính cắt tại `started_at` | §8 26/10, `team.json`: chỉ có bản 14:15 | Bên B |
| 5 | Giờ agent chạy | §7, spec web: buổi tối | §3, §8, `gemini.json`: 07:30 sáng hôm sau | Bên B |
| 6 | Head 1 ra nhãn gì | §8 26/10: "chỉ ra UP / FLAT" | §8 27/10 T-032: thực ra UP / DOWN | Bên B |
| 7 | Luật 23/10 của Gemini | `NHAT_KY_DEM.md`: "Gemini chấm ĐI NGANG" | §8 26/10, `EXCLUDED`: loại khỏi mọi phép chấm | Bên B |
| 8 | Nhóm so sánh của nhãn | §2, prompt, web Benchmark: 47 mã | §8 28/10, `market_wording`, `ForecastCard`: 48 mã; §4 "48 mã" | Live 47 mã; train 48 mã |
| 9 | Tần suất chấm lời giải thích | §6 mục Chấm: mỗi tuần | §6 Kế hoạch phân tích, `NHIEM_VU_DEM.md`: mỗi tháng 75 mẫu | Mỗi tháng (kế hoạch chốt trước) |
| 10 | Bộ kiểm `team` | §6: C1–C10 | §8, code: C1–C7 | C1–C7 |
| 11 | C1–C7 141 mẫu ck800 | §8, `HEAD2_LIVE.md`: 97,9% (kịch bản đổi chỗ) | `HEAD2_LIVE.md` cuối, §8: cùng kịch bản đúng 97,3% (188 mẫu) | Ghi cả hai, nói rõ kịch bản |
| 12 | "Đủ 40 phiên" | `CHUONG_KET_QUA_DAN_Y.md`: đủ khoảng 40 phiên (dự kiến 18/12) | `score.py`: 40 phiên đã chấm, tới 24/12 (mục 6) | Tách "niêm phong" với "đã chấm" |
| 13 | Cách bootstrap | §6, `score.py`: theo phiên | `CLAUDE.md`, phần train: khối 5 phiên | Live theo phiên, ghi rõ khác dev/test |
| 14 | StartWhenAvailable | Trước đó ghi cả hai task | §8 đính chính; [KIỂM 30/10] chỉ task 06:30 bật | Bên B |
| 15 | Phiên đã chấm trong nhật ký | `NHAT_KY_DEM.md` dòng 29/10: chưa có số phiên đã chấm | `scores/SUMMARY.md`: 1 phiên | Bên B (nhật ký thiếu do `status.py` lỗi) |
| 16 | PROTOCOL hai bản | `~/FPT_Capstone/live_benchmark/PROTOCOL.md`: 77 dòng, 22/10 | `~/lb_runner/.../PROTOCOL.md`: 191 dòng | `lb_runner` |
| 17 | Tỷ lệ FLAT | §8: khoảng 26% | `BAO_CAO_CHINH.md` §6: khoảng 27% | Ghi "khoảng 26–27%"; tần suất 60 phiên live là 28% (log) |
| 18 | PC1 tối 27/10 | `Process_phases/01` dòng 230: "khởi động lại 21:04" làm script dừng | Event log: tắt 18:46:53, bật 21:04:41; log script dừng ở 18:41:02 [KIỂM 30/10] | Event log |
| 19 | Mốc khối ngoại của hệ nhóm | `Project_proposal.md`: chỉ dùng dữ kiện có trước 14:45; `CLAUDE.md`: token sổ lệnh / khối ngoại phải `no_ob` hoặc `ob_lag1` vì chưa công bố lúc 14:45 | Head 1 đúng luật (lùi 1 phiên); fact sheet head 2 gồm khối ngoại phiên t (mục 4.8). Web chỉ ghi "tin tức đến 14:15" | Ghi rõ từng head. Chưa rõ luật `CLAUDE.md` có áp cho fact sheet không: cần người dùng quyết. Không phải nhìn tương lai vì head 2 chạy sau đóng cửa và không tạo nhãn |

---

## 9. Chưa đọc được / còn thiếu

**Không tìm thấy:**
- Rubric `GroundTruth/audit/quality_2026-10-22/REPORT.md`: không có trên minipc (tìm trong `~`) lẫn file `.md` PC1. Nội dung R1–R7 vì vậy chưa rõ.
- Lần chấm 75 lời giải thích mỗi tháng, chấm rubric Gemini, kiểm nguồn trích dẫn: không thấy kết quả nào.
- `prompts/claude_daily.md`: `predict_claude.py` cần file này nhưng `prompts/` không có.
- Log kết quả `build_live_features.py --check`: không thấy file lưu; 61/62 chỉ có ở `Process_phases/01` dòng 103.
- Nguồn gốc số "0,4 điểm %" của Phase 7 (§7).
- Ngày bảo vệ chính xác: chỉ có "cuối tháng 12".
- Lịch nghỉ chính thức của HOSE tới cuối 12/2026: chưa đối chiếu.

**Không kiểm được từ đây:**
- Reflog `git fetch lb-minipc` trên laptop: chưa rõ đã kéo bao nhiêu lần, sớm nhất khi nào. Đây là bản chứng khác máy duy nhất.
- Cái gì kích hoạt lượt `FinSTAR_TeamDaily` 21:30:38 ngày 30/10 (§8 ghi chưa rõ).
- Vĩ mô: `*_age_days` chỉ đọc ở 6 phiên gần nhất, tại 31/10 01:17, không phải giá trị đúng lúc pipeline chạy; schema `finstar` được dựng lại hằng ngày (`publish_db.py`).
- Khối ngoại trong fact sheet: mới kiểm số 1 mã 1 phiên (FPT 30/10) và đọc code. Bảng train dùng cùng chuỗi dựng (nghiệm thu `fact_sheet_vi` 100%), nên nhiều khả năng cũng gồm phiên t, nhưng chưa kiểm riêng. 23,4% fact sheet phiên 30/10 có chữ "khối ngoại" [TỰ TÍNH].

**Chưa đọc hết:**
- Nội dung `docs/team_20261028_h2_chay_bu.json` (chỉ kiểm sha).
- Nguyên văn nguồn trích trong `gemini.json`, `gemini_raw.json` (chưa kiểm ngày nguồn so với `started_at`).
- Log `night_2026-10-22/23/27/28/29.log`, `supervisor_2026-10-22/23/26/27/28.log`.
- `team/train_final.py`, `h2_facts/scripts/*`, `eval_mhqc/paired.csv`, `Training_model/runs/FROZEN.md`, `report_test.md`.
- Trang web chưa mở bằng trình duyệt trong đợt này; phần 7 đọc từ code và DB. Dữ kiện render trước đó lấy từ `Process_phases/02`.

**Cách đọc DB:** chỉ `SELECT` trong schema `benchmark`, `finstar.ohlcv_daily`, `finstar.macro_daily` và `information_schema` qua `docker exec postgres psql -U cloud`, không đọc `.env` hay mật khẩu. Không chạy `seal.py`, `score.py`, `publish_db.py`.

**File tạm ngoài hồ sơ:** 5 file dump `_mp_*.txt` trong scratchpad (đã xoá đúng tên, 30/10) và 1 CSV `/tmp/_fpt_ff_<pid>.csv` trên minipc để tính khối ngoại FPT (xoá ngay trong cùng lệnh, 31/10). Không ghi gì vào dự án, repo, DB.
