"""Build the CS541 report figures from the frozen corpus and the re-run CV scores.

Every number drawn here comes from CORPUS_FROZEN_V2.csv, OOF_SCORES.npz or the
CSVs written beside this script. Nothing is illustrative or simulated.

Palette (validated with the dataviz validator, light surface, categorical):
  #0A8F84 teal   scaffold holdout
  #A76311 orange source-document holdout, leak-free components
  #E0A961 light  canonical-document holdout (the leaky variant) - hatched and
                 directly labelled, which is the relief the contrast WARN requires
grays are context only.
"""
import numpy as np, pandas as pd
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from pathlib import Path
from sklearn.metrics import average_precision_score

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "output"
HERE.mkdir(exist_ok=True)
FIG = HERE / "fig"; FIG.mkdir(exist_ok=True)
FRZ = Path(__file__).resolve().parents[1] / "data"

TEAL, ORANGE, LORANGE = "#0A8F84", "#A76311", "#E0A961"
GRID, TRAIN, INK, INK2 = "#d8dadb", "#e7e9ea", "#191919", "#5c5c5c"
COL, FULL = 3.03, 6.31

mpl.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Nimbus Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 7.4, "axes.labelsize": 7.4, "axes.titlesize": 7.8,
    "xtick.labelsize": 6.9, "ytick.labelsize": 6.9, "legend.fontsize": 6.9,
    "axes.edgecolor": "#9a9a9a", "axes.linewidth": .5,
    "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.labelcolor": INK, "xtick.major.width": .5, "ytick.major.width": .5,
    "xtick.major.size": 2.2, "ytick.major.size": 2.2,
    "legend.frameon": False, "pdf.fonttype": 42, "savefig.bbox": "tight",
    "savefig.pad_inches": .01,
})

def bare(ax, keep=("left", "bottom")):
    for s, sp in ax.spines.items():
        sp.set_visible(s in keep)

# ---------------------------------------------------------------- data
Z = np.load(HERE / "OOF_SCORES.npz")
y, conf = Z["y"], Z["conf"].astype(bool)
G_scaf, G_comp, G_doc = Z["G_scaf"], Z["G_comp"], Z["G_doc"]
AP = pd.read_csv(HERE / "AP_WITH_INTERVALS.csv")
PS = pd.read_csv(HERE / "PER_SEED_AP.csv")
PK = pd.read_csv(HERE / "PRECISION_AT_K.csv", index_col=0)
LK = pd.read_csv(HERE / "LEAKAGE_DIAGNOSTIC.csv")
RAND = np.load(HERE / "random_ap.npy")
BASE = y[conf].mean()
RAND_AP = RAND.mean()

SCH = {"scaf": "Murcko scaffold", "doc": "canonical document (previous)",
       "comp": "document component (leak-free)"}
def ap(scheme, block):
    r = AP[(AP.scheme == SCH[scheme]) & (AP.block == block)].iloc[0]
    return r.AP, r.boot_lo, r.boot_hi
def leak(name):
    return LK[LK.scheme == name].pct_test_with_shared_document_in_train.iloc[0]
LEAK = {"scaf": leak("Murcko scaffold"), "doc": leak("canonical document"),
        "comp": leak("document component")}

# ================================================================ FIG 1
# What each rule calls "new", drawn on all 995 eligible compounds.
idx = np.arange(len(y))
order = np.lexsort((G_scaf[idx], G_comp[idx]))
ordered = idx[order]
m = len(ordered)

def foldvec(G, seed=0):
    r = np.random.default_rng(1000 + seed)
    uq = np.array(sorted(set(G))); r.shuffle(uq)
    asg = {v: k % 5 for k, v in enumerate(uq)}
    return np.array([asg[v] for v in G])

fig = plt.figure(figsize=(FULL, 1.98))
gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, .66], wspace=.30,
                      left=.045, right=.995, top=.80, bottom=.20)

for j, (G, title, c) in enumerate([
        (G_scaf, "Scaffold folds", TEAL),
        (G_comp, "Linked-paper folds", ORANGE)]):
    ax = fig.add_subplot(gs[0, j])
    fv = foldvec(G)[ordered]
    M = np.zeros((5, m), int)
    for f in range(5):
        M[f, fv == f] = 1
    ax.imshow(M, aspect="auto", interpolation="nearest",
              cmap=ListedColormap([TRAIN, c]), vmin=0, vmax=1)
    # source-component boundaries
    bounds = np.flatnonzero(np.diff(G_comp[ordered]) != 0) + .5
    for b in bounds:
        ax.axvline(b, color="#fbfbfb", lw=.28)
    ax.set_title(title, fontsize=7.8, pad=4, color=INK)
    ax.set_yticks(range(5), [str(i) for i in range(1, 6)])
    ax.set_xticks([0, 250, 500, 750, m - 1], ["1", "250", "500", "750", str(m)])
    ax.tick_params(length=0)
    bare(ax, ())
    if j == 0:
        ax.set_ylabel("Test fold", fontsize=7.4)
    ax.set_xlabel("Compounds ordered by linked-paper group", fontsize=6.9,
                  labelpad=2, color=INK2)
    ax.legend(handles=[Patch(facecolor=TRAIN, label="in training"),
                       Patch(facecolor=c, label="held out")],
              loc="upper left", bbox_to_anchor=(0, -.30), ncol=2, fontsize=6.6,
              handlelength=.9, handleheight=.75, borderpad=0, labelspacing=.2,
              columnspacing=.9, handletextpad=.4)

ax = fig.add_subplot(gs[0, 2])
names = ["Scaffold", "Assigned\npaper", "Linked\npapers"]
vals = [LEAK["scaf"], LEAK["doc"], LEAK["comp"]]
cols = [TEAL, LORANGE, ORANGE]
hat = ["", "///", ""]
ypos = np.arange(3)[::-1]
for yy, v, c, h in zip(ypos, vals, cols, hat):
    ax.barh(yy, v, height=.56, color=c, hatch=h, edgecolor="white", linewidth=.7)
    ax.text(v + 2.5, yy, "%.1f%%" % v, va="center", ha="left",
            fontsize=7.2, color=INK)
ax.set_yticks(ypos, names, fontsize=6.9)
ax.set_xlim(0, 104)
ax.set_xticks([0, 50, 100], ["0", "50", "100"])
ax.set_xlabel("Scored test compounds sharing a paper\nwith training (%)",
              fontsize=6.9, labelpad=2, color=INK2)
ax.set_title("Shared-paper overlap", fontsize=7.8, pad=4, color=INK)
ax.tick_params(length=0)
bare(ax, ())
ax.grid(axis="x", color=GRID, lw=.4, zorder=0)
ax.set_axisbelow(True)
fig.savefig(FIG / "fig1_rules.pdf"); fig.savefig(FIG / "fig1_rules.png", dpi=320)
plt.close(fig)
print("fig1 ok")

# ================================================================ FIG 2
# Grouping outcomes: the AP ladder, overlap association, and shortlist.
fig = plt.figure(figsize=(FULL, 2.02))
gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.12], wspace=.30,
                      left=.055, right=.995, top=.90, bottom=.265)
keys, lab = ["scaf", "doc", "comp"], ["Scaffold", "Assigned\npaper", "Linked\npapers"]
cols, hat = [TEAL, LORANGE, ORANGE], ["", "///", ""]

# (a) the ladder
ax = fig.add_subplot(gs[0, 0])
for i, (k, c, h) in enumerate(zip(keys, cols, hat)):
    a, lo, hi = ap(k, "ECFP4")
    ax.bar(i, a, width=.58, color=c, hatch=h, edgecolor="white", linewidth=.8, zorder=3)
    ax.vlines(i, lo, hi, color=INK, lw=.9, zorder=5)
    ax.hlines([lo, hi], i - .10, i + .10, color=INK, lw=.9, zorder=5)
    ax.text(i, hi + .03, "%.3f" % a, ha="center", fontsize=7.4, color=INK, zorder=6)
    pts = PS[(PS.scheme == SCH[k]) & (PS.block == "ECFP4") &
             (PS.view == "confident only")].AP.to_numpy()
    ax.scatter(np.full(len(pts), i) + np.linspace(-.18, .18, len(pts)), pts,
               s=2.4, color="white", edgecolor=INK2, linewidth=.3, zorder=6)
ax.axhline(RAND_AP, color=INK2, lw=.8, ls=(0, (3.2, 2.2)), zorder=2)
ax.annotate("Random mean: %.3f" % RAND_AP, xy=(1.5, RAND_AP), xytext=(1.5, .66),
            ha="center", fontsize=6.6, color=INK2,
            arrowprops=dict(arrowstyle="-", lw=.5, color=INK2, shrinkA=3, shrinkB=1))
ax.set_xticks(range(3), lab); ax.set_ylim(0, 1.06)
ax.set_yticks(np.arange(0, 1.01, .25))
ax.set_ylabel("Average precision", fontsize=7.4)
ax.set_title("(a)  AP by validation split", fontsize=7.6, pad=4, color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=.4, zorder=0); ax.set_axisbelow(True)
bare(ax); ax.tick_params(axis="x", length=0)

# (b) association across the three groupings
ax = fig.add_subplot(gs[0, 1])
xs = [LEAK["comp"], LEAK["doc"], LEAK["scaf"]]
styles = {"ECFP4": ("-", "o", INK, 8), "ErG": ((0, (4, 1.8)), "s", INK2, -12),
          "physchem6": ((0, (1.3, 1.6)), "^", "#8d8d8d", -12)}
for blk, (ls, mk, c, dy) in styles.items():
    ysv = [ap("comp", blk)[0], ap("doc", blk)[0], ap("scaf", blk)[0]]
    for xx, yy, cc in zip(xs, ysv, [ORANGE, LORANGE, TEAL]):
        ax.scatter([xx], [yy], s=21, color=cc, edgecolor="white",
                   linewidth=.8, marker=mk, zorder=4)
    display_name = "six descriptors" if blk == "physchem6" else blk
    ax.annotate(display_name, (xs[-1], ysv[-1]), textcoords="offset points", xytext=(-5, dy),
                ha="right", fontsize=6.8, color=INK, zorder=7,
                bbox=dict(boxstyle="square,pad=.08", fc="white", ec="none", alpha=.9))
ax.axhspan(np.percentile(RAND, 2.5), np.percentile(RAND, 97.5), color=GRID, alpha=.9, zorder=1)
ax.text(2, np.percentile(RAND, 97.5) + .02, "Random 95% range", fontsize=6.6, color=INK2)
ax.set_xlim(-7, 97); ax.set_ylim(0, 1.0)
ax.set_xticks([LEAK["comp"], LEAK["doc"], LEAK["scaf"]],
              ["0.0", "24.3", "86.2"])
ax.tick_params(axis="x", labelsize=6.2)
ax.set_xlabel("Scored test compounds sharing a paper\nwith training (%)",
              fontsize=6.9, labelpad=1, color=INK2)
ax.set_title("(b)  AP versus paper overlap", fontsize=7.6, pad=4, color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=.4, zorder=0); ax.set_axisbelow(True)
bare(ax)

# (c) precision at k
ax = fig.add_subplot(gs[0, 2])
kk = PK.index.to_numpy()
for k, c in [("scaf", TEAL), ("comp", ORANGE)]:
    ax.plot(kk, PK["%s|ECFP4" % SCH[k]].to_numpy(), color=c, lw=1.4, zorder=4)
ax.plot(kk, PK["random|random"].to_numpy(), color=INK2, lw=.9, ls=(0, (3.2, 2.2)), zorder=3)
ax.axvline(20, color="#bcbfc0", lw=.6, zorder=2)
for k, c in [("scaf", TEAL), ("comp", ORANGE)]:
    v = PK["%s|ECFP4" % SCH[k]].loc[20]
    ax.scatter([20], [v], s=15, color=c, edgecolor="white", linewidth=.8, zorder=6)
    ax.annotate(("%.2f" if k == "scaf" else "%.3f") % v, (20, v), textcoords="offset points", xytext=(5, 4),
                fontsize=6.9, color=c)
ax.annotate("scaffold holdout", (8, PK["%s|ECFP4" % SCH["scaf"]].loc[8]),
            textcoords="offset points", xytext=(0, -11), fontsize=6.8, color=TEAL)
ax.annotate("linked-paper holdout", (34, PK["%s|ECFP4" % SCH["comp"]].loc[34]),
            textcoords="offset points", xytext=(4, 12), ha="center", fontsize=6.8, color=ORANGE)
ax.annotate("random ranking", (45, PK["random|random"].loc[45]), textcoords="offset points",
            xytext=(0, 5), ha="center", fontsize=6.6, color=INK2)
ax.text(21.3, .60, "top 20", fontsize=6.5, color=INK2, va="center")
ax.set_xlim(1, 50); ax.set_ylim(0, 1.09)
ax.set_yticks(np.arange(0, 1.01, .25))
ax.set_xlabel("Rank cutoff (k)", fontsize=7.0, labelpad=1)
ax.set_ylabel("Precision at k", fontsize=7.4)
ax.set_title("(c)  Top-k precision", fontsize=7.6, pad=4, color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=.4, zorder=0); ax.set_axisbelow(True)
bare(ax)
fig.savefig(FIG / "fig2_result.pdf"); fig.savefig(FIG / "fig2_result.png", dpi=320)
plt.close(fig)
print("fig2 ok")

# ================================================================ FIG 3
# The decision the two rules disagree about: is ECFP4 better than ErG?
FT = pd.read_csv(HERE / "FLIP_TEST.csv")
fig, ax = plt.subplots(figsize=(COL, 1.52))
rows = [("Murcko scaffold", "Scaffold", TEAL),
        ("canonical document (previous)", "Assigned\npaper", LORANGE),
        ("document component (leak-free)", "Linked\npapers", ORANGE)]
for i, (key, name, c) in enumerate(rows):
    r = FT[FT.scheme == key].iloc[0]
    yv = 2 - i
    ax.hlines(yv, r.lo, r.hi, color=c, lw=2.0, zorder=4)
    ax.vlines([r.lo, r.hi], yv - .13, yv + .13, color=c, lw=1.1, zorder=4)
    ax.scatter([r.mean_diff], [yv], s=26, color=c, edgecolor="white",
               linewidth=.9, zorder=6)
    ax.text(r.hi + .008, yv, "%+.3f" % r.mean_diff, va="center", ha="left",
            fontsize=6.8, color=INK)
ax.axvline(0, color=INK2, lw=.8, zorder=2)
ax.text(0, 2.62, "zero difference", ha="center", fontsize=6.5, color=INK2)
ax.set_yticks([2, 1, 0], [r[1] for r in rows], fontsize=6.9)
ax.set_ylim(-.62, 2.78)
ax.set_xlim(-.17, .20)
ax.set_xticks([-.1, 0, .1], ["-0.10", "0", "+0.10"])
ax.set_xlabel("AP difference: ECFP4 minus ErG", fontsize=7.0, labelpad=1)
ax.tick_params(axis="y", length=0)
ax.grid(axis="x", color=GRID, lw=.4, zorder=0); ax.set_axisbelow(True)
bare(ax, ("bottom",))
fig.savefig(FIG / "fig3_decision.pdf"); fig.savefig(FIG / "fig3_decision.png", dpi=320)
plt.close(fig)
print("fig3 ok")

print("\nfigures in", FIG)
