# 06. run2a sụp, chẩn đoán, chạy lại (19/10 chiều, đang chạy)

**Task:** A3 trên board. **Mục tiêu:** train riêng head 1 (μ = 0) để xem loss LM có lấn át head 1 không (run2a), và token đặc trưng có giúp không (run2c).

## Diễn biến

| Thời điểm | Việc | Kết quả |
|---|---|---|
| 14:15 | Chạy chuỗi run2a → run2c (μ = 0, bs 16, lr LoRA 2e-4, lr head 1e-3) | 7,8 mẫu/s |
| 16:01 | Đọc log run2a (bước 2.650/3.744) | **Sụp:** CE đứng ở 1,0986 = ln 3 từ bước ~475; cả 5 lần eval đều đoán 1 lớp, MCC 0 |
| 16:07 | Chấm checkpoint song song với lúc đang train | Thất bại: `paging file is too small` (không đủ RAM để nạp 2 model) |
| ~16:15 | Người dùng dừng chuỗi (lệnh kill bị bộ phân loại quyền chặn) | run2c chưa bắt đầu, coi như huỷ |
| 16:20 | Chấm `run2a_snap` (checkpoint bước 468) | Xem bảng 1 |
| 16:25–16:45 | Chẩn đoán: nạp run1, μ = 0, lr LoRA 2e-5, lr head 1e-4, 3.000 mẫu | Xem bảng 2 |
| 16:42 | Chạy lại chuỗi run2a_lr5 → run2c_lr5 (lr LoRA 5e-5), pid 31552 | Đang chạy, xong khoảng 19:00 / 21:30 |

**Bảng 1: checkpoint run2a bước 468**

| | MCC | AUC FLAT | AUC chiều [CI] | Logloss |
|---|---|---|---|---|
| run2a | 0,000 (toàn UP) | 0,534 | 0,538 [0,490; 0,591] | 1,1003 |
| run1 | 0,072 | 0,606 | 0,489 | — |

Lớp phân loại sụp thật (xác suất gần đều, AUC FLAT thấp hơn run1), không phải do chọn ngưỡng argmax.

**Bảng 2: chẩn đoán từ run1 với lr nhỏ** (2.000 mẫu val)

| Bước | 0 | 47 | 94 | 141 | 188 |
|---|---|---|---|---|---|
| MCC | 0,077 | 0,075 | 0,071 | 0,066 | 0,068 |

Dự báo vẫn trộn đủ 3 lớp và không sụp.

## Kết luận
- **Code μ = 0 không có lỗi.** run2a sụp vì lr LoRA 2e-4 quá lớn khi bỏ loss LM.
- **Phát hiện cho luận văn:** loss LM của head 2 đóng vai trò chính quy hoá, giữ cho biểu diễn của head 1 không suy biến.
- run2a không tính vào cổng G1, vì một run sụp không chứng minh được "LLM không thêm gì".

## Bài học vận hành
- Xem lần eval đầu (khoảng 16 phút sau khi bắt đầu) của mọi run mới trước khi để chạy không người trông. Lần này mất ~2 h GPU vì không xem sớm.
- Máy không đủ RAM để nạp 2 model cùng lúc: muốn chấm thì phải chờ GPU rảnh.
- Từ 19/10 người dùng cho phép tự `taskkill` run sụp hoặc không tăng kết quả, sau khi hỏi advisor.

## run2a_lr5: các lần eval

| Bước (epoch) | MCC | Recall F/D/U | Logloss | Nhận định |
|---|---|---|---|---|
| 468 (0,125) | 0,021 | 0,00/0,00/1,00 | 1,0966 | Gần như toàn UP. Chưa phân biệt được "chưa học" với "sụp" (run2a cùng bước: MCC 0, logloss 1,1003) |
| 936 (0,25) | **0,053** | 0,657/0,000/0,431 | 1,0929 | **Không sụp:** đoán trộn lớp, ngang run1 cùng bước (0,054); run2a cũ ở bước này −0,027. Để chạy hết chuỗi |
| 1.404 (0,375) | **0,0715** | 0,87/0,21/0,03 | 1,0949 | Ngang mức tốt nhất của run1 (0,072); đã đoán DOWN; nghiêng về FLAT. **Best** |
| 1.872 (0,5) | 0,056 | 0,71/0,36/0,02 | 1,0892 | |
| 2.340 (0,625) | 0,042 | 0,85/0,14/0,08 | 1,0977 | |
| 2.808 (0,75) | 0,058 | 0,90/0,09/0,08 | 1,1068 | |
| 3.276 (0,875) | 0,048 | 0,85/0,17/0,05 | 1,1003 | |
| 3.744 (1,0) | 0,059 | 0,85/0,22/0,02 | 1,0992 | Train xong 19:11 |

- **Nhận định sau train (19:11):** không sụp, nhưng đạt đỉnh ở 3/8 epoch rồi đi ngang. Đỉnh 0,0715 ngang run1 và thấp hơn bvol 0,097, nên gần như chắc trượt G1 (chốt khi có report_val).

- **Quyết định sau eval 1 (đã hỏi advisor):** chưa kill. Mốc quyết định là bước 936, so trực tiếp với run1 bước 935 (MCC 0,054).
- **Tiêu chí:**
  - mọi recall lớp không phải UP < 0,05 và MCC < 0,03 → kill, chuyển A5 từ run1;
  - có recall lớp không phải UP ≥ 0,05 và MCC ≥ 0,03 → chạy tiếp;
  - ở giữa → chờ bước 1.404.
- **Giới hạn của kết luận:** lần chạy lại chỉ hạ lr LoRA, lr head vẫn 1e-3. Vì vậy chưa được khẳng định "bắt buộc phải có loss LM".

## run2a_lr5: kết quả chốt (report_val, 19:27)

| | MCC [CI] | AUC FLAT | AUC chiều [CI] | MCC chiều | ρ | Rank-IC [CI] | Logloss |
|---|---|---|---|---|---|---|---|
| t0b | 0,112 [0,080; 0,142] | 0,634 | 0,525 [0,482; 0,570] | 0,030 | 0,879 | 0,064 [−0,018; 0,148] | 1,0850 |
| run1 | 0,072 | 0,606 | 0,489 | — | — | — | — |
| **run2a_lr5** | **0,071** [0,032; 0,106] | 0,594 | 0,482 [0,438; 0,526] | −0,046 | 0,524 | −0,012 [−0,052; 0,038] | 1,0949 |

- So cặp với t0b: ΔMCC −0,041 [−0,088; −0,007] (kém có ý nghĩa), ΔAUC chiều −0,044 [−0,109; 0,025].
- **Chấm G1 cho run2a_lr5: trượt.** MCC < bvol 0,097, ngang run1. Bỏ loss LM (μ = 0) không giúp head 1, nên giả thuyết "loss LM lấn át head 1" không được ủng hộ. Không có tín hiệu chiều.

## run2c_lr5: các lần eval (bắt đầu 19:27)

| Bước | MCC | Recall F/D/U | Logloss | Nhận định |
|---|---|---|---|---|
| 468 | −0,010 | 0/1/0 | 1,0994 | Toàn DOWN, giống run2a_lr5 cùng bước (toàn UP). Chưa kill, chờ bước 936 |
| 936 | 0,000 | 0/0/1 | 1,0975 | Toàn UP: lật lớp giữa 2 eval = xác suất gần đều. CE train 500–950 đứng ở ≈ ln 3 (TB 1,0996). **Kill** sau khi hỏi advisor (lệnh kill bị chặn, chuỗi vẫn chạy) |
| 1.404 | 0,024 | 0,55/0/0,49 | 1,0985 | Vẫn ≈ ln 3 |
| 1.872 | 0,033 | 0,22/0,83/0 | 1,0978 | Lật sang nghiêng DOWN, chưa học |
| 2.340 | 0,079 | 0,76/0,37/0 | 1,0959 | Bắt đầu học |
| 2.808 | **0,097** | 0,77/0/0,38 | **1,0889** | Tốt nhất, lưu `best.json`. Tiến trình chết ở bước 3.100 (21:27), chưa predict |

- **Ghi đúng phạm vi (sửa 20/10):** quyết định kill ở bước 936 là quá sớm: run2c_lr5 học muộn, tới 0,097 ở bước 2.808. Token đặc trưng **chưa bị bác** và có dấu hiệu tích cực (logloss thấp nhất mọi run T1), nhưng 0,097 là điểm chọn trên val, cần predict + CI.

## Cổng G1 (chấm 20:06)
- run1 0,072, run2a_lr5 0,071, run2c_lr5 0,097 (sửa 20/10: không bị kill, chọn trên val, chưa có CI), đều ≤ bvol 0,097. Theo bảng G1: **dừng tune head 1 bằng LLM.** Luận văn ghi "LLM không thêm gì so với GBM ở head 1".
- **A5 khởi tạo từ run1:** MCC ngang run2a_lr5 nhưng run1 có head 2 đã học (val_lm 0,3825), còn head 2 của run2a_lr5 chưa được train.
- Chưa làm: bootstrap cặp run2a_lr5 với run1 (pha C).

## Còn chờ
- Predict run2c_lr5 (bước 2.808) để có CI, AUC chiều, so cặp với run1.
- Chạy thử 40 bước `--fold 2023`, `--ablate facts`, rồi A5 qua đêm từ run1.
- Kết luận tạm (cần run2a_lr5 chạy hết mới chốt): μ = 0 train từ đầu **chạy được** khi hạ lr LoRA xuống 5e-5. Nguyên nhân sụp ở run2a là lr LoRA 2e-4.
- Kết quả run2a_lr5 và run2c_lr5, sau đó qua cổng G1, rồi A5.
