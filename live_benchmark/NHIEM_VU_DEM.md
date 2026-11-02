# Nhiệm vụ đêm: chạy live benchmark rồi tắt máy

> Cách dùng: mỗi đêm trước khi ngủ, mở session Claude Code mới và nói:
> **"Đọc `~/Workspace/CapstoneProject/live_benchmark/NHIEM_VU_DEM.md` và làm nhiệm vụ đêm."**
> Claude làm đúng các bước dưới đây, báo ngắn gọn rồi tắt máy. Người dùng đã đồng ý trước việc tắt máy ở bước 6.

## Bối cảnh (đọc 1 lần)
- **Forward test** cho đồ án (bảo vệ cuối tháng 12/2026). Mỗi phiên giao dịch, các hệ dự báo diễn biến 5 phiên tới của 47 mã **trước khi có kết quả**, nên không thể "cheat" bằng dữ liệu tương lai.
- Luật đầy đủ ở `PROTOCOL.md`; **không được sửa luật** trừ khi người dùng yêu cầu. Nếu sửa thì ghi vào mục 8, và không áp ngược cho phiên đã niêm phong.
- **Các hệ:**
  - `gemini`: Gemini 3.8 Flash High qua agy, có web, tự tìm tin. Khoảng 5 mã mỗi lượt gọi, mỗi tài khoản 2 lượt song song.
  - `naive_flat`, `naive_momentum`: mốc ngây thơ.
  - `team` (LightGBM + Qwen 1.5B): chạy bù sau, không thuộc nhiệm vụ đêm.
- **Script làm hết phần cơ học:** `run_day.sh` → `predict_naive.py`, `predict_gemini.py`, `seal.py`, `score.py`; rồi `report.py` ghi `BAO_CAO_TONG_HOP.md`. Claude **giám sát, xử lý sự cố, kiểm tra, tóm tắt, rồi tắt máy**.

## Luật bất di bất dịch
1. **Không dự báo muộn:** chỉ chạy khi phiên kế tiếp chưa mở (trước 09:00). `run_day.sh` tự chặn; không tìm cách lách.
2. **Mỗi phiên niêm phong đúng một lần.** Không xoá, sửa hay chạy lại thư mục `predictions/<ngày>/` đã niêm phong. Không sửa `ledger.jsonl`.
3. Mã Gemini bị thiếu chỉ được gọi lại **trước** khi niêm phong; `predict_gemini.py` tự làm việc này một lần. Sau khi niêm phong thì không gọi lại.
4. Không `import vnstock`. Không đụng `split == test` của dữ liệu train. Không push nhánh git lên remote.
5. Không chạy việc dài khác trong đêm, vì máy sẽ tắt.

## Các bước

**0. Kiểm nhanh** (thời gian, đĩa, DB, quota):
```bash
cd ~/Workspace/CapstoneProject/live_benchmark
date; df -h / | tail -1
/home/zafkiel/miniconda3/envs/capstone/bin/python -c "import lib; print('DB mới nhất:', lib.prices(20).date.max().date())"
tail -3 ledger.jsonl 2>/dev/null | cut -c1-80          # các phiên đã niêm phong
```
Đọc quota agy bằng hàm `usage()` của `GroundTruth/scripts/13_l2_run_fast.py` (6 tài khoản acc1..acc6, chạy song song). Chọn nhánh:
- **Cuối tuần, hoặc phiên mới nhất trên DB đã niêm phong:** không có gì để dự báo. Sang bước 5, rồi tắt máy.
- **Ngày giao dịch mà DB chưa có giá hôm nay** (cron minipc 18:00 / 20:00): chờ, kiểm lại mỗi 5 phút, tối đa 90 phút. Quá thì báo người dùng, ghi vào báo cáo "phiên X bỏ trống vì DB chưa cập nhật", rồi tắt máy.
- **Đĩa trống dưới 3 GB:** dọn `~/.agy_profiles/acc*/.gemini/antigravity-cli/conversations/*.db*` cũ hơn 1 giờ trước khi chạy.
- **Mọi tài khoản agy có quota tuần ≤ 0%:** vẫn chạy naive (cách làm ở bước 1), ghi rõ "gemini thiếu vì hết quota", không dùng model khác thay thế.

**1. Chạy dự báo + niêm phong** (chạy nền, không tắt máy ở bước này):
```bash
cd ~/Workspace/CapstoneProject/live_benchmark
NO_POWEROFF=1 setsid nohup bash night.sh >/dev/null 2>&1 &
```
Chờ bằng thông báo hoàn tất hoặc Monitor; không poll dồn dập. Lượt chạy thường mất 10–20 phút. Log ở `logs/night_<ngày>.log`.
- Nếu chỉ muốn chạy naive khi hết quota: `predict_naive.py <ngày>` rồi `seal.py <ngày>`.

**2. Kiểm kết quả phiên vừa chạy** (`<T>` = ngày phiên):
- `predictions/<T>/gemini.json`: `len(predictions)` / `n_expected` phải là **47/47**. Có `started_at` và `wall_s`.
- `predictions/<T>/naive_flat.json`, `naive_momentum.json`: mỗi file 47 mã.
- **Nếu Gemini thiếu mã:** `predict_gemini.py` đã tự gọi lại một lần trên tài khoản khác trước khi niêm phong. Sau khi niêm phong thì để nguyên. `score.py` tính mã thiếu là ĐI NGANG với xác suất 1/3. Ghi chú vào báo cáo.
- **Niêm phong:** dòng cuối `ledger.jsonl` có `"session": "<T>"`. Bản trên minipc có sha khớp:
  `ssh minipc "cd ~/FPT_Capstone/live_benchmark/predictions/<T> && sha256sum *.json"` so với file ở máy.
- **Đọc nhanh 3 lời giải thích Gemini:**
  - đúng khuôn 5 phần;
  - có nguồn kèm ngày;
  - không có ngày nguồn nào sau `<T>` + 1 (tin buổi tối của `<T>` và sáng `<T>`+1 trước 09:00 là hợp lệ);
  - không có câu khẳng định chắc chắn.

  Lỗi lặp lại thì ghi chú, **không sửa file đã niêm phong**.

**3. Báo cáo tổng hợp và DB cho web:** `night.sh` còn chạy `publish_db.py`, đẩy dữ liệu vào schema `benchmark` trên DB minipc để trang web đọc: `sessions`, `predictions` (chỉ thêm, không sửa), `outcomes`, `scores_*`, view `v_compare`. Kiểm log có dòng `benchmark schema updated: ... predictions|<n>`; lỗi thì chạy lại `publish_db.py` (chạy lại không sao).
**3b. Báo cáo tổng hợp:** `night.sh` đã chạy `score.py` + `report.py`, commit và chép `BAO_CAO_TONG_HOP.md` + `scores/` lên minipc. Kiểm:
- file có dòng của phiên `<T>`;
- nếu có phiên vừa đủ 5 phiên sau, bảng điểm đã cập nhật.

**4. Ghi nhật ký đêm:** thêm **một dòng** vào cuối `NHAT_KY_DEM.md` (tạo file nếu chưa có), dạng:
`- <T> (chạy <giờ>): gemini 47/47, <số phút> phút; quota <acc: %>; <vấn đề nếu có>; điểm cộng dồn: <n phiên đã chấm>, Δacc gemini−flat <số> [KTC]`
Rồi:
```bash
cd ~/Workspace/CapstoneProject && git add live_benchmark/NHAT_KY_DEM.md && git commit -q -m "live benchmark: night log <T>"
rsync -a live_benchmark/NHAT_KY_DEM.md minipc:FPT_Capstone/live_benchmark/
```
Chỉ `git add` đúng file. **Không dùng `git commit -a`**: repo có nhiều thay đổi cũ không liên quan.

**5. Báo người dùng** (3–6 dòng):
- phiên nào đã chạy, đủ 47 mã chưa;
- có sự cố gì;
- điểm cộng dồn nếu đã có;
- câu cuối: "Máy sẽ tắt ngay bây giờ."

**6. Tắt máy:**
```bash
pkill -9 -f "^agy " 2>/dev/null; sync; systemctl poweroff
```
Nếu người dùng đang nói chuyện tiếp hoặc dặn không tắt thì không tắt.

## Khi người dùng hỏi kết quả (không phải nhiệm vụ đêm)
- Đọc `BAO_CAO_TONG_HOP.md` và `scores/SUMMARY.md`.
- Dưới 40 phiên chỉ nói mô tả. Kết luận "hệ A hơn hệ B" chỉ khi KTC của chênh lệch ghép cặp không chứa 0 (`PROTOCOL.md` mục 6).

## Việc còn mở (không làm trong nhiệm vụ đêm)
- Pipeline fact sheet hằng ngày + đóng băng model → chạy bù `team.json` từ 22/10 (`PROTOCOL.md` mục 4).
- Mỗi tháng: chấm 75 lời giải thích mỗi hệ theo rubric (`PROTOCOL.md` mục 6).
