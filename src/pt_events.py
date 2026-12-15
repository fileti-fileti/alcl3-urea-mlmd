#!/usr/bin/env python3
"""Urea proton-transfer events per trajectory, and the reading rule of claim ID-3.

Rule: docs/experiments/warm300-pt-333K.md (fixed 2026-12-15). Python standard library only.

Usage:
  pt_events.py events <per_frame.csv> --seed <name> --kind aimd|mlmd [--replica k]
                      [--expect-frames 1001] [--min-frames 10] [-o events.json]
  pt_events.py judge <events.json> ... [--replicas-planned 3] [--seeds-planned 15]
                     [--min-seeds 12] [--max-stopped 5] [-o judge.json]

events: reads the per-frame CSV of src/urea_scan.py (--csv), one row per frame, frames 0, 1, 2...
A frame "with PT" has at least one ureate (3 H or fewer) or uronium (5 H or more). A stretch of
consecutive frames with PT is an event if it lasts at least --min-frames frames (10 frames =
50 fs at one frame every 5 fs), otherwise a flicker. complete = exactly --expect-frames frames.
judge: per seed, a_s = 1 if the AIMD trajectory has an event; R_s = complete MLMD replicas;
m_s = trajectories with an event among the R_s + 1 of the seed. Under the null (warm300 behaves
as PBE-D3(BJ) for this property) P(a_s = 1) = m_s / (R_s + 1), and T = sum of a_s is
Poisson-binomial (exact). p_excess = P(T <= observed), p_deficit = P(T >= observed).
Outcome: excess (p_excess < 0.05); deficit (p_deficit < 0.05); consistent (neither, and no seed
without an AIMD event has 2 or more replicas with an event); inconclusive otherwise.
Missing data: a replica that is not complete (or has no file) is left out; a seed with fewer than
2 complete replicas leaves the test; fewer than --min-seeds seeds in the test, or --max-stopped
or more replicas not complete in all, makes the reading inconclusive. A missing or incomplete
AIMD trajectory is an error: the rule does not cover it (the owner decides).
"""
import argparse
import csv
import json
import sys

ALPHA = 0.05


def pt_events(rows, min_frames):
    """rows: dicts with frame, ureate, uronium, tautomer (str or int). Returns the summary."""
    pt, taut = [], 0
    for i, r in enumerate(rows):
        if int(r["frame"]) != i:
            raise ValueError("frame {} found at row {}: frames must be 0, 1, 2, ...".format(
                r["frame"], i))
        pt.append(int(r["ureate"]) + int(r["uronium"]) > 0)
        taut += int(r["tautomer"]) > 0
    stretches, start = [], None
    for i, x in enumerate(pt + [False]):
        if x and start is None:
            start = i
        elif not x and start is not None:
            stretches.append((start, i - 1))
            start = None
    events = [s for s in stretches if s[1] - s[0] + 1 >= min_frames]
    flickers = [s for s in stretches if s[1] - s[0] + 1 < min_frames]
    n = len(pt)
    return {"frames": n, "min_frames": min_frames, "pt_frames": sum(pt),
            "pt_fraction": sum(pt) / n if n else None, "tautomer_frames": taut,
            "events": [list(s) for s in events], "n_events": len(events),
            "has_event": bool(events), "first_event_frame": events[0][0] if events else None,
            "flickers": len(flickers), "flicker_frames": sum(b - a + 1 for a, b in flickers)}


def read_csv(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    need = {"frame", "ureate", "uronium", "tautomer"}
    if rows and not need <= set(rows[0]):
        raise ValueError("{}: columns {} missing".format(path, sorted(need - set(rows[0]))))
    return rows


def poisson_binomial(ps):
    """pmf[k] = P(sum of independent Bernoulli(p_i) = k)."""
    pmf = [1.0]
    for p in ps:
        new = [0.0] * (len(pmf) + 1)
        for k, q in enumerate(pmf):
            new[k] += q * (1 - p)
            new[k + 1] += q * p
        pmf = new
    return pmf


def judge(summaries, replicas_planned=3, seeds_planned=15, min_seeds=12, max_stopped=5):
    """summaries: events outputs (dicts with seed, kind, replica, complete, has_event)."""
    seeds = {}
    for s in summaries:
        d = seeds.setdefault(s["seed"], {"aimd": None, "mlmd": {}})
        if s["kind"] == "aimd":
            if d["aimd"] is not None:
                raise ValueError("seed {}: two AIMD trajectories".format(s["seed"]))
            d["aimd"] = s
        elif s["kind"] == "mlmd":
            if s["replica"] in d["mlmd"]:
                raise ValueError("seed {}: replica {} twice".format(s["seed"], s["replica"]))
            d["mlmd"][s["replica"]] = s
        else:
            raise ValueError("kind must be aimd or mlmd, got {!r}".format(s["kind"]))
    if len(seeds) > seeds_planned:
        raise ValueError("{} seeds given, {} planned".format(len(seeds), seeds_planned))
    table, stopped_total = [], 0
    for name in sorted(seeds):
        d = seeds[name]
        if d["aimd"] is None or not d["aimd"]["complete"]:
            raise ValueError("seed {}: AIMD trajectory missing or not complete; the rule does "
                             "not cover it".format(name))
        if len(d["mlmd"]) > replicas_planned:
            raise ValueError("seed {}: {} replicas, {} planned".format(
                name, len(d["mlmd"]), replicas_planned))
        done = [r for r in d["mlmd"].values() if r["complete"]]
        stopped = replicas_planned - len(done)
        stopped_total += stopped
        a = int(d["aimd"]["has_event"])
        rep_events = sum(int(r["has_event"]) for r in done)
        R = len(done)
        row = {"seed": name, "a": a, "R": R, "stopped": stopped, "replica_events": rep_events,
               "m": a + rep_events, "in_test": R >= 2}
        row["p_event"] = row["m"] / (R + 1) if row["in_test"] else None
        table.append(row)
    stopped_total += replicas_planned * (seeds_planned - len(seeds))
    test = [r for r in table if r["in_test"]]
    pmf = poisson_binomial([r["p_event"] for r in test])
    t_obs = sum(r["a"] for r in test)
    p_excess = sum(pmf[:t_obs + 1])
    p_deficit = sum(pmf[t_obs:])
    flagged = [r["seed"] for r in test if r["a"] == 0 and r["replica_events"] >= 2]
    missing = len(test) < min_seeds or stopped_total >= max_stopped
    if missing:
        outcome = "inconclusive"
    elif p_excess < ALPHA:
        outcome = "excess"
    elif p_deficit < ALPHA:
        outcome = "deficit"
    elif flagged:
        outcome = "inconclusive"
    else:
        outcome = "consistent"
    return {"rule": "docs/experiments/warm300-pt-333K.md", "alpha": ALPHA,
            "params": {"replicas_planned": replicas_planned, "seeds_planned": seeds_planned,
                       "min_seeds": min_seeds, "max_stopped": max_stopped},
            "seeds": table, "seeds_in_test": len(test), "stopped_total": stopped_total,
            "missing_data_inconclusive": missing, "t_obs": t_obs, "p_excess": p_excess,
            "p_deficit": p_deficit, "flagged_seeds": flagged, "outcome": outcome}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    e = sub.add_parser("events", help="events of one trajectory")
    e.add_argument("csv")
    e.add_argument("--seed", required=True)
    e.add_argument("--kind", required=True, choices=["aimd", "mlmd"])
    e.add_argument("--replica", type=int, default=None)
    e.add_argument("--expect-frames", type=int, default=1001)
    e.add_argument("--min-frames", type=int, default=10)
    e.add_argument("-o", "--out", default=None)
    j = sub.add_parser("judge", help="reading rule over the events files")
    j.add_argument("events", nargs="+")
    j.add_argument("--replicas-planned", type=int, default=3)
    j.add_argument("--seeds-planned", type=int, default=15)
    j.add_argument("--min-seeds", type=int, default=12)
    j.add_argument("--max-stopped", type=int, default=5)
    j.add_argument("-o", "--out", default=None)
    a = ap.parse_args(argv)
    if a.cmd == "events":
        if (a.kind == "mlmd") != (a.replica is not None):
            ap.error("--replica is required for mlmd and not allowed for aimd")
        out = {"csv": a.csv, "seed": a.seed, "kind": a.kind, "replica": a.replica,
               "expect_frames": a.expect_frames}
        out.update(pt_events(read_csv(a.csv), a.min_frames))
        out["complete"] = out["frames"] == a.expect_frames
        print("{} {}{}: {} frames (complete {}), PT frames {}, events {}, flickers {}".format(
            a.seed, a.kind, "" if a.replica is None else " " + str(a.replica), out["frames"],
            out["complete"], out["pt_frames"], out["n_events"], out["flickers"]))
    elif a.cmd == "judge":
        summaries = []
        for p in a.events:
            with open(p) as f:
                summaries.append(json.load(f))
        out = judge(summaries, a.replicas_planned, a.seeds_planned, a.min_seeds, a.max_stopped)
        print("seed          a  R  stopped  replica_events  m  p_event")
        for r in out["seeds"]:
            print("{:<12} {:>2} {:>2} {:>8} {:>15} {:>2}  {}".format(
                r["seed"], r["a"], r["R"], r["stopped"], r["replica_events"], r["m"],
                "out" if r["p_event"] is None else "{:.3f}".format(r["p_event"])))
        print("seeds in test {}, stopped {}, T observed {}, p_excess {:.4g}, p_deficit {:.4g}, "
              "flagged {}: {}".format(out["seeds_in_test"], out["stopped_total"], out["t_obs"],
                                      out["p_excess"], out["p_deficit"], out["flagged_seeds"],
                                      out["outcome"].upper()))
    else:
        ap.error("choose events or judge")
    if a.out:
        with open(a.out, "w") as f:
            json.dump(out, f, indent=1)
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
