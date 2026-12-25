#!/usr/bin/env python3
"""Diagnostic written after summary.txt was read (2026-12-25); it does not enter the rule.
Al-Al and Cl-H first peak, AIMD and each replica: raw position (rdf_compare.py definition), the
position after a 0.10 A (5-bin) and 0.20 A (11-bin) running mean, g and se at the raw peak, and the
width of the region within 2 se of the AIMD maximum. Stdlib only. Args: rdf dirs (aimd/, mlmd/)."""
import csv, glob, os, sys

def read(path, p):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return ([float(x["r_center_A"]) for x in rows], [float(x["g_" + p]) for x in rows],
            [float(x["se_" + p]) for x in rows])

def smooth(g, h):
    return [sum(g[max(0, i - h):i + h + 1]) / len(g[max(0, i - h):i + h + 1]) for i in range(len(g))]

def peak(r, g):
    i0 = next(i for i, v in enumerate(g) if v >= 0.5)
    return max((i for i in range(i0, len(g)) if r[i] <= r[i0] + 1.0), key=lambda i: g[i])

for p in ("Al-Al", "Cl-H"):
    print("\n{:5} {:9} {:>6} {:>5} {:>5} {:>11}   {:>20} {:>20} {:>20}".format(
        p, "seed", "r_ref", "g", "se", "flat top A", "dr raw s1..s3", "dr 0.10 A s1..s3", "dr 0.20 A s1..s3"))
    for d in sys.argv[1:]:
        for a in sorted(glob.glob(os.path.join(d, "aimd", "*.rdf.csv"))):
            s = os.path.basename(a).split(".")[0]
            r, g, se = read(a, p)
            i = peak(r, g)
            top = [r[j] for j in range(len(g)) if abs(r[j] - r[i]) <= 1.0 and g[j] >= g[i] - 2 * se[i]]
            cells = []
            for h in (0, 2, 5):
                ref = r[peak(r, smooth(g, h))]
                v = []
                for k in (1, 2, 3):
                    rm, gm, _ = read(os.path.join(d, "mlmd", "{}.T333.mlmd-warm300-s{}.rdf.csv".format(s, k)), p)
                    v.append("{:+.2f}".format(rm[peak(rm, smooth(gm, h))] - ref))
                cells.append(" ".join(v))
            print("{:5} {:9} {:6.2f} {:5.2f} {:5.2f} {:5.2f}-{:5.2f}   {:>20} {:>20} {:>20}".format(
                p, s, r[i], g[i], se[i], min(top), max(top), *cells))
