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
- **Giờ chạy (từ 23/10/2026):** trên minipc, cron **07:30** thứ Hai đến thứ Sáu (`~/lb_runner/live_benchmark/supervise.sh`: night.sh + Claude kiểm tra), lượt dự phòng 08:00 tự thoát nếu đã niêm phong. Mọi lượt gọi Gemini dừng ở 08:30 (từ 27/10; trước đó 08:40). Sáng thứ Hai dự báo phiên thứ Sáu. Agent thấy tin đến lúc chạy, kể cả tin qua đêm và sáng sớm trước giờ mở cửa.
- `seal.py` ghi sha256 của mọi file dự báo kèm giờ vào `ledger.jsonl`, commit git (repo `~/lb_runner` trên minipc), rồi chép sang `~/FPT_Capstone/live_benchmark/`. Laptop kéo repo đó về (`git fetch lb-minipc`) làm bản chứng độc lập; reflog ghi giờ kéo. Một phiên chỉ được niêm phong **một lần**; không chạy lại để chọn kết quả đẹp hơn.
- Ngày không chạy được (máy tắt, lỗi) thì **bỏ trống**, không chạy bù sau 09:00 phiên kế tiếp.
- **Huỷ có ghi nhận** (`void_session.py`, chỉ khi người dùng quyết định và ghi ở mục 8): một phiên đã niêm phong được thay thế **trước khi có kết quả t+5 và trước 09:00 phiên kế tiếp**. Bản cũ chuyển sang `predictions_void/<ngày>_v<k>/` (sha giữ nguyên, dòng ledger cũ giữ nguyên), ledger thêm dòng `void`, DB chuyển sang `benchmark.predictions_void`. Quyết định dùng bản mới phải có **trước khi** chạy bản mới, để không chọn bản đẹp hơn.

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
- 22/10/2026 tối, trước khi niêm phong phiên nào: chuyển nơi chạy từ laptop sang minipc, giờ chạy từ "tối trước khi ngủ" sang **07:00 sáng** phiên kế tiếp. Lý do: laptop phải bật và người dùng phải nhớ chạy; minipc bật 24/7, DB nằm cùng máy nên không phải chờ cron giá. Hệ quả: agent thấy thêm tin qua đêm và sáng sớm (mục 7, lệch thông tin nghiêng về agent); hệ của nhóm vẫn chạy bù với tin cắt tại `started_at` nên cùng mốc tin. 6 tài khoản agy dùng chung với việc khác; quota tuần gần 0% đến chiều 24/10, nên phiên 22/10 và 23/10 nhiều khả năng thiếu Gemini (ghi thiếu, không thay model).
- 22/10/2026 tối, sau khi niêm phong phiên 22/10 (chạy tay 21:53 vì quota): giờ chạy tự động dời từ 07:00 sang **07:30** để agent thấy thêm tin sáng sớm; 07:30 vẫn đủ một đợt gọi + một đợt gọi lại (25 + 25 phút) trước hạn 08:40. Không áp ngược cho phiên đã niêm phong.
- 22/10/2026 khoảng 23:00, trước 09:00 ngày 23/10, chưa có kết quả nào: người dùng quyết định **huỷ bản 22/10 v1 và chạy lại bằng prompt v2**; bản v2 là bản chính thức, quyết định có trước khi chạy v2. Lý do (đánh giá v1): agent mất nhiều lượt tìm kiếm chỉ để lấy giá; xác suất làm tròn theo bậc 0,05 và lặp lại; nhiều nguồn chỉ ghi tháng; agy được chạy lệnh trên máy. Prompt v2 (`prompts/agent_daily.md`, v1 giữ ở `agent_daily_v1.md`): thêm bảng 20 phiên OHLCV, chênh lệch so với trung vị 47 mã và khối ngoại ròng từ DB của nhóm (cùng nguồn với hệ của nhóm); thêm tần suất nhãn 60 phiên gần nhất làm điểm xuất phát cho xác suất; bắt buộc ngày nguồn dd/mm/yyyy. Không hướng dẫn agent cách suy luận. agy của benchmark chỉ còn quyền đọc web (chặn chạy lệnh, ghi và đọc file).
- 26/10/2026, sau khi niêm phong phiên 23/10: phiên 23/10 Gemini **0/47** vì agy tự cập nhật 1.4.5 → 1.4.7 lúc 07:30:21, ghi đè binary đúng lúc 10 lượt gọi khởi động ("Text file busy"); script vẫn niêm phong lúc 07:30:22. Không chạy lại (đã niêm phong, đã qua 09:00). Từ phiên 26/10: dùng agy **1.4.7**, tắt tự cập nhật (`AGY_CLI_DISABLE_AUTO_UPDATE=true` trong `agy-as`; đã kiểm 1.4.7 vẫn chặn chạy lệnh và đọc file); cả đợt 0 mã hợp lệ thì `run_day.sh` chưa niêm phong mà đợi 1 phút rồi gọi lại cả đợt (đợt mới chỉ bắt đầu trước 08:15); hạn mọi lượt gọi Gemini dời từ 08:40 về **08:30** để còn thời gian niêm phong và xử lý. Không áp ngược cho phiên đã niêm phong.
- 26/10/2026, trước khi phiên 23/10 có kết quả (t+5 = 30/10): người dùng quyết định **loại Gemini của phiên 23/10 khỏi mọi phép chấm** (cộng dồn và ghép cặp), vì lỗi kỹ thuật được ghi log (agy tự cập nhật), không phải agent bỏ mã. Luật "mã thiếu = ĐI NGANG, xác suất 1/3" vẫn giữ cho các trường hợp khác. Các hệ khác của phiên 23/10 vẫn chấm; file đã niêm phong giữ nguyên. Danh sách loại nằm ở `EXCLUDED` trong `score.py`.
- 26/10/2026 tối, **trước lần chạy bù `team.json` đầu tiên** (người dùng duyệt 26/10): đóng băng hệ của nhóm (mục 4, điều kiện 1–3).
  - **Head 1 = `MHQc_live`**, không phải `MHQc_final`. `MHQc_final` cần 14 cột (`tab_0..5`, `macro.mt_*`) mà nguồn dừng ở 23/09/2026 (us10y không có nguồn), nên không dựng được cho phiên mới. `MHQc_live` là cùng MHQc, bỏ 14 cột này, còn 65 cột.
    - Luật ghi trước "không kém hơn": AUC TB dev 3 fold 0,5595 so với 0,5612, chênh −0,0017, đạt (ngưỡng −0,005). Xem `FPT_Capstone/New_method_training/26_10_2026_Data_method/eval_mhqc/RESULTS.md`.
    - Train trên mọi dòng có nhãn đến 16/09/2026. `manifest.json` sha256 `8b4aa7134379d1a3f0bd8b16030ad99064c793610847662cd2ce665108031410`; manifest chứa sha256 của 25 booster.
    - Lưu ở PC1 `New_method_training/Seperate_task/models/MHQc_live/`, bản sao ở minipc cùng đường dẫn dưới `~/FPT_Capstone/`.
  - **Xác suất / nhãn:** hồi quy logistic 3 lớp trên điểm hạng, fit trên điểm ngoài mẫu dev 3 fold, không dùng test. `calib.json` sha256 `0fa80839399e85e3d0a3f6d4a526ca0b45744f8568cef9edaee9d89011b9397e`.
    - Nhãn = lớp có xác suất cao nhất, chốt trước, nên thực tế chỉ ra UP / FLAT.
    - Hạng trong ngày tính trên 47 mã của `universe.json`.
  - **Head 2 = LoRA `q15b` bước 800 (ck800)**, không phải bản 1 epoch. Người dùng dừng run ở bước 800 ngày 23/10 và chọn bản này ngày 26/10. `adapter_model.safetensors` sha256 `88879593fb3ca2db6cb8841c4821961d0c52ea26f1e7e15348f52148e570a120`.
    - Lời giải thích cho phiên mới chưa có pipeline. `team.json` hiện có `explanation = null` cho tới khi có; khi có sẽ ghi ở mục này trước khi dùng.
  - **Code pipeline:** `team/` (dựng đặc trưng từ `finstar.*` / `news.*` bằng scaler đóng băng; dự báo; hiệu chỉnh), commit cùng dòng này. `seal_backfill.py` niêm phong bổ sung `team.json` cho phiên đã niêm phong: thêm dòng ledger mới, giữ và kiểm lại hash cũ.
  - **Mốc tin của head 1:** chỉ có bản cắt 14:15 (media `intraday_atc`, giống lúc train), đây là "bản phụ" ở mục 4. "Bản chính" (cắt tại `started_at`) chưa dựng, vì media tính theo mốc giờ cố định. Nhóm media chỉ chiếm 0,56% gain của model.
  - **Dữ liệu thiếu đã biết (dùng nguyên như DB lúc chạy):**
    - `fown` / `fown_chg20` không có ở 16, 23, 26/10 → NaN;
    - tin 26/09–21/10 không có trong DB → `news_n_articles_5s` đếm thiếu cho phiên 22–23/10.
  - **Chạy hằng ngày:** PC1 lúc 21:00 thứ Hai đến thứ Sáu dự báo phiên t, đặt `team.json` vào `predictions/<t>/`, rồi `seal.py` lúc 07:30 niêm phong cùng các hệ khác. PC1 tắt thì phiên đó thiếu `team` (mục 3).
- 27/10/2026, **trước lần đầu dùng lời giải thích của hệ `team`** (người dùng duyệt 27/10): pipeline head 2 (lời giải thích), dùng LoRA ck800 đã ghi ở dòng trên.
  - **Fact sheet phiên t:** chạy lại chuỗi GT v12 (theo luật, không LLM) với dữ liệu DB đến ngày t; tin chỉ lấy đến 14:15 ngày t. Code: minipc `~/FPT_Capstone/New_method_training/Seperate_task/b2/h2_facts/build_day.sh <t>` (README cùng thư mục).
    - Kiểm: dựng lại 79.676 fact sheet cũ khớp 100% `fact_sheet_vi` của v4_4.
    - Fact sheet 22, 23/10 dựng lại chỉ với dữ liệu đến hôm đó: y hệt.
  - **Sinh:** PC1 (GPU), `team/gen_live_h2.py`, prompt như lúc train, kịch bản = nhãn head 1 trong `team.json`.
    - Greedy, tối đa 480 token, repetition_penalty 1,05, **lô 8 trong từng phiên**.
    - Chạy lại trên PC1, cùng môi trường (unsloth 2026.10.6, transformers 5.17.0, torch 2.11.0+cu128; ghi ở trường `env`) và cùng 47 mã, cho ra y hệt chữ (đã kiểm 3 lần).
    - Sinh trộn nhiều phiên trong một lô thì chữ đổi theo mã đi cùng lô, nên không làm vậy.
  - **Bộ kiểm chứng:** C1–C7 (`12_l2_audit.py`, như lúc dựng GT). Trượt C2/C3/C4 (sai tiêu đề / số / mã) thì thay bằng câu từ chối `[KHÔNG ĐỦ BẰNG CHỨNG] …`.
  - **Ghi:** trường `explanation` trong file của hệ `team`, cùng `explanation_model`, `lora_sha256`, `fact_sheets_sha256`, `gen`, `env`.
  - **Phiên 22, 23, 26/10** (`team.json` đã niêm phong với `explanation = null`):
    - lời giải thích sinh đêm 27/10 (sau ngày t, nhưng chỉ dùng dữ liệu đến t);
    - niêm phong bổ sung thành file riêng `team_h2_raw.json`, `team.json` giữ nguyên hash;
    - `score.py` bỏ qua file `_raw` nên head 1 không bị tính hai lần;
    - `publish_db.py` lấy `explanation` từ file này cho dòng `team`;
    - `seal_backfill.py` nhận tên file ở tham số thứ 2.
    - Kết quả chấm 141 mẫu: C1–C7 97,9%, bị loại 0%.
  - **Hạn chế đã biết của fact sheet phiên mới:**
    - BCTC dừng ở báo cáo v5 (đa số Q2/2026);
    - sự kiện rủi ro HOSE chỉ đến 02/10;
    - tin 26/09–21/10 không có;
    - số liệu HĐQT trong ESG sai khoảng 38% so với PDF (kiểm 20 trích dẫn, 26/10).
  - Từ phiên 27/10, lời giải thích nằm ngay trong `team.json`. Lịch chạy hằng ngày ghi thêm ở dòng sau khi đã thiết lập.
- 27/10/2026, sau dòng trên: **lịch head 2 hằng ngày.**
  - Task PC1 `FinSTAR_TeamH2` lúc 06:30 thứ Hai đến thứ Sáu chạy `team/run_h2_cron.ps1`:
    - lấy phiên mới nhất có `team.json` (head 1 lúc 21:00) mà chưa có lời giải thích, và chưa niêm phong;
    - dựng fact sheet trên minipc (`build_day.sh`), sinh trên GPU PC1;
    - ghi đè `predictions/<t>/team.json` bằng bản có `explanation` (phần head 1 giữ nguyên);
    - `seal.py` niêm phong lúc 07:30.
  - Lỗi bước nào thì `team.json` giữ `explanation = null`. PC1 tắt lúc 06:30 thì task chạy khi PC1 bật lại, nhưng sau 07:30 thì bỏ qua vì phiên đã niêm phong.
  - Chạy thử qua Task Scheduler ngày 27/10 (phiên 26/10, không gửi): ra y hệt chữ đã niêm phong (47/47).
  - Không dùng cách minipc ssh sang PC1: `ssh.exe` lồng trong phiên sshd của Windows treo không thoát.
- 27/10/2026: task head 1 `FinSTAR_TeamDaily` lúc 21:00 tối 26/10 thực ra **lỗi** (0x80070002: Task Scheduler không tìm thấy `pwsh`, bản Store).
  - `team.json` 26/10 vẫn có vì đã gửi tay lúc 19:03.
  - Đã đổi sang đường dẫn đầy đủ của `pwsh`; chạy thử ngày 27/10 ra mã 0.
- 27/10/2026 khoảng 17:30, **lỗi tên lớp xác suất của hệ `team`** (phát hiện 27/10, người dùng duyệt cách sửa 27/10):
  - **Lỗi:** `team/calibrate.py` và `team/predict_live.py` gọi lớp 0/1/2 của bộ hiệu chỉnh là `p_down` / `p_flat` / `p_up`. Thực ra lớp = `label_direction + 1` = FLAT / DOWN / UP. Hệ số đúng, chỉ sai tên.
    - Kiểm trên Fval: ở nhóm điểm hạng thấp nhất, lớp 1 = 0,421, khớp tỷ lệ DOWN thật 0,429.
    - Điểm `score` của MHQc không bị ảnh hưởng (code laptop dùng đúng thứ tự FLAT, DOWN, UP).
  - **Phiên đã niêm phong 22, 23, 26/10:**
    - mọi nhãn `FLAT` của `team` thực ra là DOWN của model (22 / 23 / 22 mã);
    - `p_down` và `p_flat` đổi chỗ cho nhau; nhãn UP và `score` đúng;
    - lời giải thích (`team_h2_raw.json`) của các mã đó được viết theo kịch bản ĐI NGANG.
  - **Xử lý:**
    - file đã niêm phong giữ nguyên, **điểm chính thức chấm theo nhãn đã niêm phong**;
    - bảng tham khảo `docs/team_label_fix_20261027.csv` (nhãn và xác suất đổi lại tên, lấy từ chính file niêm phong) chỉ để đọc, không vào phép chấm.
  - **Từ phiên 27/10:**
    - tên lớp đã sửa; `calib.json` chỉ đổi trường `classes` (hệ số giữ nguyên), sha256 mới `11d645089ba60c8506f02e145f860f34caf3c10b905bf96b8c0016b618ad031d`;
    - `calibrate.py` và `predict_live.py` tự kiểm: ở điểm thấp nhất thì DOWN phải có xác suất cao nhất;
    - chạy lại phiên 26/10 bằng bản sửa (không gửi): 22 FLAT → DOWN, 25 UP giữ nguyên, `score` y hệt.
  - **Hệ quả:** với luật argmax, head 1 trên phiên live gần như không ra FLAT (lớp ít nhất, khoảng 26%), chỉ ra DOWN hoặc UP.
- 28/10/2026 khoảng 00:45, **chữ hiển thị trong lời giải thích của hệ `team`** (người dùng duyệt 28/10, phương án a):
  - **Từ phiên 27/10**, trường `explanation` trong `team.json` qua một luật đổi chữ cố định (`team/gen_live_h2.py`, hàm `market_wording`):
    - tiêu đề `[DỰ BÁO 5 PHIÊN: TĂNG GIÁ / GIẢM GIÁ / ĐI NGANG]` đổi thành `MẠNH HƠN / YẾU HƠN / NGANG THỊ TRƯỜNG`;
    - trong dòng `Kết luận`, "kịch bản tăng giá / giảm giá / đi ngang" (kể cả khi có thêm "vượt / so với / kém thị trường") đổi thành "kịch bản mạnh hơn / yếu hơn / ngang thị trường";
    - thân bài giữ nguyên, vì "tăng giá" ở đó có thể là giá thật.
  - **Lý do:** nhãn là so với trung vị 48 mã (mục 4). GT viết "tăng giá" nên dễ bị đọc thành giá tuyệt đối.
  - C1–C7 và bộ kiểm chứng vẫn chấm trên **chữ gốc**. Chữ gốc lưu ở PC1 `b2/explanations/<ngày>.parquet`, cột `explanation_gen`.
  - **Kiểm trước khi dùng:** chạy trên 79.187 GT, 1.000 mẫu test và 188 mẫu live. Thân bài không đổi; tiêu đề đổi 100%; dòng Kết luận đổi 98–99% đầu ra model.
  - Model và prompt không đổi. `kich_ban` vẫn ghi ngưỡng "≥ 1 điểm %" của nhãn v3, là hạn chế đã biết. Các phiên 22, 23, 26/10 giữ nguyên.
- 28/10/2026 khoảng 11:30, **đổi LoRA head 2 của hệ `team` sang bản train xong 1 epoch** (người dùng duyệt 28/10):
  - **Từ phiên 28/10** (sinh lúc 06:30 ngày 29/10), `team/gen_live_h2.py` dùng LoRA `q15b_ck1872`: `adapter_model.safetensors` sha256 `0b257e72116c2688d8f652f0faf791bf7d6f07618ff1bdea5e79f5a0a9a86c9c`.
    - PC1: `Training_model/runs/t1/h2/q15b_ck1872/lora`. Bản sao minipc: `~/FPT_Capstone/Training_model_team/runs/t1/h2/q15b_pc1_full/lora`.
  - **Model là gì:** chính run `q15b` của laptop (Qwen2.5-1.5B, LoRA r 16, 30.000 mẫu, bảng v4_4), chạy tiếp từ checkpoint bước 800 tới hết 1 epoch (1.875 bước) trên PC1, tham số giữ nguyên (`train_h2_resume.py --resume`).
    - Checkpoint chọn theo loss trên inner (256 mẫu), không theo val hay live: tốt nhất ở bước 1.872 (0,3505; bản tốt nhất trước bước 800 là bước 702, 0,3803).
    - Đây đúng là "bản train xong 1 epoch của `q15b`" mà mục 4 điều 1 ghi từ đầu. ck800 dùng tạm vì run bị dừng ở bước 800 (dòng 26/10 ở trên).
  - **Kiểm trước khi dùng (chưa phiên nào có kết quả t+5, chỉ chấm chữ):**
    - Val 200 mẫu, cùng mẫu và kịch bản với ck800: C1–C7 99,5% (ck800 97,5%).
    - 188 lời giải thích của các phiên 22–27/10, kịch bản = nhãn đã sửa tên lớp (`docs/team_label_fix_20261027.csv`): C1–C7 98,9% (ck800 97,3%). Mẫu UP có dữ kiện ngược kịch bản mà vẫn nói rõ (C7): 44/44 (ck800 41/44).
    - `gen_live_h2.py` sau khi sửa chạy lại phiên 27/10 ra y hệt bản chấm thử ở trên (47/47).
    - Lần chấm 188 mẫu này dùng chữ của các phiên benchmark, nên ghi rõ ở đây. Quyết định dựa trên inner + val.
  - **Không có số test cho bản này.** Test head 2 (97,4%, 1.000 mẫu) là của ck800, và test đã dùng hết. Báo cáo ghi tách: phiên 22–27/10 dùng ck800, từ 28/10 dùng ck1872; chấm lời giải thích báo riêng hai đoạn.
  - Không đổi: head 1, prompt, cách sinh (greedy, lô 8 trong từng phiên), bộ kiểm chứng E3, luật chữ hiển thị (dòng 28/10 ở trên). Các phiên đã niêm phong giữ nguyên.
- 29/10/2026 khoảng 09:40, **phiên 28/10: hệ `team` lỡ head 2, niêm phong không có lời giải thích** (ghi trước khi có kết quả t+5 của phiên này):
  - Head 1 chạy đúng giờ (21:00:08 ngày 28/10, 47 mã, DOWN 25 / UP 22). PC1 bị tắt từ menu Start lúc 00:59 ngày 29/10 (Windows sự kiện 1074, "power off") và bật lại lúc 09:16, nên task head 2 06:30 không chạy.
  - seal.py niêm phong lúc 07:36: `predictions/2026-10-28/team.json` chỉ có nhãn + xác suất head 1, `explanation` null 47/47. **File niêm phong giữ nguyên.** Phiên này chấm head 1 như mọi phiên; phần lời giải thích của `team` phiên 28/10 tính là **thiếu**, không chấm.
  - **Bản chạy bù, chỉ để tham khảo, không vào phép chấm:** `docs/team_20261028_h2_chay_bu.json` (sha256 `b36d38fd9ba9974c4f3468f681c11923d6cb573ed775fe03269775d80021ad16`). Sinh 09:33 ngày 29/10 trên PC1, cùng pipeline 06:30 (`run_h2_day.ps1`), LoRA ck1872 sha `0b257e72…`, fact sheet dựng lúc 09:25 với cùng giờ chặn tin của pipeline. C1–C7 97,9% (46/47), từ chối 0%, mẫu ngược kịch bản đạt C7 23/23. Vì sinh sau giờ niêm phong nên không được coi là dự báo của phiên.
  - Phòng lần sau: hai task PC1 bật "đánh thức máy để chạy" (WakeToRun, 29/10). Cách này cứu được khi máy ngủ, không cứu được khi máy tắt hẳn; PC1 không được tắt qua đêm từ thứ Hai đến thứ Sáu.
  - Lần đầu ck1872 vào phép chấm chuyển thành phiên 29/10 (sinh 06:30 ngày 30/10).
- 29/10/2026 khoảng 11:50: từ phiên 29/10, `team.json` ghi thêm trường `started_at` (giờ head 1 bắt đầu chạy trên PC1, cùng tên trường với `gemini.json`), chỉ để web hiện giờ chạy của FinSTAR. Không đổi dự đoán: chạy thử lại phiên 28/10 ra 47 dự đoán giống hệt file đã niêm phong. Không áp ngược cho phiên đã niêm phong (22–28/10 không có giờ chạy).
- 30/10/2026 khoảng 21:50: **phiên 29/10 và 30/10.**
  - **Phiên 29/10, hệ `team` lỡ head 2.** Head 1 đúng giờ (21:00:11, 47 mã). PC1 bị tắt từ menu Start lúc 00:12 ngày 30/10 và bật lại lúc 09:35, nên task head 2 06:30 không chạy; lượt tự chạy lại 09:42 bỏ qua vì phiên đã niêm phong. `seal.py` niêm phong lúc 07:39 với `explanation` null 47/47. **File niêm phong giữ nguyên**, lời giải thích của phiên này tính là thiếu. Chưa có bản chạy bù tham khảo.
  - **Phiên 30/10, head 1 chạy trễ.** PC1 tắt từ 16:51 đến 21:27 nên task 21:00 lỡ. Task tự chạy lại lúc 21:30:38 bị Windows từ chối (`0x800710E0`), không có dự báo. Người dùng yêu cầu chạy bù: `run_daily.ps1 -T 2026-10-30` chạy tay lúc 21:34 (`started_at` 21:34:45), 47 mã, DOWN 25 / UP 22. Phiên chưa niêm phong; cùng model, cùng calib, cùng cách dựng đặc trưng.
  - **Phiên 30/10, head 2 chạy sớm** bằng đúng `run_h2_cron.ps1`, lúc 21:35–21:46 thay vì 06:30 ngày 02/11, vì PC1 đã tắt lúc 06:30 hai sáng liền. LoRA ck1872 (`0b257e72…`), 47/47 lời giải thích, C1–C7 97,9% (46/47, PVD trượt C5), từ chối 0%, mẫu ngược kịch bản đạt C7 21/21. Phần head 1 giữ nguyên. `team.json` sha `eaaf80d1…`, chờ niêm phong 07:30 ngày 02/11. Đây là lần chạy tay một phiên, chưa đổi lịch.
  - Lần đầu ck1872 vào phép chấm chuyển thành phiên 30/10.
- 30/10/2026 khoảng 22:05: **đổi lịch head 2 (T-039, người dùng duyệt).**
  - Từ phiên 02/11: `run_daily.ps1` gọi `run_h2_cron.ps1` ngay sau head 1, trọn lượt khoảng 15 phút từ 21:00. Lý do: PC1 hay tắt qua đêm nên head 2 lỡ phiên 28, 29/10.
  - Task 06:30 giữ làm dự phòng: head 2 tối trước lỗi thì sáng hôm sau chạy lại; tối trước xong thì task tự không làm gì.
  - Không đổi model, LoRA, cách sinh. Fact sheet dựng lúc 21:00 thay vì 06:30, nên không thấy dữ liệu ra sau giờ đó. Job dữ liệu `auto-crawl@ohlcv` xong muộn nhất khoảng 20:21 trong các ngày 27–30/10.
  - `run_daily.ps1` thêm chốt: phiên đã có `team_with_expl.json` thì bỏ qua, để không ghi đè bản có lời giải thích bằng bản chỉ có head 1.
  - Không áp ngược cho phiên đã niêm phong. Code: `team/run_daily.ps1`, `team/predict_live.py`.
  - Đính chính mục trên: task 21:00 không bật StartWhenAvailable (chỉ task 06:30 bật). Lượt 21:30:38 bị từ chối là theo trạng thái task; chưa rõ cái gì đã kích hoạt lượt đó.
- 31/10/2026: bật StartWhenAvailable cho task `FinSTAR_TeamDaily` (T-039). Bật máy muộn trong tối thì `run_daily.ps1` tự chạy với ngày hôm đó. Bật sang hôm sau thì `-T` mặc định là ngày mới, phiên hôm trước vẫn phải chạy tay trước giờ niêm phong. Không đổi dự đoán.
- 01/11/2026: **bản chạy bù head 2 phiên 29/10, chỉ để tham khảo, không vào phép chấm.** Người dùng yêu cầu. `docs/team_20261029_h2_chay_bu.json` (sha256 `a14e4cd168905a43624652a663024b0261fd141cc329128bfca6da1a318e6d1c`), sinh 11:12–11:21 ngày 01/11 bằng `run_h2_day.ps1`, sau khi phiên đã niêm phong. LoRA ck1872, 47/47, C1–C7 97,9% (PVD trượt C5), từ chối 0%, mẫu ngược kịch bản đạt C7 19/19. File niêm phong giữ nguyên, lời giải thích phiên 29/10 vẫn tính là thiếu.
- 02/11/2026 khoảng 22:30, **phiên 02/11 chạy bù và chạy trùng; từ phiên 03/11 fact sheet head 2 lấy số BCTC mới từ Vietcap** (người dùng duyệt 02/11):
  - **Phiên 02/11, chạy bù:** task 21:00 thoát với "không có phiên" vì DB chưa có giá 02/11: `ohlcv_validate` của pipeline giá lỗi do dòng DCM ngày 02/11 trống khối ngoại mua/bán (chỉ có nguồn SSI). Sau khi pipeline giá được sửa (`merge_recent` lấp ô trống của phiên mới nhất) và chạy lại, `run_daily.ps1` được chạy tay hai lần trùng nhau: 21:34 (người dùng) và 21:43 (claude-code). Head 1 hai lần ra cùng 47 nhãn và xác suất (UP 25 / DOWN 22); `team.json` lần 2 chỉ khác `started_at` (21:43:15) nên sha đổi. Head 2 của lần 1 (bắt đầu 21:42) đọc file 21:43 và ghi `team_with_expl.json` lúc 21:44 (47/47 lời giải thích, LoRA ck1872, C1–C7 97,9%); head 2 của lần 2 không ghi được log đang mở nên không làm gì. File đẩy lên minipc lúc 21:44 có đủ 47 lời giải thích, niêm phong 07:30 ngày 03/11 như thường. Lỗ hổng: chốt `team_with_expl.json` của `run_daily.ps1` kiểm trước khi head 2 chạy xong nên hai lượt chạy gần nhau vẫn chồng; ghi nhận, chưa sửa (theo dõi T-039).
  - **Từ phiên 03/11 (dựng 21:00 ngày 03/11): fact sheet head 2 dùng BCTC mới hơn kỳ v5, số lấy từ Vietcap IQ, không có đoạn MD&A.**
    - Trước: `extend_skeleton.py` chép kỳ BCTC cuối của bảng v5 cho mọi phiên live (tốt nhất là Q2/2026; SSI, VCI Q3/2025; VND Q2/2025; SBT Q4/2025; MWG Q1/2026 vì v5 đòi có PDF).
    - Nay: `build_day.sh` đặt `BCTC_LIVE=data/bctc_live_filings.parquet`; `extend_skeleton.py` cho mỗi dòng live kỳ mới nhất có `available_at <= prediction_at`, thay dòng `BCTC ...` của prompt và khối "2. NỀN TẢNG KINH DOANH" của lời giải thích gốc. Dòng chữ dựng bằng đúng code của v5 (`05d_bctc_api_features.build_features`, `07_package_v4.fact_text`, mẫu pillar 2 của `03_synthesize_xai_explanations`), tái lập đúng 48/48 dòng v5 hiện có.
    - Ngày công bố = ngày `publicDate` muộn nhất trong 4 phần báo cáo trên Vietcap; `available_at` = phiên đầu tiên sau ngày đó, 14:45 (luật `point_in_time.available_at`, độ chính xác ngày). Khác luật cũ (ngày đồng thuận nhiều nguồn, lấy ngày muộn nhất): ngày Vietcap có thể sớm hơn tới khoảng 5 ngày; backtest cũ trên 53 kỳ đã xác minh: 0 kỳ sớm hơn ngày thật, trễ trung vị 1 ngày. Trạng thái ghi `PROVIDER_API`.
    - Phạm vi: 65 kỳ mới cho 44 mã (43/48 có Q3/2026 trên Vietcap ngày 01/11; HAG, PLX, POW, VJC còn ở Q2/2026 tới khi công bố; ITA ngoài live). Lịch sử skeleton từ 17/09 cũng đổi theo (SSI, VCI, VND, SBT, MWG từ 17/09; 11 mã Q3 trước 29/10). Các file `live/fact_sheets_*.parquet` đã niêm phong không đổi.
    - Kiểm trước khi dùng: chạy cả chuỗi vào `data/work_ext_bctc_test` (--until 29/10): 79.676 dòng cũ y hệt, 201/1.457 dòng live đổi kỳ ở 13 mã, `v7_feat_bctc` đọc được 17/17 kỳ mới, `acceptance.py --quick` qua, 15/47 fact sheet ngày 29/10 đổi.
    - Bảng `bctc_live_filings.parquet` dựng trên PC1 bằng `BCTC_Crawler/scripts/finstar/11_bctc_live_filings.py` từ `Script_auto_crawl/data/bctc/vietcap_statements_quarterly.parquet` (crawl đêm minipc), chép tay sang; có kỳ mới thì phải dựng lại và chép lại. Bỏ dòng `export BCTC_LIVE` trong `build_day.sh` thì quay về cách cũ.
    - Không đổi: head 1, LoRA, cách sinh, bộ kiểm chứng E3, luật chữ hiển thị.
- **16/11/2026: sự cố Gemini 0/47 ở các phiên 10, 11, 12, 13/11 (phát hiện 16/11, sau khi đã niêm phong; chưa quyết định loại khỏi chấm).**
    - Nguyên nhân: từ 9/11 hub agy của chủ máy (agy 1.5.x, tự cập nhật) dùng chung `~/.agy_profiles`; agy 1.5.x chuyển đăng nhập vào keyring của profile và file `antigravity-oauth-token` biến mất (khoảng 10/11). `predict_gemini.py` dò tài khoản bằng file đó nên danh sách rỗng, `agy-as ''` báo lỗi cú pháp ở mọi lượt, phiên niêm phong với Gemini rỗng; supervisor ghi nhật ký nhưng không báo. Tài khoản vẫn đăng nhập được (acc1, acc7). Không phải lỗi của agent, giống lỗi hạ tầng phiên 23/10.
    - Sửa (16/11, áp dụng từ phiên 16/11): tài khoản = mọi `accN`, giữ cái đọc được `/usage`; không còn tài khoản thì ghi `gemini.json` rỗng kèm `error` thay vì gọi agy; `agy-as` bỏ biến `SSH_*` (agy bỏ qua keyring khi thấy phiên ssh); `status.py` in dòng `!!! SỰ CỐ` khi Gemini 0 mã hoặc không tài khoản nào đọc được quota, prompt supervisor buộc ghi `SỰ CỐ:`; chỉ giết agy mang `LB_BENCH=1` (trước đây giết mọi agy/dbus/keyring có HOME dưới `~/.agy_profiles`, tức cả hub của chủ máy). Không đổi model, prompt dự báo, luật chấm.
    - **Chạy bù tham khảo (người dùng quyết định 16/11, cách A):** `backfill_gemini_noweb.py` cho Gemini 3.8 Flash **không web, không công cụ** dự báo lại các phiên 10–13/11 → `predictions_backfill/<t>/gemini_noweb.json`. KHÔNG vào ledger, KHÔNG chấm chung với hệ niêm phong, file đã niêm phong giữ nguyên. Kiểm rò rỉ: giá/khối ngoại/tần suất nhãn cắt tại t; tin chỉ lấy từ `news.news_articles_live` đăng trước 09:00 phiên kế tiếp (giờ chính xác tới giờ tính là cuối giờ đó, 00:00–00:09 tính là cuối ngày), bỏ tin nhiễm DOM/nghi nhìn trước, bỏ tin có ngày nằm giữa cutoff và ngày chạy; quét lại cả prompt; câu trả lời nào có bước công cụ trong stream agy (web, file, lệnh) thì loại; lời giải thích có ngày sau cutoff được liệt kê để đọc tay. Prompt từng phiên lưu ở `prompts.md` cạnh kết quả. Đây là hệ khác (không web), không so ngang với Gemini có web.
    - **Tài khoản và agy, từ phiên 16/11 (dự báo sáng 17/11), người dùng quyết định 16/11:** Gemini chạy trên 5 tài khoản của người dùng `_acc2`..`_acc6` (vẫn giữ cài đặt chỉ web: cấm lệnh, cấm đọc/ghi file), không dùng acc1/acc7 nữa vì hub agy của chủ máy dùng chung và đã nới quyền ở đó (cho chạy lệnh, đọc/ghi file). `predict_gemini.py` bỏ qua tài khoản nào có `settings.json` không còn chặn `command(*)`, `read_file(*)`, `write_file(*)`, và `status.py` báo `!!! SỰ CỐ`. Lúc 16:47 ngày 16/11, agy riêng của benchmark tự cập nhật 1.4.7 → 1.5.9 trong một lượt chạy thử trên acc1; đã khôi phục 1.4.7 và khoá thư mục `~/lb_runner/bin` (chỉ đọc) để agy không tự thay file. Lượt chạy bù không web 10–12/11 chạy trên agy 1.5.9, cùng model.
- **16/11/2026 (người dùng quyết định, trước mọi kết quả của các phiên áp dụng): Gemini chuyển sang dự báo cuối phiên, cùng mốc tin với model của nhóm, từ phiên 16/11** (lúc đầu định từ 17/11; 21:00 ngày 16/11 người dùng quyết định áp dụng luôn cho phiên 16/11, chạy tay lúc 21:03 ngày 16/11, trước mọi kết quả).
    - Lý do: Gemini và model của nhóm trả lời cùng một câu hỏi (đóng cửa t → đóng cửa t+5, so với trung vị 47 mã), nhưng từ 22/10 Gemini chạy lúc 07:30 sáng t+1 và được tìm web không giới hạn giờ, nên thấy cả tin tối t và tin sáng t+1. Model của nhóm chỉ dùng tin đến 14:15 ngày t. **Mọi phiên trước 16/11, Gemini có lợi thế thông tin rõ so với model của nhóm**; con số của giai đoạn đó là cận trên của Gemini, không phải so sánh cân bằng.
    - Từ phiên 16/11: `run_evening.sh` (cron minipc 18:30 thứ Hai–thứ Sáu từ 17/11, lúc đầu đặt 19:20; script tự chờ giá phiên t vào DB) chạy `predict_gemini.py <t> --cutoff 14:15` ngay tối ngày t, sau khi giá phiên t vào DB (khoảng 18:20) và pipeline news 19:00 xong. Prompt `prompts/agent_close.md`: chỉ dùng nguồn công bố trước 14:15 ngày t, ngoài bảng dữ liệu của nhóm (đã có giá đóng cửa t, giống model của nhóm); nguồn không rõ ngày giờ thì không dùng. `predict_gemini --cutoff` từ chối chạy nếu không phải ngày t. Các bước tìm kiếm và đọc trang của agent được lưu trong `gemini_raw.json` (trường `tools`). File được commit git ngay khi chạy xong; sáng t+1 `run_day.sh` chỉ chạy mốc naive và niêm phong, **không chạy lại Gemini**. Tối ngày t lỗi thì được chạy lại đến 22:30; quá giờ thì mã thiếu = ĐI NGANG.
    - Chấm: từ phiên 16/11 là hệ riêng `gemini_close` (score.py `CLOSE_FROM`), cặp chính mới `team − gemini_close`. Hệ `gemini` (22/10–13/11) giữ nguyên, báo cáo riêng. Không gộp hai giai đoạn.
    - Giới hạn đã biết: agent có web nên vẫn có thể đọc tin đăng sau 14:15 ngày t (từ 14:15 đến lúc chạy khoảng 19:20) mà không trích; mốc ngày trong lời giải thích không phân biệt được trước hay sau 14:15 cùng ngày. Rủi ro này nhỏ hơn nhiều so với chạy sáng hôm sau. Đến lúc bảo vệ, giai đoạn mới có khoảng 20–25 phiên: chỉ mô tả, chưa đủ cỡ mẫu của mục 6.
    - Không còn phiên nào chạy theo cách cũ sau 13/11; sáng 17/11 `run_day.sh` không chạy lại Gemini cho phiên 16/11.
    - **16/11/2026 tối (người dùng duyệt): từ phiên 17/11 Gemini chạy lúc 15:00, không phụ thuộc crawler của nhóm.** Model của nhóm lọc dữ liệu theo mốc giờ trong code nên chạy muộn không đổi đầu vào; chỉ Gemini (web, không cố định được theo giờ) cần chạy sát giờ đóng phiên. Bảng 20 phiên của Gemini: 19 phiên trước lấy từ DB, dòng phiên t đọc thẳng từ SSI iBoard (một trong hai nguồn của DB) bằng `predict_gemini --live-close`; chỉ dùng khi hai lần đọc cách 3 phút giống hệt nhau cho cả 47 mã (số liệu đã chốt sau ATC), không thì thử lại 5 phút một lần. Kiểm trước khi áp dụng: phiên 16/11 đọc từ SSI khớp DB ở cả 47 mã cho giá đóng cửa, khối lượng, khối ngoại ròng, lợi suất và giá điều chỉnh; ngưỡng ĐI NGANG trùng. Dự phòng: đến 18:30 SSI chưa chốt thì lấy cả bảng từ DB như trước. `gemini_raw.json` ghi `price_source_session_t` (`ssi_live` / `team_db`) và các dòng đã dùng. Bản chụp 14:46 (DNSE) không dùng được: nến 1 phút của cổ phiếu dừng ở 14:29, thiếu kết quả ATC. Mốc nguồn web giữ nguyên 14:15.
- **17/11/2026: BCTC live bỏ doanh thu khi công ty đổi phạm vi hợp nhất (T-048, người dùng duyệt 16/11, áp dụng từ phiên 17/11).**
    - Lý do: từ Q1/2026 FPT không còn hợp nhất một công ty con lớn có cổ đông thiểu số (phần LNST của cổ đông thiểu số 16–18% → ≈0, tổng tài sản −15 nghìn tỷ), nên "Doanh thu thuần tăng trưởng -17,1% / -20,1% YoY" so hai phạm vi khác nhau. Đã xuất hiện ở 10 fact sheet live niêm phong (22/10–13/11) và 96 dòng test v4.4 (giữ nguyên, không chấm lại).
    - Luật (`11_bctc_live_filings.py` → `scope_breaks`): filing live bị bỏ doanh thu và doanh thu YoY khi tỷ lệ LNST của cổ đông thiểu số `1 − isa22/isa20` lệch ≥ 10 điểm % so với cùng quý năm trước, một phía ≈ 0 (≤ 2%), LNST hai kỳ đều dương, và điều kiện này đúng **cả quý trước** (2 quý liên tiếp; quý đầu của một đứt gãy bị bỏ sót). Hiện chỉ đổi `FPT_Q3_2026`.
    - Đi kèm khi dựng lại bảng từ Vietcap mới: thêm 5 filing Q3/2026 (HAG, ITA, PLX, POW, VJC) và 4 dòng được Vietcap bổ sung số (BID, CTG: nợ xấu + CASA; HDB: nợ xấu + CASA; GAS: LCTT quý).
    - Kiểm trước khi bật (thư mục thử `data/work_ext_t048`, --until 13/11): 79.676 fact sheet cũ y hệt (acceptance lệch đúng 57 mẫu như bản đang chạy), 47/1.974 dòng live đổi (FPT 11; HAG, PLX, POW, VJC mỗi mã 9), không ghi gì vào `live/`.
    - File: `h2_facts/data/bctc_live_filings.parquet` sha `d1cb4f2c…` (bản cũ `bctc_live_filings_20261102.parquet` sha `365a15f7…`); script sha `71ac163b…` (bản cũ `scripts/11_bctc_live_filings.py.bak_20261117`). Quay lại: chép bản cũ đè lên. Không đổi head 1, LoRA, cách sinh, bộ kiểm, luật chấm.
