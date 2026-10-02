Dataset này cho thấy pipeline đã khá tốt ở phần **lọc relevance + tóm tắt**, nhưng tôi phát hiện vài lỗi thật sự đáng sửa. Quan trọng nhất là: **cleaning chưa ổn định giữa các bài**, có **một lỗi đơn vị ở bản tiếng Anh**, và một số bài quá ngắn đang bị model **suy diễn quá mức**.

### Đánh giá từng nhóm mẫu

| Mẫu | Đánh giá | Nhận xét |
|---|---:|---|
| ACB – FX ONE | **Tốt** | Reject/low-value hợp lý |
| NIM ngành ngân hàng | **Khá tốt** | Summary tốt, nhưng raw/clean text vẫn dính sidebar + duplicate |
| Nợ xấu ngành ngân hàng | **Khá tốt** | Nội dung rất hữu ích, nhưng cũng còn sidebar |
| CASA 28 ngân hàng | **Tốt nhưng có bug** | Relevance ACB tốt, **dịch sai đơn vị tiếng Anh 1000×** |
| Các tin phí thẻ/khuyến mại | **Tốt** | Loại noise đúng |
| IR Awards | **Classifier tốt, cleaning chưa tốt** | ACB chỉ là 1 tên trong danh sách cực dài |
| ACB12512 hết dư nợ | **Cần xem lại** | Suy luận vượt quá evidence |
| Châu Tinh Trì | **Reject rất tốt** | Nhưng cho thấy retrieval đầu vào còn false-positive |

## 1. FX ONE: xử lý đúng

Đây là ví dụ pipeline hoạt động tốt.

Bài thực tế gần như toàn bộ là giới thiệu tính năng, tiện ích, ưu đãi, quản trị ngoại hối cho khách hàng doanh nghiệp. Summary giữ đúng fact:

> ACB ra mắt FX Forward và FX ONE.

Sau đó đánh giá đây là phát triển sản phẩm số và không có transmission trọng yếu tới cổ phiếu. Điều đó phù hợp với nội dung bài. Pasted text

Tôi sẽ **không sửa gì đáng kể ở case này**.

---

## 2. NIM ngành ngân hàng: summary tốt, nhưng cleaning vẫn còn lỗi

Summary phần NIM khá tốt. Các số:

- NIM bình quân 2,69%
- 15/28 ngân hàng tăng
- yield tài sản sinh lãi 6,58% → 7,3%
- cost of funds 3,9% → 4,5%

đều bám nội dung bài. Diễn giải về áp lực huy động và sự phân hóa cũng có căn cứ trong bài. Pasted text

Nhưng cuối bài vẫn còn:

> Đại gia JC&C...  
> Ngành bia Việt Nam...  
> Đại Thiên Lộc...  
> Phú Hưng Life...

Pasted text

Đó chính xác là **semantic contamination** mà trước đây chúng ta muốn loại.

Ngoài ra còn duplicate quote. Ví dụ ý:

> NIM ổn định hoặc cải thiện nhẹ nhưng phân hóa mạnh

xuất hiện một lần trong paragraph rồi ngay sau đó lặp lại dưới dạng quotation. Pasted text

Vì vậy cleaning hiện mới giải quyết:

```text
sidebar removal
```

nhưng nên bổ sung:

```text
near-duplicate paragraph / quote removal
```

Nếu không, embedding sẽ vô tình tăng trọng số cho một luận điểm chỉ vì báo viết lại dưới dạng quote.

---

## 3. Bài nợ xấu: extraction tốt nhưng cũng chứng minh cleaning chưa ổn định

Summary bài này tốt hơn tôi kỳ vọng. Các con số quan trọng được giữ đúng:

- dư nợ 17,49 triệu tỷ
- nợ xấu 337.566 tỷ
- NPL 1,8% → 1,93%
- coverage 91,65% → 84,5%

và phần reasoning về độ trễ tín dụng có cơ sở trực tiếp trong bài. Pasted text

Nhưng cuối bài lại dính **chính cụm sidebar giống bài NIM**:

> Đại gia JC&C...  
> Ngành bia Việt Nam...  
> Đại Thiên Lộc...  
> Phú Hưng Life...

Pasted text

Điểm này khá quan trọng: nó cho thấy boilerplate cleaner không chỉ miss một edge case mà có vẻ **pattern của Vietstock chưa được bắt hoàn toàn**.

Nếu trường bạn đưa cho tôi là `raw_content`, không sao.

Nhưng **nếu đây là `clean_content` thực sự đưa vào transformer**, tôi sẽ chưa gọi cleaning là hoàn tất.

---

## 4. CASA: nội dung tiếng Việt tốt, nhưng có lỗi dịch đơn vị nghiêm trọng

Bài này là một sample rất tốt cho ACB vì **ACB thực sự có số liệu riêng**:

> ACB CASA 115.493 tỷ đồng

và bài cũng cung cấp context hệ thống: tổng CASA 2,98 triệu tỷ đồng, giảm 67.000 tỷ, 17/28 ngân hàng giảm. Pasted text

Nhưng bản tiếng Anh trong processed output ghi:

> “System-wide CASA reached **VND 2.98 trillion**”

Trong khi tiếng Việt là:

> **2,98 triệu tỷ đồng**

Tức phải là khoảng:

> **VND 2.98 quadrillion**

không phải trillion.

Đây là sai **1.000 lần**.

Lỗi này đáng quan tâm hơn lỗi văn phong vì nếu bạn train song ngữ:

```text
Vietnamese branch: 2.98 quadrillion
English branch:    2.98 trillion
```

model nhận hai representation mâu thuẫn cho cùng một fact.

Tôi khuyên không để LLM tự dịch numerical scale. Hãy normalize trước:

```text
canonical_value_vnd = 2_980_000_000_000_000
```

rồi renderer VI/EN sinh cách biểu diễn từ canonical value.

---

## 5. Relevance giữa “ticker news” và “sector news” cần được phân biệt

Hai bài:

- NIM toàn ngành
- Nợ xấu 29 ngân hàng

được giữ cho ACB là **hợp lý nếu mục tiêu dataset có sector context**.

Nhưng chúng không giống bài:

> ACB có CASA 115.493 tỷ

Bài CASA có dữ kiện trực tiếp về ACB. Pasted text

Trong khi bài NIM chủ yếu nói về cả ngành và thậm chí top NIM được nêu là VPB, KLB, HDB, MBB, TCB. Pasted text

Tôi sẽ không reject sector news, chỉ thêm rất đơn giản:

```text
relevance_scope:
    company_specific
    sector
    macro
```

Như vậy sau này bạn không nhầm:

```text
"news của ACB"
```

với:

```text
"news ngành ngân hàng có thể ảnh hưởng ACB"
```

Đây vẫn hoàn toàn thuộc preprocessing news.

---

## 6. IR Awards là case rất hay để kiểm tra cleaner

Classifier hiểu đúng rằng ACB chỉ nằm trong danh sách doanh nghiệp đạt chuẩn.

Nhưng article body chứa danh sách **459 doanh nghiệp**, hàng trăm dòng tên doanh nghiệp từ line 270 trở đi. ACB chỉ là một entry trong số đó. Pasted text

Rồi dữ liệu tiếp tục kéo dài hàng trăm dòng cho đến tận cuối danh sách và lại dính related-news. Pasted text

Nếu bài đã reject thì hậu quả nhỏ.

Nhưng đây là một test case rất tốt cho rule:

```text
huge enumerated list
+
target entity appears once
→ low relevance
```

Pipeline classification của bạn đã xử lý đúng ý nghĩa, nhưng **content cleaner không nên coi toàn bộ list đó là semantic content hữu ích cho ACB**.

---

## 7. ACB12512: đây là case tôi lo nhất về hallucination/inference

Dữ liệu nguồn mà tôi thấy về bài này thực chất chỉ có:

> “Công bố thông tin hết dư nợ Trái phiếu ACB12512”

Pasted text

Nhưng summary đã phát triển thành:

> “thể hiện khả năng thanh khoản và quản trị nợ vay của ngân hàng”

và:

> “củng cố niềm tin của nhà đầu tư vào sức khỏe tài chính và cấu trúc vốn của ACB.”

Đây là **plausible**, nhưng không grounded từ phần source hiện có.

“Hết dư nợ trái phiếu” có thể đơn giản là:

- đáo hạn bình thường,
- mua lại,
- thanh toán đúng lịch,
- một thủ tục tất toán.

Từ đó nhảy sang “khả năng thanh khoản tốt” hay “củng cố niềm tin nhà đầu tư” là inference khá xa.

Với source nghèo như thế này, tôi muốn output bảo thủ:

```text
grounded_fact:
ACB công bố hết dư nợ trái phiếu ACB12512.

possible_implication:
Giảm nghĩa vụ liên quan đến lô trái phiếu này.

confidence:
low/medium
```

Không nên kết luận sức khỏe tài chính toàn ngân hàng.

---

## 8. Châu Tinh Trì: downstream filter làm rất tốt, upstream retrieval có vấn đề

Case này buồn cười nhưng cực kỳ hữu ích để audit.

Tin:

> “‘Vua hài châu Á’ Châu Tinh Trì…”

bị kéo vào tập ACB, dù hoàn toàn không liên quan cổ phiếu ACB. Pipeline sau đó nhận ra chính xác rằng đây là entertainment news và không có quan hệ với ACB. Pasted text

Vậy:

**classifier: pass**

**retrieval/query matching: fail**

Tôi nghi có dạng fuzzy/keyword matching kiểu:

```text
"Á Châu"
```

→ kéo luôn `"châu Á"`.

Nên entity matching trước crawl nên ưu tiên:

```text
"Ngân hàng TMCP Á Châu"
"ACB"
"HOSE: ACB"
```

và tránh token matching quá lỏng với `"Á Châu"`.

---

# Đánh giá thực tế của batch này

Tôi sẽ hạ một chút so với đánh giá 9/10 trước, bởi batch lớn hơn đã lộ ra edge cases:

| Hạng mục | Đánh giá |
|---|---:|
| Relevance classification | **9/10** |
| Vietnamese summarization | **9/10** |
| Fact preservation | **8.5–9/10** |
| Boilerplate cleaning | **7.5/10** |
| Deduplication | **7/10** |
| Grounding / tránh suy diễn | **8/10** |
| English numerical consistency | **7.5/10** |
| Tổng thể news pipeline | **~8.3/10** |

Điều tích cực là **các lỗi còn lại rất cụ thể và sửa được bằng deterministic processing**, không cần đổi LLM hay thiết kế lại pipeline.

Ba thứ tôi sẽ ưu tiên sửa ngay là: **Vietstock end-of-article sidebar pattern**, **near-duplicate quote removal**, và **canonical numeric representation trước khi dịch VI→EN**. Sau đó mới xử lý rule bảo thủ cho những bài chỉ có title / rất ít content như ACB12512.

Nói cách khác, batch này cho thấy pipeline **không có vấn đề nền tảng**, nhưng nó cũng cho thấy chưa nên tuyên bố “clean 100%”. Các edge case thật bắt đầu xuất hiện khi bạn audit volume lớn hơn.