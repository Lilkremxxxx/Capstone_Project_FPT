"""Rule-based interpretation clauses for explanation facts (layer 1, no LLM).

Each fact metric (and its direction '+', '-', None) maps to short Vietnamese clauses that say what the fact
means for the stock. Rules: no numbers (every number stays in the fact phrase, so grounding checks still hold),
no claims about the future ("sẽ"), no reference to the label. Frequent metrics have two variants; the variant
is picked deterministically from (sample_id, metric) so the same sample always reads the same way.
"""
import hashlib
import re

# metric -> {direction: [variants]}; key "*" = any direction
CLAUSES = {
    # --- OHLCV: price action ---
    "ret_ref": {"+": ["lực cầu chiếm ưu thế trong phiên", "bên mua kiểm soát diễn biến phiên"],
                "-": ["áp lực bán chiếm ưu thế trong phiên", "bên bán kiểm soát diễn biến phiên"]},
    "ceiling_hit": {"*": ["cho thấy lực cầu rất mạnh, bên bán gần như vắng mặt ở cuối phiên"]},
    "floor_hit": {"*": ["cho thấy áp lực bán rất mạnh, thanh khoản bên mua cạn kiệt"]},
    "limit_hit_up5": {"*": ["phản ánh dòng tiền đầu cơ tập trung mạnh trong thời gian ngắn"]},
    "limit_hit_dn5": {"*": ["phản ánh tâm lý bán tháo lan rộng trong thời gian ngắn"]},
    "gap_open": {"+": ["cho thấy nhà đầu tư sẵn sàng mua giá cao ngay từ đầu phiên"],
                 "-": ["cho thấy tâm lý bi quan đã hình thành trước khi phiên mở cửa"]},
    "streak": {"+": ["đà tăng đang được duy trì liên tục", "xu hướng tăng ngắn hạn đang kéo dài"],
               "-": ["đà giảm đang kéo dài liên tục", "xu hướng giảm ngắn hạn chưa có dấu hiệu dừng"]},
    # --- OHLCV: volatility / volume ---
    "vol20_high": {"*": ["rủi ro dao động giá lớn hơn bình thường"]},
    "vol20_low": {"*": ["thị trường đang tích lũy, thường đi trước một nhịp biến động mạnh"]},
    "bbw_expansion": {"*": ["biến động đang bùng nổ theo hướng của xu hướng hiện tại"]},
    "bbw_squeeze": {"*": ["giá đang nén chặt, một nhịp bứt phá có thể xảy ra theo cả hai chiều"]},
    "vol_spike": {"+": ["dòng tiền vào mạnh xác nhận đà tăng", "khối lượng lớn củng cố độ tin cậy của nhịp tăng"],
                  "-": ["khối lượng lớn khi giảm cho thấy áp lực bán có tính chủ động", "dòng tiền rút ra mạnh xác nhận đà giảm"]},
    "obv_bull_div": {"*": ["dòng tiền âm thầm tích lũy dù giá yếu, hàm ý khả năng đảo chiều"]},
    "obv_bear_div": {"*": ["giá tăng nhưng dòng tiền không xác nhận, hàm ý rủi ro suy yếu"]},
    # --- OHLCV: trend / momentum ---
    "ret20_momentum": {"+": ["động lượng ngắn hạn rất mạnh"], "-": ["động lượng ngắn hạn rất yếu"]},
    "ma_gap": {"+": ["xu hướng giá đang tích cực", "giá duy trì trên đường trung bình"],
               "-": ["xu hướng giá đang tiêu cực", "giá nằm dưới đường trung bình"]},
    "ma_golden_cross": {"*": ["tín hiệu kỹ thuật cho thấy xu hướng trung hạn chuyển sang tích cực"]},
    "ma_death_cross": {"*": ["tín hiệu kỹ thuật cho thấy xu hướng trung hạn chuyển sang tiêu cực"]},
    "macd_cross_up": {"*": ["động lượng đang chuyển sang tích cực"]},
    "macd_cross_dn": {"*": ["động lượng đang suy yếu"]},
    "rsi_overbought": {"*": ["đà tăng đã nóng, rủi ro điều chỉnh ngắn hạn tăng lên", "cổ phiếu đã ở vùng quá mua, dễ xuất hiện áp lực chốt lời"]},
    "rsi_oversold": {"*": ["lực bán đã quá đà, khả năng xuất hiện nhịp hồi kỹ thuật", "cổ phiếu đã ở vùng quá bán, áp lực bán có thể đã cạn dần"]},
    # --- OHLCV: price history ---
    "hi252": {"*": ["giá đang thử thách vùng đỉnh một năm, nơi thường có áp lực chốt lời"]},
    "lo252": {"*": ["giá đang ở sát vùng đáy một năm, cần quan sát khả năng giữ được vùng hỗ trợ"]},
    "new_hi252": {"*": ["giá bứt phá lên vùng cao nhất một năm, cho thấy xu hướng tăng mạnh"]},
    "new_lo252": {"*": ["giá thủng đáy một năm, cho thấy xu hướng giảm chưa dừng"]},
    "rebound_3y_trough": {"+": ["cổ phiếu đang trong quá trình phục hồi sau giai đoạn sụt giảm sâu"],
                          "*": ["mức phục hồi còn khiêm tốn so với mức sụt giảm trước đó"]},
    "dd_peak756": {"*": ["cổ phiếu vẫn đang trong một giai đoạn suy giảm dài hạn"]},
    "hist_close_high_since": {"*": ["giá đã vượt qua toàn bộ vùng giá của giai đoạn trước đó"]},
    "hist_close_low_since": {"*": ["giá đã mất toàn bộ thành quả của giai đoạn trước đó"]},
    "hist_vol_high_since": {"*": ["mức quan tâm của dòng tiền lên cao bất thường"]},
    "hist_vol_low_since": {"*": ["dòng tiền đang thờ ơ với cổ phiếu"]},
    "hist_ret20_high_since": {"*": ["đây là nhịp tăng ngắn hạn mạnh hiếm thấy của cổ phiếu"]},
    "hist_ret20_low_since": {"*": ["đây là nhịp giảm ngắn hạn sâu hiếm thấy của cổ phiếu"]},
    "hist_excess_1y": {"+": ["cổ phiếu thuộc nhóm dẫn dắt trong năm qua"], "-": ["cổ phiếu kém hấp dẫn so với mặt bằng chung trong năm qua"]},
    "hist_excess_3y": {"+": ["cổ phiếu tạo giá trị vượt trội so với thị trường trong dài hạn"], "-": ["cổ phiếu tụt hậu so với thị trường trong dài hạn"]},
    # --- precedents (direction = which way history leans) ---
    "precedent_thin": {"*": ["số lần còn ít nên tiền lệ chưa đủ tin cậy"]},
    "precedent": {"+": ["tiền lệ của chính cổ phiếu nghiêng về kịch bản vượt thị trường"],
                  "-": ["tiền lệ của chính cổ phiếu nghiêng về kịch bản kém thị trường"],
                  None: ["tiền lệ của chính cổ phiếu không cho thấy xu hướng rõ ràng"]},
    # --- market / macro ---
    "vni_ret5": {"+": ["tâm lý chung của thị trường đang tích cực"], "-": ["tâm lý chung của thị trường đang tiêu cực"]},
    "vni_ret20": {"+": ["thị trường chung đang trong nhịp tăng mạnh"], "-": ["thị trường chung đang trong nhịp điều chỉnh"]},
    "vni_dd252": {"+": ["mặt bằng thị trường đang ở vùng cao"], "-": ["thị trường chung đang trong giai đoạn suy giảm"],
                  None: ["thị trường chung đang ở gần vùng đỉnh"]},
    "rs20_market": {"+": ["cổ phiếu mạnh hơn mặt bằng chung", "dòng tiền ưu tiên cổ phiếu hơn thị trường"],
                    "-": ["cổ phiếu yếu hơn mặt bằng chung", "dòng tiền đang bỏ qua cổ phiếu so với thị trường"]},
    "rs20_sector": {"+": ["cổ phiếu nổi trội trong nhóm ngành"], "-": ["cổ phiếu tụt lại trong nhóm ngành"]},
    "beta60_context": {"+": ["cổ phiếu khuếch đại nhịp tăng chung"], "-": ["cổ phiếu dễ giảm sâu hơn khi thị trường đi xuống"]},
    "fx_ret20": {"+": ["áp lực tỷ giá hạ nhiệt, thuận lợi cho dòng vốn ngoại"], "-": ["áp lực tỷ giá tăng, bất lợi cho dòng vốn ngoại"]},
    "usd_ret20": {"+": ["đồng USD suy yếu, giảm áp lực lên tỷ giá trong nước"], "-": ["đồng USD mạnh lên, gia tăng áp lực tỷ giá"]},
    "brent_ret20": {"*": ["biến động giá dầu ảnh hưởng tới chi phí đầu vào và nhóm cổ phiếu năng lượng"]},
    "spx_ret5": {"+": ["tâm lý thị trường toàn cầu thuận lợi"], "-": ["tâm lý thị trường toàn cầu kém tích cực"]},
    "petrol_chg_last": {"+": ["chi phí nhiên liệu giảm, hỗ trợ lạm phát và biên lợi nhuận doanh nghiệp"],
                        "-": ["chi phí nhiên liệu tăng, gây áp lực lên lạm phát và chi phí doanh nghiệp"]},
    "policy_rate_refi": {"+": ["chính sách tiền tệ nới lỏng, hỗ trợ mặt bằng định giá cổ phiếu"],
                         "-": ["chính sách tiền tệ thắt chặt, gây áp lực lên định giá cổ phiếu"]},
    "hist_policy_sessions": {"*": ["môi trường lãi suất điều hành ổn định trong thời gian dài"]},  # <= 60 sessions: see interpret()
    "policy_recent": {"*": ["chính sách lãi suất vừa được điều chỉnh gần đây, tác động có thể chưa phản ánh hết"]},
    "hist_regime_memory": {"+": ["trong bối cảnh tương tự trước đây, cổ phiếu chống chịu tốt hơn thị trường"],
                           "-": ["trong bối cảnh tương tự trước đây, cổ phiếu chịu thiệt hại nặng hơn thị trường"]},
    "hist_crisis_behavior": {"+": ["cổ phiếu có tính phòng thủ khi thị trường biến động"], "-": ["cổ phiếu nhạy cảm với các đợt suy giảm của thị trường"]},
    "foreign_net_val5_pct": {"+": ["khối ngoại đang ủng hộ cổ phiếu"], "-": ["khối ngoại đang tạo áp lực bán"]},
    "foreign_net_val20_pct": {"+": ["khối ngoại tích lũy bền bỉ"], "-": ["khối ngoại rút vốn kéo dài"]},
    "foreign_ownership_chg20_pct": {"+": ["nhà đầu tư nước ngoài đang gia tăng tỷ trọng nắm giữ"], "-": ["nhà đầu tư nước ngoài đang giảm tỷ trọng nắm giữ"]},
    "foreign_room_pct": {"*": ["room ngoại gần cạn, hạn chế khả năng mua thêm của khối ngoại"]},
    # --- news ---
    "dominant_catalyst": {"+": ["thông tin doanh nghiệp gần đây mang tính hỗ trợ"], "-": ["thông tin doanh nghiệp gần đây mang tính bất lợi"],
                          None: ["thông tin gần đây chưa có hàm ý rõ ràng về triển vọng"]},
    "news_volume_burst": {"*": ["cổ phiếu đang nhận được sự chú ý bất thường của truyền thông"]},
    "unique_sources_count": {"*": ["thông tin được lan tỏa qua nhiều kênh"]},
    "max_cluster_size": {"*": ["sự kiện được nhiều báo đồng loạt đưa tin"]},
    "news_velocity_60m": {"*": ["thông tin lan truyền rất nhanh"]},
    "hist_media_record": {"*": ["mức độ chú ý của truyền thông lên cao nhất trong một thời gian dài"]},
    "hist_story_persistence": {"*": ["câu chuyện này đã được thị trường theo dõi trong nhiều tháng"]},
    "hist_tone_trend": {"+": ["sắc thái tin tức về doanh nghiệp đang cải thiện"], "-": ["sắc thái tin tức về doanh nghiệp đang xấu đi"]},
    "hist_last_legal_penalty": {"*": ["doanh nghiệp từng có vấn đề pháp lý cần lưu ý"]},
    "hist_last_management_change": {"*": ["bộ máy lãnh đạo có thay đổi trong quá khứ gần"]},
    "hist_last_debt": {"*": ["hoạt động huy động hoặc trả nợ là chủ đề cần theo dõi"]},
    "context_news_count": {"*": ["bối cảnh ngành và đối tác cũng đang có diễn biến đáng chú ý"]},
    "silent_move": {"*": ["biến động có thể đến từ dòng tiền hoặc yếu tố kỹ thuật hơn là thông tin cơ bản"]},
    # neutral on purpose: a figure quoted in the press may refer to another period (e.g. year-to-date) than the
    # latest BCTC, so judging it good or bad could contradict the BCTC pillar (PNJ 15/09/2026)
    "news_figure": {"*": ["đây là số liệu báo chí vừa đưa tin, cần đối chiếu với kỳ báo cáo chính thức"]},
    # --- BCTC ---
    "revenue_yoy": {"+": ["quy mô kinh doanh đang mở rộng"], "-": ["quy mô kinh doanh đang thu hẹp"]},
    "npat_yoy": {"+": ["khả năng sinh lời cải thiện so với cùng kỳ"], "-": ["khả năng sinh lời suy giảm so với cùng kỳ"]},
    "npat_streak": {"+": ["tăng trưởng lợi nhuận mang tính bền vững"], "-": ["đà suy giảm lợi nhuận kéo dài"]},
    "gross_margin": {"*": ["phản ánh năng lực định giá và kiểm soát chi phí của doanh nghiệp"]},
    "gross_margin_change": {"+": ["hiệu quả hoạt động đang cải thiện"], "-": ["hiệu quả hoạt động đang chịu áp lực"]},
    "ocf": {"+": ["hoạt động kinh doanh tạo ra tiền thực"], "-": ["hoạt động kinh doanh đang tiêu tốn tiền"], None: ["dòng tiền kinh doanh gần như cân bằng"]},
    "ocf_profit_divergence": {"*": ["chất lượng lợi nhuận cần được lưu ý vì dòng tiền không đi cùng lợi nhuận"]},
    "credit_growth": {"*": ["phản ánh tốc độ mở rộng hoạt động cho vay"]},
    "credit_growth_change": {"+": ["hoạt động tín dụng đang tăng tốc"], "-": ["hoạt động tín dụng đang chậm lại"]},
    "npl_ratio": {"-": ["chất lượng tài sản là điểm cần theo dõi"], "*": ["phản ánh chất lượng danh mục cho vay"]},
    "npl_ratio_change": {"+": ["chất lượng tài sản đang cải thiện"], "-": ["chất lượng tài sản đang suy giảm"]},
    "casa": {"*": ["phản ánh lợi thế chi phí vốn của ngân hàng"]},
    "casa_change": {"+": ["lợi thế chi phí vốn đang cải thiện"], "-": ["lợi thế chi phí vốn đang thu hẹp"]},
    "hist_record_revenue": {"+": ["quy mô kinh doanh đạt đỉnh trong giai đoạn quan sát"], "-": ["quy mô kinh doanh rơi về đáy trong giai đoạn quan sát"]},
    "hist_record_npat": {"+": ["lợi nhuận đạt đỉnh trong giai đoạn quan sát"], "-": ["lợi nhuận rơi về đáy trong giai đoạn quan sát"]},
    "hist_turning_point": {"+": ["kết quả kinh doanh đánh dấu bước ngoặt tích cực"], "-": ["kết quả kinh doanh đánh dấu bước ngoặt tiêu cực, cơ bản suy yếu rõ rệt"]},
    "hist_turning_point_yoy": {"+": ["chu kỳ lợi nhuận đang đảo chiều đi lên"], "-": ["chu kỳ lợi nhuận đang đảo chiều đi xuống"]},
    "hist_npat_yoy_vs_range": {"+": ["mức tăng trưởng lợi nhuận nổi bật so với chính lịch sử của doanh nghiệp"],
                               "-": ["mức tăng trưởng lợi nhuận yếu nhất so với chính lịch sử của doanh nghiệp"]},
    # --- sector / breadth ---
    "sec_momentum_rank": {"+": ["dòng tiền đang ưu tiên nhóm ngành này"], "-": ["nhóm ngành đang bị dòng tiền rời bỏ"],
                          "*": ["vị thế của nhóm ngành so với các nhóm khác là bối cảnh quan trọng"]},
    "sec_excess20": {"+": ["ngành đang dẫn dắt thị trường"], "-": ["ngành đang kém hơn mặt bằng chung"]},
    "stock_sec_ret20_rank": {"+": ["cổ phiếu thuộc nhóm dẫn đầu trong ngành"], "-": ["cổ phiếu thuộc nhóm yếu nhất trong ngành"],
                             "*": ["cổ phiếu ở vị trí trung bình trong ngành"]},
    "stock_sec_npat_rank": {"+": ["kết quả kinh doanh nổi trội so với doanh nghiệp cùng ngành"],
                            "-": ["kết quả kinh doanh kém hơn phần lớn doanh nghiệp cùng ngành"],
                            "*": ["kết quả kinh doanh ở mức trung bình của ngành"]},
    "breadth_above_ma20": {"+": ["xu hướng tăng lan rộng trên toàn thị trường"], "-": ["đà suy yếu lan rộng trên toàn thị trường"]},
    "breadth_pos_ret20": {"+": ["phần lớn cổ phiếu đang tăng giá, môi trường chung thuận lợi"], "-": ["phần lớn cổ phiếu đang giảm giá, môi trường chung bất lợi"]},
    "sec_peer_news_count": {"*": ["cả ngành đang có nhiều thông tin, cần đặt cổ phiếu trong bối cảnh chung của ngành"]},
    "sec_peer_negative_news": {"*": ["tin xấu của doanh nghiệp cùng ngành có thể ảnh hưởng tới tâm lý với cả nhóm"]},
    "sec_peer_negative_legal": {"*": ["rủi ro pháp lý trong ngành có thể lan sang tâm lý với các doanh nghiệp cùng nhóm"]},
    "sec_memory_last_drawdown": {"+": ["khi ngành khủng hoảng trước đây, cổ phiếu chống chịu tốt hơn doanh nghiệp cùng ngành"],
                                 "-": ["khi ngành khủng hoảng trước đây, cổ phiếu chịu thiệt hại nặng hơn doanh nghiệp cùng ngành"]},
    # --- ESG ---
    "delta_independent_board_ratio": {"+": ["HĐQT độc lập hơn, tăng cường giám sát quản trị"], "-": ["tính độc lập của HĐQT giảm"]},
    "delta_female_board_ratio": {"+": ["HĐQT đa dạng hơn"], "-": ["mức độ đa dạng của HĐQT giảm"]},
    "delta_board_size": {"*": ["cơ cấu HĐQT có thay đổi đáng kể"]},
    "esg_new_practice": {"*": ["doanh nghiệp nâng mức minh bạch về phát triển bền vững"]},
    "report_freshness": {"*": ["thông tin quản trị và ESG vừa được cập nhật"]},
    # --- memory ---
    "memory_neg": {"*": ["rủi ro sự kiện từng tác động mạnh tới cổ phiếu"]},
    "memory_pos": {"*": ["cổ phiếu từng có những nhịp tăng vượt trội thị trường"]},
}


MIN_PRECEDENTS = 5  # below this many past cases, history is reported but not interpreted as a lean
PREC_N = re.compile(r"\d+/(\d+) lần|Ở (\d+) lần|^(\d+) lần trước")


def family(metric, value=None, phrase=""):
    """Map a raw metric name to a key of CLAUSES."""
    if metric.startswith(("hist_prec_", "precedent_", "hist_reaction_")):
        m = PREC_N.search(phrase)
        if m:
            for g in m.groups():
                if g:
                    n = int(g)
                    break
            else:
                raise StopIteration  # same as the former next() when no group matched
        else:
            n = None
        return "precedent_thin" if n is not None and n < MIN_PRECEDENTS else "precedent"
    if metric.endswith(("_vnd_adj", "_pct_adj", "_vnd", "_dividend_pct", "shares_volume", "ownership_pct_target",
                        "ownership_pct_change")) and metric not in CLAUSES:
        return "news_figure"
    if metric.startswith("new_has_"):
        return "esg_new_practice"
    if metric == "hist_policy_sessions" and value is not None and value <= 60:
        return "policy_recent"
    if metric.endswith("episode_excess20"):
        return "memory_neg" if (value or 0) < 0 else "memory_pos"
    return metric


def interpret(fact, sample_id):
    """Interpretation clause for one fact, or None when no rule exists."""
    rules = CLAUSES.get(family(fact["metric"], fact.get("value"), fact.get("phrase_vi", "")))
    if not rules:
        return None
    variants = rules.get(fact.get("direction")) or rules.get("*")
    if not variants:
        return None
    h = int(hashlib.md5(f"{sample_id}|{fact['metric']}".encode()).hexdigest(), 16)
    return variants[h % len(variants)]
