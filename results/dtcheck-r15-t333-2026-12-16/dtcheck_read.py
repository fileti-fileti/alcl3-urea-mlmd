#!/usr/bin/env python3
"""Apply the fixed reading rule of docs/experiments/dt-check-r15reag-T333.md (M1-M3).

Stdlib only. Usage, from the repo root:
  python3 -I runs/dtcheck-r15-T333-analysis/dtcheck_read.py [-o out.json]
Inputs: runs/dtcheck-r15-T333-reag-<k>/{DONE,STOPPED,prod.thermo.csv,prod.xyz} and
runs/dtcheck-r15-T333-analysis/m3-<ou k>.bond_width.json (src/bond_width.py --blocks 20).
"""
import csv
import json
import math
import os
import sys

RUNS = "runs"
PFX = "dtcheck-r15-T333-reag-"
AN = os.path.join(RUNS, "dtcheck-r15-T333-analysis")
KINDS = ["ou05", "ou10", "ou10d", "nve05", "nve10", "nve10d"]
M2_LIMIT = 0.026  # meV/atom/ps
R_CUT = 0.03


def mean(x):
    return sum(x) / len(x)


def std(x):  # population std, as numpy's default
    m = mean(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / len(x))


def slope(t, y):
    mt, my = mean(t), mean(y)
    return sum((a - mt) * (b - my) for a, b in zip(t, y)) / sum((a - mt) ** 2 for a in t)


def natoms(run):
    with open(os.path.join(run, "prod.xyz")) as f:
        return int(f.readline())


def thermo(run):
    with open(os.path.join(run, "prod.thermo.csv")) as f:
        rows = list(csv.DictReader(f))
    col = {k: [float(r[k]) for r in rows] for k in rows[0]}
    t, n = col["time_ps"], natoms(run)
    first = [T for T, tt in zip(col["T_K"], t) if tt < 1.0]
    last = [T for T, tt in zip(col["T_K"], t) if tt > t[-1] - 1.0]
    sps = [v for v in col["steps_per_s"] if not math.isnan(v)]
    s = slope(t, col["conserved_eV"])
    return {"natoms": n, "rows": len(rows), "t_end_ps": t[-1],
            "conserved_slope_eV_ps": s, "conserved_slope_meV_atom_ps": 1e3 * s / n,
            "T_mean_K": mean(col["T_K"]), "T_first_ps_K": mean(first), "T_last_ps_K": mean(last),
            "etot_std_eV": std(col["etot_eV"]),
            "epot_first_ps_eV": mean([e for e, tt in zip(col["epot_eV"], t) if tt < 1.0]),
            "epot_last_ps_eV": mean([e for e, tt in zip(col["epot_eV"], t) if tt > t[-1] - 1.0]),
            "steps_per_s_mean": mean(sps)}


def m3(k):
    with open(os.path.join(AN, "m3-{}.bond_width.json".format(k))) as f:
        bw = json.load(f)
    w = [b["intact_std_A"] for b in bw["blocks"]]
    return {"blocks": len(w), "w_A": mean(w), "se_A": std(w) / math.sqrt(len(w)),
            "intact_mean_A": mean([b["intact_mean_A"] for b in bw["blocks"]]),
            "beyond_cut_total": sum(b["beyond_cut"] for b in bw["blocks"]), "bonds": bw["bonds"]}


def main(argv):
    out = {"runs": {}, "m3": {}, "verdict": {}}
    for k in KINDS:
        run = os.path.join(RUNS, PFX + k)
        r = thermo(run)
        r["M1_done"] = os.path.exists(os.path.join(run, "DONE"))
        r["M1_stopped"] = os.path.exists(os.path.join(run, "STOPPED"))
        r["M1_pass"] = r["M1_done"] and not r["M1_stopped"]
        if k.startswith("nve"):
            r["M2_pass"] = abs(r["conserved_slope_meV_atom_ps"]) <= M2_LIMIT
        out["runs"][k] = r
    for k in ["ou05", "ou10", "ou10d"]:
        out["m3"][k] = m3(k)
    ref = out["m3"]["ou05"]
    runs = out["runs"]
    ref_ok = runs["ou05"]["M1_pass"] and runs["nve05"]["M1_pass"] and runs["nve05"]["M2_pass"]
    out["verdict"]["reference_check"] = "pass" if ref_ok else "fail (whole test inconclusive)"
    for c in ["10", "10d"]:
        w = out["m3"]["ou" + c]
        R = w["w_A"] / ref["w_A"]
        se = R * math.sqrt((w["se_A"] / w["w_A"]) ** 2 + (ref["se_A"] / ref["w_A"]) ** 2)
        m12 = runs["ou" + c]["M1_pass"] and runs["nve" + c]["M1_pass"] and runs["nve" + c]["M2_pass"]
        if not ref_ok:
            v = "inconclusive (reference check failed)"
        elif m12 and abs(R - 1) + 2 * se <= R_CUT:
            v = "pass"
        elif (not m12) or abs(R - 1) - 2 * se > R_CUT:
            v = "fail"
        else:
            v = "inconclusive"
        out["verdict"][c] = {"R": R, "SE_R": se, "abs_R_minus_1_plus_2SE": abs(R - 1) + 2 * se,
                             "abs_R_minus_1_minus_2SE": abs(R - 1) - 2 * se,
                             "M1_M2_pass": m12, "outcome": v}
    print(json.dumps(out, indent=1))
    if len(argv) == 2 and argv[0] == "-o":
        with open(argv[1], "w") as f:
            json.dump(out, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
