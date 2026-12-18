#!/usr/bin/env python3
"""Integrated autocorrelation time of a census fraction, with Sokal's automatic window.

Usage (numpy: the MLMD venv):
  autocorr.py <prefix>.species.csv [--species AlCl4_m] [--block-frames 400] [-o out.json]

Series (from src/census.py): x(frame) = Al in fragments named --species / all Al of the frame
(sum of n_al * count; must be the same in every frame). A frame without that species gives 0.
Frames must be consecutive with one time step.

tau (in frames) = 1 + 2 sum_{t=1..M} rho(t): the statistical inefficiency, var(mean) =
var(x) tau / N (emcee's convention; Sokal's tau_int = 1/2 + sum rho is half of it). M is the
smallest window with M >= c tau(M), c = 5 (Sokal 1997; emcee's auto_window). rho: FFT
autocovariance of x - mean, biased, normalised by rho(0). Reliable only if a window was found
and N / tau >= 50. A constant series has no tau (null).
Also reported, not used by the rule: the mean of each block of --block-frames frames (trend)
and the block standard error for block lengths 2^k frames with at least 5 blocks (plateau).
Estimator fixed 2026-12-18 before any tau was computed (owner: "sim"; prod-T333.md).
"""
import argparse
import collections
import csv
import json
import sys

import numpy as np

C_WINDOW = 5.0
MIN_N_OVER_TAU = 50.0


def acf(x):
    """Normalised autocorrelation rho(t), t = 0..N-1 (biased autocovariance, FFT)."""
    x = np.asarray(x, float) - np.mean(x)
    n = len(x)
    f = np.fft.rfft(x, n=2 * n)
    a = np.fft.irfft(f * np.conj(f))[:n]
    return a / a[0]


def tau_sokal(x, c=C_WINDOW):
    """(tau in frames, window M, window found?) or (None, None, False) for a constant series."""
    x = np.asarray(x, float)
    if len(x) < 2 or np.all(x == x[0]):
        return None, None, False
    taus = 2.0 * np.cumsum(acf(x)) - 1.0
    ok = np.arange(len(taus)) >= c * taus
    if not ok.any():
        return float(taus[-1]), len(taus) - 1, False
    m = int(np.argmax(ok))
    return float(taus[m]), m, True


def read_series(path, species):
    """(frames, time_fs, x) from a census.py species CSV."""
    al_all, al_sp, time = collections.OrderedDict(), collections.Counter(), {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            k = int(r["frame"])
            n = int(r["n_al"]) * int(r["count"])
            al_all[k] = al_all.get(k, 0) + n
            time[k] = r["time_fs"]
            if r["species"] == species:
                al_sp[k] += n
    frames = list(al_all)
    if frames != list(range(frames[0], frames[0] + len(frames))):
        raise ValueError("{}: frames are not consecutive".format(path))
    if len(set(al_all.values())) != 1:
        raise ValueError("{}: the number of Al changes between frames".format(path))
    n_al = al_all[frames[0]]
    t = np.array([float(time[k]) for k in frames])
    if len(t) > 1 and not np.allclose(np.diff(t), t[1] - t[0]):
        raise ValueError("{}: time step is not constant".format(path))
    return frames, t, np.array([al_sp[k] / n_al for k in frames]), n_al


def block_stats(x, block):
    nb = len(x) // block
    return [float(m) for m in x[:nb * block].reshape(nb, block).mean(axis=1)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("species_csv")
    ap.add_argument("--species", default="AlCl4_m")
    ap.add_argument("--block-frames", type=int, default=400, help="trend blocks (frames)")
    ap.add_argument("-o", "--out", help="JSON summary (default: stdout)")
    args = ap.parse_args(argv)

    frames, t, x, n_al = read_series(args.species_csv, args.species)
    dt_ps = float(t[1] - t[0]) / 1000.0 if len(t) > 1 else None
    tau, window, found = tau_sokal(x)
    n = len(x)
    se_by_block = []
    b = 1
    while n // b >= 5:
        means = np.array(block_stats(x, b))
        se_by_block.append({"block_frames": b, "blocks": len(means),
                            "se": float(means.std(ddof=1) / np.sqrt(len(means)))})
        b *= 2
    out = {
        "input": args.species_csv, "species": args.species, "n_al": n_al,
        "frames": n, "first_frame": frames[0], "frame_ps": dt_ps,
        "mean": float(x.mean()), "std": float(x.std(ddof=1)) if n > 1 else None,
        "tau_frames": tau, "tau_ps": tau * dt_ps if tau is not None and dt_ps else None,
        "window_frames": window, "window_found": found,
        "n_over_tau": n / tau if tau else None,
        "reliable": bool(found and tau and n / tau >= MIN_N_OVER_TAU),
        "estimator": "tau = 1 + 2 sum rho, Sokal window c = {}".format(C_WINDOW),
        "block_means": {"block_frames": args.block_frames,
                        "means": block_stats(x, args.block_frames)},
        "se_by_block": se_by_block,
    }
    text = json.dumps(out, indent=1)
    if args.out:
        with open(args.out, "w") as f:
            f.write(text + "\n")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
