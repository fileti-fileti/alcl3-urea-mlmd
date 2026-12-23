"""g(r) of Al-N, Cl-H, O-H, Al-Al: AIMD r10_ion (dark ink, band +-2 se) and three time windows of
the 1512-atom ion run (one-hue ramp, light = early). Reported, not judged.
Usage: plot_windows.py <out.png> <aimd.csv> <w000-050.csv> <w350-400.csv> <w950-1000.csv>
"""
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PAIRS = ["Al-N", "Cl-H", "O-H", "Al-Al"]
XLIM = {"Al-N": (2.5, 8.0), "Cl-H": (1.5, 8.0), "O-H": (1.5, 8.0), "Al-Al": (3.5, 8.0)}
RAMP = ["#84b9f3", "#257de0", "#0f4a96"]           # blue steps 250, 450, 650 (time order)
LABELS = ["1512 atoms, prod 0–50 ps", "1512 atoms, prod 350–400 ps", "1512 atoms, prod 950–1000 ps"]
REF, TEXT1, TEXT2, GRID = "#191919", "#191919", "#666666", "#e6e6e6"


def read(path):
    with open(path) as f:
        cols = f.readline().strip().split(",")
    data = np.loadtxt(path, delimiter=",", skiprows=1)
    return {c: data[:, i] for i, c in enumerate(cols)}


def main(out, aimd, *wins):
    a = read(aimd)
    ws = [read(p) for p in wins]
    r = a["r_center_A"]
    fig, axes = plt.subplots(1, 4, figsize=(11, 3.4))
    for ax, p in zip(axes, PAIRS):
        g, se = a["g_" + p], a["se_" + p]
        ax.fill_between(r, g - 2 * se, g + 2 * se, color="#9c9c9c", alpha=0.25, linewidth=0)
        ax.plot(r, g, color=REF, linewidth=1.2)
        for w, c in zip(ws, RAMP):
            ax.plot(r, w["g_" + p], color=c, linewidth=1.1)
        ax.set_xlim(*XLIM[p])
        ax.set_title(p, loc="left", fontsize=9, color=TEXT1)
        ax.set_xlabel("r (Å)", fontsize=8, color=TEXT2)
        ax.grid(True, color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(TEXT2)
            ax.spines[s].set_linewidth(0.6)
        ax.tick_params(colors=TEXT2, labelcolor=TEXT2, width=0.6, labelsize=7)
    axes[0].set_ylabel("g(r)", fontsize=8, color=TEXT2)
    handles = [plt.Line2D([], [], color=REF, linewidth=1.3)] + \
        [plt.Line2D([], [], color=c, linewidth=1.3) for c in RAMP]
    fig.legend(handles, ["AIMD r10_ion (432 atoms, 5 ps; band ±2 se)"] + LABELS,
               loc="lower center", ncol=4, fontsize=7.5, frameon=False, labelcolor=TEXT1)
    fig.text(0.01, 0.99, "g(r) by time window, r = 1.0, ionic start, 333 K, warm300 "
             "(reported; rule in run_windows.sh)", fontsize=9, color=TEXT1, va="top")
    fig.tight_layout(rect=(0, 0.08, 1, 0.94))
    fig.savefig(out, dpi=200)


if __name__ == "__main__":
    main(*sys.argv[1:])
