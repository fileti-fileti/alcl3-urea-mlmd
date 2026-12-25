#!/usr/bin/env python3
"""Apply the rule fixed in run_rdf.sh (2026-12-25) to <compare_new> (7 seeds) and <compare_old>
(8 seeds, 2026-12-21), rdf_compare.py outputs <seed>-s<k>.json. Stdlib only."""
import json
import os
import sys

TOL_R, ZMAX, MIN_REP = 0.04, 2.0, 2
NEW = ["r10_fora", "r10_neut", "r10_reag", "r13_neut", "r13_reag", "r15_neut", "r15_reag"]
OLD = ["r10_ion", "r10_mist", "r13_ionA", "r13_ionB", "r13_mist", "r15_ionA", "r15_ionB",
       "r15_mist"]
REPS = (1, 2, 3)


def load(d, seeds):
    out = {}
    for s in seeds:
        for k in REPS:
            with open(os.path.join(d, "{}-s{}.json".format(s, k))) as f:   # a missing file stops
                out[(s, k)] = json.load(f)["pairs"]
    return out


def fails(x):
    if x["status"] == "no peak":
        return None
    sg = lambda v: "+" if v > 0 else "-"
    q = []
    if abs(x["dr_peak_A"]) > TOL_R + 1e-9:
        q.append("r" + sg(x["dr_peak_A"]))
    if x["z_cn_min"] > ZMAX:
        q.append("c" + sg(x["dcn_min"]))
    return q


def seed_fails(rep, seeds, p):
    by_q = {}
    for s in seeds:
        n = {}
        for k in REPS:
            for q in fails(rep[(s, k)][p]) or []:
                n[q] = n.get(q, 0) + 1
        for q, c in n.items():
            if c >= MIN_REP:
                by_q.setdefault(q, []).append(s)
    return by_q


def reading(title, rep, seeds, need):
    print("\n{} (disagreement if >= {} of {} seeds)".format(title, need, len(seeds)))
    bad = []
    for p in pairs:
        q = seed_fails(rep, seeds, p)
        d = any(len(v) >= need for v in q.values())
        bad += [p] if d else []
        print("{:6} {:13} {}".format(p, "DISAGREEMENT" if d else "agreement", q or "-"))
    print("READING: " + ("disagreement for " + ", ".join(bad) if bad else "agreement for every pair"))


new, old = load(sys.argv[1], NEW), load(sys.argv[2], OLD)
pairs = list(new[(NEW[0], 1)])
print("rule: |dr_peak| <= {} A and z_cn <= {}; seed fails if >= {}/3 replicas, same quantity+sign"
      .format(TOL_R, ZMAX, MIN_REP))
print("per replica: r = peak shift fail, c = cn fail, sign of MLMD - AIMD; . pass; - not judged")
print("{:12}".format("seed-rep") + "".join("{:>7}".format(p) for p in pairs))
for (s, k), x in new.items():
    c = [fails(x[p]) for p in pairs]
    print("{:12}".format("{}-s{}".format(s, k))
          + "".join("{:>7}".format("-" if q is None else "".join(q) or ".") for q in c))
reading("READING 1, the 7 seeds of 2026-12-23", new, NEW, 4)
both = dict(new)
both.update(old)
reading("READING 2, all 15 seeds", both, NEW + OLD, 8)
f = {p: seed_fails(new, ["r10_fora"], p) for p in pairs}
f = {p: sorted(q) for p, q in f.items() if q}
print("\nREADING 3, r10_fora (held out at 333 K): " + ("fails: {}".format(f) if f else "agreement for every pair"))

print("\nReported, not judged: size of the differences (MLMD - AIMD), 21 comparisons and r10_fora")
print("{:6} {:>7} {:>9} {:>17} {:>17} {:>15} {:>8} {:>17}".format(
    "pair", "cn_ref", "|dcn|med", "dcn min..max", "dr_peak min..max", "dg_pk % range", "z_g>2", "fora dcn s1..s3"))
for p in pairs:
    x = [new[key][p] for key in new if new[key][p]["status"] != "no peak"]
    if not x:
        continue
    dc = [v["dcn_min"] for v in x]
    dr = [v["dr_peak_A"] for v in x]
    dg = [100 * v["dg_peak"] / v["g_peak_ref"] for v in x]
    cn = [v["cn_min_ref"] for v in x]
    fo = [new[("r10_fora", k)][p] for k in REPS]
    print("{:6} {:7.2f} {:9.3f} {:>17} {:>17} {:>15} {:>8} {:>17}".format(
        p, sum(cn) / len(cn), sorted(abs(v) for v in dc)[len(dc) // 2],
        "{:+.3f}..{:+.3f}".format(min(dc), max(dc)), "{:+.2f}..{:+.2f}".format(min(dr), max(dr)),
        "{:+.1f}..{:+.1f}".format(min(dg), max(dg)),
        "{}/{}".format(sum(v["z_g_peak"] > 2 for v in x), len(x)),
        " ".join("-" if v["status"] == "no peak" else "{:+.2f}".format(v["dcn_min"]) for v in fo)))
