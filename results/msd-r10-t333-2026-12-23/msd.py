"""Mean squared displacement per element from an xyz trajectory (cubic box, frames equally spaced).

Consecutive frames whose displacement exceeds L/2 in any component are unwrapped by the minimum
image (the driver does not wrap during MD; this only guards against it) and counted. MSD(tau) is
averaged over all time origins and all atoms of the element; the centre of mass is fixed by the
driver (FixCom). beta = slope of log MSD against log tau over [tau_max/10, tau_max].
Usage: msd.py <traj.xyz> <box_A> <frame_ps> <tau_max_ps> <out_prefix> <label>
"""
import json
import sys

import numpy as np

ELEMENTS = ["Al", "Cl", "C", "N", "O", "H"]


def read_xyz(path):
    frames, symbols = [], None
    with open(path) as f:
        while True:
            head = f.readline()
            if not head:
                break
            n = int(head)
            f.readline()
            rows = [f.readline().split() for _ in range(n)]
            if symbols is None:
                symbols = np.array([r[0] for r in rows])
            frames.append(np.array([[float(x) for x in r[1:4]] for r in rows]))
    return symbols, np.array(frames)


def main(path, box, frame_ps, tau_max_ps, prefix, label):
    L, frame_ps, tau_max_ps = float(box), float(frame_ps), float(tau_max_ps)
    sym, X = read_xyz(path)
    d = np.diff(X, axis=0)
    jumps = int((np.abs(d) > L / 2).sum())
    d -= L * np.round(d / L)
    U = np.concatenate([X[:1], X[0] + np.cumsum(d, axis=0)])
    nf = len(U)
    kmax = int(round(tau_max_ps / frame_ps))
    if kmax >= nf:
        sys.exit("tau_max longer than the trajectory")
    lags = np.unique(np.round(np.logspace(0, np.log10(kmax), 60)).astype(int))
    out = {"label": label, "traj": path, "frames": nf, "frame_ps": frame_ps, "box_A": L,
           "window_ps": (nf - 1) * frame_ps, "tau_max_ps": tau_max_ps, "jumps_unwrapped": jumps,
           "max_step_disp_A": float(np.abs(d).max()), "elements": {}}
    table = {"tau_ps": (lags * frame_ps).tolist()}
    for e in ELEMENTS:
        idx = np.where(sym == e)[0]
        msd = np.array([((U[k:, idx] - U[:-k, idx]) ** 2).sum(axis=2).mean() for k in lags])
        t = lags * frame_ps
        sel = t >= tau_max_ps / 10.0 - 1e-9
        beta = float(np.polyfit(np.log(t[sel]), np.log(msd[sel]), 1)[0])
        out["elements"][e] = {"atoms": int(len(idx)), "beta_last_decade": beta,
                              "msd_tau_max_A2": float(msd[-1]),
                              "rms_tau_max_A": float(np.sqrt(msd[-1]))}
        table[e] = msd.tolist()
    with open(prefix + ".json", "w") as f:
        json.dump(out, f, indent=1)
    with open(prefix + ".csv", "w") as f:
        f.write(",".join(["tau_ps"] + ELEMENTS) + "\n")
        for i in range(len(lags)):
            f.write(",".join("{:.6g}".format(table[c][i]) for c in ["tau_ps"] + ELEMENTS) + "\n")
    print("{}: {} frames, window {:.1f} ps, jumps unwrapped {}, max step {:.2f} A".format(
        label, nf, out["window_ps"], jumps, out["max_step_disp_A"]))
    for e, v in out["elements"].items():
        print("  {:2s} beta {:.3f}  MSD({:.0f} ps) {:.2f} A^2  rms {:.2f} A".format(
            e, v["beta_last_decade"], tau_max_ps, v["msd_tau_max_A2"], v["rms_tau_max_A"]))


if __name__ == "__main__":
    main(*sys.argv[1:])
