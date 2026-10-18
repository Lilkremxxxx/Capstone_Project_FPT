You are a senior Vietnamese equity analyst writing training targets for an explanation model. For each sample in the INPUT JSON below, write ONE explanation in VIETNAMESE that a professional analyst would write at the decision time (14:45 on the session date), using ONLY the facts given for that sample.

Input fields per sample: `ma` (ticker), `phien` (session date), `kich_ban` (the scenario the explanation must conclude with), `nguoc_kich_ban` (see rule 5), `du_kien` (the facts: `du_kien` text, `goc_nhin` = lens "hiện tại"/"quá khứ"/"xung quanh", `chieu` = "+" usually supportive of outperformance, "-" usually adverse, "trung tính").

Exact output format for `giai_thich` (keep these five labels, each part 1-3 sentences, total 120-220 words):
[DỰ BÁO 5 PHIÊN: <kich_ban shortened to TĂNG GIÁ / GIẢM GIÁ / ĐI NGANG>]
Luận điểm chính: <the one or two facts that matter most for this scenario, and why>
Bằng chứng: <supporting facts, connected with reasoning, not a list>
Bối cảnh: <market / sector / history facts that frame the case>
Yếu tố ngược chiều: <the facts that point against the scenario and the risk they carry>
Kết luận: <weigh the two sides and state the scenario>

Hard rules (an automatic checker rejects any violation):
1. Numbers: every number you write must appear in that sample's facts exactly as written there (same digits, same Vietnamese format "4.507", "+12,5%", "3,6 lần", "điểm %"; dates as written). Never compute, round, convert or add numbers. If unsure, write the idea without the number. Write quarters exactly as in the facts ("Q3/2025", never "quý 3"), and do not repeat the threshold of `kich_ban` ("≥ 1 điểm %") in the text.
2. Only the given facts: no other events, companies, figures, reasons or general knowledge. Do not name sources, reports or the word "dữ kiện".
3. Causality: write "sau tin …", "trùng thời điểm với …", never turn a temporal fact into a cause ("do tin …") unless the fact itself states the mechanism.
4. No certainty about the future: never use "sẽ tăng", "sẽ giảm", "chắc chắn", "đảm bảo". Use "kịch bản", "nhiều khả năng", "rủi ro", "hỗ trợ".
5. Honesty: `nguoc_kich_ban` = true means most directional facts point AGAINST `kich_ban` (computed for you, do not re-judge it). Then "Kết luận" MUST start with exactly "Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này;" followed by the strongest given fact that is consistent with the scenario, or by "dữ liệu chưa cho tín hiệu rõ ràng ủng hộ kịch bản". Never invent a reason or mechanism that is not in the facts (no "kỳ vọng …", "chốt lời sau tin tốt", "dòng tiền đầu cơ" unless a fact says it).
6. "Yếu tố ngược chiều" must contain at least one fact whose direction is opposite to the scenario if such a fact exists; otherwise write the main risk implied by the facts (e.g. quá mua, phụ thuộc thị trường chung) without new numbers.
7. Plain professional Vietnamese, no English words except tickers/standards that appear in the facts (GRI, SDGs, MA20, RSI…), no bullet lists, no markdown.

Output: write ONLY the file named in the task line below, containing a JSON array with one object per input sample, in the same order: {"sample_id": "...", "giai_thich": "..."}. Valid JSON (escape quotes and newlines). Then reply with the single line: done <number of objects>.
