"""Figures for the Phase 1 report: proposed architecture, papers per year and theme, topic timeline."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from figs import box, arrow, C, INK, MUTED, GRID, OUT
from p1_data import P, THEMES


def fig_arch():
    f, ax = plt.subplots(figsize=(7.4, 3.9)); ax.set_axis_off(); ax.set_xlim(-.01, 1.01); ax.set_ylim(0, 1)
    src = [("Chuỗi số\nOHLCV, vĩ mô", "Patch 60 phiên,\nchiếu 50 → 1.536", "#e8f0fb"),
           ("Báo cáo doanh nghiệp\nBCTC, BCTN, ESG", "Chỉ tiêu: tên, giá trị,\ntuổi, mặt nạ thiếu", "#fdeee7"),
           ("Tin tức có mã nguồn\nvà thời điểm", "Tokenizer Qwen\ncho văn bản", "#e9f7f1")]
    for i, (a, b, c) in enumerate(src):
        y = .72 - i * .31
        box(ax, 0, y, .185, .2, a, fc=c, size=7.8)
        box(ax, .215, y, .165, .2, b, size=7.8)
        arrow(ax, (.185, y + .1), (.215, y + .1)); arrow(ax, (.38, y + .1), (.415, .5))
    box(ax, .415, .22, .115, .56, "Chuỗi ghép\n\n[patch giá\n| chỉ tiêu\n| văn bản\n| DECISION]", size=7.8)
    arrow(ax, (.53, .5), (.56, .5))
    box(ax, .56, .32, .13, .36, "Qwen2.5-1.5B\ndecoder-only\ndùng chung\n\nQLoRA 4-bit", fc="#f4f3f0", size=8, weight="bold")
    arrow(ax, (.625, .68), (.625, .79)); arrow(ax, (.625, .32), (.625, .21))
    box(ax, .56, .79, .215, .17, "Nhánh dự báo\nMLP đọc DECISION\n→ P(UP), loss BCE", fc="#e8f0fb", size=7.8)
    box(ax, .56, .04, .215, .17, "Nhánh giải trình\nLM head, sinh từng token\nloss cross-entropy", fc="#fdeee7", size=7.8)
    arrow(ax, (.735, .79), (.735, .21), color=C["blue"])
    ax.text(.745, .5, "nhãn\nUP/DOWN\nthêm vào\nprompt", fontsize=7.6, color=MUTED, va="center")
    box(ax, .84, .04, .16, .17, "Bộ kiểm chứng\nsau sinh\n(có thể từ chối)", size=7.8)
    arrow(ax, (.775, .125), (.84, .125))
    ax.text(.92, .26, "chỉ đánh giá, chặn đầu ra\nkhông truyền gradient", fontsize=7.4, color=MUTED, ha="center", style="italic")
    f.savefig(f"{OUT}/p1_arch.png"); plt.close(f)


def fig_themes():
    years = list(range(2021, 2027))
    col = dict(A=C["blue"], B=C["aqua"], C=C["yellow"], D=C["orange"], E=C["magenta"], F=C["violet"])
    f, ax = plt.subplots(figsize=(6.4, 2.9))
    base = [0] * len(years)
    for k, name in THEMES.items():
        v = [sum(1 for p in P.values() if p[3] == k and p[1] == y) for y in years]
        n = sum(v)
        ax.bar(years, v, bottom=base, color=col[k], width=.62, edgecolor="#ffffff", linewidth=.6, label=f"{name} ({n})")
        for x, h, b in zip(years, v, base):
            if h >= 2:
                ax.text(x, b + h / 2, str(h), ha="center", va="center", fontsize=8.2, color="#ffffff")
        base = [a + b for a, b in zip(base, v)]
    for x, t in zip(years, base):
        ax.text(x, t + .4, str(t), ha="center", fontsize=9, color=INK, weight="bold")
    ax.set_ylabel("Số bài"); ax.set_xticks(years); ax.set_ylim(0, max(base) + 2.5); ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, fontsize=8.2, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    f.savefig(f"{OUT}/p1_themes.png"); plt.close(f)


def fig_timeline():
    ev = [("17/09", "Phiếu đọc\n48 bài", 0), ("06/10", "Đề xuất\nbản đầu", 0), ("12/10", "Đề xuất\nbản chính", 0), ("13/10", "Bản nháp\ndata paper", 3),
          ("14–16/10", "BCTC số:\n0/22 qua cổng", 1), ("19/10", "Bỏ LLM lớn,\nthi tuyển\nbộ mã hóa", 1), ("21/10", "Nhãn v4,\ntách hai head", 2), ("22/10", "Bắt đầu chạy\nthời gian thực", 3),
          ("25/10", "Head 1\ntest một lần", 3), ("27/10", "Head 2\ntest một lần", 3), ("28/10", "Chỉ giữ dự\nđoán so với\nthị trường", 2), ("31/10", "Chốt số\nbáo cáo", 0)]
    col = {0: C["blue"], 1: C["orange"], 2: C["violet"], 3: C["aqua"]}
    f, ax = plt.subplots(figsize=(7.4, 2.9)); ax.set_axis_off(); ax.set_xlim(-.4, len(ev) - .6); ax.set_ylim(-1.5, 1.5)
    ax.plot([-.3, len(ev) - .7], [0, 0], color=MUTED, lw=1.2)
    for i, (d, t, g) in enumerate(ev):
        s = 1 if i % 2 == 0 else -1
        ax.plot([i, i], [0, s * .32], color=col[g], lw=1)
        ax.scatter([i], [0], s=26, color=col[g], zorder=3)
        ax.text(i, s * .38, d, ha="center", va="bottom" if s > 0 else "top", fontsize=8.4, weight="bold", color=INK)
        ax.text(i, s * .62, t, ha="center", va="bottom" if s > 0 else "top", fontsize=7.8, color=INK, linespacing=1.15)
    for i, (lab, g) in enumerate((("Đề tài", 0), ("Dữ liệu", 1), ("Đổi hướng", 2), ("Công bố, đánh giá", 3))):
        ax.scatter([.0 + i * 2.6], [-1.42], s=22, color=col[g]); ax.text(.14 + i * 2.6, -1.42, lab, fontsize=8, va="center", color=MUTED)
    f.savefig(f"{OUT}/p1_timeline.png"); plt.close(f)


if __name__ == "__main__":
    fig_arch(); fig_themes(); fig_timeline()
