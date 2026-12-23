"""log-log MSD per element, one panel per start, with a slope-1 guide. Reported, not judged.
Usage: plot_msd.py <out.png> <ion.csv> <reag.csv>
"""
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ELEMENTS = ["Al", "Cl", "C", "N", "O", "H"]
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
TEXT1, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
TITLES = ["ion (ionic), prod 350–1000 ps", "reag (molecular), prod 500–1000 ps"]


def read(path):
    data = np.loadtxt(path, delimiter=",", skiprows=1)
    with open(path) as f:
        cols = f.readline().strip().split(",")
    return {c: data[:, i] for i, c in enumerate(cols)}


def main(out, *csvs):
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
    for ax, path, title in zip(axes, csvs, TITLES):
        d = read(path)
        t = d["tau_ps"]
        for e, c in zip(ELEMENTS, SLOTS):
            ax.loglog(t, d[e], color=c, linewidth=1.4)
        ypos, last = {}, None                            # end labels, at least x1.15 apart
        for e in sorted(ELEMENTS, key=lambda k: d[k][-1]):
            y = d[e][-1] if last is None else max(d[e][-1], last * 1.15)
            ypos[e] = last = y
        for e in ELEMENTS:
            ax.text(t[-1] * 1.08, ypos[e], e, va="center", fontsize=7.5, color=TEXT1)
        ref = d["Al"][-1] * (t / t[-1])
        ax.loglog(t, ref, color=TEXT2, linewidth=0.8)
        ax.text(t[len(t) // 3], ref[len(t) // 3] * 0.55, "slope 1", fontsize=7, color=TEXT2)
        ax.set_xlim(t[0] * 0.8, t[-1] * 1.6)
        ax.set_title(title, loc="left", fontsize=9, color=TEXT1)
        ax.set_xlabel("τ (ps)", fontsize=8, color=TEXT2)
        ax.grid(True, which="major", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(TEXT2)
            ax.spines[s].set_linewidth(0.6)
        ax.tick_params(colors=TEXT2, labelcolor=TEXT2, width=0.6, labelsize=7, which="both")
    axes[0].set_ylabel("MSD (Å²)", fontsize=8, color=TEXT2)
    fig.text(0.01, 0.99, "MSD per element, r = 1.0, 333 K, regime A (massive OU τ 100 fs, H at D "
             "mass: motion slowed; reported, not judged)", fontsize=8.5, color=TEXT1, va="top")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(out, dpi=200)


if __name__ == "__main__":
    main(*sys.argv[1:])
