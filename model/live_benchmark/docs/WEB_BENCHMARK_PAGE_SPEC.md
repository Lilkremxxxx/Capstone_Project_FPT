# Yêu cầu: trang "Benchmark: Agent vs FinSTAR" cho website của nhóm

> Gửi cho Claude đang phụ trách web trên minipc. Viết ngày 22/10/2026, máy zafkiel.
> **Giai đoạn này chỉ dựng khung:** dữ liệu thật chưa có. Schema `benchmark` đã tạo nhưng còn trống: phiên đầu tiên được niêm phong đêm 22/10, kết quả thật đầu tiên có sau 5 phiên (khoảng 29/10), model local chưa train xong.

## 1. Mục đích của trang
Cho người dùng **so sánh hằng ngày** hai cách dự báo diễn biến 5 phiên tới của 47 cổ phiếu, mỗi bên kèm lời giải thích:
- **Agent AI có web:** Gemini 3.8 Flash (High), tự tìm tin trên mạng, dự báo và giải thích. Đại diện cho cách nhà đầu tư đang dùng chatbot / agent.
- **FinSTAR, model của nhóm, chạy cục bộ:** LightGBM đoán xu hướng (head 1), Qwen2.5-1.5B LoRA viết lời giải thích (head 2) từ bộ dữ kiện đã kiểm duyệt.
- **Hai mốc ngây thơ để đối chiếu:** "luôn ĐI NGANG" và "động lượng 5 phiên".

Mọi dự báo được ghi và niêm phong (sha256 + giờ) **trước khi** có kết quả. Trang phải làm người xem tin được điều đó (mục 5).

Sau này sẽ có chế độ **chạy trực tiếp**: người dùng bấm chạy agent và model ngay trên web. Khung trang nên chừa chỗ cho chế độ này (mục 7), nhưng **chưa làm**.

## 2. Nguồn dữ liệu: chỉ ĐỌC từ Postgres `fin_cap`, schema `benchmark`
- Thông tin kết nối giống các trang khác (`~/FPT_Capstone/.env`).
- **Chỉ đọc.** Không ghi, sửa, xoá hay tạo bảng trong `benchmark`; schema này do pipeline `~/FPT_Capstone/live_benchmark/` (máy zafkiel) quản lý và ghi đè mỗi đêm.
- **Không dùng schema `finstar`** làm nơi lưu gì mới: cron OHLCV xoá và dựng lại schema đó hằng ngày.

| Bảng / view | Khoá | Cột |
|---|---|---|
| `benchmark.sessions` | `session` (date) | `sealed_at` (timestamptz), `files` (jsonb: tên file → sha256) |
| `benchmark.predictions` | (`session`, `ticker`, `system`) | `label` (`UP`/`DOWN`/`FLAT`), `p_flat`, `p_down`, `p_up` (real, tổng = 1), `explanation` (text, có thể null hoặc rất dài, có xuống dòng), `started_at` (timestamptz, giờ hệ bắt đầu chạy), `file_sha256` |
| `benchmark.outcomes` | (`session`, `ticker`) | `end_date`, `fwd_pct` (lợi suất 5 phiên, %), `excess_pct` (so với trung vị 47 mã, %), `sigma_pct`, `label` (nhãn thật) |
| `benchmark.scores_session` | (`session`, `system`) | `n`, `missing`, `acc`, `mcc`, `f1_macro`, `auc_updown`, `logloss` |
| `benchmark.scores_cumulative` | `system` | `n_sessions`, `n`, `acc`, `mcc`, `mcc_lo`, `mcc_hi` (KTC 95%), `f1_macro`, `auc_updown`, `logloss`, `updated_at` |
| `benchmark.scores_paired` | (`system`, `baseline`) | `n_sessions`, `d_acc`, `d_acc_lo`, `d_acc_hi`, `d_logloss`, `d_logloss_lo`, `d_logloss_hi`, `updated_at` |
| `benchmark.v_compare` (view) | (`session`, `ticker`) | `outcome`, `excess_pct`, `agent_label`, `agent_p_up/p_down/p_flat`, `agent_explanation`, `team_label`, `team_p_up/p_down/p_flat`, `team_explanation` |

**Tên hệ** (cột `system`) và tên hiển thị:

| `system` | Hiển thị |
|---|---|
| `gemini` | Agent AI có web (Gemini 3.8 Flash) |
| `team` | FinSTAR (model của nhóm) |
| `naive_flat` | Mốc: luôn ĐI NGANG |
| `naive_momentum` | Mốc: động lượng 5 phiên |

Có thể xuất hiện thêm hệ mới; hệ chưa có trong bảng thì hiển thị tên gốc.

**Mã hoá nhãn:**

| `label` | Hiển thị | Ghi chú |
|---|---|---|
| `UP` | TĂNG | |
| `DOWN` | GIẢM | |
| `FLAT` | ĐI NGANG | |

Định nghĩa nhãn (đặt trong ô "Cách chấm"):
- So với **trung vị 47 mã**, không phải tăng/giảm tuyệt đối.
- ĐI NGANG khi |excess| nhỏ hơn ngưỡng riêng của từng mã (0,27 × độ dao động riêng 60 phiên × √5).

**Dữ liệu chậm:**
- Một phiên có dự đoán ngay đêm đó.
- Có `outcomes` và điểm sau **5 phiên giao dịch**.
- Phiên chưa đủ 5 phiên thì `outcome` là null.

## 3. Bố cục trang (khung)

### 3.1 Đầu trang
- Tiêu đề, mô tả 2–3 câu (mục 1).
- Dòng trạng thái: "Đã niêm phong N phiên (từ … đến …). M phiên đã có kết quả."
- Link "Cách chấm & giao thức": nội dung tóm tắt ở mục 6, kèm đường dẫn `live_benchmark/PROTOCOL.md`.

### 3.2 Bảng xếp hạng (`scores_cumulative`, `scores_paired`)
- Mỗi hệ một dòng: độ chính xác, MCC [KTC 95%], AUC UP/DOWN, log-loss, số phiên.
- Bảng phụ "so với mốc": Δ độ chính xác [KTC] và Δ log-loss [KTC] của từng hệ so với `naive_flat` và `naive_momentum`. Log-loss: số âm là tốt hơn.
- **Bắt buộc có cảnh báo** khi `n_sessions < 40`: "Mới N phiên: kết quả chỉ mang tính mô tả, chưa đủ để kết luận hệ nào tốt hơn."
- Chỉ đánh dấu "khác biệt có ý nghĩa" khi KTC **không chứa 0**.

### 3.3 Lịch sử theo ngày (`v_compare`, `predictions`, `outcomes`)
- **Bộ lọc:** chọn phiên (mặc định phiên mới nhất), chọn mã (47 mã), lọc "chỉ mã hai bên dự đoán khác nhau", lọc theo kết quả đúng/sai khi đã có.
- **Bảng tổng quan phiên:** mỗi mã một dòng. Cột: mã, dự đoán agent (nhãn + xác suất lớn nhất), dự đoán FinSTAR, kết quả thật (hoặc "chờ kết quả" + ngày dự kiến), đánh dấu đúng/sai cho từng bên.
- **Bấm vào một mã** mở khung so sánh **2 cột cạnh nhau**:
  - trái: Agent, phải: FinSTAR;
  - mỗi cột: nhãn, thanh xác suất 3 lớp (TĂNG / ĐI NGANG / GIẢM), lời giải thích đầy đủ;
  - bên dưới: kết quả thật (excess %, nhãn thật).
- **Lời giải thích:**
  - Có 5 phần cố định: `[DỰ BÁO 5 PHIÊN: …]`, `Luận điểm chính:`, `Bằng chứng:`, `Bối cảnh:`, `Yếu tố ngược chiều:`, `Kết luận:`. Hiển thị mỗi phần một đoạn, in đậm nhãn phần.
  - Agent có ghi nguồn trong ngoặc (tên báo + ngày); giữ nguyên, không tự sinh link.
  - Văn bản có thể có xuống dòng và ký tự đặc biệt: **escape HTML**, không render như HTML hay markdown thô.

### 3.4 Biểu đồ (có thể làm sau)
- Đường độ chính xác cộng dồn theo phiên cho từng hệ (`scores_session`).
- Phân bố dự đoán UP/DOWN/FLAT theo phiên cho từng hệ.

## 4. Trạng thái rỗng (bắt buộc làm ngay, vì hiện bảng đang trống)
- **Không có phiên nào:** "Benchmark bắt đầu từ phiên 22/10/2026; dữ liệu đầu tiên sẽ xuất hiện sau đêm đó."
- **Có dự đoán nhưng chưa có `outcomes`:** hiện dự đoán, kết quả ghi "chờ kết quả (sau 5 phiên)", bảng xếp hạng ghi "chưa có phiên nào đủ 5 phiên".
- **Chưa có hệ `team`:** cột FinSTAR ghi "Model của nhóm đang hoàn thiện; dự đoán sẽ được chạy bù đúng thời điểm cho các phiên từ 22/10". **Không ẩn cột**, để người xem hiểu đây là so sánh hai bên.
- `explanation` null hoặc rỗng: "Không có lời giải thích". Hệ naive không có lời giải thích.
- **Dữ liệu giả để phát triển giao diện:** dùng file mock **cục bộ** (JSON trong thư mục dev của web), **không chèn vào DB**. Ví dụ dòng mock:
  ```json
  {"session":"2026-10-22","ticker":"ACB","outcome":null,"excess_pct":null,
   "agent_label":"FLAT","agent_p_up":0.25,"agent_p_down":0.25,"agent_p_flat":0.5,
   "agent_explanation":"[DỰ BÁO 5 PHIÊN: ĐI NGANG]\nLuận điểm chính: … (cafef.vn 22/10/2026)\nBằng chứng: …\nBối cảnh: …\nYếu tố ngược chiều: …\nKết luận: …",
   "team_label":null,"team_p_up":null,"team_p_down":null,"team_p_flat":null,"team_explanation":null}
  ```

## 5. Minh bạch (để người xem tin không ai sửa dự đoán sau khi biết kết quả)
- Mỗi phiên hiện: giờ niêm phong (`sessions.sealed_at`), giờ mỗi hệ bắt đầu chạy (`predictions.started_at`), sha256 từng file (`sessions.files`, rút gọn 12 ký tự, bấm để xem đủ).
- Một dòng giải thích: "Dự đoán được ghi, băm sha256 và lưu git + máy chủ trước khi có kết quả; mỗi phiên chỉ niêm phong một lần."
- Ghi rõ khác biệt thông tin: agent đọc web đến lúc chạy (buổi tối); FinSTAR dùng dữ liệu thu thập của nhóm (giá đến hết phiên, tin tức). Khi chạy bù, FinSTAR được cắt tin tại đúng giờ agent chạy.

## 6. Ô "Cách chấm" (nội dung tĩnh)
- **Nhãn:** như mục 2. **Kỳ hạn:** từ đóng cửa phiên t đến đóng cửa 5 phiên sau.
- **Chỉ số:**
  - Độ chính xác.
  - MCC (−1..1, 0 = như đoán bừa).
  - AUC UP/DOWN (0,5 = ngẫu nhiên).
  - Log-loss (càng thấp càng tốt, đánh giá xác suất có đúng mức tự tin không).
- **KTC 95%:** bootstrap theo phiên, vì các mã cùng phiên biến động cùng nhau.
- **Kết quả chính đã đăng ký trước:** chênh lệch ghép cặp so với mốc ngây thơ. Dưới 40 phiên chỉ mô tả.

## 7. Chừa chỗ cho "chạy trực tiếp" (chưa làm)
- Một khu vực / tab "Chạy thử ngay" bị **vô hiệu**, ghi "Sắp có": người dùng chọn mã, hệ chạy agent và FinSTAR rồi hiện hai lời giải thích cạnh nhau.
- Kết quả chạy trực tiếp sẽ **không** trộn vào bảng benchmark (không niêm phong); khi làm sẽ lưu ở bảng riêng.

## 8. Yêu cầu kỹ thuật
- Theo đúng stack, cấu trúc thư mục, style và cách truy vấn DB đang dùng của website. Không thêm framework mới nếu không cần.
- **Truy vấn có giới hạn:**
  - bảng tổng quan một phiên: 47 dòng;
  - lời giải thích chỉ tải khi mở chi tiết;
  - phân trang danh sách phiên.
- **Gợi ý index** đã có sẵn: khoá chính các bảng. Web **không tạo index** trong schema `benchmark`; nếu cần thì báo nhóm pipeline thêm.
- **Ngôn ngữ:** tiếng Việt; số theo kiểu Việt Nam (12,5%), ngày dd/mm/yyyy.
- **Responsive:** khung so sánh 2 cột chuyển thành 2 khối trên dưới ở màn hình hẹp.
- **Không** hiển thị gì từ `split == test` của dữ liệu train. Trang này chỉ dùng schema `benchmark`.

## 9. Truy vấn mẫu
```sql
-- trạng thái
select count(*) n_sealed, min(session), max(session) from benchmark.sessions;
select count(distinct session) n_scored from benchmark.outcomes;
-- bảng xếp hạng
select * from benchmark.scores_cumulative order by acc desc;
select * from benchmark.scores_paired order by system, baseline;
-- danh sách phiên
select s.session, s.sealed_at, count(distinct p.system) n_systems
from benchmark.sessions s left join benchmark.predictions p using (session)
group by 1, 2 order by 1 desc limit 30 offset 0;
-- tổng quan một phiên (không kèm lời giải thích)
select session, ticker, outcome, excess_pct, agent_label, agent_p_up, agent_p_down, agent_p_flat,
       team_label, team_p_up, team_p_down, team_p_flat
from benchmark.v_compare where session = $1 order by ticker;
-- chi tiết một mã
select * from benchmark.v_compare where session = $1 and ticker = $2;
-- thời điểm chạy của từng hệ
select system, min(started_at) started_at, max(file_sha256) sha from benchmark.predictions
where session = $1 group by system;
```

## 10. Hoàn thành giai đoạn khung khi
- Trang chạy được với DB **trống**: đủ các trạng thái rỗng ở mục 4.
- Trang chạy được với file mock: bảng phiên, khung so sánh 2 cột, bảng xếp hạng có cảnh báo dưới 40 phiên.
- Không có câu lệnh ghi nào vào DB.
- Ghi chú lại cho nhóm: các route / file đã thêm, cách bật/tắt mock.

## Cập nhật 22/10/2026 23:10: bảng `benchmark.predictions_void`
- Bảng mới, cùng cột với `benchmark.predictions` cộng thêm `void_tag` (ví dụ `v1`). Chứa các bản dự báo đã niêm phong nhưng **bị huỷ có ghi nhận** trước khi có kết quả (PROTOCOL.md mục 3 và 8). Hiện có 141 dòng: phiên 2026-10-22 bản v1 (prompt cũ).
- `benchmark.predictions`, `benchmark.sessions` và `v_compare` chỉ chứa **bản chính thức** (phiên 2026-10-22 hiện là bản v2, niêm phong 23:08:34). Trang web không cần đổi truy vấn cũ.
- Nếu muốn minh bạch: thêm một ghi chú nhỏ ở phiên có bản huỷ, ví dụ "Phiên 22/10: bản v1 đã huỷ trước khi có kết quả (đổi prompt), xem PROTOCOL mục 8", lấy từ `select distinct session, void_tag from benchmark.predictions_void`. Không tính bản huỷ vào điểm.
