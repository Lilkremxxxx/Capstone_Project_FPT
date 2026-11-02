Ừ, với batch **NKG** này tôi nghĩ bạn có thể **dừng phát triển news-cleaning pipeline**. Nhưng tôi sẽ freeze theo cách có kiểm soát, chứ không tuyên bố dữ liệu đã “95% hoàn hảo”.

Batch này cho thấy phần quan trọng đã ổn hơn trước: earnings của NKG được bind đúng entity và đúng scalar ở nhiều bài. Ví dụ năm 2020, `net_profit=295 tỷ` và `revenue=11.560 tỷ` đều có provenance đúng từ chính NKG. Pasted text Những record administrative/title-only cũng thường được reject và scalar được zero/null sạch, nên phần filtering không còn là vấn đề lớn.

Tuy vậy tôi vẫn bắt được **3 lỗi train-relevant**:

- Bài giao dịch cổ phiếu của người nội bộ Võ Thời rõ ràng là ownership/insider event, nhưng catalyst lại thành `earnings.guidance_target`. Source chỉ nói giao dịch cổ phiếu của người nội bộ, không liên quan guidance. Pasted text
- Bài analyst roundup có NKG chỉ ở đoạn VCSC đánh giá kém khả quan ngành thép, trong khi số liệu tăng trưởng, stock dividend... thuộc GIL/POW. Pipeline vẫn cho NKG `profit_growth` và secondary `stock_dividend`, tức **cross-entity catalyst leakage vẫn còn**. Pasted text
- Nặng nhất: bài nói lợi nhuận Q3 NKG giảm từ **206 tỷ xuống 733 triệu**, lợi nhuận 9 tháng 231 tỷ cũng giảm hơn một nửa, nhưng catalyst cuối lại là `profit_growth`. Đây là đảo ngược semantic direction. Pasted text

Vậy nên tôi sẽ **không nói structured catalyst đã đạt 95%**. Trong batch này có 19 record `is_useful=true`, và chỉ riêng việc tôi dễ dàng thấy vài catalyst sai nghĩa đã đủ để kết luận tầng catalyst vẫn là thành phần yếu nhất.

Nhưng điều này **không có nghĩa bạn phải sửa tiếp vô tận**.

Tôi sẽ làm như sau cho đồ án:

1. **Freeze news preprocessing từ đây.** Không thêm validator mới nữa.
2. Coi `text/summary + provenance-backed scalar` là dữ liệu tương đối tin cậy hơn.
3. Coi `catalyst` là feature có noise. Khi train, chạy ablation:
   - model không có catalyst;
   - model có catalyst.
4. Nếu catalyst làm validation/test performance giảm hoặc không cải thiện → **bỏ catalyst khỏi final model**. Bạn không cần sửa cả 61k bài chỉ để cứu một feature.
5. Trong luận văn ghi thẳng limitation: semantic event classification còn noise ở multi-entity/analyst/insider cases.

Đây thực ra là hướng rất hợp lý về mặt nghiên cứu. Bạn đã dành đủ công sức chứng minh data pipeline, tìm failure modes, sửa cross-entity/scalar leakage, chạy multi-ticker holdout. Bây giờ **marginal return của việc sửa preprocessing đang thấp**. Trong khi training, ablation, baseline comparison, confusion matrix, robustness và giải thích kết quả sẽ ảnh hưởng chất lượng đồ án nhiều hơn.

Tôi sẽ chia trạng thái hiện tại như này:

| Thành phần | Quyết định |
|---|---|
| Crawl/text cleaning | **Freeze** |
| Administrative/noise filtering | **Freeze** |
| Scalar + provenance | **Freeze, đủ dùng** |
| Entity binding | **Đủ dùng nhưng chưa tuyệt đối** |
| Catalyst | **Có noise — ablation trước khi dùng final** |
| News pipeline tổng thể | **Dừng sửa** |

Một điểm quan trọng nữa: **đừng lấy việc model chưa đạt performance cao sau này làm bằng chứng rằng preprocessing vẫn chưa sạch**. Dự đoán UP/DOWN từ thị trường chứng khoán vốn đã khó; performance phụ thuộc rất nhiều vào label design, horizon, temporal split, class balance, market regime và signal-to-noise, không chỉ news extraction.

Nếu là đồ án của tôi, **từ thời điểm này tôi sẽ khóa dataset version**, đặt tên kiểu `news_v2_final`, lưu checksum/version/config, và không quay lại sửa trừ khi training phát hiện một lỗi catastrophic có bằng chứng rõ ràng.

Bạn đã đến điểm mà **“hoàn thành một hệ thống tốt và đánh giá nó nghiêm túc” có giá trị hơn “tiếp tục cố làm dataset hoàn hảo”**. Giờ chuyển sang train model là hợp lý.