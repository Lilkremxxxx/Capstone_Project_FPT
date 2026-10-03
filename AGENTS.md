# Các lỗi semantic còn dễ gặp trong pipeline news

Sau khi audit nhiều ticker khác nhau, các lỗi còn lại không còn chủ yếu nằm ở crawl/cleaning hay filtering administrative/PR, mà tập trung vào **semantic extraction và mapping structured features**.

Không nên vá theo article ID. Cần sửa theo các failure mode tổng quát dưới đây.

## 1. Cross-entity leakage

### Mô tả

Bài có nhiều doanh nghiệp/thực thể, nhưng số liệu của entity A bị populate vào row của ticker B chỉ vì B xuất hiện trong bài.

Ví dụ đã gặp:

- KSF lãi gần 285 tỷ, tăng 796%.
- PDR chỉ xuất hiện vì KSF có khoản phải thu hơn 990 tỷ từ PDR.
- Nhưng row PDR lại nhận `net_profit_vnd = 285B`, `yoy_growth_pct = 796%` và catalyst `profit_growth`. 

### Nguyên nhân có thể

- LLM extract đúng số nhưng không bind `subject_entity`.
- Hoặc LLM bind đúng nhưng deterministic mapping copy mọi fact trong article vào ticker hiện tại.

### Rule bắt buộc

Mọi quantitative fact phải có:

```text
subject_entity
metric
value
unit
period/comparison
source_span
```

Chỉ populate company feature khi:

```text
subject_entity == target_ticker_entity
```

Nếu không cùng entity:

```text
không populate dense scalar
không tạo company-specific catalyst
```

---

## 2. Percentage semantic confusion

### Mô tả

Bất kỳ số `%` nào cũng có nguy cơ bị map nhầm sang ownership/growth/dividend vì parser không hiểu denominator hoặc noun phrase.

Ví dụ:

`35% đến dưới 50% tổng tài sản`

bị biến thành:

```text
ownership_pct_target = 35%
```

và thậm chí catalyst thành `ownership.insider_sell`, trong khi hoàn toàn không có thay đổi sở hữu hay insider transaction. 

### Rule bắt buộc

Không được map percentage chỉ dựa vào `%`.

Phải hiểu:

```text
value + denominator/noun + event
```

Ví dụ:

```text
35% tổng tài sản
→ investment_size_pct_of_assets

35% cổ phần công ty X
→ ownership_pct

9.9% tăng dư nợ
→ credit_growth_pct

20% tăng lợi nhuận
→ profit_growth_pct

10% cổ tức tiền mặt
→ cash_dividend_pct
```

Nếu không xác định chắc metric:

```text
để null tốt hơn gán sai
```

---

## 3. Generic growth leakage

### Mô tả

Các câu dạng “tăng X%” dễ bị đưa vào generic `yoy_growth_pct` hoặc catalyst `profit_growth`, dù metric thực sự là tín dụng, doanh thu, tài sản, nợ, sản lượng...

Case BID:

- dư nợ >1,953 triệu tỷ;
- tăng 9,9% so với đầu năm.

Nhưng pipeline tạo:

```text
yoy_growth_pct = 9.9
credit_growth_pct = null
primary = profit_growth
```

 

### Rule bắt buộc

Growth value phải inherit metric của noun mà nó bổ nghĩa.

```text
"dư nợ tăng 9.9%"
→ metric = loan_balance
→ credit_growth_pct = 9.9
→ comparison_basis = YTD
```

Không được:

```text
"tăng 9.9%"
→ generic growth
→ profit_growth
```

---

## 4. Macro/sector aggregate leak vào company feature

### Mô tả

Article được nhận đúng là `sector` hoặc `macro`, nhưng số liệu aggregate toàn thị trường vẫn bị populate vào dense feature của ticker.

Case BID:

`HOSE trung bình 496 triệu cp/phiên`

bị đưa vào:

```text
BID.shares_volume = 496M
```

dù đó là volume toàn HOSE. 

### Rule bắt buộc

Nếu:

```text
scope in {sector, macro}
```

thì chỉ populate company dense feature khi:

```text
fact.subject_entity == target_company
```

Các fact như:

```text
VN-Index
HOSE
ngành ngân hàng
27 ngân hàng
toàn thị trường
```

phải đi vào `market_context/sector_context`, không vào feature của ticker.

---

## 5. Event taxonomy confusion

### Mô tả

Pipeline có xu hướng map event dựa trên keyword đơn giản thay vì semantic của action.

Các lỗi đã gặp:

```text
cooperation agreement → M&A
bond redemption → debt issuance
bond repurchase → treasury buyback
sector turnover article → insider_sell
```

Case BIDV-BSC: chỉ là thỏa thuận hợp tác CD_Flex nhưng bị gán `m_and_a_restructuring`.

Case BID mua lại trái phiếu trước hạn lại bị gán `debt_issuance`/`treasury_buyback`.

### Rule bắt buộc

Phân loại theo event/action:

```text
cooperate / partnership
→ business_partnership / business_expansion

acquire / merge / transfer ownership
→ M&A

issue bond
→ debt_issuance

repay / redeem / repurchase bond
→ debt_redemption / bond_repurchase

repurchase own shares
→ treasury_buyback
```

Không dùng taxonomy chỉ vì cùng xuất hiện các từ “mua”, “phát hành”, “hợp tác”.

---

## 6. Company role confusion

### Mô tả

Ticker xuất hiện trong bài nhưng không phải event subject.

Các role thường dễ nhầm:

```text
subject
counterparty
intermediary
lender
custodian
customer
incidental mention
```

Ví dụ ngân hàng chỉ giữ tài khoản hoặc thực hiện phong tỏa cho khách hàng không đồng nghĩa ngân hàng là đối tượng bị xử phạt.

### Rule bắt buộc

Mọi event nên có:

```text
subject_entity
target_entity_role
counterparty_entity
```

Chỉ giữ company-specific catalyst khi:

```text
target_entity_role == subject
```

hoặc event thực sự material với target.

---

## 7. Scalar type confusion do keyword gần nghĩa

### Mô tả

Numeric extractor vẫn dễ map sai loại số khi context có từ ngữ gần nhau.

Các pattern đã thấy:

```text
service fee → deal_value
tax debt → deal_value
market turnover → deal_value
profit → deal_value
dividend payout → deal_value
40,000 products → shares_volume
```

Ví dụ bài Vinamilk đã bị reject nhưng `40.000 sản phẩm` vẫn bị parse thành `shares_volume=40,000`. 

### Rule bắt buộc

Scalar extraction phải kiểm tra compatibility giữa:

```text
metric ↔ noun phrase ↔ unit ↔ subject
```

Ví dụ:

```text
shares_volume
chỉ hợp lệ khi noun thuộc:
shares / cổ phiếu / cp / khối lượng giao dịch / khớp lệnh
```

Không chỉ dựa vào việc thấy một con số.

---

## 8. Cross-field inconsistency

### Mô tả

Một correction có thể sửa provenance nhưng không sửa dense feature, hoặc sửa summary nhưng catalyst cũ vẫn còn.

Các biểu hiện trước đây:

```text
provenance nói pre_tax_profit
nhưng dense vẫn net_profit

summary nói không đủ evidence
nhưng financial_mechanism vẫn khẳng định liquidity mạnh

scope đã sector
nhưng company scalar vẫn populated
```

### Rule bắt buộc

Mọi semantic correction phải atomic và propagate tới:

```text
dense feature
mask
provenance
typed fact
scope
catalyst
summary/mechanism nếu cần
training export
```

Không được để các representation mâu thuẫn nhau.

---

## 9. Over-inference từ source nghèo nội dung

### Mô tả

Một số disclosure chỉ có title hoặc một câu nhưng enrichment tự suy ra:

```text
tối ưu chi phí vốn
củng cố thanh khoản
mở rộng nguồn thu
đảm bảo CAR
giao dịch quy mô lớn
```

mà source không trực tiếp nói.

### Rule bắt buộc

Phân biệt:

```text
grounded_fact
inferred_mechanism
```

Nếu source quá ngắn:

```text
mechanism = null
```

hoặc đánh dấu rõ `hypothesis/inference`.

Không để inference được biểu diễn như factual evidence.

---

# Thứ tự ưu tiên sửa

## P0 — train-critical

```text
1. cross_entity_fact_guard
2. percentage_semantic_binding
3. metric_growth_binding
4. scope_aware_feature_guard
```

Đây là các lỗi có thể trực tiếp làm model học sai doanh nghiệp hoặc sai metric.

## P1 — rất nên sửa

```text
5. event_to_catalyst_mapping
6. entity_role_binding
7. cross-field propagation
```

## P2 — có thể chấp nhận nếu thời gian ít

```text
8. semantic noise trong rejected records
9. over-inference nhẹ ở title-only disclosure
```

---

# Cách debug

Không nên tiếp tục nhìn chỉ final row.

Với mỗi regression case cần log:

```text
SOURCE SENTENCE
↓
RAW LLM OUTPUT
↓
NORMALIZED FACT
↓
VALIDATOR OUTPUT
↓
FINAL FEATURE / CATALYST
```

Như vậy mới xác định được lỗi nằm ở:

```text
LLM extraction
hay
deterministic normalization/mapping
```

Không nên mặc định tất cả đều là lỗi LLM hoặc tất cả đều là lỗi validator.

---

# Freeze gate

Sau khi sửa P0/P1, lấy holdout mới chỉ gồm các record:

```text
is_useful = true
```

và audit tối thiểu:

```text
entity binding
metric correctness
scope correctness
catalyst correctness
cross-entity leakage
```

Nếu các lỗi nghiêm trọng kiểu:

```text
KSF earnings → PDR
sector volume → BID
35% assets → ownership
credit growth → profit growth
```

gần như biến mất, có thể freeze pipeline và train model.

Không cần tiếp tục tối ưu các lỗi cosmetic để đạt 100%.