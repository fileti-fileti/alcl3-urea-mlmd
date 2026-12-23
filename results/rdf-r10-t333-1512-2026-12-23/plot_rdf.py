"""g(r) of the 10 pairs: AIMD r10_ion (333 K, 432 atoms, 5 ps; band = +-2 se), warm300 1512 atoms
(ion, prod 350-1000 ps) and warm300 432 atoms (mean of the 3 ID-3 replicas of r10_ion, 5 ps each).
Reported, not judged (the rule is in run_rdf.sh). Usage: plot_rdf.py <out.png> <aimd.csv>
<mlmd1512.csv> <mlmd432_s1.csv> <mlmd432_s2.csv> <mlmd432_s3.csv>
"""
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PAIRS = ["Al-Cl", "Al-O", "Al-N", "Al-Al", "Cl-Cl", "Cl-H", "O-H", "C-O", "C-N", "N-H"]
C_AIMD, C_1512, C_432 = "#257de0", "#f47230", "#00b894"      # categorical slots 1-3
TEXT1, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"


def read(path):
    with open(path) as f:
        cols = f.readline().strip().split(",")
    data = np.loadtxt(path, delimiter=",", skiprows=1)
    return {c: data[:, i] for i, c in enumerate(cols)}


def main(out, aimd, m1512, *m432):
    a, b = read(aimd), read(m1512)
    cs = [read(p) for p in m432]
    r = a["r_center_A"]
    fig, axes = plt.subplots(2, 5, figsize=(11, 4.8))
    for ax, p in zip(axes.ravel(), PAIRS):
        g, se = a["g_" + p], a["se_" + p]
        ax.fill_between(r, g - 2 * se, g + 2 * se, color=C_AIMD, alpha=0.18, linewidth=0)
        ax.plot(r, g, color=C_AIMD, linewidth=1.3)
        ax.plot(r, np.mean([c["g_" + p] for c in cs], axis=0), color=C_432, linewidth=1.0)
        ax.plot(r, b["g_" + p], color=C_1512, linewidth=1.0)
        ax.set_xlim(0.8, 8.0)
        ax.set_title(p, loc="left", fontsize=9, color=TEXT1)
        ax.grid(True, color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(TEXT2)
            ax.spines[s].set_linewidth(0.6)
        ax.tick_params(colors=TEXT2, labelcolor=TEXT2, width=0.6, labelsize=7)
    for ax in axes[1]:
        ax.set_xlabel("r (Å)", fontsize=8, color=TEXT2)
    for ax in axes[:, 0]:
        ax.set_ylabel("g(r)", fontsize=8, color=TEXT2)
    handles = [plt.Line2D([], [], color=C_AIMD, linewidth=1.3),
               plt.Line2D([], [], color=C_1512, linewidth=1.3),
               plt.Line2D([], [], color=C_432, linewidth=1.3)]
    fig.legend(handles, ["AIMD r10_ion (432 atoms, 5 ps; band ±2 se)",
                         "warm300, 1512 atoms (ion, prod 350–1000 ps)",
                         "warm300, 432 atoms (mean of 3 replicas, 5 ps each)"],
               loc="lower center", ncol=3, fontsize=8, frameon=False, labelcolor=TEXT1)
    fig.text(0.01, 0.99, "g(r), r = 1.0, ionic start, 333 K (reported; rule in run_rdf.sh)",
             fontsize=9, color=TEXT1, va="top")
    fig.tight_layout(rect=(0, 0.06, 1, 0.96))
    fig.savefig(out, dpi=200)


if __name__ == "__main__":
    main(*sys.argv[1:])
