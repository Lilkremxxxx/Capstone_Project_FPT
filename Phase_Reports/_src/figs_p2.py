"""Figures for the Phase 2 data report. Every number is copied from the dossiers; nothing touches test labels."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import figs
from figs import plt, box, arrow, vn_axis, C, INK, MUTED, GRID, OUT
from matplotlib.patches import Rectangle

BLUE_F, ORANGE_F, AQUA_F, GREY_F = "#e8f0fb", "#fdeee7", "#e3f6ef", "#f4f3f0"


def vn(n):
    return f"{n:,}".replace(",", ".")


def dec(x, nd=1):
    return f"{x:.{nd}f}".replace(".", ",")


def funnel(ax, rows, color, width=1.0, note_x=None):
    """rows: (label, value, note). Bars keep true proportions; labels sit on the right."""
    top = max(r[1] for r in rows)
    for i, (lab, v, note) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y, v / top * width, color=color, height=.62)
        ax.text(v / top * width + .012, y, vn(v), va="center", fontsize=9.4, color=INK, weight="bold")
        ax.text(-.012, y, lab, va="center", ha="right", fontsize=9, color=INK)
        if note:
            ax.text(note_x if note_x else v / top * width + .15, y, note, va="center", fontsize=8.2, color=MUTED)
    ax.set_xlim(0, width * 1.75); ax.set_ylim(-.6, len(rows) - .4); ax.set_axis_off()


def fig_arch():
    f, ax = plt.subplots(figsize=(7.4, 4.5)); ax.set_axis_off(); ax.set_xlim(-.01, 1.01); ax.set_ylim(0, 1)
    ax.text(.085, .985, "Nguồn ngoài", ha="center", fontsize=9.6, weight="bold")
    ax.text(.335, .985, "Xử lý", ha="center", fontsize=9.6, weight="bold")
    ax.text(.60, .985, "Kho dữ liệu (8,66 GB, 57 bảng)", ha="center", fontsize=9.6, weight="bold")
    ax.text(.885, .985, "Sử dụng", ha="center", fontsize=9.6, weight="bold")
    rows = [("Vietcap, SSI", "Hợp nhất từng ô,\ngiá theo thời điểm", "Giá, đặc trưng, vĩ mô\n73,1 MB"),
            ("SBV, Yahoo, FRED,\nMOIT, Vietcombank", "Ngày khả dụng\ncho từng dòng", None),
            ("CDN PDF BCTC,\nVietcap IQ", "OCR, đối chiếu,\nngày công bố", "BCTC\n352,0 MB"),
            ("Kho công bố BCTN,\nHOSE, SSC", "OCR chọn lọc,\nboolean có căn cứ", "BCTN và ESG\n52,2 MB"),
            ("Vietstock, CafeF,\nTin Nhanh CK", "Lọc, LLM,\ngom cụm, NLI", "Tin tức\n758,9 MB")]
    ys = [.80, .625, .45, .275, .10]
    for (a, b, c), y in zip(rows, ys):
        box(ax, .0, y, .17, .125, a, size=7.9)
        box(ax, .245, y, .18, .125, b, fc=BLUE_F, size=7.9)
        arrow(ax, (.17, y + .0625), (.245, y + .0625))
    box(ax, .51, .625, .18, .30, "Giá, đặc trưng, vĩ mô\n9 bảng, 73,1 MB\ncập nhật T2–T6", fc=AQUA_F, size=7.9)
    box(ax, .51, .45, .18, .125, "BCTC\n2 bảng, 352,0 MB", fc=AQUA_F, size=7.9)
    box(ax, .51, .275, .18, .125, "BCTN và ESG\n9 bảng, 52,2 MB", fc=AQUA_F, size=7.9)
    box(ax, .51, .10, .18, .125, "Tin tức, 14 bảng,\n2 view, 758,9 MB", fc=AQUA_F, size=7.9)
    for y in ys[2:]:
        arrow(ax, (.425, y + .0625), (.51, y + .0625))
    arrow(ax, (.425, .8625), (.51, .8625)); arrow(ax, (.425, .6875), (.51, .6875))
    box(ax, .775, .475, .205, .25, "Ground truth và huấn\nluyện: 8 bảng, 7,15 GB\nđóng băng, 79.676 mẫu", fc=ORANGE_F, size=7.9)
    for y in (.775, .5125, .3375, .1625):
        ax.annotate("", xy=(.775, .6), xytext=(.69, y), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=.9))
    box(ax, .775, .80, .205, .10, "Head 1: 79 cột số", fc=BLUE_F, size=7.9)
    box(ax, .775, .315, .205, .10, "Head 2: fact sheet\nvà lời giải thích", fc=BLUE_F, size=7.9)
    arrow(ax, (.8775, .725), (.8775, .80)); arrow(ax, (.8775, .475), (.8775, .415))
    box(ax, .775, .10, .205, .125, "Kiểm chứng thời gian thực\n7 bảng, 1 view, 1,1 MB", fc=GREY_F, size=7.9)
    arrow(ax, (.8775, .315), (.8775, .225))
    ax.text(.60, .025, "Ngoài ra: 8 bảng cũ (87,0 MB), không còn ghi mới", ha="center", fontsize=8.1, color=MUTED, style="italic")
    f.savefig(f"{OUT}/p2_arch.png"); plt.close(f)


def fig_pit():
    f, ax = plt.subplots(figsize=(7.4, 3.9)); ax.set_axis_off(); ax.set_xlim(-.27, 1.09); ax.set_ylim(-.09, 1.04)
    marks = [(.0, "14:15\nphiên t−1"), (.30, "08:45\nphiên t"), (.52, "14:15"), (.63, "14:45\ndự báo"), (.74, "15:00\nđóng cửa"), (.875, "18:00\ntải dữ liệu"), (1.015, "03–05h\nMỹ đóng cửa")]
    for x, t in marks:
        ax.plot([x, x], [.03, .90], color=GRID, lw=.8, zorder=0)
        ax.text(x, .985, t, ha="center", va="top", fontsize=7.9, color=C["orange"] if "dự báo" in t else MUTED, weight="bold" if "dự báo" in t else "normal")
    ax.plot([.63, .63], [.03, .90], color=C["orange"], lw=1.4, zorder=5)
    OK, BAD, ASS = C["blue"], C["orange"], C["yellow"]
    lanes = [("Tin tức", [(.0, .52, OK, "bài đăng trong cửa sổ, cắt lúc 14:15")]),
             ("Giá phiên t", [(.30, .74, ASS, "giả định: giá đóng cửa coi như biết lúc 14:45")]),
             ("Sổ lệnh, khối ngoại", [(.0, .30, OK, "dùng số phiên t−1")]),
             ("Chuỗi Mỹ, đúng luật", [(.0, .30, OK, "ngày d < t")]),
             ("6 cột macro cũ", [(.30, 1.015, BAD, "dùng số ngày t, có sau 14:45 (hạn chế)")]),
             ("Khối ngoại trong fact sheet", [(.30, .74, BAD, "cộng dồn gồm phiên t (hạn chế)")]),
             ("BCTC, BCTN", [(.0, .30, OK, "chỉ khi ngày khả dụng ≤ t")])]
    for i, (name, seg) in enumerate(lanes):
        y = .80 - i * .118
        ax.text(-.012, y, name, ha="right", va="center", fontsize=8.5, color=INK)
        for a, b, col, t in seg:
            ax.add_patch(Rectangle((a, y - .036), b - a, .072, fc=col, ec="none", alpha=.85))
            ax.text(b + .012 if b < .6 else a + .012, y, t, va="center", fontsize=7.5, color=INK if b < .6 else "#ffffff" if col != ASS else INK, zorder=6)
    ax.add_patch(Rectangle((-.26, -.075), .035, .05, fc=OK)); ax.text(-.215, -.05, "dùng được", va="center", fontsize=7.9)
    ax.add_patch(Rectangle((.0, -.075), .035, .05, fc=ASS)); ax.text(.045, -.05, "giả định", va="center", fontsize=7.9)
    ax.add_patch(Rectangle((.2, -.075), .035, .05, fc=BAD)); ax.text(.245, -.05, "vi phạm mốc 14:45, đã ghi nhận", va="center", fontsize=7.9)
    f.savefig(f"{OUT}/p2_pit.png"); plt.close(f)


def fig_ohlcv():
    f, (a, b) = plt.subplots(1, 2, figsize=(7.4, 3.0), gridspec_kw={"width_ratios": [1.25, 1], "wspace": .3})
    names = ["Giá cao", "Giá thấp", "Giá đóng cửa", "Trần, sàn", "Giá mở cửa", "Giá tham chiếu", "Khối ngoại mua (KL)", "Khối ngoại bán (KL)", "Khối ngoại mua (GT)", "Khối ngoại bán (GT)", "Khối lượng", "Giá trị khớp"]
    v = [99.9914, 99.9840, 99.6942, 99.9063, 98.6178, 97.7214, 91.8907, 89.2040, 64.0375, 62.2694, 38.2053, 29.7963]
    o = np.argsort(v)
    a.barh([names[i] for i in o], [v[i] for i in o], color=[C["orange"] if v[i] < 70 else C["blue"] for i in o], height=.66)
    for k, i in enumerate(o):
        a.text(v[i] + 1, k, dec(v[i], 2), va="center", fontsize=7.8, color=INK)
    a.set_xlim(0, 118); a.tick_params(axis="y", labelsize=8, length=0); a.grid(axis="y", visible=False); a.set_xlabel("Tỷ lệ ô khớp hai nguồn (%)", fontsize=8.8)
    a.set_title("(a) Theo trường, 81.104 cặp dòng", fontsize=9.4, loc="left")
    y = ["2020", "2021", "2022", "2023", "2024", "2025", "2026"]; w = [90.76, 97.46, 69.15, .03, 0, 0, 1.05]
    b.bar(y, w, color=C["blue"], width=.66)
    for i, q in enumerate(w):
        b.text(i, q + 2, dec(q, 2), ha="center", fontsize=7.8, color=INK)
    b.set_ylim(0, 112); b.set_ylabel("Khối lượng khớp giữa hai nguồn (%)", fontsize=8.8); b.tick_params(axis="x", labelsize=8.2); b.grid(axis="x", visible=False)
    b.set_title("(b) Khối lượng theo năm, 80.211 cặp", fontsize=9.4, loc="left")
    f.savefig(f"{OUT}/p2_ohlcv.png"); plt.close(f)


def fig_macro():
    f, (a, b) = plt.subplots(1, 2, figsize=(7.4, 2.9), gridspec_kw={"wspace": .27})
    y = ["2020", "2021", "2022", "2023", "2024", "2025", "2026"]
    a.plot(y, [100] * 7, color=C["aqua"], lw=2, marker="o", ms=4, label="12 đặc trưng dùng")
    a.plot(y, [77.38, 74.00, 75.10, 75.10, 76.80, 57.43, 100], color=C["blue"], lw=2, marker="o", ms=4, label="Tỷ giá SBV, đúng ngày")
    a.plot(y, [77.78, 18.00, 85.94, 91.97, 100, 98.39, 98.04], color=C["orange"], lw=2, marker="o", ms=4, label="Giá xăng")
    a.set_ylim(0, 118); a.set_ylabel("Độ phủ theo phiên (%)", fontsize=8.8); a.grid(axis="x", visible=False); a.tick_params(axis="x", labelsize=8.2)
    a.legend(frameon=False, fontsize=7.4, ncol=3, loc="upper center", bbox_to_anchor=(.52, 1.02), columnspacing=.6, handlelength=1, handletextpad=.3); a.set_title("(a) Độ phủ theo năm", fontsize=9.4, loc="left")
    fold = ["2023", "2024", "2025", "2026"]
    base, c16, c12 = [.4934, .4989, .5215, .5393], [.5728, .4982, .5158, .5810], [.4924, .5626, .5258, .5890]
    x = np.arange(4)
    for i in range(4):
        b.plot([x[i], x[i]], [min(base[i], c16[i], c12[i]), max(base[i], c16[i], c12[i])], color=GRID, lw=2, zorder=1)
    b.scatter(x, base, color=MUTED, s=30, zorder=3, label="21 OHLCV")
    b.scatter(x, c16, color=C["orange"], s=30, zorder=3, label="+ 16 macro")
    b.scatter(x, c12, color=C["blue"], s=30, zorder=3, label="+ 12 macro")
    b.axhline(.5, color=INK, lw=.9, ls="--"); b.set_xticks(x); b.set_xticklabels(fold, fontsize=8.2); b.set_ylabel("AUC (mô hình đo, 2 lớp)", fontsize=8.8)
    vn_axis(b, x=False, y=True); b.grid(axis="x", visible=False); b.legend(frameon=False, fontsize=7.8, ncol=3, loc="upper center", columnspacing=.8, handlelength=1); b.set_ylim(.47, .63); b.set_yticks([.48, .50, .52, .54, .56, .58, .60, .62])
    b.set_title("(b) Giá trị dự báo theo fold", fontsize=9.4, loc="left")
    f.savefig(f"{OUT}/p2_macro.png"); plt.close(f)


def fig_bctc():
    f, (a, b) = plt.subplots(1, 2, figsize=(7.4, 2.75), gridspec_kw={"width_ratios": [1.15, 1], "wspace": .42})
    funnel(a, [("48 mã × 26 kỳ", 1248, None), ("Có trong bộ dữ liệu", 1226, None), ("Có ngày công bố dùng được", 1121, None), ("Thực dùng trong bảng train", 1110, None)], C["blue"], width=.8)
    a.set_xlim(-.78, 1.02); a.set_title("(a) Từ kỳ lý thuyết tới kỳ dùng được", fontsize=9.4, loc="left")
    n = ["Tổng tài sản", "Vốn chủ", "Doanh thu", "CFO lũy kế", "LNST", "LNST mẹ"]; v = [90.1, 82.7, 63.8, 61.9, 55.9, 39.6]
    b.barh(n[::-1], v[::-1], color=C["blue"], height=.62)
    for i, q in enumerate(v[::-1]):
        b.text(q + 1.5, i, dec(q), va="center", fontsize=8.2, color=INK, zorder=5, bbox=dict(fc="white", ec="none", pad=.6))
    b.axvline(67.4, color=C["orange"], lw=1.2, ls="--"); b.text(68.5, 5.42, "toàn bộ 67,4", fontsize=7.8, color=C["orange"], va="bottom")
    b.set_xlim(0, 105); b.tick_params(axis="y", labelsize=8.2, length=0); b.grid(axis="y", visible=False); b.set_xlabel("Ô OCR khớp Vietcap, sai lệch ≤ 2% (%)", fontsize=8.6)
    b.set_title("(b) Chất lượng OCR", fontsize=9.4, loc="left", pad=11)
    f.savefig(f"{OUT}/p2_bctc.png"); plt.close(f)


def fig_esg():
    f, (a, b) = plt.subplots(1, 2, figsize=(7.4, 2.75), gridspec_kw={"wspace": .24})
    lab = ["Ban đầu", "Bản v3.0\n(ngày ký)", "v3.1.0", "v3.1.1", "v3.2.0"]; v = [60, 225, 3, 88, 267]
    col = [GRID, "#cfccc3", C["blue"], C["blue"], C["blue"]]
    a.bar(lab, v, color=col, width=.66)
    for i, q in enumerate(v):
        a.text(i, q - 20 if q == 267 else q + 6, str(q), ha="center", fontsize=8.6, color="#ffffff" if q == 267 else INK)
    a.text(1, 262, "bị bác", ha="center", fontsize=8, color=C["orange"], weight="bold")
    a.axhline(283, color=INK, lw=.8, ls="--"); a.text(-.4, 288, "283 báo cáo", fontsize=7.8, color=MUTED)
    a.set_ylim(0, 325); a.tick_params(axis="x", labelsize=7.9); a.grid(axis="x", visible=False); a.set_ylabel("Báo cáo có ngày xác minh", fontsize=8.8)
    a.set_title("(a) Ngày công bố qua các bản", fontsize=9.4, loc="left")
    n = ["GRI", "SDGs", "NL tái\ntạo", "Kiểm kê\nKNK", "Đảm bảo\nđộc lập"]; old = [158, 180, 160, 124, 73]; new = [100, 66, 63, 54, 3]
    x = np.arange(5); b.bar(x - .19, old, .36, color="#cfccc3", label="Trước khi có căn cứ"); b.bar(x + .19, new, .36, color=C["blue"], label="Có trang và câu trích")
    for i in range(5):
        b.text(x[i] - .19, old[i] + 3, str(old[i]), ha="center", fontsize=7.7); b.text(x[i] + .19, new[i] + 3, str(new[i]), ha="center", fontsize=7.7)
    b.set_xticks(x); b.set_xticklabels(n, fontsize=7.7); b.set_ylim(0, 235); b.grid(axis="x", visible=False); b.legend(frameon=False, fontsize=7.8, loc="upper right", ncol=1); b.set_ylabel("Số báo cáo TRUE", fontsize=8.8)
    b.set_title("(b) Năm chỉ tiêu có/không", fontsize=9.4, loc="left")
    f.savefig(f"{OUT}/p2_esg.png"); plt.close(f)


def fig_news():
    f, ax = plt.subplots(figsize=(7.2, 2.9))
    funnel(ax, [("Link đã thu (theo tài liệu)", 78006, None), ("Bài sau làm sạch", 61173, None), ("Lọc năm và ≥ 600 ký tự", 39397, "loại 21.776 bằng code, trước khi gọi LLM"),
                ("Hữu ích theo LLM", 26837, "loại 12.560: 4.292 lặp giá, 4.119 quảng bá, 2.851 nhắc qua"), ("Công ty là chủ thể", 20907, None), ("Bỏ nghi nhìn trước (V2.3)", 20904, "bản đi vào ground truth")], C["blue"], width=.62, note_x=.74)
    ax.set_xlim(-.42, 1.55)
    f.savefig(f"{OUT}/p2_news.png"); plt.close(f)


def fig_news_ic():
    f, ax = plt.subplots(figsize=(7.0, 2.7))
    sig = ["Cảm xúc ròng,\n5 phiên", "Cảm xúc ròng,\nphiên t", "Tăng trưởng LN\ntrong tin, phiên t", "Tin tiêu cực,\nphiên t", "Tin pháp lý,\nphiên t"]
    d = {"5 phiên trước": ([.082, .079, .101, -.073, -.126], "#cfccc3"), "Phiên t": ([.034, .082, .095, -.080, -.077], C["blue"]), "Phiên t+1": ([.017, .025, .000, -.026, -.051], C["aqua"]), "5 phiên tới": ([.013, .032, -.016, -.026, -.062], C["orange"])}
    x = np.arange(5)
    for i, (k, (v, c)) in enumerate(d.items()):
        ax.bar(x + (i - 1.5) * .2, v, .19, color=c, label=k)
    ax.axhline(0, color=INK, lw=.8); ax.set_xticks(x); ax.set_xticklabels(sig, fontsize=8); ax.grid(axis="x", visible=False); ax.set_ylabel("IC Spearman theo ngày", fontsize=8.8); vn_axis(ax, x=False, y=True)
    ax.legend(frameon=False, fontsize=8, ncol=4, loc="upper right")
    ax.set_ylim(-.15, .15)
    f.savefig(f"{OUT}/p2_news_ic.png"); plt.close(f)


def fig_gt():
    f, ax = plt.subplots(figsize=(7.4, 3.0)); ax.set_axis_off(); ax.set_xlim(-.01, 1.01); ax.set_ylim(-.03, 1)
    top = [(.0, "Khoảng 50 cột số,\ntin, BCTC, ESG\n(bảng chụp đóng băng)", GREY_F), (.205, "7 module dữ kiện\nTB 28,8 dữ kiện/mẫu\nkhông nhìn nhãn", BLUE_F), (.41, "Tầng 1: câu tiếng Việt\nvà mức nổi bật\n(không LLM)", BLUE_F), (.615, "Bộ chọn: tối đa 6 ý\ntối đa 2 ý mỗi nhóm\n3 góc nhìn, có ý ngược", BLUE_F), (.82, "Fact sheet\ntrung vị 352 token\np99 485 token", AQUA_F)]
    for i, (x, t, c) in enumerate(top):
        box(ax, x, .62, .18, .30, t, fc=c, size=7.9)
        if i:
            arrow(ax, (x - .025, .77), (x, .77))
    box(ax, .615, .14, .18, .30, "Tầng 2: Gemini viết\n120–220 từ, 5 phần\nthêm nhãn, kịch bản", fc=ORANGE_F, size=7.9)
    box(ax, .41, .14, .18, .30, "Bộ kiểm C1–C10\nviết lần đầu 77.663\nviết lại 1.572", fc=ORANGE_F, size=7.9)
    box(ax, .205, .14, .18, .30, "Khuôn dự phòng\n441 mẫu,\nkhông làm đích", fc=GREY_F, size=7.9)
    box(ax, .0, .14, .18, .30, "Mặt nạ head 2\n79.187 / 79.676\nmẫu dùng được", fc=AQUA_F, size=7.9)
    arrow(ax, (.705, .62), (.705, .44)); arrow(ax, (.615, .29), (.59, .29)); arrow(ax, (.41, .29), (.385, .29)); arrow(ax, (.205, .29), (.18, .29))
    ax.annotate("", xy=(.09, .13), xytext=(.5, .13), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=.9, connectionstyle="arc3,rad=-.22"))
    ax.annotate("", xy=(.665, .44), xytext=(.55, .44), arrowprops=dict(arrowstyle="-|>", color=C["orange"], lw=.9, connectionstyle="arc3,rad=-.5"))
    ax.text(.60, .535, "viết lại khi trượt", fontsize=7.6, color=C["orange"], ha="center")
    f.savefig(f"{OUT}/p2_gt.png"); plt.close(f)


if __name__ == "__main__":
    for fn in (fig_arch, fig_pit, fig_ohlcv, fig_macro, fig_bctc, fig_esg, fig_news, fig_news_ic, fig_gt):
        fn()
    print(sorted(x for x in os.listdir(OUT) if x.startswith("p2_")))
