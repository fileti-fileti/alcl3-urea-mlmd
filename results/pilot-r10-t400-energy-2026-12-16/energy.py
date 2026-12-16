#!/usr/bin/env python3
"""Potential energy of the three 400 K pilot starts (reag, ion, neut), block averages.

Exploration only (status block, Now item 4; no claim). Written 2026-12-16 by the agent
(owner: "Começa com o item 4"). Standard library only.
Usage: python3 -I runs/pilot-r10-T400-energy/energy.py > runs/pilot-r10-T400-energy/energy.txt
Checks first that the three runs share model sha256, dtype, box, stages and composition
(element counts of the first eq frame); refuses otherwise.
Blocks: prod 0-200 ps in 10 blocks of 20 ps; second half (100-200 ps) mean with the standard
error of its 5 block means (and of 10 blocks of 10 ps, to see whether blocks are long enough).
"""
import csv
import json
import math
import os
from collections import Counter

R = "/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd/runs"
STARTS = ["reag", "ion", "neut"]
KJ_PER_EV = 96.485332  # kJ/mol per eV


def first_frame_counts(path):
    with open(path) as f:
        n = int(f.readline())
        f.readline()
        return Counter(f.readline().split()[0] for _ in range(n))


def blocks(t, x, t0, t1, width):
    out = []
    a = t0
    while a < t1 - 1e-9:
        sel = [v for tt, v in zip(t, x) if a <= tt < a + width or (a + width >= t1 and tt == t1)]
        out.append(sum(sel) / len(sel))
        a += width
    return out


def mean_se(bm):
    m = sum(bm) / len(bm)
    sd = math.sqrt(sum((b - m) ** 2 for b in bm) / (len(bm) - 1))
    return m, sd / math.sqrt(len(bm))


runs = {}
for s in STARTS:
    d = os.path.join(R, "pilot-r10-T400-" + s)
    j = json.load(open(os.path.join(d, "run.json")))
    stages = [(g["name"], g["kind"], g.get("ps"), g.get("T_K"), g.get("dt_fs"), g.get("taut_fs"))
              for g in j["stages"]]
    key = (j["model"]["sha256"], j["dtype"], j["structure"]["box_A"], tuple(stages))
    comp = first_frame_counts(os.path.join(d, "eq.xyz"))
    with open(os.path.join(d, "prod.thermo.csv")) as f:
        rows = list(csv.DictReader(f))
    t = [float(r["time_ps"]) for r in rows]
    runs[s] = dict(key=key, comp=comp, t=t,
                   epot=[float(r["epot_eV"]) for r in rows],
                   T=[float(r["T_K"]) for r in rows],
                   p=[float(r["pressure_bar"]) for r in rows],
                   n=len(rows), struct=os.path.basename(j["structure"]["path"]))

ref = runs[STARTS[0]]
for s in STARTS[1:]:
    if runs[s]["key"] != ref["key"] or runs[s]["comp"] != ref["comp"]:
        raise SystemExit("refused: {} differs from {} in model/dtype/box/stages/composition".format(
            s, STARTS[0]))
natoms = sum(ref["comp"].values())
nfu = ref["comp"]["Al"]  # AlCl3:urea formula units at r = 1.0 (1 Al each)
print("model sha256 {}, dtype {}, box {} A".format(ref["key"][0], ref["key"][1], ref["key"][2]))
print("composition {} ({} atoms, {} AlCl3 units)".format(dict(sorted(ref["comp"].items())),
                                                       natoms, nfu))
for s in STARTS:
    r = runs[s]
    print("{}: {} ({} prod rows, {}-{} ps)".format(s, r["struct"], r["n"], r["t"][0], r["t"][-1]))

print("\nE_pot (eV), prod blocks of 20 ps:")
print("block_ps " + " ".join("{:>14}".format(s) for s in STARTS))
bm20 = {s: blocks(runs[s]["t"], runs[s]["epot"], 0.0, 200.0, 20.0) for s in STARTS}
for i in range(10):
    print("{:>3}-{:<4} ".format(20 * i, 20 * (i + 1)) +
          " ".join("{:14.2f}".format(bm20[s][i]) for s in STARTS))

print("\nSecond half (100-200 ps): mean +- SE (5 blocks of 20 ps | 10 blocks of 10 ps)")
half = {}
for s in STARTS:
    r = runs[s]
    m5, se5 = mean_se(blocks(r["t"], r["epot"], 100.0, 200.0, 20.0))
    m10, se10 = mean_se(blocks(r["t"], r["epot"], 100.0, 200.0, 10.0))
    mT, seT = mean_se(blocks(r["t"], r["T"], 100.0, 200.0, 20.0))
    mp, sep = mean_se(blocks(r["t"], r["p"], 100.0, 200.0, 20.0))
    half[s] = (m5, max(se5, se10))
    print("{:5} E_pot {:.2f} +- {:.2f} | +- {:.2f} eV;  T {:.2f} +- {:.2f} K;  p {:.0f} +- {:.0f} bar"
          .format(s, m5, se5, se10, mT, seT, mp, sep))

print("\nDifferences, second half (error: larger SE of each, in quadrature):")
for a, b in [("neut", "reag"), ("neut", "ion"), ("ion", "reag")]:
    d = half[a][0] - half[b][0]
    e = math.hypot(half[a][1], half[b][1])
    print("{} - {}: {:+.2f} +- {:.2f} eV/box = {:+.2f} +- {:.2f} meV/atom = {:+.2f} +- {:.2f} kJ/mol per AlCl3 unit"
          .format(a, b, d, e, 1000 * d / natoms, 1000 * e / natoms,
                  KJ_PER_EV * d / nfu, KJ_PER_EV * e / nfu))
