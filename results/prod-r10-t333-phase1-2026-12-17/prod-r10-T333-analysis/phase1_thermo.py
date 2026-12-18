#!/usr/bin/env python3
"""Phase 1 of the 333 K production (r = 1.0): guards, T, E_pot and drift of the three starts.

Exploration only, never judged (docs/experiments/prod-T333.md, Phases). Written 2026-12-17 by
the agent (owner: "comece a leitura"), after runs/pilot-r10-T400-energy/energy.py (registered
in results/pilot-r10-t400-energy-2026-12-16). Standard library only.
Usage: python3 -I runs/prod-r10-T333-analysis/phase1_thermo.py > runs/prod-r10-T333-analysis/phase1_thermo.txt
Checks first that the three runs share model sha256, dtype, box, stages, masses, guards and
composition (element counts of the first prod frame); refuses otherwise.
Guards: DONE present, no STOPPED file, no "STOPPED", "resuming" or "budget" line in mlmd.log.
Blocks: prod 0-200 ps in 10 blocks of 20 ps; second half (100-200 ps) mean with the standard
error of its 5 block means (and of 10 blocks of 10 ps, to see whether blocks are long enough).
Drift: least-squares slope of conserved_eV (E_pot + E_kin - energy the thermostat moved) over
all prod rows, in meV/atom/ps, as dtcheck_read.py. Pressure is not read: the model has no
trained stress (ADR-0019).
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


def slope(t, y):
    mt, my = sum(t) / len(t), sum(y) / len(y)
    return sum((a - mt) * (b - my) for a, b in zip(t, y)) / sum((a - mt) ** 2 for a in t)


def guards(d):
    log = open(os.path.join(d, "mlmd.log")).read().splitlines()
    bad = [x for x in log if "STOPPED" in x or "resuming" in x or "budget" in x]
    return {"DONE": os.path.exists(os.path.join(d, "DONE")),
            "STOPPED_file": os.path.exists(os.path.join(d, "STOPPED")),
            "flagged_log_lines": bad,
            "last_log_line": log[-1].split("] ", 1)[-1] if log else ""}


runs = {}
for s in STARTS:
    d = os.path.join(R, "prod-r10-T333-" + s)
    j = json.load(open(os.path.join(d, "run.json")))
    stages = [(g["name"], g["kind"], g.get("ps"), g.get("T_K"), g.get("dt_fs"), g.get("taut_fs"))
              for g in j["stages"]]
    key = (j["model"]["sha256"], j["dtype"], j["structure"]["box_A"], tuple(stages),
           tuple(sorted(j.get("masses_amu", {}).items())), j["min_distance_A"], j["check_every"])
    comp = first_frame_counts(os.path.join(d, "prod.xyz"))
    with open(os.path.join(d, "prod.thermo.csv")) as f:
        rows = list(csv.DictReader(f))
    col = {k: [float(r[k]) for r in rows] for k in ("time_ps", "T_K", "epot_eV", "conserved_eV",
                                                    "wall_s", "step")}
    runs[s] = dict(key=key, comp=comp, t=col["time_ps"], T=col["T_K"], epot=col["epot_eV"],
                   cons=col["conserved_eV"], wall=col["wall_s"][-1], steps=col["step"][-1],
                   n=len(rows), struct=os.path.basename(j["structure"]["path"]),
                   seed=j["seed"], commit=j["provenance"]["commit"], guards=guards(d))

ref = runs[STARTS[0]]
for s in STARTS[1:]:
    if runs[s]["key"] != ref["key"] or runs[s]["comp"] != ref["comp"]:
        raise SystemExit("refused: {} differs from {} in model/dtype/box/stages/masses/guards/"
                         "composition".format(s, STARTS[0]))
natoms = sum(ref["comp"].values())
nfu = ref["comp"]["Al"]  # AlCl3:urea formula units at r = 1.0 (1 Al each)
print("model sha256 {}, dtype {}, box {} A, masses {}".format(ref["key"][0], ref["key"][1],
                                                             ref["key"][2], dict(ref["key"][4])))
print("stages {}".format(list(ref["key"][3])))
print("composition {} ({} atoms, {} AlCl3 units)".format(dict(sorted(ref["comp"].items())),
                                                       natoms, nfu))
for s in STARTS:
    r = runs[s]
    print("{}: {} seed {} commit {} ({} prod rows, {}-{} ps)".format(
        s, r["struct"], r["seed"], r["commit"][:12], r["n"], r["t"][0], r["t"][-1]))

print("\nGuards (min_distance {} A, checked every {} steps):".format(ref["key"][5], ref["key"][6]))
for s in STARTS:
    g = runs[s]["guards"]
    print("{:5} DONE {}, STOPPED file {}, flagged log lines {}, last line '{}'".format(
        s, g["DONE"], g["STOPPED_file"], len(g["flagged_log_lines"]), g["last_log_line"]))
    for x in g["flagged_log_lines"]:
        print("      " + x)

print("\nSpeed (prod wall clock): " + "; ".join(
    "{} {:.2f} steps/s, {:.2f} h".format(s, runs[s]["steps"] / runs[s]["wall"], runs[s]["wall"] / 3600)
    for s in STARTS))

for name, key, fmt in [("E_pot (eV)", "epot", "{:14.2f}"), ("T (K)", "T", "{:14.2f}")]:
    print("\n{}, prod blocks of 20 ps:".format(name))
    print("block_ps " + " ".join("{:>14}".format(s) for s in STARTS))
    bm = {s: blocks(runs[s]["t"], runs[s][key], 0.0, 200.0, 20.0) for s in STARTS}
    for i in range(10):
        print("{:>3}-{:<4} ".format(20 * i, 20 * (i + 1)) + " ".join(fmt.format(bm[s][i]) for s in STARTS))

print("\nWhole prod: T mean, T std (rows); conserved-energy slope")
for s in STARTS:
    r = runs[s]
    m = sum(r["T"]) / r["n"]
    sd = math.sqrt(sum((v - m) ** 2 for v in r["T"]) / r["n"])
    sl = slope(r["t"], r["cons"])
    print("{:5} T {:.2f} K, std {:.2f} K; drift {:+.4f} eV/ps = {:+.4f} meV/atom/ps".format(
        s, m, sd, sl, 1000 * sl / natoms))

print("\nSecond half (100-200 ps): mean +- SE (5 blocks of 20 ps | 10 blocks of 10 ps)")
half = {}
for s in STARTS:
    r = runs[s]
    m5, se5 = mean_se(blocks(r["t"], r["epot"], 100.0, 200.0, 20.0))
    m10, se10 = mean_se(blocks(r["t"], r["epot"], 100.0, 200.0, 10.0))
    mT, seT = mean_se(blocks(r["t"], r["T"], 100.0, 200.0, 20.0))
    sl = slope([t for t in r["t"] if t >= 100.0], [e for t, e in zip(r["t"], r["epot"]) if t >= 100.0])
    half[s] = (m5, max(se5, se10))
    print("{:5} E_pot {:.2f} +- {:.2f} | +- {:.2f} eV; slope {:+.4f} eV/ps; T {:.2f} +- {:.2f} K"
          .format(s, m5, se5, se10, sl, mT, seT))

print("\nDifferences, second half (error: larger SE of each, in quadrature):")
for a, b in [("neut", "reag"), ("neut", "ion"), ("ion", "reag")]:
    d = half[a][0] - half[b][0]
    e = math.hypot(half[a][1], half[b][1])
    print("{} - {}: {:+.2f} +- {:.2f} eV/box = {:+.2f} +- {:.2f} meV/atom = {:+.2f} +- {:.2f} kJ/mol per AlCl3 unit"
          .format(a, b, d, e, 1000 * d / natoms, 1000 * e / natoms,
                  KJ_PER_EV * d / nfu, KJ_PER_EV * e / nfu))
