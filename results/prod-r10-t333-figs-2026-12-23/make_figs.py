"""Exploration figures of the r = 1.0 production at 333 K (prod-T333.md); reported, never judged.

Written 2026-12-23 by the agent (owner: "ok, registra e faz as figuras").
  1. fig-speciation: fraction of Al per census species, 20 ps blocks, one panel per start.
     Shown: the 7 species with the largest 20 ps block fraction in any start; the rest is
     "other" (the 8-colour cap of the palette). Al fraction of a species = n_al * count / 126.
  2. fig-xAlCl4: x(AlCl4-) per 20 ps block, the three starts on one axis (ID-1's quantity).
  3. fig-epot: E_pot per 10 ps block minus ion's mean over its production so far (t* to the end
     of its data), the three starts on one axis; t* of each run from scripts/eq_point.py (JSON).
Inputs: the census tables (prod time axis, joined) and the thermo files of each run, in stage
order; a later stage's first row repeats the previous stage's last one and is dropped. Blocks
with fewer than 90 % of their rows (ends, a running stage) are dropped.
Usage: make_figs.py <out_dir>   (paths below are fixed; run_figs.sh records commit and sha256)
"""
import csv
import collections
import hashlib
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

R = "/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd"
CEN = R + "/runs/prod-r10-T333-census"
N_AL = 126
STARTS = ["reag", "ion", "neut"]
CENSUS = {"reag": CEN + "/census-reag-0-1000.species.csv",
          "ion": CEN + "/census-ion-0-1000.species.csv",
          "neut": CEN + "/census-neut.species.csv"}
THERMO = {"reag": ["prod", "prod1b"], "ion": ["prod", "prod2"], "neut": ["prod", "prod2"]}
STAGE_PS = 200.0          # length of `prod`, the offset of the stage after it
FRAME_PS = 0.05
SPEC_BLOCK = 400          # frames: 20 ps
EPOT_BLOCK_PS = 10.0
N_SHOWN = 7

# Reference palette (dataviz skill, light mode): categorical slots in fixed order; text inks.
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"]
OTHER = "#c4c4c4"
TEXT1, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
START_COLOR = {"reag": SLOTS[0], "ion": SLOTS[1], "neut": SLOTS[2]}
START_NAME = {"reag": "reag (molecular)", "ion": "ion (ionic)", "neut": "neut (neutral)"}
PRETTY = {"AlCl4_m": r"AlCl$_4^-$", "AlCl2U2_p": r"[AlCl$_2$U$_2$]$^+$", "AlCl3U": r"AlCl$_3$U",
          "Al2Cl6U": r"Al$_2$Cl$_6$U", "Al2Cl6": r"Al$_2$Cl$_6$", "Al3Cl9U": r"Al$_3$Cl$_9$U",
          "Al2Cl7_m": r"Al$_2$Cl$_7^-$", "AlCl3": r"AlCl$_3$", "Al4Cl12U": r"Al$_4$Cl$_{12}$U"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def species_blocks(path):
    """{block: {species: mean Al fraction}} and {block: frames}, complete blocks only."""
    acc = collections.defaultdict(lambda: collections.defaultdict(float))
    frames = collections.defaultdict(set)
    with open(path) as f:
        for r in csv.DictReader(f):
            b = int(r["frame"]) // SPEC_BLOCK
            frames[b].add(r["frame"])
            acc[b][r["species"]] += int(r["n_al"]) * int(r["count"]) / N_AL
    out = {}
    for b in sorted(acc):
        n = len(frames[b])
        if n >= 0.9 * SPEC_BLOCK:
            out[b] = {s: v / n for s, v in acc[b].items()}
    return out


def epot_series(start):
    """(t_ps, epot_eV) on the prod time axis; complete rows only."""
    ts, es, offset = [], [], 0.0
    for i, stage in enumerate(THERMO[start]):
        path = "{}/runs/prod-r10-T333-{}/{}.thermo.csv".format(R, start, stage)
        with open(path) as f:
            rows = list(csv.DictReader(f))
        for j, r in enumerate(rows):
            if i > 0 and j == 0:
                continue
            try:
                t, e = float(r["time_ps"]) + offset, float(r["epot_eV"])
            except (TypeError, ValueError):
                continue
            ts.append(t)
            es.append(e)
        offset += STAGE_PS if i == 0 else 0.0
    return ts, es


def epot_blocks(ts, es):
    acc = collections.defaultdict(list)
    for t, e in zip(ts, es):
        acc[int(t // EPOT_BLOCK_PS)].append(e)
    full = max(len(v) for v in acc.values())
    return {b: sum(v) / len(v) for b, v in sorted(acc.items()) if len(v) >= 0.9 * full}


def style(ax):
    ax.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(TEXT2)
        ax.spines[s].set_linewidth(0.6)
    ax.tick_params(colors=TEXT2, labelcolor=TEXT2, width=0.6, labelsize=8)


def main(out):
    os.makedirs(out, exist_ok=True)
    blocks = {s: species_blocks(CENSUS[s]) for s in STARTS}
    peak = collections.defaultdict(float)
    for s in STARTS:
        for d in blocks[s].values():
            for k, v in d.items():
                peak[k] = max(peak[k], v)
    shown = [k for k, _ in sorted(peak.items(), key=lambda x: -x[1])[:N_SHOWN]]
    color = dict(zip(shown, SLOTS))

    with open(out + "/speciation-blocks.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["start", "t_mid_ps"] + shown + ["other"])
        for s in STARTS:
            for b, d in blocks[s].items():
                vals = [d.get(k, 0.0) for k in shown]
                w.writerow([s, (b + 0.5) * SPEC_BLOCK * FRAME_PS]
                           + ["{:.5f}".format(v) for v in vals + [1.0 - sum(vals)]])

    # 1. speciation, one panel per start (shared axes)
    fig, axes = plt.subplots(3, 1, figsize=(7.2, 7.4), sharex=True, sharey=True)
    for ax, s in zip(axes, STARTS):
        bs = sorted(blocks[s])
        t = [(b + 0.5) * SPEC_BLOCK * FRAME_PS for b in bs]
        layers = [[blocks[s][b].get(k, 0.0) for b in bs] for k in shown]
        other = [1.0 - sum(col) for col in zip(*layers)]
        ax.stackplot(t, *layers, other, colors=[color[k] for k in shown] + [OTHER],
                     edgecolor="white", linewidth=0.8)
        base = 0.0
        for k, ys in zip(shown + ["other"], layers + [other]):   # direct labels, wide bands only
            if ys[-1] >= 0.06:
                ax.text(t[-1] + 8, base + ys[-1] / 2, PRETTY.get(k, k), va="center",
                        fontsize=7.5, color=TEXT1)
            base += ys[-1]
        end_ps = (max(bs) + 1) * SPEC_BLOCK * FRAME_PS
        ax.set_title(START_NAME[s] + ("" if end_ps >= 1000 else
                     "  (census to {:.0f} ps; prod2 running)".format(end_ps)),
                     loc="left", fontsize=9, color=TEXT1)
        ax.set_ylim(0, 1)
        ax.set_xlim(0, 1000)
        ax.set_ylabel("fraction of Al", fontsize=8, color=TEXT2)
        style(ax)
    axes[-1].set_xlabel("prod time (ps)", fontsize=8, color=TEXT2)
    handles = [plt.Rectangle((0, 0), 1, 1, color=color[k]) for k in shown]
    handles.append(plt.Rectangle((0, 0), 1, 1, color=OTHER))
    fig.legend(handles, [PRETTY.get(k, k) for k in shown] + ["other"], loc="lower center",
               ncol=8, fontsize=7.5, frameon=False, labelcolor=TEXT1,
               handlelength=1.0, columnspacing=1.0)
    fig.text(0.01, 0.995, "Al speciation, r = 1.0, 333 K, warm300, 1512 atoms "
             "(20 ps blocks; U = urea; exploration, not judged)", fontsize=8, color=TEXT2,
             va="top")
    fig.tight_layout(rect=(0, 0.04, 0.93, 0.98))
    fig.savefig(out + "/fig-speciation-r10-T333.png", dpi=200)
    plt.close(fig)

    # 2. x(AlCl4-) for the three starts
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    for s in STARTS:
        bs = sorted(blocks[s])
        t = [(b + 0.5) * SPEC_BLOCK * FRAME_PS for b in bs]
        x = [blocks[s][b].get("AlCl4_m", 0.0) for b in bs]
        ax.plot(t, x, color=START_COLOR[s], linewidth=1.5)
        ax.text(t[-1] + 8, x[-1], START_NAME[s].split()[0], va="center", fontsize=8,
                color=TEXT1)
    ax.set_xlim(0, 1060)
    ax.set_ylim(-0.02, 0.56)
    ax.set_xlabel("prod time (ps)", fontsize=8, color=TEXT2)
    ax.set_ylabel(r"x(AlCl$_4^-$)  (1 Al = 1/126)", fontsize=8, color=TEXT2)
    ax.set_title(r"x(AlCl$_4^-$) per 20 ps block, r = 1.0, 333 K (exploration, not judged)",
                 loc="left", fontsize=9, color=TEXT1)
    style(ax)
    fig.tight_layout()
    fig.savefig(out + "/fig-xAlCl4-r10-T333.png", dpi=200)
    plt.close(fig)

    # 3. E_pot relative to ion's production mean so far
    eq = {s: json.load(open("{}/eq-{}.json".format(out, s))) for s in STARTS}
    series = {s: epot_series(s) for s in STARTS}
    t_ion = eq["ion"]["t_star_ps"]
    ion_t, ion_e = series["ion"]
    ref_vals = [e for t, e in zip(ion_t, ion_e) if t >= t_ion]
    ref = sum(ref_vals) / len(ref_vals)
    eb = {s: epot_blocks(*series[s]) for s in STARTS}
    with open(out + "/epot-blocks.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["start", "t_mid_ps", "epot_eV", "epot_minus_ref_eV"])
        for s in STARTS:
            for b, e in eb[s].items():
                w.writerow([s, (b + 0.5) * EPOT_BLOCK_PS, "{:.4f}".format(e),
                            "{:.4f}".format(e - ref)])
    # two panels, same quantity and units: full scale, and a zoom on ion and neut
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 5.6), sharex=True,
                                   gridspec_kw={"height_ratios": [1.4, 1]})
    curves = {}
    for s in STARTS:
        curves[s] = ([(b + 0.5) * EPOT_BLOCK_PS for b in eb[s]], [e - ref for e in eb[s].values()])
    for ax, starts in ((ax1, STARTS), (ax2, ["ion", "neut"])):
        for s in starts:
            t, y = curves[s]
            ax.plot(t, y, color=START_COLOR[s], linewidth=1.5)
        ax.axhline(0, color=TEXT2, linewidth=0.6)
        if t_ion is not None:
            ax.axvline(t_ion, color=START_COLOR["ion"], linewidth=0.8)
        style(ax)
    for s in STARTS:                                   # end labels on the full-scale panel
        t, y = curves[s]
        dy = {"reag": 0, "ion": -6, "neut": 7}[s]
        ax1.text(t[-1] + 8, y[-1] + dy, s, va="center", fontsize=8, color=TEXT1)
    for s in ("ion", "neut"):                          # and on the zoom
        t, y = curves[s]
        dy = {"ion": -1.5, "neut": 2.0}[s]
        ax2.text(t[-1] + 8, y[-1] + dy, s, va="center", fontsize=8, color=TEXT1)
    ax1.text(t_ion + 8, ax1.get_ylim()[1] * 0.92, "ion t*", fontsize=7.5, color=TEXT2)
    ax2.set_ylim(-3, 12)
    ax1.set_xlim(0, 1040)
    ax2.set_xlabel("prod time (ps)", fontsize=8, color=TEXT2)
    for ax in (ax1, ax2):
        ax.set_ylabel("ΔE$_{pot}$ (eV per box)", fontsize=8, color=TEXT2)
    note = "; ".join("{} {}".format(s, "t* = {:.0f} ps".format(eq[s]["t_star_ps"])
                                    if eq[s]["t_star_ps"] is not None else
                                    "not reached (data to {:.0f} ps)".format(eq[s]["data_end_ps"]))
                     for s in STARTS)
    ax1.set_title("E$_{pot}$ per 10 ps block minus ion's production mean, r = 1.0, 333 K (health)",
                  loc="left", fontsize=9, color=TEXT1)
    ax2.set_title("zoom on ion and neut", loc="left", fontsize=8, color=TEXT2)
    fig.text(0.01, 0.005, "t* (eq_point.py): " + note, fontsize=7.5, color=TEXT2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out + "/fig-epot-r10-T333.png", dpi=200)
    plt.close(fig)

    inputs = list(CENSUS.values()) + ["{}/runs/prod-r10-T333-{}/{}.thermo.csv".format(R, s, st)
                                      for s in STARTS for st in THERMO[s]]
    meta = {"shown_species": shown, "rule_shown": "top {} by largest 20 ps block fraction in "
            "any start; rest = other".format(N_SHOWN),
            "epot_ref_eV": ref, "epot_ref": "ion mean E_pot over prod t >= {} ps (t*) to the end "
            "of its data".format(t_ion),
            "t_star_ps": {s: eq[s]["t_star_ps"] for s in STARTS},
            "inputs": [{"path": p, "bytes": os.path.getsize(p), "sha256": sha256(p)}
                       for p in inputs],
            "matplotlib": matplotlib.__version__}
    with open(out + "/figs.json", "w") as f:
        json.dump(meta, f, indent=1)
    print("shown:", shown)
    print("E_pot reference {:.4f} eV (ion, t >= {} ps)".format(ref, t_ion))
    print("t*:", meta["t_star_ps"])


if __name__ == "__main__":
    main(sys.argv[1])
