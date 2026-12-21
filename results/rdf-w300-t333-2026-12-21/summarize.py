#!/usr/bin/env python3
"""Apply the rule fixed in run_rdf.sh (2026-12-21) to compare/<seed>-s<k>.json (rdf_compare.py
output). Stdlib only. Per pair, replica: fail_r if |dr_peak| > 0.04 A, fail_cn if z_cn_min > 2.
Per pair and seed: a quantity fails with a sign if >= 2 of 3 replicas fail on it with that sign.
Per pair: disagreement if the same quantity and sign fail in >= 4 of the 8 seeds."""
import glob
import json
import os
import sys

TOL_R, ZMAX, MIN_REP, MIN_SEEDS = 0.04, 2.0, 2, 4
SEEDS = ["r10_ion", "r10_mist", "r13_ionA", "r13_ionB", "r13_mist", "r15_ionA", "r15_ionB",
         "r15_mist"]
d = sys.argv[1]
rep = {}
for s in SEEDS:
    for k in (1, 2, 3):
        f = os.path.join(d, "{}-s{}.json".format(s, k))
        if os.path.exists(f):
            rep[(s, k)] = json.load(open(f))["pairs"]
missing = [(s, k) for s in SEEDS for k in (1, 2, 3) if (s, k) not in rep]
pairs = list(next(iter(rep.values())))
sgn = lambda x: "+" if x > 0 else "-"
print("rule: |dr_peak| <= {} A and z_cn <= {}; seed fails if >= {}/3 replicas same quantity+sign;"
      " pair disagrees if >= {}/8 seeds".format(TOL_R, ZMAX, MIN_REP, MIN_SEEDS))
print("missing comparisons: {}".format(missing or "none"))
print("\nper replica (r = peak shift fail, c = cn fail, sign of test - AIMD; . = pass; - = not judged)")
print("{:9}".format("seed-rep") + "".join("{:>8}".format(p) for p in pairs))
seedfail = {p: {} for p in pairs}
for s in SEEDS:
    for k in (1, 2, 3):
        if (s, k) not in rep:
            continue
        cells = []
        for p in pairs:
            x = rep[(s, k)][p]
            if x["status"] == "no peak":
                cells.append("-")
                continue
            c = ""
            if abs(x["dr_peak_A"]) > TOL_R + 1e-9:
                c += "r" + sgn(x["dr_peak_A"])
                seedfail[p].setdefault((s, "r" + sgn(x["dr_peak_A"])), 0)
                seedfail[p][(s, "r" + sgn(x["dr_peak_A"]))] += 1
            if x["z_cn_min"] > ZMAX:
                c += "c" + sgn(x["dcn_min"])
                seedfail[p].setdefault((s, "c" + sgn(x["dcn_min"])), 0)
                seedfail[p][(s, "c" + sgn(x["dcn_min"]))] += 1
            cells.append(c or ".")
        print("{:9}".format("{}-s{}".format(s, k)) + "".join("{:>8}".format(c) for c in cells))
print("\nper pair: seeds failing (quantity+sign, >= {}/3 replicas)".format(MIN_REP))
verdict = {}
for p in pairs:
    by_q = {}
    for (s, q), n in seedfail[p].items():
        if n >= MIN_REP:
            by_q.setdefault(q, []).append(s)
    dis = {q: ss for q, ss in by_q.items() if len(ss) >= MIN_SEEDS}
    verdict[p] = "DISAGREEMENT" if dis else "agreement"
    print("{:6} {:13} {}".format(p, verdict[p], by_q or "-"))
print("\nr10_mist (held out of both trainings), per replica: see rows r10_mist-s1..s3 above")
print("\nREADING: " + ("agreement for every pair" if all(v == "agreement" for v in verdict.values())
                       else "disagreement for " + ", ".join(p for p, v in verdict.items()
                                                             if v != "agreement")))
