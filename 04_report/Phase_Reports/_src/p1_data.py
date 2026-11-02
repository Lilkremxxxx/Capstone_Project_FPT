"""Phase 1 report data: the 48 reviewed papers (order = reading log) and extra references.
Authors and pages come from Crossref/arXiv (verify/refs48.json), summaries from the reading log."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
THEMES = {"A": "Dự báo đa phương thức", "B": "LLM, Transformer cho chuỗi thời gian", "C": "Mô hình tài chính chuyên biệt",
          "D": "Sinh giải thích và tính trung thành", "E": "ESG và văn bản tài chính", "F": "Đánh giá và benchmark"}
# n: (short name, year, short venue, theme, status, summary). Status: K khớp, S đã sửa, P preprint.
P = {
    1: ("Karadaş và cộng sự", 2025, "ICAART", "A", "K", "Ghép giá với sắc thái từ tweet, tin (ChatGPT-4o, FinBERT), dự báo bằng LSTM cho ba mã Mỹ."),
    2: ("Pei và cộng sự", 2025, "PAIS @ ECAI", "A", "K", "Hợp nhất giá, vĩ mô, tin và báo cáo bằng Transformer, phân loại hướng giá 5 doanh nghiệp FTSE100."),
    3: ("Bui và cộng sự", 2025, "EUSIPCO", "C", "K", "Transformer Encoder với Time2Vec và chọn đặc trưng theo tương quan; chỉ dùng chuỗi giá."),
    4: ("FinSight, Jin và cộng sự", 2026, "ACL", "F", "K", "Hệ đa tác tử viết báo cáo nghiên cứu tài chính có biểu đồ; không trực tiếp dự báo tăng giảm."),
    5: ("FinCall-Surprise, Shu và cộng sự", 2026, "ACL", "E", "K", "Benchmark earnings call có transcript, audio, slide; cảnh báo accuracy gây hiểu nhầm khi lệch lớp."),
    6: ("InvestorBench, Li và cộng sự", 2025, "ACL", "F", "K", "Benchmark tác tử LLM cho quyết định đa tài sản, so nhiều backbone trong cùng môi trường."),
    7: ("Koval và cộng sự", 2025, "IJCNLP-AACL", "A", "K", "Chuỗi xen kẽ văn bản và lợi suất, chuyên gia riêng cho từng phương thức, căn chỉnh chéo; dữ liệu FNSPID."),
    8: ("VTA, Koa và cộng sự", 2026, "ICLR", "D", "S", "Verbal Technical Analysis: kết hợp suy luận ngôn từ và suy luận ẩn trên chuỗi giá."),
    9: ("STRUX, Lu và cộng sự", 2025, "NAACL", "D", "K", "Cô đọng tài liệu dài thành bảng dữ kiện, chỉ ra dữ kiện thuận lợi, bất lợi rồi ra quyết định."),
    10: ("FinDVer, Zhao và cộng sự", 2024, "EMNLP", "F", "K", "Xác minh phát biểu trên tài liệu tài chính dài, kèm bằng chứng và giải thích."),
    11: ("DataTales, Yang và cộng sự", 2024, "EMNLP", "F", "K", "Sinh văn bản từ dữ liệu thị trường; mô hình còn yếu về độ chính xác và chiều sâu."),
    12: ("FinDAP, Ke và cộng sự", 2025, "EMNLP", "C", "K", "Nghiên cứu có hệ thống các bước hậu huấn luyện để tạo LLM tài chính."),
    13: ("AlphaAgent, Tang và cộng sự", 2025, "KDD", "C", "K", "Tác tử LLM khai phá alpha, có điều chuẩn để chống suy giảm alpha; đánh giá bằng backtest."),
    14: ("CryptoTrade, Li và cộng sự", 2024, "EMNLP", "C", "K", "Tác tử LLM cho tiền mã hóa, ghép dữ liệu on-chain, tin và cơ chế phản tư."),
    15: ("Koval và cộng sự", 2024, "Findings EMNLP", "A", "S", "Dự báo earnings quý sau từ số kế toán, vĩ mô và văn bản dài; mỗi nguồn mang thông tin riêng."),
    16: ("Bonnier", 2024, "Findings ACL", "A", "S", "Tabular-Text Transformer hai luồng; xét cách mã hóa số, cách hợp nhất và độ bất định."),
    17: ("TabPFN, Hollmann và cộng sự", 2025, "Nature", "B", "S", "Transformer tiền huấn luyện trên dữ liệu tổng hợp cho bảng nhỏ."),
    18: ("Siegel và cộng sự", 2024, "ACL", "D", "K", "Đo độ trung thành của giải thích tự do qua thay đổi xác suất dự đoán."),
    19: ("FinAnchor, He và cộng sự", 2026, "arXiv", "E", "P", "Căn chỉnh biểu diễn của nhiều LLM khi đọc văn bản tài chính dài; chỉ dùng văn bản."),
    20: ("PatchTST, Nie và cộng sự", 2023, "ICLR", "B", "K", "Chia chuỗi thành patch, chiếu tuyến tính, xử lý độc lập từng kênh."),
    21: ("Time-LLM, Jin và cộng sự", 2024, "ICLR", "B", "K", "Tái lập trình patch số qua nguyên mẫu văn bản để đưa vào LLM giữ nguyên trọng số."),
    22: ("ChatTime, Wang và cộng sự", 2025, "AAAI", "B", "S", "Coi chuỗi số như một ngoại ngữ, mở rộng từ vựng để vào ra hai chiều số và chữ."),
    23: ("UniTS, Gao và cộng sự", 2024, "NeurIPS", "B", "K", "Một backbone chia sẻ cho nhiều tác vụ chuỗi thời gian."),
    24: ("PEN, Li và cộng sự", 2023, "AAAI", "D", "K", "Căn chỉnh dự báo hướng giá với việc chọn câu làm giải thích; giải thích ở mức trích câu."),
    25: ("SEP, Koa và cộng sự", 2024, "WWW", "D", "K", "Tóm tắt, giải thích, dự báo với tác tử tự phản tư; tự sinh dữ liệu giải thích."),
    26: ("Hsieh và cộng sự", 2023, "Findings ACL", "D", "S", "Mô hình nhỏ học đồng thời nhãn và lý do được chưng cất từ mô hình lớn."),
    27: ("Parcalabescu, Frank", 2024, "ACL", "D", "K", "Đo tính tự nhất quán giữa giải thích và dự đoán của mô hình ngôn ngữ."),
    28: ("PIXIU, Xie và cộng sự", 2023, "NeurIPS", "C", "K", "Mô hình FinMA, tập chỉ dẫn và benchmark mở cho các tác vụ tài chính."),
    29: ("FinGPT, Yang và cộng sự", 2023, "IJCAI FinLLM", "C", "K", "Khung mã nguồn mở tinh chỉnh LLM tài chính bằng LoRA, QLoRA."),
    30: ("multivariateGPT, Loza và cộng sự", 2025, "arXiv", "B", "S", "Decoder-only cho chuỗi hỗn hợp biến số và biến phân loại, thử trên dữ liệu y tế."),
    31: ("AlphaFin, Li và cộng sự", 2024, "LREC-COLING", "C", "S", "Bộ dữ liệu và khung Stock-Chain dùng truy xuất tăng cường cho dự báo và hỏi đáp tài chính."),
    32: ("Stockformer, Ma và cộng sự", 2025, "ESWA", "C", "S", "Wavelet với self-attention đa nhiệm, dự báo đồng thời lợi suất và xu hướng; cổ phiếu Trung Quốc."),
    33: ("RiskAwareTNet, Nova và cộng sự", 2025, "ECCE", "C", "K", "BiLSTM và Transformer đa nhiệm, dự báo giá và rủi ro cho hai mã Mỹ."),
    34: ("NumHTML, Yang và cộng sự", 2022, "AAAI", "C", "K", "Transformer phân cấp nhận biết loại con số trong earnings call, tối ưu đa nhiệm Pareto."),
    35: ("FinTral, Bhatia và cộng sự", 2024, "Findings ACL", "C", "S", "Họ mô hình đa phương thức tài chính dựa trên Mistral-7B."),
    36: ("MSGCA, Zong và cộng sự", 2025, "CAIS", "A", "S", "Gated cross-attention hợp nhất chỉ báo kỹ thuật, tin và đồ thị quan hệ."),
    37: ("ESGLens, Yang, Chen", 2026, "arXiv", "E", "P", "RAG kết hợp LLM bóc tách báo cáo ESG theo chuẩn GRI và dự đoán điểm ESG."),
    38: ("MASTER, Li và cộng sự", 2024, "AAAI", "C", "K", "Transformer dẫn hướng bằng thông tin thị trường, mô hình hóa tương quan giữa các mã."),
    39: ("Sun và cộng sự", 2025, "ICAIF", "D", "K", "Bộ thước đo độ bền của NLP tài chính trước trôi ngữ nghĩa, có điểm nhất quán dựa trên NLI."),
    40: ("AutoTimes, Liu và cộng sự", 2024, "NeurIPS", "B", "S", "Chiếu patch tuyến tính vào embedding của LLM decoder-only, dự báo tự hồi quy."),
    41: ("Gruver và cộng sự", 2023, "NeurIPS", "B", "K", "Token hóa chuỗi số như văn bản, đưa vào LLM để dự báo không cần huấn luyện lại."),
    42: ("One Fits All, Zhou và cộng sự", 2023, "NeurIPS", "B", "S", "Đóng băng Transformer tiền huấn luyện, chỉ tinh chỉnh tầng đầu vào và đầu ra."),
    43: ("MOMENT, Goswami và cộng sự", 2024, "ICML", "B", "K", "Họ mô hình nền tảng mở cho chuỗi thời gian, tiền huấn luyện kiểu che mặt nạ."),
    44: ("FinQA, Chen và cộng sự", 2021, "EMNLP", "F", "S", "Hỏi đáp suy luận số trên báo cáo tài chính, sinh chương trình kiểm tra được."),
    45: ("TAT-QA, Zhu và cộng sự", 2021, "ACL-IJCNLP", "F", "S", "Hỏi đáp trên nội dung lai giữa bảng và văn bản tài chính."),
    46: ("MultiHiertt, Zhao và cộng sự", 2022, "ACL", "F", "K", "Suy luận số trên nhiều bảng phân cấp và văn bản dài."),
    47: ("Koval và cộng sự", 2023, "Findings ACL", "E", "S", "Dự báo earnings surprise từ toàn văn biên bản họp công bố kết quả."),
    48: ("Koval và cộng sự", 2024, "Findings EACL", "E", "S", "So sánh báo cáo năm liền kề để lọc phần lặp, phục vụ dự báo tài chính."),
}
V = {
    1: "in *Proc. ICAART*, 2025, pp. 687–694.", 2: "*Frontiers in Artificial Intelligence and Applications* (PAIS @ ECAI 2025), 2025, doi: 10.3233/FAIA251474.",
    3: "in *Proc. EUSIPCO*, 2025, pp. 1682–1686.", 4: "in *Proc. ACL*, 2026, pp. 5868–5894.", 5: "in *Proc. ACL*, 2026, pp. 13357–13370.", 6: "in *Proc. ACL*, 2025, pp. 2509–2525.",
    7: "in *Proc. IJCNLP-AACL*, 2025, pp. 987–1001.", 8: "in *Proc. ICLR*, 2026; arXiv:2511.08616.", 9: "in *Proc. NAACL (Short Papers)*, 2025, pp. 131–141.",
    10: "in *Proc. EMNLP*, 2024, pp. 14739–14752.", 11: "in *Proc. EMNLP*, 2024, pp. 10764–10788.", 12: "in *Proc. EMNLP*, 2025, pp. 31021–31047.", 13: "in *Proc. ACM SIGKDD*, 2025, pp. 2813–2822.",
    14: "in *Proc. EMNLP*, 2024, pp. 1094–1106.", 15: "in *Findings of EMNLP*, 2024, pp. 8289–8300.", 16: "in *Findings of ACL*, 2024, pp. 1481–1500.",
    17: "*Nature*, vol. 637, no. 8045, pp. 319–326, 2025.", 18: "in *Proc. ACL (Short Papers)*, 2024, pp. 530–546.", 19: "arXiv:2602.20859, 2026 (preprint).",
    20: "in *Proc. ICLR*, 2023; arXiv:2211.14730.", 21: "in *Proc. ICLR*, 2024, pp. 23857–23880.", 22: "in *Proc. AAAI*, vol. 39, no. 12, pp. 12694–12702, 2025.",
    23: "in *Proc. NeurIPS*, 2024, pp. 140589–140631.", 24: "in *Proc. AAAI*, vol. 37, no. 4, pp. 5187–5194, 2023.", 25: "in *Proc. The Web Conference*, 2024, pp. 4304–4315.",
    26: "in *Findings of ACL*, 2023, pp. 8003–8017.", 27: "in *Proc. ACL*, 2024, pp. 6048–6089.", 28: "in *Proc. NeurIPS (Datasets and Benchmarks)*, 2023, pp. 33469–33484.",
    29: "FinLLM Symposium at IJCAI 2023; arXiv:2306.06031.", 30: "arXiv:2505.21680, 2025 (preprint).", 31: "in *Proc. LREC-COLING*, 2024; arXiv:2403.12582.",
    32: "*Expert Systems with Applications*, vol. 273, art. 126803, 2025.", 33: "in *Proc. ECCE*, 2025, pp. 1–6.", 34: "in *Proc. AAAI*, vol. 36, no. 10, pp. 11604–11612, 2022.",
    35: "in *Findings of ACL*, 2024, pp. 13064–13087.", 36: "*Complex & Intelligent Systems*, vol. 11, no. 9, art. 396, 2025.", 37: "arXiv:2604.19779, 2026 (preprint).",
    38: "in *Proc. AAAI*, vol. 38, no. 1, pp. 162–170, 2024.", 39: "in *Proc. ACM ICAIF*, 2025, pp. 177–184.", 40: "in *Proc. NeurIPS*, 2024, pp. 122154–122184.",
    41: "in *Proc. NeurIPS*, 2023, pp. 19622–19635.", 42: "in *Proc. NeurIPS*, 2023, pp. 43322–43355.", 43: "in *Proc. ICML*, PMLR vol. 235, 2024, pp. 16115–16152.",
    44: "in *Proc. EMNLP*, 2021, pp. 3697–3711.", 45: "in *Proc. ACL-IJCNLP*, 2021, pp. 3277–3287.", 46: "in *Proc. ACL*, 2022, pp. 6588–6600.",
    47: "in *Findings of ACL*, 2023, pp. 8197–8209.", 48: "in *Findings of EACL*, 2024, pp. 500–512.",
}
TITLE_FIX = {3: "Transformer Encoder and Multi-features Time2Vec for Financial Prediction", 21: "TIME-LLM: Time Series Forecasting by Reprogramming Large Language Models"}
EXTRA = [
    'S. Gu, B. Kelly, D. Xiu, "Empirical Asset Pricing via Machine Learning," *The Review of Financial Studies*, vol. 33, no. 5, pp. 2223–2273, 2020.',
    'C. R. Harvey, Y. Liu, H. Zhu, "... and the Cross-Section of Expected Returns," *The Review of Financial Studies*, vol. 29, no. 1, pp. 5–68, 2016.',
    'D. Chicco, G. Jurman, "The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation," *BMC Genomics*, vol. 21, no. 1, 2020.',
    'H. R. Künsch, "The Jackknife and the Bootstrap for General Stationary Observations," *The Annals of Statistics*, vol. 17, no. 3, pp. 1217–1241, 1989.',
    'S. Hochreiter, J. Schmidhuber, "Long Short-Term Memory," *Neural Computation*, vol. 9, no. 8, pp. 1735–1780, 1997.',
    'T. Chen, C. Guestrin, "XGBoost: A Scalable Tree Boosting System," in *Proc. ACM SIGKDD*, 2016, pp. 785–794.',
    'G. Ke et al., "LightGBM: A Highly Efficient Gradient Boosting Decision Tree," in *Proc. NeurIPS*, 2017, pp. 3146–3154.',
    'T. Dettmers, A. Pagnoni, A. Holtzman, L. Zettlemoyer, "QLoRA: Efficient Finetuning of Quantized LLMs," arXiv:2305.14314, 2023.',
    'E. J. Hu et al., "LoRA: Low-Rank Adaptation of Large Language Models," in *Proc. ICLR*, 2022; arXiv:2106.09685.',
    'A. Yang et al., "Qwen2 Technical Report," arXiv:2407.10671, 2024.',
    'A. Jain, B. C. Wallace, "Attention is not Explanation," in *Proc. NAACL*, 2019, pp. 3543–3556.',
]


def initials(name):
    parts = name.replace("&amp;", "&").split()
    out = []
    for w in parts[:-1]:
        if re.fullmatch(r"[A-Z]\.?", w) or re.fullmatch(r"[A-Z]\.[A-Z]\.?", w):
            out.append(w if w.endswith(".") else w + ".")
        else:
            out.append("-".join(x[0] + "." for x in w.split("-")))
    return " ".join(out + [parts[-1]])


def ref(n, d):
    r = d[str(n)]
    a = r.get("cr_authors") or r.get("ax_authors")
    t = TITLE_FIX.get(n) or r.get("cr_title") or r.get("ax_title")
    au = ", ".join(initials(x) for x in a) if len(a) <= 6 else initials(a[0]) + " et al."
    return f'[{n}] {au}, "{t}," {V[n]}'


def load():
    return json.load(open(os.path.join(HERE, "verify", "refs48.json"), encoding="utf8"))


def stats():
    y, t = {}, {}
    for v in P.values():
        y[v[1]] = y.get(v[1], 0) + 1
        t[v[3]] = t.get(v[3], 0) + 1
    return y, t


if __name__ == "__main__":
    assert len(P) == 48 and len(V) == 48
    y, t = stats()
    assert sum(y.values()) == 48 and sum(t.values()) == 48
    print(sorted(y.items()), sorted(t.items()))
    acl = [n for n, v in P.items() if re.search("ACL|EMNLP|COLING", v[2])]
    print("ACL family", len(acl), "preprint", [n for n, v in P.items() if v[4] == "P" or v[2] == "arXiv"], "sua", sum(v[4] == "S" for v in P.values()))
    d = load()
    for n in (8, 17, 22, 25, 30, 31, 36, 44, 45):
        print(ref(n, d))
