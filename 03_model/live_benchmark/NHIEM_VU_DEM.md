# Live benchmark: chạy tự động trên minipc, Claude chỉ kiểm tra

> **Từ 23/10/2026 không còn "nhiệm vụ đêm" trên laptop.** Minipc tự chạy bằng cron lúc **07:30** (lượt dự phòng 08:00), thứ Hai đến thứ Sáu.
> Khi người dùng nói "nhiệm vụ đêm", "kiểm tra benchmark" hay "benchmark sáng nay thế nào", Claude làm phần **Kiểm tra** bên dưới. Không tắt máy, không chạy dự báo bằng tay.

## Bối cảnh (đọc 1 lần)
- **Forward test** cho đồ án (bảo vệ cuối tháng 12/2026). Mỗi phiên giao dịch, các hệ dự báo diễn biến 5 phiên tới của 47 mã **trước khi có kết quả**, nên không thể "cheat" bằng dữ liệu tương lai.
- Luật đầy đủ ở `PROTOCOL.md`; **không được sửa luật** trừ khi người dùng yêu cầu. Nếu sửa thì ghi vào mục 8, và không áp ngược cho phiên đã niêm phong.
- **Các hệ:** `gemini` (Gemini 3.8 Flash High qua agy, có web, khoảng 5 mã mỗi lượt gọi, 2 lượt song song mỗi tài khoản); `naive_flat`, `naive_momentum`; `team` (LightGBM + Qwen 1.5B) chạy bù sau.

## Nơi chạy (minipc, user `nhatbang`, `ssh minipc`)
- **Repo chạy:** `~/lb_runner` (git riêng, nhánh `main`). Gồm `live_benchmark/` và `GroundTruth/scripts/13_l2_run_fast.py`, cùng cấu trúc với `CapstoneProject`. **Đây là bản gốc của `ledger.jsonl` và `predictions/`.** Bản `live_benchmark/` trên laptop chỉ để sửa code.
- **Cron** (`crontab -l` trên minipc; bản trước khi thêm: `~/lb_runner/crontab.before_lb.txt`):
  `30 7 * * 1-5` chạy `supervise.sh`, `0 8 * * 1-5` chạy `night.sh` (dự phòng), cả hai với `PATH=~/lb_runner/bin:... LB_PY=~/miniconda3/envs/lb/bin/python`.
- **Giám sát bằng Claude** (`supervise.sh`, cron 07:30): chạy `night.sh`, rồi Claude Code của chủ máy (Sonnet, `--tools ""`: không có công cụ) đọc `status.py` và chọn việc từ danh sách cố định (`rerun_night`, `seal_naive`, `rerun_publish`, `clean_disk`, `kill_agy`; prompt ở `prompts/supervisor.md`). Script tự kiểm điều kiện (giờ, đã niêm phong chưa) rồi mới làm, tối đa 3 vòng; Claude ghi dòng nhật ký vào `NHAT_KY_DEM.md` và báo cáo vào `logs/supervisor_<ngày>.log`. Claude lỗi thì chỉ còn script (vẫn đủ). Khoảng 0,14 USD mỗi vòng (giá API).
- `night.sh`: khoá `.night.lock` → `run_day.sh` (naive + Gemini → `seal.py` → `score.py`) → `report.py` → `publish_db.py` → commit → chép báo cáo sang `~/FPT_Capstone/live_benchmark/` → giết agy **của các profile benchmark** (không đụng `agy remote-control serve` của chủ máy). **Không tắt máy.**
- **agy:** bản 1.4.7 riêng ở `~/lb_runner/bin/agy` (từ 26/10; trước đó 1.4.5, tự cập nhật lúc 07:30 26/10 ghi đè binary giữa lúc chạy nên phiên 23/10 Gemini 0/47 "Text file busy"), `~/lb_runner/bin/agy-as` (đặt `AGY_CLI_DISABLE_AUTO_UPDATE=true`: giá trị `1` bị agy bỏ qua; kiểm bằng dòng "Auto-update disabled" trong log của profile; HOME, D-Bus, gnome-keyring riêng cho từng profile; chi phí khởi động khoảng 1 giây ở lần gọi đầu, sau đó dùng lại). Profile ở `~/.agy_profiles/accN` (acc1..acc8; acc7, acc8 do chủ máy cấp). `predict_gemini.py` tự dùng mọi `accN` đã đăng nhập. Mỗi profile phải là một email khác nhau. **Thêm hoặc đăng nhập lại** (cần trình duyệt, người dùng tự làm): tạo thư mục profile (chép `GEMINI.md`, `config`, `settings.json` từ acc6, không chép token), rồi chạy `ssh -t minipc 'PATH=$HOME/lb_runner/bin:$PATH agy-as accN'`. Đăng nhập trên minipc lưu ở `.gemini/antigravity-cli/antigravity-oauth-token`; xoá file đó là đăng xuất. Keyring chép từ laptop sang minipc không dùng được. agy và đăng nhập của chủ máy (`~/.local/bin/agy`, `~/.gemini`) để nguyên.
- **Tốc độ và hạn chót** (`predict_gemini.py`): mọi phần chạy trong một đợt (mỗi tài khoản 2 lượt song song, tự tăng tới 4 khi ít tài khoản còn quota); phần lỗi được gọi lại song song trên tài khoản khác; không lượt gọi nào chạy quá **08:30** (`--deadline`; nếu cả đợt 0 mã hợp lệ thì `run_day.sh` đợi 1 phút và gọi lại cả đợt, đợt mới chỉ bắt đầu trước 08:15), phần trả lời kịp thì niêm phong, mã thiếu chấm theo PROTOCOL. Profile chưa đăng nhập (acc7, acc8 khi chưa có token) tự bị bỏ qua.
- **Python:** env conda `lb` (Python 3.10, pandas 2.3.3, numpy 2.2.6, scikit-learn 1.7.2, khớp env `capstone` trên laptop).
- `ssh minipc` trên chính minipc trỏ về 127.0.0.1 (`~/.ssh/config`), nên `lib.py`, `seal.py`, `publish_db.py` chạy y như trên laptop.
- **Bản chứng độc lập:** trên laptop, `git fetch lb-minipc` (remote `minipc:lb_runner`) kéo ledger về; reflog ghi giờ kéo. Nên kéo ít nhất một lần mỗi vài ngày, trước khi phiên có kết quả t+5.

## Luật bất di bất dịch
1. **Không dự báo muộn:** chỉ chạy trước 09:00 của phiên kế tiếp. `run_day.sh` tự chặn; không tìm cách lách.
2. **Mỗi phiên niêm phong đúng một lần.** Không xoá, sửa hay chạy lại `predictions/<ngày>/` đã niêm phong. Không sửa `ledger.jsonl` (chỉ thêm dòng). Ngoại lệ duy nhất: `void_session.py` khi người dùng quyết định (PROTOCOL mục 3 và 8). Mọi script đọc ledger qua `lib.ledger()`.
3. Mã Gemini bị thiếu chỉ được gọi lại **trước** khi niêm phong (`predict_gemini.py` tự làm một lần).
4. Không `import vnstock`. Không đụng `split == test` của dữ liệu train. Không push lên remote công khai.
5. **Chỉ minipc chạy.** Không chạy `night.sh` / `run_day.sh` trên laptop nữa: hai máy sẽ niêm phong cùng một phiên vào hai ledger khác nhau. Timer `live-benchmark.timer` trên laptop đã tắt.
6. Minipc là máy của bạn người dùng: không tắt máy, không giết tiến trình không phải của benchmark, không sửa cron ngoài hai dòng benchmark.

## Kiểm tra (`<T>` = phiên vừa dự báo)
```bash
ssh minipc 'cd ~/lb_runner/live_benchmark && tail -30 logs/night_$(date +%F).log; tail -2 ledger.jsonl | cut -c1-120; git -C .. log --oneline -3'
```
- `predictions/<T>/gemini.json`: `len(predictions)` / `n_expected` = **47/47**, có `started_at`, `wall_s`. Thiếu mã thì ghi chú, không gọi lại sau khi niêm phong (`score.py` tính mã thiếu là ĐI NGANG, xác suất 1/3).
- `naive_flat.json`, `naive_momentum.json`: mỗi file 47 mã.
- Dòng cuối `ledger.jsonl` có `"session": "<T>"`; sha của `~/FPT_Capstone/live_benchmark/predictions/<T>/*.json` khớp ledger.
- Log có dòng `benchmark schema updated: ... predictions|<n>`; lỗi thì chạy lại `LB_PY=~/miniconda3/envs/lb/bin/python; cd ~/lb_runner/live_benchmark && $LB_PY publish_db.py` (chạy lại không sao).
- Đọc nhanh 3 lời giải thích Gemini: đúng khuôn 5 phần; có nguồn kèm ngày; không có nguồn ngày sau 09:00 của `<T>`+1; không khẳng định chắc chắn. Lỗi lặp lại thì ghi chú, **không sửa file đã niêm phong**.
- Quota (`usage()` trong `13_l2_run_fast.py`, gọi qua `agy-as accN` trên minipc). Mọi tài khoản ≤ 0% thì Gemini ghi thiếu, không dùng model khác.
- Trên laptop: `cd ~/Workspace/CapstoneProject && git fetch lb-minipc` (bản chứng).
- Ghi **một dòng** vào cuối `~/lb_runner/live_benchmark/NHAT_KY_DEM.md` trên minipc rồi commit ở `~/lb_runner` (chỉ `git add` đúng file):
  `- <T> (chạy <giờ>): gemini 47/47, <số phút> phút; quota <acc: %>; <vấn đề nếu có>; điểm cộng dồn: <n phiên đã chấm>, Δacc gemini−flat <số> [KTC]`
- Báo người dùng 3–6 dòng: phiên nào, đủ 47 mã chưa, sự cố, điểm cộng dồn nếu có.

**Phiên bị bỏ trống** (cron không chạy, DB chưa có giá, minipc tắt): ghi vào nhật ký "phiên X bỏ trống vì ...", không chạy bù sau 09:00.

## Sửa code
Sửa trên laptop (`CapstoneProject/live_benchmark`), commit, rồi `rsync` đúng file sang `minipc:lb_runner/live_benchmark/` và commit ở `~/lb_runner`. Không sửa trong lúc 07:00–08:30 ngày giao dịch. Không rsync đè `predictions/`, `ledger.jsonl`, `scores/` từ laptop lên minipc.

## Khi người dùng hỏi kết quả
- Đọc `BAO_CAO_TONG_HOP.md` và `scores/SUMMARY.md` trên minipc (bản trên laptop có thể cũ).
- Dưới 40 phiên chỉ nói mô tả. Kết luận "hệ A hơn hệ B" chỉ khi KTC của chênh lệch ghép cặp không chứa 0 (`PROTOCOL.md` mục 6).

## Việc còn mở
- Pipeline fact sheet hằng ngày + đóng băng model → chạy bù `team.json` từ 22/10 (`PROTOCOL.md` mục 4).
- Mỗi tháng: chấm 75 lời giải thích mỗi hệ theo rubric (`PROTOCOL.md` mục 6).
- Timer laptop tự `git fetch lb-minipc` (chưa đặt; hiện kéo bằng tay).
