# PHASE 1: KHUNG THỜI GIAN VÀ BỘ NHÃN ĐỊNH LƯỢNG (SKELETON & LABELING)

> **Mục tiêu:** Xây dựng bảng khung xương thời gian cho 48 mã cổ phiếu qua 1.684 phiên giao dịch (02/01/2020 - 2026), tính toán chuỗi giá điều chỉnh Point-in-Time (PIT), các thước đo lợi suất tương lai 5 phiên tới ($T+5$) và gán nhãn xu hướng giá chuẩn mực.

---

## 1. CÔNG THỨC TOÁN HỌC VÀ ĐỊNH NGHĨA BỘ NHÃN

### 1.1. Chuỗi giá điều chỉnh Point-in-Time ($adj\_close\_pit$)
- Tuyệt đối **không** dùng giá điều chỉnh của các bên thứ 3 (như FireAnt, CafeF) vì họ tính giật lùi từ tương lai về quá khứ, làm rò rỉ thông tin chia tách cổ tức trước khi sự kiện xảy ra.
- Chuỗi $adj\_close\_pit$ được dựng xuôi dòng lũy kế từ lợi suất thực tế từng phiên và neo giá trị $1.0$ (hoặc giá đóng cửa gốc) tại phiên đầu tiên $D_1$ (02/01/2020):
  $$adj\_close_{i, t} = adj\_close_{i, t-1} \times (1 + r_{i, t})$$
  trong đó $r_{i, t} = \frac{P_{i, t} - P^{\text{ref}}_{i, t}}{P^{\text{ref}}_{i, t}}$ với $P^{\text{ref}}_{i, t}$ là giá tham chiếu đã được Sở GDCK điều chỉnh cổ tức tiền mặt/cổ phiếu tại đúng ngày GDKHQ phiên $t$.

### 1.2. Lợi suất tương lai 5 phiên tới ($R_{i, 5d}$)
$$R_{i, 5d}(t) = \frac{adj\_close_{i, t+5} - adj\_close_{i, t}}{adj\_close_{i, t}} \times 100\%$$

### 1.3. Lợi suất thị trường chuẩn đối chuẩn ($R_{\text{mkt}, 5d}$)
Để đo lường năng lực lựa chọn cổ phiếu (Alpha) và loại bỏ biến động chung của thị trường (Beta):
- **Cách 1 (VN-Index):** $R_{\text{VNINDEX}, 5d}(t) = \frac{\text{VNINDEX}_{t+5} - \text{VNINDEX}_t}{\text{VNINDEX}_t} \times 100\%$
- **Cách 2 (Trung vị 48 mã - Khuyên dùng):** $R_{\text{median}, 5d}(t) = \text{Median}\Big( \{ R_{j, 5d}(t) \}_{j=1}^{48} \Big)$

### 1.4. Lợi suất vượt trội (Excess Return)
$$\text{Excess\_Return}_{5d}(i, t) = R_{i, 5d}(t) - R_{\text{mkt}, 5d}(t)$$

### 1.5. Lợi suất bất thường (Abnormal Return theo CAPM)
$$\text{Abnormal\_Return}_{5d}(i, t) = R_{i, 5d}(t) - \beta_{i, 60d}(t) \times R_{\text{mkt}, 5d}(t)$$
với $\beta_{i, 60d}(t) = \frac{\text{Cov}(r_i, r_{\text{mkt}})_{60d}}{\text{Var}(r_{\text{mkt}})_{60d}}$ tính trên cửa sổ trượt 60 phiên kết thúc tại $t$.

### 1.6. Quy tắc phân lớp nhãn xu hướng (`direction`)
Để triệt tiêu bẫy thanh khoản và vùng dao động ngẫu nhiên (Deadband $\pm 1.0\%$):
$$\text{direction}(i, t) = \begin{cases} 
\text{UP} \; (1) & \text{nếu } \text{Excess\_Return}_{5d}(i, t) \ge +1.0\% \\ 
\text{DOWN} \; (0) & \text{nếu } \text{Excess\_Return}_{5d}(i, t) \le -1.0\% \\ 
\text{FLAT} \; (-1) & \text{nếu } -1.0\% < \text{Excess\_Return}_{5d}(i, t) < +1.0\% 
\end{cases}$$

---

## 2. CÁC LƯU Ý KỸ THUẬT SỐNG CÒN

1. **Khóa nhân quả (Causal Timing):** Nhãn tương lai $R_{i, 5d}$ chỉ dùng để tính hàm loss tại giai đoạn training, tuyệt đối không được đưa vào bất kỳ nhánh trích xuất đặc trưng hay prompt đầu vào nào tại thời điểm $t$.
2. **Loại trừ mẫu không hợp lệ (D12 trong Phase OHLCV):**
   - Loại bỏ các quan sát nằm trong diện ngừng giao dịch dài hạn (`flag_no_trade`).
   - 5 phiên cuối cùng của tập dữ liệu lịch sử ($T_{\text{max}}-4 \dots T_{\text{max}}$) không có giá $t+5$ sẽ được gán nhãn NaN (dành cho chế độ inference thực tế, không dùng để train).
3. **Embargo Buffer (Đệm cách ly):** Khi chia tập Train/Val/Test, phải chèn một khoảng đệm 5 phiên ở biên phân chia để tránh rò rỉ nhãn $t+5$ từ tập trước sang tập sau.

---

## 3. TIÊU CHÍ NGHIỆM THU PHASE 1 (ACCEPTANCE CRITERIA)
- [ ] Số lượng quan sát đạt từ $75.000 - 76.000$ mẫu hợp lệ trên 48 mã.
- [ ] Tỷ lệ phân bổ nhãn: Nhãn `UP` và `DOWN` cân bằng quanh mức $45\% - 50\%$, nhãn `FLAT` chiếm từ $3\% - 8\%$.
- [ ] Tỷ lệ rò rỉ tương lai: $0\%$ (kiểm định cắt cụt).
- [ ] Xuất file: `BCTC_Done/finstar/01_labels_skeleton.parquet`.
