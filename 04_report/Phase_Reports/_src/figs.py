"""Figures for the phase reports. Dev numbers come from the harmonised benchmark CSVs;
test numbers are copied from the frozen one-shot results, nothing is recomputed on test."""
import os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "..", "bench")
OUT = os.path.join(HERE, "fig")
os.makedirs(OUT, exist_ok=True)
INK, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#ffffff"
C = dict(blue="#2a78d6", orange="#eb6834", aqua="#1baf7a", yellow="#eda100", magenta="#e87ba4", green="#008300", violet="#6250d6")
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 10.5, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True, "savefig.dpi": 300, "savefig.bbox": "tight"})


def vn_axis(ax, x=True, y=False, nd=2):
    from matplotlib.ticker import FuncFormatter
    fm = FuncFormatter(lambda v, _: f"{v:.{nd}f}".replace(".", ","))
    if x: ax.xaxis.set_major_formatter(fm)
    if y: ax.yaxis.set_major_formatter(fm)


def box(ax, x, y, w, h, text, fc="#f4f3f0", ec=MUTED, size=9.5, weight="normal"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.012", fc=fc, ec=ec, lw=.9))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, color=INK, weight=weight, linespacing=1.25)


def arrow(ax, a, b, color=MUTED, style="-|>"):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle=style, color=color, lw=1.0, shrinkA=0, shrinkB=0))


def fig_pipeline():
    f, ax = plt.subplots(figsize=(7.4, 3.5)); ax.set_axis_off(); ax.set_xlim(-.01, 1.01); ax.set_ylim(0, 1)
    src = ["Giá OHLCV", "BCTC", "BCTN / ESG", "Tin tức", "Vĩ mô"]
    for i, t in enumerate(src):
        box(ax, 0, .82 - i * .19, .125, .13, t, size=8.8)
        arrow(ax, (.125, .885 - i * .19), (.17, .5))
    box(ax, .17, .36, .135, .28, "Kho dữ liệu\ntheo thời điểm", size=8.8)
    arrow(ax, (.305, .56), (.345, .72)); arrow(ax, (.305, .44), (.345, .28))
    box(ax, .345, .63, .15, .19, "Nhãn v4 và\nđặc trưng số", fc="#e8f0fb", size=8.8)
    box(ax, .345, .18, .15, .19, "Ground truth:\nfact sheet và\nlời giải thích", fc="#fdeee7", size=8.8)
    box(ax, .545, .63, .2, .19, "Head 1\nLightGBM đa kỳ hạn\n(MHQc)", fc="#e8f0fb", size=8.8)
    box(ax, .545, .18, .2, .19, "Head 2\nQwen2.5-1.5B + LoRA\n(S1872)", fc="#fdeee7", size=8.8)
    arrow(ax, (.495, .725), (.545, .725)); arrow(ax, (.495, .275), (.545, .275))
    arrow(ax, (.645, .63), (.645, .37), color=C["blue"])
    ax.text(.653, .5, "nhãn dự báo, nối qua\nfile dự đoán", fontsize=8.2, color=MUTED, va="center")
    box(ax, .84, .63, .16, .19, "Đánh giá dev\nvà test một lần", size=8.8)
    box(ax, .84, .18, .16, .19, "Kiểm chứng\nthời gian thực\n(niêm phong)", size=8.8)
    arrow(ax, (.745, .725), (.84, .725)); arrow(ax, (.745, .275), (.84, .275))
    f.savefig(f"{OUT}/pipeline.png"); plt.close(f)


def fig_lineage():
    f, ax = plt.subplots(figsize=(7.2, 3.7)); ax.set_axis_off(); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    lanes = [("Dòng A\nBản train đầu\n(khuôn tất định)", .78, ["v1\n12/10", "v2\n15/10", "v3\n15/10", "v4\n15/10", "v5\n16/10"], C["blue"]),
             ("Dòng B\nGround truth\n(LLM viết)", .47, ["v6\n17/10", "v7\n18/10", "FINAL\n18/10", "v8\n21/10", "v9\n21/10", "v10\n22/10", "v11\n22/10", "v12\n22/10"], C["orange"]),
             ("Dòng C\nGói train", .16, ["gói v1\n19/10", "gói v2\n19/10", "gói v3\n21/10", "v4\n21/10", "v4.1\n21/10", "v4.2\n22/10", "v4.3\n22/10", "v4.4\n22/10", "v4.4+ext\n26/10"], C["aqua"])]
    for name, y, items, col in lanes:
        ax.text(0, y + .045, name, fontsize=8.8, va="center", color=INK, linespacing=1.2)
        x0, x1 = .15, .985
        xs = np.linspace(x0, x1 - .075, max(len(items), 1))
        for i, (x, t) in enumerate(zip(xs, items)):
            final = t.startswith("v12") or t.startswith("v4.4\n") or t.startswith("v5")
            ax.add_patch(FancyBboxPatch((x, y), .07, .1, boxstyle="round,pad=0.003,rounding_size=0.01", fc=col if final else "#ffffff", ec=col, lw=1.0))
            ax.text(x + .035, y + .05, t, ha="center", va="center", fontsize=7.6, color="#ffffff" if final else INK, linespacing=1.15)
            if i:
                arrow(ax, (xs[i - 1] + .072, y + .05), (x - .002, y + .05), color=col)
    xb = np.linspace(.15, .91, 8); xc = np.linspace(.15, .91, 9)
    arrow(ax, (.91 + .035, .775), (xb[0] + .035, .575), color=MUTED)
    ax.text(.33, .735, "GT v6 dựng trên v5, giữ nhãn và chia tập", fontsize=8, color=MUTED, ha="center", style="italic")
    for b, c in [(2, 0), (3, 2), (4, 4), (5, 5), (6, 6), (7, 7)]:
        ax.annotate("", xy=(xc[c] + .035, .262), xytext=(xb[b] + .035, .466), arrowprops=dict(arrowstyle="-|>", color=GRID if False else "#b9b7b0", lw=.8))
    f.savefig(f"{OUT}/lineage.png"); plt.close(f)


def fig_arch():
    f, axs = plt.subplots(1, 2, figsize=(7.2, 3.1), gridspec_kw={"wspace": .04})
    a, b = axs
    for ax in axs:
        ax.set_axis_off(); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    a.text(.5, .97, "(a) Mô hình chung T1 (đã bỏ)", ha="center", fontsize=10, weight="bold")
    box(a, .03, .70, .44, .15, "11 token số\n(giá, macro, kỹ thuật...)", size=8.6)
    box(a, .53, .70, .44, .15, "Fact sheet\ntiếng Việt", size=8.6)
    arrow(a, (.25, .70), (.42, .55)); arrow(a, (.75, .70), (.58, .55))
    box(a, .2, .38, .6, .16, "Qwen2.5-1.5B + LoRA\nchuỗi dừng tại token [DECISION]", fc="#f4f3f0", size=8.6)
    arrow(a, (.35, .38), (.25, .24)); arrow(a, (.65, .38), (.75, .24))
    box(a, .03, .07, .44, .17, "Head 1: 3 lớp\n+ hồi quy excess", fc="#e8f0fb", size=8.6)
    box(a, .53, .07, .44, .17, "Head 2: viết tiếp\nlời giải thích", fc="#fdeee7", size=8.6)
    b.text(.5, .97, "(b) Hai head tách rời (chốt)", ha="center", fontsize=10, weight="bold")
    box(b, .03, .70, .44, .15, "65–79 đặc trưng số\n(bỏ ESG, BCTC số)", size=8.6)
    box(b, .53, .70, .44, .15, "Fact sheet\n+ câu kịch bản", size=8.6)
    arrow(b, (.25, .70), (.25, .56)); arrow(b, (.75, .70), (.75, .56))
    box(b, .03, .34, .44, .22, "LightGBM\n5 kỳ hạn × 5 seed\ntrain lại mỗi quý", fc="#e8f0fb", size=8.6)
    box(b, .53, .34, .44, .22, "Qwen2.5-1.5B\n+ LoRA, chỉ học chữ", fc="#fdeee7", size=8.6)
    arrow(b, (.47, .45), (.53, .45), color=C["blue"])
    arrow(b, (.25, .34), (.25, .24)); arrow(b, (.75, .34), (.75, .24))
    box(b, .03, .07, .44, .17, "Điểm xếp hạng,\nnhãn sau hiệu chỉnh", fc="#e8f0fb", size=8.6)
    box(b, .53, .07, .44, .17, "Lời giải thích\nqua bộ kiểm E3", fc="#fdeee7", size=8.6)
    f.savefig(f"{OUT}/arch.png"); plt.close(f)


LABEL = {"MHQc": "MHQc (chốt)", "MHQc_live": "MHQc_live", "MHc": "MHc", "MHX": "MHX (+83 mã)", "MHB": "MHB (2 nhị phân)", "MHS": "MHS (+ngành)", "DE_MH": "DE_MH", "E_MHQc": "E_MHQc (+PatchTST)",
         "STACK_EQ": "STACK_EQ", "Q_nt": "Q_nt", "S_nt": "S_nt", "GroupsOnly_ens5": "MLP nhóm (5 seed)", "ENS2": "ENS2", "NN_NUM": "NN_NUM", "E_Q": "E_Q", "PatchTST_ens5": "PatchTST (5 seed)",
         "NN_NEWS": "NN_NEWS (đọc tin)", "A_ob": "A_ob (mốc)", "MOM5": "Động lượng 5 phiên"}


def fig_forest():
    m = pd.read_csv(f"{B}/bench_mean.csv").sort_values("auc")
    f, ax = plt.subplots(figsize=(6.6, 4.5))
    y = np.arange(len(m))
    for i, r in enumerate(m.itertuples()):
        main = r.model in ("MHQc", "MHQc_live")
        naive = r.model == "MOM5"
        col = C["orange"] if main else (MUTED if naive else C["blue"])
        ax.plot([r.lo, r.hi], [i, i], color=col, lw=1.6 if main else 1.2, solid_capstyle="round")
        ax.scatter([r.auc], [i], s=34 if main else 22, color=col, zorder=3, edgecolor="#fff", linewidth=.6)
    ax.axvline(.5, color=INK, lw=.9, ls="--")
    ax.text(.5, len(m) - .35, "AUC = 0,5 (đoán đều)", fontsize=8.5, ha="center", color=MUTED)
    ax.set_yticks(y); ax.set_yticklabels([LABEL[k] for k in m.model], fontsize=9.3)
    ax.set_xlabel("AUC UP/DOWN trung bình 3 fold dev, KTC 95% bootstrap khối 5 phiên"); vn_axis(ax)
    ax.grid(axis="y", visible=False); ax.tick_params(axis="y", length=0)
    f.savefig(f"{OUT}/forest.png"); plt.close(f)


def fig_devtest():
    # dev = mean of the 3 logged folds; test = one-shot results as recorded on the freeze date
    d = [("MHQc", .5612, .52017, .49663, .54354), ("MHc", .5602, .52165, .49664, .54520), ("S_nt", .5464, .51801, .49225, .54190), ("Q_nt", .5469, .50588, .48134, .52908), ("A_ob", .5343, .50790, .48276, .53429)]
    f, ax = plt.subplots(figsize=(6.2, 2.6))
    for i, (n, dv, t, lo, hi) in enumerate(d[::-1]):
        ax.plot([lo, hi], [i, i], color=C["orange"], lw=1.2, alpha=.65, solid_capstyle="round")
        ax.plot([t, dv], [i, i], color="#b9b7b0", lw=1, ls=":")
        ax.scatter([t], [i], color=C["orange"], s=30, zorder=3, label="Test (một lần)" if i == 0 else None)
        ax.scatter([dv], [i], color=C["blue"], s=30, zorder=3, label="Dev (TB 3 fold)" if i == 0 else None)
    ax.axvline(.5, color=INK, lw=.9, ls="--")
    ax.set_yticks(range(5)); ax.set_yticklabels([x[0] for x in d[::-1]]); ax.grid(axis="y", visible=False); ax.tick_params(axis="y", length=0)
    ax.set_xlabel("AUC UP/DOWN"); vn_axis(ax); ax.legend(frameon=False, fontsize=9, loc="lower right", ncol=1)
    f.savefig(f"{OUT}/devtest.png"); plt.close(f)


def fig_quarter():
    q = ["2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3"]
    a = [.50517, .49607, .55985, .52293, .52019]; b = [.47109, .47787, .56178, .49554, .53838]
    f, ax = plt.subplots(figsize=(5.6, 2.5))
    ax.plot(q, a, color=C["blue"], lw=2, marker="o", ms=5, label="MHQc"); ax.plot(q, b, color=C["orange"], lw=2, marker="o", ms=5, label="A_ob")
    ax.axhline(.5, color=INK, lw=.9, ls="--"); ax.set_ylabel("AUC UP/DOWN"); vn_axis(ax, x=False, y=True); ax.grid(axis="x", visible=False); ax.legend(frameon=False, fontsize=9, ncol=2, loc="upper left")
    f.savefig(f"{OUT}/quarter.png"); plt.close(f)


def fig_selective():
    keep = [100, 80, 60, 40, 20]
    d = {"2023": ([.564, .571, .574, .577, .574], C["blue"]), "2024": ([.545, .553, .563, .578, .604], C["orange"]), "2025H1": ([.575, .581, .588, .597, .605], C["aqua"])}
    f, ax = plt.subplots(figsize=(5.6, 2.7))
    for lab, (v, col) in d.items():
        ax.plot(keep, v, color=col, lw=2, marker="o", ms=5, label=lab)
    ax.invert_xaxis(); ax.set_xlabel("Tỷ lệ mã được giữ mỗi phiên (%)"); ax.set_ylabel("AUC UP/DOWN")
    vn_axis(ax, x=False, y=True, nd=2); ax.grid(axis="x", visible=False); ax.legend(frameon=False, fontsize=9, ncol=3, loc="upper left")
    f.savefig(f"{OUT}/selective.png"); plt.close(f)


def fig_ladder():
    st = [234, 468, 702, 936, 1170, 1404, 1638, 1872]
    d = {"Qwen2.5-1.5B (bảng v4.4)": ([.4318, .3977, .3803, .3686, .3605, .3546, .3517, .3505], C["blue"]),
         "Qwen2.5-3B (bảng v4.1)": ([.4236, .3943, .3792, .3656, .3563, .3508, .3473, .3462], C["orange"]),
         "Qwen2.5-7B 4-bit (bảng v4.1)": ([.4017, .3772, .3639, .3518, .3442, .3372, .3336, .3333], C["aqua"])}
    f, ax = plt.subplots(figsize=(5.6, 2.7))
    for k, (v, c) in d.items():
        ax.plot(st, v, color=c, lw=2, marker="o", ms=4, label=k)
    ax.set_xlabel("Bước huấn luyện"); ax.set_ylabel("Mất mát ngôn ngữ trên inner"); vn_axis(ax, x=False, y=True); ax.grid(axis="x", visible=False); ax.legend(frameon=False, fontsize=9)
    f.savefig(f"{OUT}/ladder.png"); plt.close(f)


if __name__ == "__main__":
    fig_pipeline(); fig_lineage(); fig_arch(); fig_forest(); fig_devtest(); fig_quarter(); fig_selective(); fig_ladder()
    print(sorted(os.listdir(OUT)))
