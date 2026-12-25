#!/usr/bin/env python3
"""Diagnostic written after summary.txt was read (2026-12-25); not part of the fixed rule. First-peak
height judged as in the owner's LEIA-ME (|dg| > 2 combined se), with the same counting: a seed fails
if >= 2 of 3 replicas fail with the same sign. Args: compare dirs. Stdlib only."""
import glob, json, os, sys
rep = {}
for d in sys.argv[1:]:
    for f in glob.glob(os.path.join(d, "*-s?.json")):
        s, k = os.path.basename(f)[:-5].rsplit("-s", 1)
        rep[(s, int(k))] = json.load(open(f))["pairs"]
seeds = sorted({s for s, _ in rep})
print("{} seeds, {} comparisons".format(len(seeds), len(rep)))
for p in next(iter(rep.values())):
    out, n = {"+": [], "-": []}, 0
    for s in seeds:
        x = [rep[(s, k)][p] for k in (1, 2, 3)]
        bad = [v for v in x if v["status"] != "no peak" and v["z_g_peak"] > 2]
        n += len(bad)
        for q in "+-":
            if sum((v["dg_peak"] > 0) == (q == "+") for v in bad) >= 2:
                out[q].append("{}({})".format(s, "/".join("{:+.0f}%".format(100 * v["dg_peak"] / v["g_peak_ref"]) for v in x)))
    print("{:6} z>2 in {:2}/{}  g+: {}  g-: {}".format(p, n, len(rep), out["+"] or "-", out["-"] or "-"))
