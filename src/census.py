#!/usr/bin/env python3
"""Species census frame by frame, with the neumann criterion (src/extract_species.py, verbatim).

Usage (numpy, scipy, ase: the MLMD venv):
  census.py <traj.xyz> --box <L_A> -o <prefix> [--start N] [--stop N]

Criterion: the functions `find_bonds`, `components` and `label` of src/extract_species.py,
the copy received from neumann (docs/handoffs/2026-12-18-neumann-extract-species.md; never
edited, sha256 checked by tests/test_census.py). Cubic cell of edge --box, pbc, no wrap (as
extract_species.py: the bond graph uses the minimum image). Species names are neumann's, verbatim.
Added here, nothing else: dH = n_H - 4 n_U of each fragment (n_U = n_C). A neumann name does not
tell a ureate from a uronium (both `_ODD`, charge from Al and Cl only): dH = -1 marks one H
missing (ureate), +1 one H too many (uronium). Also n_al, the Al atoms of each fragment, for
fractions of Al: names do not give it safely (a free Cl- is `AlCl_m` in neumann's naming).
dH is per fragment: a ureate and a uronium bonded into one fragment would add up to 0.

Frames: plain or extended xyz, one element order for all frames. The comment line gives the
step (`i = N`) and the time (`time = X`, fs, as written; empty if absent); a `Lattice="..."` in
it must equal the cubic --box within 1e-6 A. A truncated last frame (a running job) is dropped
and reported. Frame numbers count from 0 in the file.

Outputs:
  <prefix>.species.csv  frame, step, time_fs, species, n_al, dH, count  (a row per kind, frame)
  <prefix>.cn.csv       frame, step, time_fs, cn, count             (Al coordination numbers)
  <prefix>.json         inputs (sha256), box, frames read, partial last frame, versions
"""
import argparse
import collections
import csv
import hashlib
import json
import os
import re
import sys
from pathlib import Path

# One BLAS/OpenMP thread: extra threads only spin (same output, same wall time, 4x the CPU
# time that the login node's `ulimit -t 1800` counts). Measured 2026-12-18.
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extract_species as es  # noqa: E402

RE_STEP = re.compile(r"\bi\s*=\s*(\d+)")
RE_TIME = re.compile(r"\btime\s*=\s*([-+0-9.eE]+)")
RE_LATTICE = re.compile(r'Lattice="([^"]*)"')


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def iter_frames(path, box, info):
    """Yield (elements, positions, step, time_fs) per complete frame; info["partial_last_frame"]
    tells if a truncated last frame was dropped."""
    info["partial_last_frame"] = False
    sym0 = None
    with open(path) as f:
        while True:
            head = f.readline()
            if not head.strip():
                return
            n = int(head)
            comment = f.readline()
            rows = [f.readline().split() for _ in range(n)]
            if any(len(r) < 4 for r in rows):
                if f.read(1) == "":
                    info["partial_last_frame"] = True
                    return
                raise ValueError("{}: malformed frame".format(path))
            lat = RE_LATTICE.search(comment)
            if lat:
                cell = np.array([float(v) for v in lat.group(1).split()]).reshape(3, 3)
                if not np.allclose(cell, box * np.eye(3), rtol=0, atol=1e-6):
                    raise ValueError("{}: Lattice {} is not the cubic --box {}".format(
                        path, lat.group(1), box))
            sym = [r[0] for r in rows]
            if sym0 is None:
                sym0 = sym
            elif sym != sym0:
                raise ValueError("{}: element order changes between frames".format(path))
            step, time = RE_STEP.search(comment), RE_TIME.search(comment)
            yield (sym0, np.array([[float(v) for v in r[1:4]] for r in rows]),
                   step.group(1) if step else "", time.group(1) if time else "")


def census_frame(sym, X, box):
    """Counter {(name, n_al, dH): fragments} and Counter {CN: Al atoms} of one frame, as the loop of
    extract_species.main (cubic cell, pbc)."""
    from ase import Atoms
    atoms = Atoms(symbols=sym, positions=X, cell=[box, box, box], pbc=True)
    sym = atoms.get_chemical_symbols()
    i, j, D = es.find_bonds(atoms)
    adj = collections.defaultdict(list)
    for a, b, v in zip(i, j, D):
        adj[a].append((b, v))
    ncomp, lab = es.components(len(atoms), i, j)
    species, cn = collections.Counter(), collections.Counter()
    for a, s in enumerate(sym):
        if s == "Al":
            cn[len(adj[a])] += 1
    for c in range(ncomp):
        idx = list(np.where(lab == c)[0])
        fsyms = [sym[a] for a in idx]
        name, _ = es.label(fsyms, idx, adj, sym)
        n = collections.Counter(fsyms)
        dh = n.get("H", 0) - 4 * (n.get("C", 0) // es.C_PER_LIGAND)
        species[(name, n.get("Al", 0), dh)] += 1
    return species, cn


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("traj")
    ap.add_argument("--box", type=float, required=True, help="cubic cell edge (A)")
    ap.add_argument("-o", "--out", required=True, help="output prefix")
    ap.add_argument("--start", type=int, default=0, help="first frame (from 0)")
    ap.add_argument("--stop", type=int, default=None, help="frame to stop before")
    args = ap.parse_args(argv)

    import ase
    import scipy
    info, n_read = {}, 0
    out = Path(args.out)
    head = ["frame", "step", "time_fs"]
    with open(str(out) + ".species.csv", "w", newline="") as fs, \
            open(str(out) + ".cn.csv", "w", newline="") as fc:
        ws, wc = csv.writer(fs), csv.writer(fc)
        ws.writerow(head + ["species", "n_al", "dH", "count"])
        wc.writerow(head + ["cn", "count"])
        for k, (sym, X, step, time) in enumerate(iter_frames(args.traj, args.box, info)):
            if k < args.start:
                continue
            if args.stop is not None and k >= args.stop:
                break
            species, cn = census_frame(sym, X, args.box)
            for (name, n_al, dh), n in sorted(species.items()):
                ws.writerow([k, step, time, name, n_al, dh, n])
            for c, n in sorted(cn.items()):
                wc.writerow([k, step, time, c, n])
            n_read += 1
    summary = {
        "traj": str(Path(args.traj).resolve()), "traj_sha256": sha256(args.traj),
        "extract_species_sha256": sha256(es.__file__), "box_A": args.box,
        "start": args.start, "stop": args.stop, "frames": n_read,
        "partial_last_frame": info.get("partial_last_frame", False),
        "versions": {"python": sys.version.split()[0], "numpy": np.__version__,
                     "scipy": scipy.__version__, "ase": ase.__version__},
        "argv": sys.argv if argv is None else ["census.py"] + list(argv),
    }
    Path(str(out) + ".json").write_text(json.dumps(summary, indent=1) + "\n")
    print("{} frames -> {}.species.csv, {}.cn.csv".format(n_read, out, out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
