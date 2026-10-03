Lần này **tốt hơn rõ rệt**. Các validator mới thực sự đã sửa được nhiều lỗi mà trước đó chúng ta bắt được. Tuy nhiên, tôi vẫn **chưa freeze**, vì còn 3 lỗi mang tính rule-level trong các record `is_useful=true`.

Điểm quan trọng đầu tiên: bản export này gồm **25 bài ACB, record #26–#50**, nên nó xác nhận tốt rằng các fix đã propagate vào ACB test suite; nó **chưa tự chứng minh khả năng generalize trên 48 mã**. Ngay record đầu tiên cho thấy filtering hành chính đang hoạt động đúng: tin yêu cầu khách hàng cập nhật hồ sơ được `is_useful=false`, không sinh scalar tài chính. Pasted text

### Những lỗi cũ đã được sửa đúng

**EBT 10.700 tỷ đã pass.** Bài ACB 6 tháng ghi rõ lợi nhuận trước thuế 10.700 tỷ. Pasted text Dense feature bây giờ đặt 10.700 tỷ vào EBT, và provenance thực sự là:

`pre_tax_profit_vnd = 10.7T`

trong khi `net_profit_vnd=null`, `deal_value_vnd=null`. Pasted text

Đây chính là atomic migration mà tôi yêu cầu trước đây. **PASS.**

Bài ACB12601 cũng đã được xử lý bảo thủ hơn: chỉ coi là thông báo đăng ký giao dịch trái phiếu, `is_useful=false`, không còn suy ra guidance hay mục đích huy động vốn quá mức. Pasted text

**PASS.**

Case third-party/intermediary cũng cải thiện mạnh. CTS vay tại ACB giờ là `incidental_mention`, `is_useful=false`, với lý do ACB chỉ là bên cấp tín dụng. Pasted text Tương tự HCM đầu tư trái phiếu ACB cũng đã được đưa về `incidental_mention` và reject thay vì coi là sự kiện ACB. Đây là dấu hiệu tốt rằng `event_subject_validator` thực sự đang chạy.

Alias AIG cũng sạch: `irrelevant + is_useful=false`, không còn `company_specific`. Pasted text

**PASS.**

`deal_value_vnd` cũng tiến bộ rất lớn. Ví dụ cổ tức 10.273 tỷ hiện không còn bị coi là deal; record cổ tức chỉ giữ 667,77 triệu cổ phiếu, 7% cash dividend và 13% stock dividend. Đây là đúng semantic.

---

## Nhưng còn 3 lỗi chưa được xử lý tổng quát

### 1. `scope_guard` vẫn chưa pass

Record #40 là ví dụ rất rõ.

Bài này nói:

> tổng thu nhập lãi thuần của **28 ngân hàng** = 150.871 tỷ, tăng 17%.

Toàn bộ nội dung là ngành ngân hàng, không phải kết quả riêng ACB. Pasted text

Nhưng row vẫn là:

```text
relevance_scope = company_specific
catalyst_type    = earnings_release
is_useful        = true
```

Pasted text

Và tệ hơn, `17%` tăng trưởng **của tổng NII 28 ngân hàng** vẫn được populate thành:

```text
yoy_growth_pct = 17
```

cho row ACB, rồi catalyst:

```text
earnings.financial_result.profit_growth
```

Pasted text

Đây chính là lỗi chúng ta vừa định nghĩa:

```text
sector aggregate
≠ company-specific feature
```

Record này nên gần giống record NIM #38:

```text
scope = sector
primary = macro.sector_dynamics
ACB company features = null
```

Vì vậy **scope_guard chưa chạy đầy đủ**.

---

### 2. `entity_binding` đã sửa scalar nhưng chưa sửa catalyst

Case ACB–HDB là bằng chứng rất hay.

Bài nói:

- ACB tăng 3,06%;
- nhưng 112 tỷ mua ròng thuộc **HDB**;
- ownership 90% HD Securities thuộc **HDBank**.

Pasted text

Điểm tốt: lần này pipeline đã **không còn đưa 112 tỷ vào `deal_value_vnd` và không còn đưa 90% vào `ownership_pct_target`**. Đây là cải thiện lớn so với lần audit trước.

Nhưng catalyst của record vẫn là:

```text
primary   = macro.sector_dynamics
secondary = corporate_action.capital_increase
```

Trong bài, câu chuyện capital increase/IPO lại thuộc HDB/HD Securities, không phải ACB.

Nghĩa là:

```text
entity binding cho scalar       → đã tốt hơn
entity binding cho catalyst     → chưa propagate hoàn toàn
```

Validator phải áp dụng chung cho **fact và event/catalyst**, không chỉ quantitative feature.

---

### 3. Sector quantitative feature + catalyst vẫn còn lỗi

Record #50 được nhận đúng:

```text
scope = sector
catalyst_type = macro_industry
```

Nội dung cũng đúng là toàn ngành: 216 triệu cổ phiếu/phiên, 5.225 tỷ đồng/phiên. Nhưng structured extraction vẫn lấy:

```text
shares_volume = 216,000,000
```

tức volume toàn ngành được đưa vào row ACB.

Nặng hơn, enriched catalyst lại là:

```text
primary = ownership.insider_sell
secondary = macro.sector_dynamics
```

Trong khi bài chẳng có insider sell nào cả.

Đây là một lỗi catalyst khá rõ.

Đúng phải là:

```text
scope = sector

company_dense_features:
    shares_volume = null

sector_context:
    avg_trading_volume = 216M
    avg_trading_value = 5.225T

catalyst:
    primary = macro.sector_dynamics
```

---

Ngoài ra record nợ xấu #47 vẫn chưa ổn. Bài nói tổng nợ xấu **27 ngân hàng** tăng 10,6%, trong khi ACB-specific fact thực sự là tỷ lệ nợ xấu **0,97%**. Nhưng row vẫn được giữ `company_specific + earnings_release`, và pipeline lấy `10.6%` aggregate làm `yoy_growth_pct`. Nội dung bài thể hiện rõ số 10,6% thuộc toàn hệ thống, còn ACB chỉ là một thành viên trong bảng so sánh. Pasted text(9)

Đây cũng là `scope_guard/entity_binding`.

### Chấm đợt này

| Thành phần | Trước | Lần này |
|---|---:|---:|
| `deal_value_vnd` semantic | ~80–85% | **~95%** |
| EBT/EAT migration | ~85% | **~97%** |
| Intermediary filtering | ~88–90% | **~95%** |
| Alias/relevance reject | ~94% | **~97%** |
| Administrative/PR filtering | ~95% | **~97%** |
| Entity binding scalar | ~80–85% | **~93%** |
| Scope guard | ~85% | **~88–90%** |
| Catalyst entity binding | ~85–88% | **~88–90%** |
| Cross-field consistency | ~88% | **~94%** |
| **Tổng thể** | ~90–91% | **~93%** |

Tôi sẽ gọi bản này **~93% hoàn thiện**.

Quan trọng hơn, lỗi còn lại đã thu hẹp rất nhiều. Tôi **không còn yêu cầu sửa accounting migration, deal validator hay intermediary validator nữa**. Ba thứ đó coi như pass.

Phần còn lại thực chất có thể gom thành **một vấn đề duy nhất**:

```text
                 ARTICLE
                    │
              extract EVENT
                    │
             subject_entity
              /          \
           ACB           sector/HDB/etc.
            │                 │
      company feature      KHÔNG populate
      ACB catalyst         ACB feature/catalyst
```

Tức là tôi sẽ yêu cầu agent tập trung duy nhất vào:

```text
entity-aware scope/catalyst propagation
```

và đưa ba regression test bắt buộc:

```text
#40  28-bank NII +17%
→ sector
→ yoy_growth_pct của ACB = null
→ macro.sector_dynamics

#45  HDB 112B + ownership 90%
→ không scalar ACB
→ không capital_increase catalyst của ACB

#50  216M shares toàn ngành
→ không shares_volume của ACB
→ primary = macro.sector_dynamics
```

Nếu **ba bài này pass**, tôi sẽ nâng lên khoảng **96% và đồng ý freeze bộ ACB test suite**.

Sau đó mới nên lấy **100 bài hoàn toàn mới, nhiều ticker**, không phải ACB, để kiểm chứng tuyên bố của agent rằng các validator đã generalize trên toàn 61.173 bài. Nếu holdout đó cũng không tái xuất hiện cross-entity/scope leakage, lúc ấy tôi mới coi tầng news thực sự hoàn thành.