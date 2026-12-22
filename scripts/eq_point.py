#!/usr/bin/env python3
"""End of equilibration from E_pot (prod-T333.md, Equilibration; owner's ok of 2026-12-22).

Rule: from t_min (200 ps of prod) on, every `step` ps (50), take the trailing `window` ps (200)
of E_pot, split it into two halves (100 ps each), and cut each half into blocks of `block` ps
(10). Equilibration is reached at the first t where |mean2 - mean1| < 2 * sqrt(SE1^2 + SE2^2),
SE = std(block means, ddof 1) / sqrt(n blocks). If it is not reached by t_max (2000 ps),
production starts at t_max anyway and the run is flagged "equilibration not reached".

Input: one or more <stage>.thermo.csv files of one run, in stage order (prod, prod1b, prod2,
...). Each later file restarts time_ps at 0 and its first row repeats the previous stage's last
frame: that row is dropped and the file's time is offset by the end of the previous one.
Standard library only, Python >= 3.6.

  python3 scripts/eq_point.py runs/<run>/prod.thermo.csv [runs/<run>/prod2.thermo.csv ...]
"""
import argparse
import bisect
import csv
import json
import math
import sys


def read_epot(paths):
    """(time_ps, epot_eV) of the joined stages, in order, time strictly increasing.

    A row whose time is not after the last kept one (a segment resumed from an earlier
    checkpoint) is dropped; so is a last row cut short by a job still writing.
    """
    out, offset = [], 0.0
    for k, p in enumerate(paths):
        with open(p) as f:
            rows = list(csv.DictReader(f))
        if k > 0:
            rows = rows[1:]
        for i, r in enumerate(rows):
            try:
                t, e = float(r["time_ps"]) + offset, float(r["epot_eV"])
            except (TypeError, ValueError):
                if k == len(paths) - 1 and i == len(rows) - 1:
                    break
                raise
            if not out or t > out[-1][0]:
                out.append((t, e))
        if out:
            offset = out[-1][0]
    return out


def half_stats(data, times, t0, t1, block):
    """Mean and block SE of E_pot over [t0, t1); None if a block is empty."""
    nb = int(round((t1 - t0) / block))
    sums, counts = [0.0] * nb, [0] * nb
    for t, e in data[bisect.bisect_left(times, t0):bisect.bisect_left(times, t1)]:
        i = min(int((t - t0) // block), nb - 1)
        sums[i] += e
        counts[i] += 1
    if min(counts) == 0:
        return None
    means = [s / c for s, c in zip(sums, counts)]
    m = sum(means) / nb
    var = sum((x - m) ** 2 for x in means) / (nb - 1)
    return m, math.sqrt(var / nb)


def scan(data, t_min=200.0, t_max=2000.0, step=50.0, window=200.0, block=10.0):
    t_end = data[-1][0] if data else 0.0
    times = [t for t, _ in data]
    checks, t_star = [], None
    t = t_min
    while t <= min(t_end, t_max) + 1e-9:
        h1 = half_stats(data, times, t - window, t - window / 2, block)
        h2 = half_stats(data, times, t - window / 2, t, block)
        if h1 is None or h2 is None:
            break
        diff = h2[0] - h1[0]
        se = math.sqrt(h1[1] ** 2 + h2[1] ** 2)
        ok = abs(diff) < 2 * se
        checks.append({"t_ps": t, "mean1_eV": h1[0], "mean2_eV": h2[0], "diff_eV": diff,
                       "se_eV": se, "pass": ok})
        if ok:
            t_star = t
            break
        t += step
    if t_star is not None:
        status = "reached"
    elif t_end >= t_max:
        status = "not reached by t_max"
    else:
        status = "not reached yet (data end {:.2f} ps)".format(t_end)
    return {"t_star_ps": t_star, "status": status, "data_end_ps": t_end, "checks": checks,
            "rule": {"t_min_ps": t_min, "t_max_ps": t_max, "step_ps": step,
                     "window_ps": window, "block_ps": block, "threshold": "2 SE"}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("thermo", nargs="+", help="<stage>.thermo.csv files of one run, in order")
    ap.add_argument("-o", help="write the JSON here as well")
    a = ap.parse_args(argv)
    res = scan(read_epot(a.thermo))
    res["inputs"] = a.thermo
    txt = json.dumps(res, indent=1)
    if a.o:
        with open(a.o, "w") as f:
            f.write(txt + "\n")
    for c in res["checks"]:
        print("t {:7.1f} ps  dE {:+8.3f} eV  2SE {:6.3f} eV  {}".format(
            c["t_ps"], c["diff_eV"], 2 * c["se_eV"], "pass" if c["pass"] else "-"))
    print("t* = {} ({})".format(res["t_star_ps"], res["status"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
