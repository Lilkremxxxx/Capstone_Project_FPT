Có cải thiện rõ rệt. Sau khi rà cả batch 22 bài, tôi đánh giá tầng news hiện khoảng **89–92% hoàn thiện**. Những lỗi lớn lần trước đã được sửa, nhưng tôi vẫn thấy **2 lỗi đáng sửa trước khi freeze**, cộng vài lỗi vệ sinh nhỏ.

Điểm tốt nhất là cleaning Vietstock đã tiến bộ thật. Hai bài NIM và nợ xấu giờ kết thúc ở nội dung bài chính, không còn cụm headline JC&C / ngành bia / Đại Thiên Lộc / Phú Hưng Life như lần trước. Bài NIM cũng không còn đoạn quote lặp mà tôi từng bắt. Pasted text Bài nợ xấu tương tự, nội dung giữ được phần phân tích ngành mà không còn related-news ở đuôi. Pasted text

Lỗi scale VI–EN cũng đã sửa đúng. `2,98 triệu tỷ đồng` hiện được dịch thành **VND 2.98 quadrillion**, không còn `2.98 trillion`. Pasted text Đây là một fix quan trọng.

ACB12512 cũng đã được sửa khá đúng: summary mới không còn khẳng định quá mức rằng việc tất toán chứng minh sức khỏe tài chính toàn ngân hàng, mà nói rõ dữ liệu không đủ để đánh giá cấu trúc vốn/sức khỏe tài chính tổng thể. Pasted text

Tuy nhiên, ở chính record này vẫn còn **stale field cũ**:

> “thể hiện khả năng thanh khoản và quản trị nợ vay… củng cố niềm tin của nhà đầu tư…”

nằm trong `financial_mechanism`, dù summary đã được sửa. Ngoài ra title trong `content` vẫn bị lặp hai lần. Pasted text

Đây là lỗi dễ xử lý: khi backfill summary bảo thủ, phải **đồng bộ/overwrite luôn `financial_mechanism`**, không chỉ `sum_context`/`sum_transmission`.

Lỗi quan trọng nhất tôi mới phát hiện nằm ở **scalar/provenance extraction**. Bài thay đổi phí ACB có con số `5.500 đồng` — đó là **phí giao dịch**, nhưng pipeline lại tạo:

```text
deal_value_vnd = 5,500
```

với confidence 0.95. Pasted text

Tôi quét cả 22 mẫu và thấy cùng pattern còn xảy ra với:

- `15.914.730 đồng` tiền **nợ thuế của hộ kinh doanh** → `deal_value_vnd`;
- `8.800 tỷ` **tài sản Châu Tinh Trì** → `deal_value_vnd`;
- `9.781.783 đồng` **nợ thuế của khách hàng doanh nghiệp** → `deal_value_vnd`.

Điều này cho thấy rule hiện tại gần giống:

```text
thấy money amount
→ nếu không biết loại gì
→ deal_value_vnd
```

Đây không nên xảy ra.

Đặc biệt, ba case đầu ít nguy hiểm nếu `is_useful=false` được loại trước train. Nhưng case nợ thuế `9.781.783 đồng` đáng chú ý hơn: bài đó lại được giữ là **`is_useful=true` + `legal_penalty`**, trong khi nội dung nói cơ quan thuế cưỡng chế **khách hàng**, ACB chỉ là ngân hàng thực hiện phong tỏa/trích tiền. Tức ACB không phải đối tượng bị phạt. Đây là một false positive relevance/catalyst rõ ràng.

Trong 22 bài này có **6 bài được giữ `is_useful=true`**; tôi thấy 1 bài trong số đó chắc chắn nên reject. Vì sample nhỏ nên không nên suy rộng thành tỷ lệ toàn dataset, nhưng nó cho thấy gate relevance vẫn thiếu một rule kiểu:

```text
event subject != target company
AND target company only acts as
bank / custodian / payment intermediary
→ third_party_incidental
→ is_useful = false
```

Một điểm nhỏ nữa: bài Châu Tinh Trì hiện đã được nhận diện đúng là false-positive retrieval và bị reject, rất tốt. Nhưng `relevance_scope` vẫn là `company_specific`, trong khi rejection reason nói rõ “không thuộc doanh nghiệp mục tiêu”. Hai field này đang tự mâu thuẫn. Nên khi reject vì entity mismatch thì set:

```text
relevance_scope = irrelevant
```

hoặc `incidental_mention`.

Bài IR Awards vẫn giữ nguyên danh sách 459 doanh nghiệp trong `content` dù đã `is_useful=false`. Pasted text Đây không phải vấn đề nếu bạn **hard-filter `is_useful=false` trước khi text encoder nhìn thấy content**. Nếu các rejected article không bao giờ vào train thì tôi thậm chí không khuyên tốn công clean sâu chúng.

Vì vậy tôi sẽ chốt tình trạng như sau:

| Phần | Hiện tại |
|---|---:|
| Boilerplate/sidebar cleaning | **~95%** |
| Dedup article body | **~90%** |
| VI–EN number normalization | **~95%** |
| Summary grounding | **~92%** |
| Relevance filtering | **~90%** |
| Scalar semantic extraction | **~80–85%** |
| Tổng thể news processing | **~90%** |

Và điều quan trọng: **vẫn không cần rerun toàn bộ LLM**. Tôi chỉ sửa deterministic thêm ba rule:

1. `deal_value_vnd` chỉ được phép xuất hiện khi sentence có semantic trigger kiểu **giá trị giao dịch / thương vụ / mua bán / chuyển nhượng / phát hành / huy động**, không phải cứ có `đồng` là nhận.
2. Kiểm tra **entity-role ownership** của scalar: số tiền thuộc ACB, khách hàng ACB, hay một người hoàn toàn khác.
3. Khi backfill summary/reasoning, overwrite đồng bộ mọi field cũ để không còn `financial_mechanism` stale.

Sau ba fix đó, tôi sẽ coi tầng news **khoảng 94–95% và đủ để freeze**. Phần còn lại chủ yếu là audit ngẫu nhiên trên sample lớn hơn, chứ không còn vấn đề thiết kế pipeline nữa.