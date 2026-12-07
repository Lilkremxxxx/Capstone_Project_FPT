"""Static white-background picture of VIC's links in the merged graph (view date 02/12/2026), for the thesis and slides.
Edges and counts are copied from VIC_duong_di.md (section "Ngày xem 2026-12-02")."""
import math, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = sys.argv[1] if len(sys.argv) > 1 else "vic_ego_static.png"

COL = {"own": "#1f4e79", "credit": "#c55a11", "coop": "#2e7d32", "rp": "#7f7f7f"}
LABEL = {"own": "Ownership (statement notes)", "credit": "Credit (annual reports)",
         "coop": "Cooperation or deal (news)", "rp": "Related party (statement notes)"}

# ticker: (angle deg, kind, evidence count, edge text)
listed = {
    "VHM": (160, "own", 38, "subsidiary 72.07%"),
    "VRE": (186, "own", 15, "associate 18.82%"),
    "SSI": (135, "credit", 1, ""), "HDB": (112, "credit", 2, ""), "VPB": (89, "credit", 3, ""),
    "TCB": (66, "credit", 5, ""), "CTG": (43, "credit", 3, ""), "BID": (20, "credit", 3, ""),
    "VCB": (-3, "credit", 3, ""), "MBB": (-26, "credit", 3, ""),
    "FPT": (-52, "coop", 2, ""), "POW": (-78, "coop", 2, ""), "STB": (-104, "coop", 1, ""),
}
unlisted = {"Vinpearl": (214, 1.3), "VinFast Trading": (238, 1.07)}   # Vinpearl pushed out so the VRE–VinFast dash does not cross it

fig, ax = plt.subplots(figsize=(5.6, 6.6), dpi=200)
fig.patch.set_facecolor("white"); ax.set_facecolor("white")
R = 3.0
pos = {"VIC": (0, 0)}
for t, (a, *_ ) in listed.items():
    pos[t] = (R * math.cos(math.radians(a)), R * math.sin(math.radians(a)))
for t, (a, r) in unlisted.items():
    pos[t] = (R * r * math.cos(math.radians(a)), R * r * math.sin(math.radians(a)))

def edge(a, b, kind, w, style="-"):
    (x1, y1), (x2, y2) = pos[a], pos[b]
    ax.plot([x1, x2], [y1, y2], style, color=COL[kind], lw=w, zorder=1, solid_capstyle="round")

for t, (ang, kind, n, txt) in listed.items():
    edge("VIC", t, kind, 1.2 + 0.18 * n)
    if txt:
        mx, my = pos[t][0] * 0.52, pos[t][1] * 0.52   # VHM label shifted off its thick line and node
        ax.text(mx + (0.45 if t == 'VHM' else 0), my + (0.42 if t == 'VHM' else 0.18), txt, ha="center", va="bottom", fontsize=8.5, color=COL[kind],
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"), zorder=3)
for t in unlisted:
    edge("VIC", t, "own", 1.6)
    edge("VRE", t, "rp", 1.2, "--")

def node(t, fc, ec, size, fs, color="black", bold=True):
    x, y = pos[t]
    ax.add_patch(plt.Circle((x, y), size, fc=fc, ec=ec, lw=1.6, zorder=4))
    ax.text(x, y, t.replace(" ", "\n"), ha="center", va="center", fontsize=fs, color=color, weight="bold" if bold else "normal", zorder=5)

node("VIC", "#1f4e79", "#1f4e79", 0.55, 13, "white")
for t, (_, kind, _, _) in listed.items():
    node(t, "white", COL[kind], 0.42, 10)
for t in unlisted:
    node(t, "#f2f2f2", "#7f7f7f", 0.5, 7.5, bold=False)

handles = []
for k in COL:
    if k == "rp":
        line_style = "--"
    else:
        line_style = "-"
    handles.append(plt.Line2D([], [], color=COL[k], lw=3, ls=line_style, label=LABEL[k]))
handles += [plt.Line2D([], [], marker="o", ls="", mfc="white", mec="black", ms=9, label="Listed stock in the 48"),
            plt.Line2D([], [], marker="o", ls="", mfc="#f2f2f2", mec="#7f7f7f", ms=9, label="Unlisted company")]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.03), ncol=2, frameon=False, fontsize=9.5, columnspacing=1.0, handlelength=1.6)
# view date and 24-month rule are stated in the thesis text and caption
ax.set_xlim(-4.0, 3.8); ax.set_ylim(-3.9, 3.8); ax.set_aspect("equal"); ax.axis("off")
fig.savefig(OUT, bbox_inches="tight", facecolor="white")
print("wrote", OUT)
