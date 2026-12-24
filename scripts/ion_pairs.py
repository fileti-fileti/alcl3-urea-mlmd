#!/usr/bin/env python3
"""y, the ion pairs per Al, frame by frame, from the species tables of src/census.py
(claims ID-4 and ID-5; docs/experiments/prod-T333-r13-r15.md, Reading rule).

  y = sum of |q_f| over the fragments with n_Al > 0 and q_f < 0, divided by N_Al,
  q_f = 3 n_Al - n_Cl (from the formula; proton-transfer charges, dH, are not counted).

n_Cl is read from the species name. The names write one Cl and no Cl alike (`AlCl...`), so
there the charge suffix decides; in every other case the suffix must agree with the formula.
A name that does not, or a N_Al that changes between frames, is an error.
Also given, reported and not judged: x_AlCl4_m, x_Al2Cl7_m and x_cation, the fractions of Al
in AlCl4-, in Al2Cl7- and in fragments with q_f > 0.
This script computes y only; it does not apply the reading rule. Standard library only, Python >= 3.6.

  python3 scripts/ion_pairs.py <prefix>.species.csv [more.species.csv ...] [-o y.csv]

Several files are pieces of one run, in order: their frames are kept as written, one row each.
"""
import argparse
import csv
import re
import sys

NAME_RE = re.compile(r"^Al(\d*)Cl(\d*)(?:U\d*)?(?:_(2?[pm]|q-?\d+))?(?:_iso[\d-]+)?(?:_ODD)?$")
SUFFIX = {None: 0, "p": 1, "m": -1, "2p": 2, "2m": -2}
FIELDS = ["frame", "step", "time_fs", "n_al", "y", "x_AlCl4_m", "x_Al2Cl7_m", "x_cation"]


def al_cl_charge(name, n_al):
    """(n_Cl, q) of a fragment with n_al > 0 Al atoms, from its neumann name."""
    m = NAME_RE.match(name)
    if not m or int(m.group(1) or 1) != n_al:
        raise ValueError("species {!r} with n_al {}: name not understood".format(name, n_al))
    tag = m.group(3)
    q = SUFFIX[tag] if tag in SUFFIX else int(tag[1:])
    n_cl = int(m.group(2)) if m.group(2) else 3 * n_al - q
    if (not m.group(2) and n_cl not in (0, 1)) or 3 * n_al - n_cl != q:
        raise ValueError("species {!r}: charge suffix and formula disagree".format(name))
    return n_cl, q


def read_frames(path):
    """Yield (frame, step, time_fs, [(name, n_al, count)]) in file order."""
    key, rows = None, []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            k = (r["frame"], r["step"], r["time_fs"])
            if k != key:
                if key is not None:
                    yield key + (rows,)
                key, rows = k, []
            rows.append((r["species"], int(r["n_al"]), int(r["count"])))
    if key is not None:
        yield key + (rows,)


def frame_y(rows):
    """{n_al, y, x_AlCl4_m, x_Al2Cl7_m, x_cation} of one frame."""
    total = anionic = cation = alcl4 = al2cl7 = 0
    for name, n_al, count in rows:
        if n_al == 0:
            continue
        q = al_cl_charge(name, n_al)[1]
        total += n_al * count
        if q < 0:
            anionic += -q * count
        elif q > 0:
            cation += n_al * count
        if name == "AlCl4_m":
            alcl4 += count
        elif name == "Al2Cl7_m":
            al2cl7 += 2 * count
    if total == 0:
        raise ValueError("a frame without Al")
    n = float(total)
    return {"n_al": total, "y": anionic / n, "x_AlCl4_m": alcl4 / n, "x_Al2Cl7_m": al2cl7 / n,
            "x_cation": cation / n}


def series(paths):
    out = []
    for p in paths:
        for frame, step, time_fs, rows in read_frames(p):
            d = frame_y(rows)
            if out and d["n_al"] != out[0]["n_al"]:
                raise ValueError("{} frame {}: N_Al {} != {}".format(
                    p, frame, d["n_al"], out[0]["n_al"]))
            d.update(frame=frame, step=step, time_fs=time_fs)
            out.append(d)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("species", nargs="+", help="<prefix>.species.csv files of one run, in order")
    ap.add_argument("-o", help="write the per-frame table here (csv)")
    a = ap.parse_args(argv)
    s = series(a.species)
    if not s:
        ap.error("no frames")
    if a.o:
        with open(a.o, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(FIELDS)
            for d in s:
                w.writerow([d[k] if k in FIELDS[:4] else "{:.6f}".format(d[k]) for k in FIELDS])
    print("frames {}  N_Al {}  mean over all frames:  {}".format(
        len(s), s[0]["n_al"], "  ".join("{} {:.4f}".format(k, sum(d[k] for d in s) / len(s))
                                        for k in FIELDS[4:])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
