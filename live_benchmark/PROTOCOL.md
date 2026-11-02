# Live benchmark (forward test): giao thức, chốt ngày 22/10/2026 trước lượt dự báo đầu tiên

**Mục đích:** so khả năng đoán xu hướng 5 phiên và chất lượng lời giải thích của các hệ, trên những phiên **chưa xảy ra lúc dự báo**. Không hệ nào nhìn được tương lai, nên không có rò rỉ hay "cheat" bằng dữ liệu sau ngày t. Chạy tích luỹ từ 22/10/2026 đến ngày bảo vệ đồ án.

Mọi thay đổi giao thức sau ngày này phải ghi ở mục 8 kèm ngày và lý do, và **không** được áp ngược cho các phiên đã niêm phong.

## 1. Mã và phiên
- **Mã:** 47 mã trong `universe.json`. Đây là 48 mã của dữ liệu train trừ ITA (không có phiên giao dịch nào trong 90 ngày gần nhất). ITA vẫn nằm trong dữ liệu train để tránh survivorship bias.
- **Phiên t:** mỗi phiên giao dịch. Dự báo cho đoạn từ đóng cửa t đến đóng cửa phiên thứ 5 sau t.

## 2. Nhãn (chấm tự động, giống nhãn v4 của dữ liệu train)
- Công thức nằm trong `lib.labels_for`, k = 0,270749. Giá lấy từ `finstar.ohlcv_daily` trên minipc (`adj_close_pit`).
- **excess** = lợi suất 5 phiên − trung vị lợi suất 5 phiên của các mã hợp lệ trong 47 mã. Mã hợp lệ là mã có giao dịch ở t và ở cả t+1 đến t+5.
- **ĐI NGANG** nếu |excess| < k × σ × √5. σ là độ lệch chuẩn 60 phiên của (lợi suất ngày − trung vị cùng ngày), chỉ dùng dữ liệu đến hết t.
- Ngoài dải đó: **TĂNG** nếu excess > 0, **GIẢM** nếu excess < 0.

## 3. Thời điểm và niêm phong
- **Dự báo** chạy sau khi phiên t đóng cửa và DB đã có giá phiên t (cron minipc 18:00 / 20:00), và phải xong **trước 09:00 phiên kế tiếp**. `run_day.sh` từ chối chạy nếu sai điều kiện này.
- **Giờ chạy:** mỗi đêm trước khi đi ngủ (`night.sh`), càng muộn agent càng có nhiều tin. Timer 07:30 sáng hôm sau là lưới an toàn khi quên chạy.
- `seal.py` ghi sha256 của mọi file dự báo kèm giờ vào `ledger.jsonl`, commit git, rồi chép lên minipc `~/FPT_Capstone/live_benchmark/`. Một phiên chỉ được niêm phong **một lần**; không chạy lại để chọn kết quả đẹp hơn.
- Ngày không chạy được (máy tắt, lỗi) thì **bỏ trống**, không chạy bù sau 09:00 phiên kế tiếp.

## 4. Các hệ
| Tên file | Hệ | Thông tin được dùng |
|---|---|---|
| `naive_flat.json` | Luôn ĐI NGANG | Không có |
| `naive_momentum.json` | Động lượng: dấu của excess 5 phiên vừa qua, nếu vượt dải ĐI NGANG | Giá đến hết t |
| `gemini.json` | **Gemini 3.8 Flash (High)** qua agy (`predict_gemini.py`), tự tìm web, prompt `prompts/agent_daily.md`. Khoảng 5 mã mỗi lượt gọi, mỗi tài khoản 2 lượt song song; lượt lỗi được gọi lại một lần trên tài khoản khác | **Thế giới mở**: mọi thứ trên web đến lúc chạy |
| `team.json` (khi có pipeline hằng ngày) | LightGBM (head 1) + Qwen2.5-1.5B LoRA (head 2) | Dữ liệu của nhóm: 48 mã, tin 3 nguồn cắt 14:15, BCTC, vĩ mô |

### Hệ của nhóm vào sau, chạy bù đúng thời điểm (quyết định 22/10/2026)
Pipeline hằng ngày của nhóm chưa có, nên `team.json` sẽ được **chạy bù** cho các phiên từ 22/10. Agent có web thì không chạy bù được, vì web đã có thông tin sau t. Hệ của nhóm thì chạy bù được, vì mọi đầu vào đều có mốc thời gian. Điều kiện bắt buộc:
1. **Model đóng băng trước khi chạy bù:** ghi sha256 của LightGBM (head 1) và adapter SLM (head 2, bản train xong 1 epoch của `q15b`) vào mục 8. Sau đó không train lại hay chỉnh dựa trên kết quả các phiên benchmark.
2. **Đầu vào đúng thời điểm, cùng mốc tin với agent:**
   - Giá đến hết t; BCTC có `available_at` ≤ t.
   - Tin tức: chỉ các bài có **giờ đăng** (`publish_time`) ≤ `started_at` của agent phiên đó (ghi trong `gemini.json`), để hai hệ thấy cùng một mốc tin.
   - Dùng giờ đăng chứ không dùng `crawled_at`, vì tin được crawl dồn.
   - **Bản chính:** cắt tin tại `started_at`. Các bài đăng sau 14:15 t được tính vào cửa sổ của t, khác với lúc train (14:15).
   - **Bản phụ:** cắt tin 14:15 như lúc train, để kiểm tra độ lệch phân phối. Báo cáo cả hai.
3. **Code pipeline đóng băng:** commit trước lần chạy bù đầu tiên. Báo cáo ghi rõ là "chạy bù đúng thời điểm", không phải chạy trực tiếp.

## 5. Phép so
- **So cả hệ thống, thế giới mở:** agent frontier có web (`gemini`) so với hệ của nhóm (`team`) so với mốc ngây thơ. Đo một người dùng có agent + web đoán và giải thích tốt hơn hệ của nhóm bao nhiêu.
- Thông tin hai bên **khác nhau**: agent thấy toàn ngành và toàn web, hệ của nhóm chỉ thấy dữ liệu đã thu thập. Đó là điều phép so này đo, không phải lỗi thiết kế.
- **Không** có phép so cùng thông tin (agent không web); quyết định 22/10, xem mục 8.

## 6. Chấm
- **Đoán xu hướng** (`score.py`): accuracy, MCC 3 lớp, F1 macro, AUC UP/DOWN, log-loss trên các mã hợp lệ. Mã mà một hệ bỏ trống được tính là ĐI NGANG với xác suất 1/3 mỗi lớp.
- **KTC 95%:** bootstrap theo **phiên**, vì các mã cùng phiên biến động cùng nhau. Các cửa sổ 5 phiên chồng nhau, nên số mẫu độc lập ít hơn nhiều so với số dòng; đọc chênh lệch nhỏ phải thận trọng.
- **Lời giải thích:**
  - Lời giải thích của hệ của nhóm: C1–C10. Lời giải thích của agent: chấm tay hoặc dùng LLM chấm theo rubric R1–R7 (`GroundTruth/audit/quality_2026-10-22/REPORT.md`) trên một mẫu ngẫu nhiên mỗi tuần, cộng kiểm nguồn trích dẫn có thật.

### Kế hoạch phân tích (chốt 22/10/2026, trước khi có kết quả)
- **Giai đoạn:** các phiên từ 22/10/2026 đến khoảng 18/12/2026 (dự kiến khoảng 42 phiên), báo cáo khi bảo vệ cuối tháng 12.
- **Kết quả chính:** chênh lệch **ghép cặp** (cùng mã, cùng phiên) của độ chính xác và log-loss giữa từng hệ và mốc `naive_flat` / `naive_momentum`, và giữa `gemini` và `team` trên các phiên cả hai cùng có. KTC 95% bootstrap theo phiên, 2.000 lần.
- **Kết quả phụ (mô tả):** MCC, F1 macro, AUC UP/DOWN theo hệ, có KTC.
- **Quy tắc đọc:**
  - Dưới 40 phiên chỉ báo cáo mô tả.
  - Từ 40 phiên trở lên, chỉ kết luận "hệ A hơn hệ B" khi KTC của chênh lệch ghép cặp không chứa 0.
  - Chênh lệch MCC giữa các hệ dưới khoảng 60 phiên chỉ là sơ bộ. Đo trên val của LightGBM: ở 40 phiên, khoảng 95% của MCC rộng khoảng 0,07.
- **Lời giải thích:** mỗi tháng rút ngẫu nhiên 75 lời giải thích mỗi hệ (seed = yyyymm), chấm theo rubric R1–R7 cộng kiểm nguồn trích dẫn có thật và đúng ngày (không sau t).
- **Ngày thiếu:** ngày nào thiếu dự báo của một hệ thì loại khỏi phép so ghép cặp của hệ đó. Không chạy bù.

## 7. Giới hạn đã biết khi chốt
- **Lệch thông tin về thời gian:** agent chạy buổi tối nên thấy cả tin ra sau 14:15 phiên t; hệ của nhóm chỉ dùng tin đến 14:15. Lợi thế này nghiêng về agent và được ghi nhận, **không giới hạn** (người dùng chọn 22/10, mô phỏng đúng cách nhà đầu tư dùng agent buổi tối). Lưu ý khi đọc kết quả: nhãn tính từ đóng cửa t nên chứa cả phản ứng giá lúc mở cửa t+1. Phase 7 đo được tin qua đêm làm giá lệch khoảng 0,4 điểm % lúc mở cửa. Một phần độ chính xác của agent có thể đến từ tin ra sau 14:45, mà nhà đầu tư quyết định lúc đóng cửa không có.
- **Chi phí và quota:** `gemini` dùng quota agy. Lượt thử 2 mã tốn khoảng 1 điểm quota 5 giờ; quota tuần không đổi thấy được. Nếu một ngày hết quota thì ghi thiếu (mục 3), không đổi model giữa chừng.
- **Mẫu nhỏ:** đến lúc bảo vệ chỉ có vài chục phiên. Kết quả là bằng chứng sơ bộ, không đủ để kết luận chênh lệch MCC nhỏ.

## 8. Nhật ký thay đổi giao thức
- 22/10/2026: bản đầu.
- 22/10/2026, trước khi niêm phong phiên nào: prompt agent thêm 2 yêu cầu (tách sự kiện đã xác nhận với suy đoán; nêu điều kiện khiến dự báo sai). Khuôn 5 phần giữ nguyên.
- 22/10/2026: chạy mỗi đêm trước khi ngủ bằng `night.sh` (chạy, niêm phong rồi tắt máy), thay cho timer 20:30/21:45. Agent tìm kỹ hơn: 5 mã mỗi lượt gọi, prompt yêu cầu tin mới nhất.
- 22/10/2026: tin tức của agent không giới hạn mốc giờ (đã cân nhắc mốc 14:45, người dùng chọn không giới hạn). Để công bằng, hệ của nhóm chạy bù với tin cắt tại giờ bắt đầu chạy của agent (`started_at`), lọc theo giờ đăng; bản cắt 14:15 là bản phụ.
- 22/10/2026, trước khi niêm phong phiên nào:
  - Đổi agent đối thủ từ Claude Code (Opus) sang **Gemini 3.8 Flash (High) qua agy**. Lý do: chi phí. Claude khoảng 12 USD mỗi tối cho 47 mã; Gemini vẫn là model frontier và nằm trong quota agy sẵn có.
  - Bỏ hệ "agent không web" và phép so cùng thông tin. Lý do: người dùng chỉ muốn so với cách nhà đầu tư thực sự dùng agent (có web).
  - `predict_claude.py` giữ lại, không chạy.
